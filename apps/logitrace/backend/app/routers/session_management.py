"""
LogiTrace: LMS Session & Classroom Management Router (Google Classroom Standard).
Enables creating reusable evaluation sessions, tracking student attempts,
resetting individual or class-wide sessions, and restarting evaluations from Question 1.
"""

from datetime import datetime, timezone
from typing import Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..auth import Principal, new_class_code, require_teacher, require_teacher_or_student
from ..db.database import get_db
from ..db.models import ClassRoom, Interaction, QuizSession, StudentAttempt, Student, MasterySnapshot, KnowledgeComponent

router = APIRouter(prefix="/api/sessions", tags=["LMS Session Management"])


class CreateSessionRequest(BaseModel):
    title: str = Field(..., examples=["Pertemuan 2: Jaringan VoIP & Server Softswitch DHCP"])
    class_rombel: str = Field(default="XI TKJ 1", examples=["XI TKJ 1"])
    session_number: int = Field(default=2, ge=1)
    max_items: int = Field(default=12, ge=6, le=50)
    allowed_kc_ids: Optional[List[str]] = Field(
        default=None,
        description="Optional list of KC IDs allowed in this meeting (KM-10). None/empty = all active KCs.",
    )


class UpdateSessionScopeRequest(BaseModel):
    title: Optional[str] = None
    max_items: Optional[int] = Field(default=None, ge=6, le=50)
    allowed_kc_ids: Optional[List[str]] = None


class SessionSummary(BaseModel):
    id: str
    class_rombel: str
    title: str
    session_number: int
    max_items: int
    allowed_kc_ids: Optional[List[str]] = None
    is_active: bool
    created_at: str
    total_students: int
    not_started_count: int
    in_progress_count: int
    completed_count: int


async def _validate_allowed_kcs(db: AsyncSession, kc_ids: Optional[List[str]]) -> Optional[List[str]]:
    """Normalize and validate optional session KC scope against active KCs."""
    if not kc_ids:
        return None
    seen = set()
    cleaned: List[str] = []
    for k in kc_ids:
        kid = str(k).strip()
        if kid and kid not in seen:
            seen.add(kid)
            cleaned.append(kid)
    if not cleaned:
        return None

    active_rows = (
        await db.execute(select(KnowledgeComponent.id).where(KnowledgeComponent.is_active == True))
    ).all()
    active_ids = {r[0] for r in active_rows}
    unknown = [kid for kid in cleaned if kid not in active_ids]
    if unknown:
        raise HTTPException(
            status_code=400,
            detail=f"KC tidak dikenal pada bank aktif: {', '.join(unknown)}",
        )
    return cleaned


@router.get("", response_model=List[SessionSummary])
async def list_sessions(class_rombel: Optional[str] = None, db: AsyncSession = Depends(get_db),
                        _: Principal = Depends(require_teacher_or_student)):
    """Lists all evaluation assignments/sessions with LMS progress metrics."""
    stmt = select(QuizSession).order_by(desc(QuizSession.created_at))
    if class_rombel:
        stmt = stmt.where(QuizSession.class_rombel == class_rombel)
    res = await db.execute(stmt)
    sessions = res.scalars().all()

    # Pre-aggregate attempt counts in a single query (O(1) database roundtrip)
    session_ids = [s.id for s in sessions]
    counts_map: Dict[str, Dict[str, int]] = {}
    if session_ids:
        att_stmt = (
            select(StudentAttempt.session_id, StudentAttempt.status, func.count(StudentAttempt.id))
            .where(StudentAttempt.session_id.in_(session_ids))
            .group_by(StudentAttempt.session_id, StudentAttempt.status)
        )
        att_res = await db.execute(att_stmt)
        for sid, att_status, cnt in att_res.all():
            if sid not in counts_map:
                counts_map[sid] = {}
            counts_map[sid][att_status] = cnt

    summaries = []
    for s in sessions:
        s_counts = counts_map.get(s.id, {})
        not_started = s_counts.get("NOT_STARTED", 0)
        in_progress = s_counts.get("IN_PROGRESS", 0)
        completed = s_counts.get("COMPLETED", 0)
        total = not_started + in_progress + completed

        summaries.append(
            SessionSummary(
                id=s.id,
                class_rombel=s.class_rombel,
                title=s.title,
                session_number=s.session_number,
                max_items=s.max_items,
                allowed_kc_ids=list(s.allowed_kc_ids) if s.allowed_kc_ids else None,
                is_active=s.is_active,
                created_at=s.created_at.isoformat(),
                total_students=total,
                not_started_count=not_started,
                in_progress_count=in_progress,
                completed_count=completed
            )
        )
    return summaries


@router.get("/active")
async def get_active_session(class_rombel: str = "XI TKJ 1", db: AsyncSession = Depends(get_db),
                             _: Principal = Depends(require_teacher_or_student)):
    """Returns currently active evaluation session for classroom."""
    stmt = select(QuizSession).where(
        QuizSession.class_rombel == class_rombel,
        QuizSession.is_active == True
    ).order_by(desc(QuizSession.created_at))
    res = await db.execute(stmt)
    active = res.scalar_one_or_none()
    if not active:
        # Fallback to the latest session
        stmt_latest = select(QuizSession).where(QuizSession.class_rombel == class_rombel).order_by(desc(QuizSession.created_at))
        res_latest = await db.execute(stmt_latest)
        active = res_latest.scalar_one_or_none()
        if not active:
            raise HTTPException(status_code=404, detail="No session found. Please initialize sessions.")

    return {
        "id": active.id,
        "title": active.title,
        "session_number": active.session_number,
        "max_items": active.max_items,
        "allowed_kc_ids": list(active.allowed_kc_ids) if active.allowed_kc_ids else None,
        "class_rombel": active.class_rombel,
        "is_active": active.is_active
    }


@router.post("", response_model=Dict)
async def create_new_session(req: CreateSessionRequest, db: AsyncSession = Depends(get_db),
                             _: Principal = Depends(require_teacher)):
    """
    Teacher creates a new evaluation assignment/session (like in Google Classroom).
    Automatically enrolls class students with fresh NOT_STARTED attempts.
    """
    validated_kcs = await _validate_allowed_kcs(db, req.allowed_kc_ids)

    # Deactivate older sessions in this class so new session becomes active
    old_stmt = select(QuizSession).where(QuizSession.class_rombel == req.class_rombel)
    old_res = await db.execute(old_stmt)
    for old_s in old_res.scalars().all():
        old_s.is_active = False

    cls_res = await db.execute(select(ClassRoom).where(ClassRoom.name == req.class_rombel))
    classroom = cls_res.scalar_one_or_none()

    new_session = QuizSession(
        classroom_id=classroom.id if classroom else None,
        class_rombel=req.class_rombel,
        title=req.title,
        session_number=req.session_number,
        max_items=req.max_items,
        allowed_kc_ids=validated_kcs,
        is_active=True,
        join_code=new_class_code(),
    )
    db.add(new_session)
    await db.flush()

    # Query students in this class
    std_stmt = select(Student).where(Student.class_rombel == req.class_rombel)
    std_res = await db.execute(std_stmt)
    students = std_res.scalars().all()

    # Create NOT_STARTED attempt for each student
    for st in students:
        attempt = StudentAttempt(
            student_id=st.id,
            session_id=new_session.id,
            status="NOT_STARTED",
            current_sequence=0,
            answered_item_ids=[]
        )
        db.add(attempt)

    await db.commit()
    return {
        "status": "success",
        "message": f"Session '{new_session.title}' created with {len(students)} enrolled students.",
        "session_id": new_session.id,
        "allowed_kc_ids": validated_kcs,
    }


@router.patch("/{session_id}/scope")
async def update_session_scope(
    session_id: str,
    req: UpdateSessionScopeRequest,
    db: AsyncSession = Depends(get_db),
    _: Principal = Depends(require_teacher),
):
    """Updates allowed_kc_ids, max_items, and/or title for an existing meeting session (KM-10)."""
    session = await db.get(QuizSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    fields_set = req.model_fields_set
    if "allowed_kc_ids" in fields_set:
        session.allowed_kc_ids = await _validate_allowed_kcs(db, req.allowed_kc_ids)
    if req.max_items is not None:
        session.max_items = req.max_items
    if req.title is not None and req.title.strip():
        session.title = req.title.strip()

    await db.commit()
    return {
        "status": "success",
        "session_id": session.id,
        "title": session.title,
        "max_items": session.max_items,
        "allowed_kc_ids": list(session.allowed_kc_ids) if session.allowed_kc_ids else None,
    }


@router.post("/{session_id}/activate")
async def activate_session(session_id: str, db: AsyncSession = Depends(get_db),
                           _: Principal = Depends(require_teacher)):
    """
    Sets this session as the active assignment for the classroom.
    """
    session = await db.get(QuizSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    stmt = select(QuizSession).where(QuizSession.class_rombel == session.class_rombel)
    res = await db.execute(stmt)
    for s in res.scalars().all():
        s.is_active = (s.id == session_id)
    session.join_code = new_class_code()  # new class code each time a session (re)opens
    await db.commit()

    return {
        "status": "success",
        "message": f"Sesi '{session.title}' sekarang aktif sebagai tugas utama kelas.",
        "active_session_id": session_id,
        "class_code": session.join_code
    }


@router.post("/{session_id}/deactivate")
async def deactivate_session(session_id: str, db: AsyncSession = Depends(get_db),
                             _: Principal = Depends(require_teacher)):
    """
    Sets this session inactive (archived/closed) without modifying any attempts or audit logs.
    """
    session = await db.get(QuizSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    session.is_active = False
    await db.commit()

    return {
        "status": "success",
        "message": f"Sesi '{session.title}' disetel tidak aktif.",
        "session_id": session_id,
        "is_active": False
    }


@router.post("/{session_id}/reset-all")
async def reset_session_for_all(
    session_id: str,
    reset_mastery: Optional[bool] = None,
    db: AsyncSession = Depends(get_db),
    _: Principal = Depends(require_teacher),
):
    """
    Resets all student attempts in this session to Question 1 (NOT_STARTED).
    By default, baseline mastery snapshots (0.25) are only reset on session 1 when no prior
    cross-session interactions exist, protecting accumulated P1..P(k-1) mastery (KM-10).
    """
    session = await db.get(QuizSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    # Fetch attempts
    att_stmt = select(StudentAttempt).where(StudentAttempt.session_id == session_id)
    att_res = await db.execute(att_stmt)
    attempts = att_res.scalars().all()

    for att in attempts:
        att.status = "NOT_STARTED"
        att.current_sequence = 0
        att.answered_item_ids = []
        att.current_item_id = None
        att.current_item_served_at = None
        att.final_mastery = None
        att.started_at = None
        att.completed_at = None

    std_stmt = select(Student.id).where(Student.class_rombel == session.class_rombel)
    std_res = await db.execute(std_stmt)
    student_ids = [r[0] for r in std_res.all()]

    should_reset_mastery = reset_mastery
    if should_reset_mastery is None:
        other_int_cnt = 0
        if student_ids:
            other_int_cnt = (
                await db.execute(
                    select(func.count(Interaction.id)).where(
                        Interaction.student_id.in_(student_ids),
                        Interaction.session_id != session_id,
                    )
                )
            ).scalar() or 0
        should_reset_mastery = (session.session_number == 1 and other_int_cnt == 0)

    if should_reset_mastery and student_ids:
        snap_stmt = select(MasterySnapshot).where(MasterySnapshot.student_id.in_(student_ids))
        snap_res = await db.execute(snap_stmt)
        for snap in snap_res.scalars().all():
            snap.current_mastery = 0.25
            snap.confidence = "low"

    await db.commit()

    return {
        "status": "success",
        "message": (
            f"Sesi '{session.title}' berhasil di-reset dari awal! Seluruh {len(attempts)} siswa dapat memulai kembali dari Soal 1."
            if should_reset_mastery
            else f"Percobaan pada sesi '{session.title}' di-reset ke Soal 1 untuk {len(attempts)} siswa (penguasaan dari pertemuan sebelumnya tetap dijaga)."
        ),
        "session_id": session_id,
        "reset_students_count": len(attempts),
        "mastery_reset": bool(should_reset_mastery),
    }


@router.post("/{session_id}/reset-student/{student_code}")
async def reset_student_attempt(
    session_id: str,
    student_code: str,
    reset_mastery: Optional[bool] = None,
    db: AsyncSession = Depends(get_db),
    principal: Principal = Depends(require_teacher_or_student),
):
    """
    Teacher resets an individual student's attempt to restart from Question 1.
    A logged-in student may restart only their own attempt, and only in the active session.
    Cross-session mastery is preserved on sessions > 1 unless reset_mastery=True.
    """
    if not principal.is_teacher:
        principal.assert_is_student(student_code)
    session = await db.get(QuizSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if not principal.is_teacher and not principal.wildcard and not session.is_active:
        raise HTTPException(status_code=409, detail="SESSION_INACTIVE: Sesi ini sudah tidak aktif.")

    std_stmt = select(Student).where(Student.anonymous_code == student_code)
    std_res = await db.execute(std_stmt)
    student = std_res.scalar_one_or_none()
    if not student:
        raise HTTPException(status_code=404, detail=f"Student '{student_code}' not found")

    att_stmt = select(StudentAttempt).where(
        StudentAttempt.session_id == session_id,
        StudentAttempt.student_id == student.id
    )
    att_res = await db.execute(att_stmt)
    attempt = att_res.scalar_one_or_none()
    if not attempt:
        # Create fresh attempt if missing
        attempt = StudentAttempt(
            student_id=student.id,
            session_id=session_id,
            status="NOT_STARTED",
            current_sequence=0,
            answered_item_ids=[]
        )
        db.add(attempt)
    else:
        attempt.status = "NOT_STARTED"
        attempt.current_sequence = 0
        attempt.answered_item_ids = []
        attempt.current_item_id = None
        attempt.current_item_served_at = None
        attempt.final_mastery = None
        attempt.started_at = None
        attempt.completed_at = None

    should_reset_mastery = reset_mastery
    if should_reset_mastery is None:
        other_int_cnt = (
            await db.execute(
                select(func.count(Interaction.id)).where(
                    Interaction.student_id == student.id,
                    Interaction.session_id != session_id,
                )
            )
        ).scalar() or 0
        should_reset_mastery = (session.session_number == 1 and other_int_cnt == 0)

    if should_reset_mastery:
        snap_stmt = select(MasterySnapshot).where(MasterySnapshot.student_id == student.id)
        snap_res = await db.execute(snap_stmt)
        for snap in snap_res.scalars().all():
            snap.current_mastery = 0.25
            snap.confidence = "low"

    await db.commit()

    return {
        "status": "success",
        "message": f"Siswa {student_code} berhasil di-reset ke Soal 1 untuk sesi ini.",
        "student_code": student_code,
        "mastery_reset": bool(should_reset_mastery),
    }


@router.get("/{session_id}/student/{student_code}/status")
async def get_student_session_status(session_id: str, student_code: str, db: AsyncSession = Depends(get_db),
                                     principal: Principal = Depends(require_teacher_or_student)):
    """
    Google Classroom style card: shows student their current status in this assignment:
    NOT_STARTED, IN_PROGRESS (item X of 20), or COMPLETED.
    """
    if not principal.is_teacher:
        principal.assert_is_student(student_code)
    std_stmt = select(Student).where(Student.anonymous_code == student_code)
    std_res = await db.execute(std_stmt)
    student = std_res.scalar_one_or_none()
    if not student:
        raise HTTPException(status_code=404, detail=f"Student '{student_code}' not found")

    session = await db.get(QuizSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    att_stmt = select(StudentAttempt).where(
        StudentAttempt.session_id == session_id,
        StudentAttempt.student_id == student.id
    )
    att_res = await db.execute(att_stmt)
    attempt = att_res.scalar_one_or_none()

    if not attempt:
        return {
            "status": "NOT_STARTED",
            "current_sequence": 0,
            "max_items": session.max_items,
            "session_title": session.title,
            "final_mastery": None
        }

    return {
        "status": attempt.status,
        "current_sequence": attempt.current_sequence,
        "max_items": session.max_items,
        "session_title": session.title,
        "final_mastery": attempt.final_mastery
    }
