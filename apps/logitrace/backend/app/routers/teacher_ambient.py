"""
LogiTrace: Teacher Ambient Dashboard Router & WebSocket (US-04).
Presents Top-3 Stuck Students priority cards and the student x KC mastery heatmap.
"""

import csv
import io
from datetime import datetime, timezone
from typing import Dict, List, Set, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse, PlainTextResponse
from sqlalchemy import case, desc, func, select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from .. import content_bank
from ..auth import is_teacher_request, require_teacher
from ..db.database import get_db, AsyncSessionLocal
from ..db.models import Student, KnowledgeComponent, Interaction, MasterySnapshot, QuizSession, StudentAttempt, Item, AgentLog, FocusEvent, utc_now
from ..engine.rte import response_time_effort
from ..schemas.ambient import TeacherAmbientState, TopStuckStudent, HeatmapCell, RapidGuessStudent, AppLeaveStudent
from ..schemas.summary import SessionSummaryResponse
from ..schemas.labeling import ItemLabelRequest, ItemLabelResult, ReviewQueueItem, LabelApprovalRequest
from ..rag.summary_service import summary_service
from ..rag.labeling_service import labeling_service

router = APIRouter(prefix="/api/teacher", tags=["Teacher Ambient Dashboard"],
                   dependencies=[Depends(require_teacher)])
# WebSocket lives on its own router: it authenticates from the cookie inside the handler.
ws_router = APIRouter(prefix="/api/teacher", tags=["Teacher Ambient Dashboard"])


class ConnectionManager:
    """Manages active WebSocket connections for teacher ambient dashboards."""
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast_state(self, state_dict: dict):
        dead_connections = []
        for connection in list(self.active_connections):
            try:
                await connection.send_json(state_dict)
            except Exception:
                dead_connections.append(connection)
        for dead in dead_connections:
            self.disconnect(dead)


ws_manager = ConnectionManager()

# A student is listed as "menjawab terlalu cepat" when >= RAPID_ALERT_MIN of their last
# RECENT_WINDOW answers in the session were rapid guesses.
RECENT_WINDOW = 5
RAPID_ALERT_MIN = 2
# Leaving the app: leaves shorter than this are ignored; open leaves older than STALE_AWAY_S
# (phone locked and put away, page closed) are not shown as "away now".
MIN_AWAY_MS = 3_000
STALE_AWAY_S = 15 * 60


async def compute_ambient_state(db: AsyncSession, session_id: Optional[str] = None) -> TeacherAmbientState:
    """Computes Top-3 Stuck Students and the class x KC mastery heatmap, optionally filtered by session."""
    # 0. Resolve target session & LMS student attempt metrics
    target_session = None
    if session_id:
        target_session = await db.get(QuizSession, session_id)
    if not target_session:
        stmt_active = select(QuizSession).where(
            QuizSession.class_rombel == "XI TKJ 1",
            QuizSession.is_active == True
        ).order_by(desc(QuizSession.created_at))
        res_active = await db.execute(stmt_active)
        target_session = res_active.scalar_one_or_none()

    not_started_cnt = 0
    in_progress_cnt = 0
    completed_cnt = 0
    attempt_map: Dict[str, StudentAttempt] = {}
    if target_session:
        att_stmt = select(StudentAttempt).where(StudentAttempt.session_id == target_session.id)
        att_res = await db.execute(att_stmt)
        for att in att_res.scalars().all():
            attempt_map[att.student_id] = att
            if att.status == "NOT_STARTED":
                not_started_cnt += 1
            elif att.status == "IN_PROGRESS":
                in_progress_cnt += 1
            elif att.status == "COMPLETED":
                completed_cnt += 1

    # 1. Fetch all students
    std_stmt = select(Student).order_by(Student.anonymous_code)
    std_res = await db.execute(std_stmt)
    students = std_res.scalars().all()

    # 2. Fetch KCs of the active content bank & resolve optional per-meeting KC scope (KM-10)
    kc_stmt = select(KnowledgeComponent).where(KnowledgeComponent.is_active == True)
    kc_res = await db.execute(kc_stmt)
    kcs = {kc.id: kc.name for kc in kc_res.scalars().all()}
    scoped_kc_list = (
        [kid for kid in target_session.allowed_kc_ids if kid in kcs]
        if target_session and target_session.allowed_kc_ids
        else None
    )
    scoped_kc_set = set(scoped_kc_list) if scoped_kc_list else set(kcs.keys())

    # 3. Fetch all snapshots
    snap_stmt = select(MasterySnapshot)
    snap_res = await db.execute(snap_stmt)
    snapshots = snap_res.scalars().all()

    # Map (student_id, kc_id) -> snapshot
    snap_map = {(s.student_id, s.kc_id): s for s in snapshots}

    # 4. Build Heatmap Cells (all active KCs for visual matrix consistency; class_avg & alerts stay strictly in-scope)
    heatmap_cells: List[HeatmapCell] = []
    total_mastery_sum = 0.0
    total_mastery_count = 0

    for student in students:
        for kc_id in kcs.keys():
            snap = snap_map.get((student.id, kc_id))
            m = snap.current_mastery if snap else 0.25
            conf = snap.confidence if snap else "low"
            heatmap_cells.append(
                HeatmapCell(
                    student_code=student.anonymous_code,
                    kc_id=kc_id,
                    mastery=round(m, 2),
                    confidence=conf
                )
            )
            if kc_id in scoped_kc_set:
                total_mastery_sum += m
                total_mastery_count += 1

    class_avg = total_mastery_sum / total_mastery_count if total_mastery_count > 0 else 0.25

    # 5. Detect Top-3 Stuck Students (strictly within KCs taught in this meeting's scope)
    recent_int_stmt = (
        select(Interaction)
        .options(selectinload(Interaction.item))
        .order_by(desc(Interaction.created_at))
        .limit(200)
    )
    if target_session:
        recent_int_stmt = recent_int_stmt.where(Interaction.session_id == target_session.id)
    recent_int_res = await db.execute(recent_int_stmt)
    recent_interactions = recent_int_res.scalars().all()

    # Calculate consecutive errors per student per KC
    stuck_candidates = []
    for student in students:
        # Avoid false alerts: skip students who have not started or have no answered items in this session
        if target_session:
            att = attempt_map.get(student.id)
            if not att or att.status == "NOT_STARTED" or not att.answered_item_ids:
                continue

        # Find lowest mastery KC for this student within this meeting's allowed KCs
        lowest_kc_id = None
        min_m = 1.0
        for kc_id in scoped_kc_set:
            snap = snap_map.get((student.id, kc_id))
            m = snap.current_mastery if snap else 0.25
            if m < min_m:
                min_m = m
                lowest_kc_id = kc_id

        if lowest_kc_id and min_m < 0.50:
            # Count consecutive errors on this KC
            consecutive_errs = 0
            has_attempts = False
            for it in recent_interactions:
                if it.student_id == student.id and it.item.primary_kc_id == lowest_kc_id:
                    has_attempts = True
                    if it.response_result == 0:
                        consecutive_errs += 1
                    else:
                        break

            # Only flag as stuck if student has actively attempted and experienced errors (avoids cold-start false alerts)
            if consecutive_errs >= 1 or (has_attempts and min_m < 0.30):
                stuck_candidates.append({
                    "student_code": student.anonymous_code,
                    "kc_id": lowest_kc_id,
                    "kc_name": kcs.get(lowest_kc_id, lowest_kc_id),
                    "mastery": min_m,
                    "consecutive_errors": consecutive_errs
                })

    # Sort candidates by lowest mastery and highest consecutive errors
    stuck_candidates.sort(key=lambda x: (x["mastery"], -x["consecutive_errors"]))
    top_3_data = stuck_candidates[:3]

    top_3_stuck: List[TopStuckStudent] = []
    for c in top_3_data:
        action_text = (
            f"Kunjungi meja siswa di Zona B; berikan bimbingan terarah "
            f"pada konsep dasar {c['kc_name']} tanpa menyebut jawaban kuis."
        )
        top_3_stuck.append(
            TopStuckStudent(
                student_code=c["student_code"],
                stuck_kc_id=c["kc_id"],
                stuck_kc_name=c["kc_name"],
                current_mastery=round(c["mastery"], 2),
                consecutive_errors=c["consecutive_errors"],
                recommended_action=action_text
            )
        )

    # 6. Rapid guessing (response-time effort) in this session
    rg_stmt = select(Interaction.student_id, Interaction.is_rapid_guess).order_by(Interaction.created_at)
    if target_session:
        rg_stmt = rg_stmt.where(Interaction.session_id == target_session.id)
    per_student: Dict[str, List[bool]] = {}
    for sid, flag in (await db.execute(rg_stmt)).all():
        per_student.setdefault(sid, []).append(bool(flag))
    code_by_id = {s.id: s.anonymous_code for s in students}
    all_flags = [f for flags in per_student.values() for f in flags]
    rapid_students: List[RapidGuessStudent] = []
    for sid, flags in per_student.items():
        recent = flags[-RECENT_WINDOW:]
        if sum(recent) >= RAPID_ALERT_MIN and sid in code_by_id:
            rapid_students.append(RapidGuessStudent(
                student_code=code_by_id[sid], recent_rapid=sum(recent), recent_window=len(recent),
                rapid_total=sum(flags), answered_total=len(flags)))
    rapid_students.sort(key=lambda r: (-r.recent_rapid, -r.rapid_total, r.student_code))

    # 7. Leaving the app (tab switch / other app) in this session
    fe_stmt = select(FocusEvent)
    if target_session:
        fe_stmt = fe_stmt.where(FocusEvent.session_id == target_session.id)
    now = utc_now()
    leaves: Dict[str, Dict[str, int]] = {}
    for ev in (await db.execute(fe_stmt)).scalars().all():
        left_at = ev.left_at if ev.left_at.tzinfo else ev.left_at.replace(tzinfo=now.tzinfo)
        open_s = (now - left_at).total_seconds()
        away = ev.away_ms if ev.away_ms is not None else (ev.client_away_ms
                                                           if ev.returned_at else int(open_s * 1000))
        rec = leaves.setdefault(ev.student_id, {"count": 0, "away": 0, "now": 0})
        if ev.returned_at is None and open_s <= STALE_AWAY_S:
            rec["now"] = 1
        if (away or 0) >= MIN_AWAY_MS:
            rec["count"] += 1
            rec["away"] += away
    leave_students = [
        AppLeaveStudent(student_code=code_by_id[sid], leave_count=r["count"],
                        away_seconds_total=r["away"] // 1000, is_away_now=bool(r["now"]))
        for sid, r in leaves.items() if sid in code_by_id and (r["count"] > 0 or r["now"])
    ]
    leave_students.sort(key=lambda a: (not a.is_away_now, -a.leave_count, -a.away_seconds_total, a.student_code))

    return TeacherAmbientState(
        app_leave_students=leave_students,
        class_rte=response_time_effort(all_flags),
        rapid_guess_students=rapid_students,
        class_rombel="XI TKJ 1",
        active_students_count=len(students),
        class_average_mastery=round(class_avg, 3),
        top_stuck_students=top_3_stuck,
        heatmap=heatmap_cells,
        timestamp=datetime.now(timezone.utc).isoformat(),
        session_id=target_session.id if target_session else None,
        session_title=target_session.title if target_session else None,
        session_number=target_session.session_number if target_session else None,
        allowed_kc_ids=scoped_kc_list,
        not_started_count=not_started_cnt,
        in_progress_count=in_progress_cnt,
        completed_count=completed_cnt
    )


@router.get("/kcs")
async def get_active_kcs():
    """KC list and fixed meeting presets of the active content bank for the teacher dashboard."""
    return {
        "bank": content_bank.active_bank_name(),
        "label": content_bank.bank_setting("label"),
        "kcs": content_bank.kc_meta(),
        "presets": content_bank.meeting_presets(),
    }


@router.get("/ambient", response_model=TeacherAmbientState)
async def get_teacher_ambient(session_id: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    """REST endpoint for ambient dashboard initial hydration, optionally filtered by session."""
    return await compute_ambient_state(db, session_id=session_id)


@ws_router.websocket("/ws/ambient")
async def websocket_teacher_ambient(websocket: WebSocket):
    """WebSocket stream for real-time ambient telemetry in Zone B."""
    if not is_teacher_request(websocket):
        await websocket.close(code=1008)  # policy violation: teacher login required
        return
    await ws_manager.connect(websocket)
    try:
        async with AsyncSessionLocal() as session:
            initial_state = await compute_ambient_state(session)
            await websocket.send_json(initial_state.model_dump())

        while True:
            # Keep socket open and handle incoming pings
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception:
        ws_manager.disconnect(websocket)


@router.get("/session-summary", response_model=SessionSummaryResponse)
@router.post("/session-summary", response_model=SessionSummaryResponse)
async def get_session_summary(
    session_id: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """
    US-06: Agent T3 — Session Narrative Summary & Peer-Tutoring Recommendations.
    Generates structured reflection for closing session (minute 80) and peer pairs.
    """
    return await summary_service.generate_session_summary(db=db, session_id=session_id)


@router.post("/items/label", response_model=ItemLabelResult)
async def label_new_item(
    req: ItemLabelRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    US-05: Agent T1 — Automatic Semantic Item Labeling.
    Suggests KC, Bloom level, difficulty and a confidence score for a new item.
    """
    return await labeling_service.label_item(req=req, db=db)


async def _load_item_session_map(db: AsyncSession):
    sessions_res = await db.execute(select(QuizSession.id, QuizSession.session_number, QuizSession.title, QuizSession.is_active))
    session_meta = {
        sid: {"id": sid, "session_number": snum, "title": title, "is_active": is_active}
        for sid, snum, title, is_active in sessions_res.all()
    }
    inter_res = await db.execute(
        select(Interaction.item_id, Interaction.session_id)
        .where(Interaction.session_id.is_not(None))
        .distinct()
    )
    item_sessions: Dict[str, Set[str]] = {}
    for item_id, sid in inter_res.all():
        if sid in session_meta:
            item_sessions.setdefault(item_id, set()).add(sid)
    return session_meta, item_sessions


def _csv_safe(val):
    if val is None:
        return ""
    s = str(val)
    if s and s[0] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + s
    return s


@router.get("/items/review-summary")
async def get_item_review_summary(db: AsyncSession = Depends(get_db)):
    """Per-meeting item counts and validation progress for the Tinjau Soal overview."""
    session_meta, item_sessions = await _load_item_session_map(db)
    items = (await db.execute(select(Item).where(Item.is_active == True))).scalars().all()

    per_session = {
        sid: {"total_items": 0, "reviewed_items": 0, "flagged_items": 0}
        for sid in session_meta
    }
    unassigned = {"total_items": 0, "reviewed_items": 0, "flagged_items": 0}
    total_unique_flagged = 0

    for item in items:
        label = await labeling_service.label_item(
            ItemLabelRequest(prompt_text=item.prompt_text, options=item.options, explanation=item.explanation)
        )
        is_flagged = label.needs_teacher_review or (label.primary_kc_id != item.primary_kc_id)
        is_reviewed = item.label_status == "ditinjau_guru"
        if is_flagged:
            total_unique_flagged += 1

        sids = item_sessions.get(item.id, set())
        if not sids:
            unassigned["total_items"] += 1
            if is_reviewed:
                unassigned["reviewed_items"] += 1
            if is_flagged:
                unassigned["flagged_items"] += 1
        else:
            for sid in sids:
                bucket = per_session[sid]
                bucket["total_items"] += 1
                if is_reviewed:
                    bucket["reviewed_items"] += 1
                if is_flagged:
                    bucket["flagged_items"] += 1

    return {
        "total_unique_flagged": total_unique_flagged,
        "sessions": per_session,
        "unassigned": unassigned,
    }


@router.get("/items/export")
async def export_meeting_items(
    session_id: Optional[str] = None,
    format: str = Query("json", pattern=r"^(json|csv)$"),
    db: AsyncSession = Depends(get_db),
):
    """Exports active curriculum items served in a specific meeting (or unassigned bank items)."""
    session_meta, item_sessions = await _load_item_session_map(db)
    scope_label = "semua"
    filename_stem = "logitrace_soal_semua"

    if session_id == "unassigned":
        scope_label = "bank_umum"
        filename_stem = "logitrace_soal_bank_umum"
    elif session_id:
        ses = session_meta.get(session_id)
        if not ses:
            raise HTTPException(status_code=404, detail=f"Sesi '{session_id}' tidak ditemukan.")
        scope_label = ses["title"]
        filename_stem = f"logitrace_soal_sesi_{ses['session_number']}_{session_id[:8]}"

    kc_rows = (await db.execute(select(KnowledgeComponent.id, KnowledgeComponent.name))).all()
    kc_names = {kid: name for kid, name in kc_rows}

    items = (await db.execute(select(Item).where(Item.is_active == True).order_by(Item.id))).scalars().all()
    records = []
    for item in items:
        sids = item_sessions.get(item.id, set())
        if session_id == "unassigned" and sids:
            continue
        if session_id and session_id != "unassigned" and session_id not in sids:
            continue
        sids_sorted = sorted(sids, key=lambda sid: (session_meta[sid]["session_number"], sid), reverse=True)
        snums_sorted = sorted({session_meta[sid]["session_number"] for sid in sids_sorted})
        opts = item.options or {}
        records.append({
            "item_id": item.id,
            "primary_kc_id": item.primary_kc_id,
            "primary_kc_name": kc_names.get(item.primary_kc_id, item.primary_kc_id),
            "indikator_id": item.indikator_id,
            "bloom_level": item.bloom_level,
            "jonassen_phase": item.jonassen_phase,
            "difficulty_nominal": item.difficulty_nominal,
            "is_calibration": item.is_calibration,
            "label_status": item.label_status,
            "prompt_text": item.prompt_text,
            "options": opts,
            "correct_answer": item.correct_answer,
            "explanation": item.explanation,
            "hint_item": item.hint_item,
            "session_ids": sids_sorted,
            "session_numbers": snums_sorted,
        })

    if format == "csv":
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow([
            "item_id", "primary_kc_id", "primary_kc_name", "indikator_id",
            "bloom_level", "jonassen_phase", "difficulty_nominal", "is_calibration",
            "label_status", "prompt_text", "option_a", "option_b", "option_c", "option_d",
            "correct_answer", "explanation", "hint_item", "session_numbers"
        ])
        for rec in records:
            opts = rec["options"]
            w.writerow([
                _csv_safe(rec["item_id"]),
                _csv_safe(rec["primary_kc_id"]),
                _csv_safe(rec["primary_kc_name"]),
                _csv_safe(rec["indikator_id"]),
                _csv_safe(rec["bloom_level"]),
                _csv_safe(rec["jonassen_phase"]),
                rec["difficulty_nominal"],
                rec["is_calibration"],
                _csv_safe(rec["label_status"]),
                _csv_safe(rec["prompt_text"]),
                _csv_safe(opts.get("A", "")),
                _csv_safe(opts.get("B", "")),
                _csv_safe(opts.get("C", "")),
                _csv_safe(opts.get("D", "")),
                _csv_safe(rec["correct_answer"]),
                _csv_safe(rec["explanation"]),
                _csv_safe(rec["hint_item"]),
                ",".join(str(n) for n in rec["session_numbers"]),
            ])
        return PlainTextResponse(
            content="\ufeff" + buf.getvalue(),
            media_type="text/csv; charset=utf-8",
            headers={"Content-Disposition": f'attachment; filename="{filename_stem}.csv"'},
        )

    return JSONResponse(
        content={
            "scope": scope_label,
            "session_id": session_id,
            "record_count": len(records),
            "items": records,
        },
        headers={"Content-Disposition": f'attachment; filename="{filename_stem}.json"'},
    )


@router.get("/items/review-queue", response_model=List[ReviewQueueItem])
async def get_item_review_queue(
    session_id: Optional[str] = None,
    limit: int = Query(20, ge=1, le=500),
    db: AsyncSession = Depends(get_db)
):
    """
    US-05: Teacher Review Queue.

    Items are re-labelled by the rule-based T1 classifier. An item enters the queue when
    the classifier confidence is < 0.60 or its suggested KC disagrees with the stored KC.
    Each item includes the meeting sessions where it has appeared in student interactions.
    Lowest confidence first.
    """
    session_meta, item_sessions = await _load_item_session_map(db)
    session_num_map = {sid: m["session_number"] for sid, m in session_meta.items()}

    stmt = select(Item).where(Item.is_active == True)
    res = await db.execute(stmt)
    items = res.scalars().all()

    flagged = []
    for item in items:
        sids = item_sessions.get(item.id, set())
        if session_id and session_id not in sids:
            continue
        label = await labeling_service.label_item(
            ItemLabelRequest(prompt_text=item.prompt_text, options=item.options, explanation=item.explanation)
        )
        disagrees = label.primary_kc_id != item.primary_kc_id
        if label.needs_teacher_review or disagrees:
            status = "pending_review" if label.needs_teacher_review else "kc_mismatch"
            flagged.append((label.confidence, item, status, sids))

    flagged.sort(key=lambda x: x[0])
    result = []
    for conf, item, status, sids in flagged[:limit]:
        sids_sorted = sorted(sids, key=lambda sid: (session_num_map[sid], sid), reverse=True)
        snums_sorted = sorted({session_num_map[sid] for sid in sids_sorted})
        result.append(
            ReviewQueueItem(
                item_id=item.id,
                prompt_text=item.prompt_text,
                options=item.options,
                current_primary_kc_id=item.primary_kc_id,
                current_indikator_id=item.indikator_id,
                current_bloom_level=item.bloom_level,
                current_jonassen_phase=item.jonassen_phase,
                current_difficulty=item.difficulty_nominal,
                confidence=conf,
                status=status,
                session_ids=sids_sorted,
                session_numbers=snums_sorted,
            )
        )
    return result


@router.post("/items/{item_id}/approve-label")
async def approve_item_label(
    item_id: str,
    req: LabelApprovalRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    US-05: Allows the teacher to approve or edit labels for an item in the bank.
    """
    item = await db.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail=f"Item '{item_id}' not found")

    # Validate that primary_kc_id exists in Knowledge Component registry
    kc = await db.get(KnowledgeComponent, req.primary_kc_id)
    if not kc:
        raise HTTPException(status_code=400, detail=f"Knowledge Component '{req.primary_kc_id}' tidak valid atau tidak terdaftar.")

    item.primary_kc_id = req.primary_kc_id
    item.bloom_level = req.bloom_level
    if req.indikator_id is not None:
        item.indikator_id = req.indikator_id
    if req.jonassen_phase is not None:
        item.jonassen_phase = req.jonassen_phase
    item.label_status = "ditinjau_guru"
    item.difficulty_nominal = req.difficulty_nominal

    # Log teacher approval in AgentLog
    agent_log = AgentLog(
        trigger_type="T1_REVIEW",
        prompt_hash=None,
        model_id="teacher_human_in_the_loop",
        raw_output=f"Approved item {item_id}: KC={req.primary_kc_id}, Bloom={req.bloom_level}, Indikator={item.indikator_id}, Fase={item.jonassen_phase}, Diff={req.difficulty_nominal}. Notes: {req.teacher_notes or '-'}",
        is_accepted=True,
        latency_ms=0
    )
    db.add(agent_log)
    await db.commit()

    return {
        "status": "success",
        "message": f"Label untuk butir '{item_id}' berhasil diverifikasi dan diperbarui.",
        "item_id": item_id,
        "primary_kc_id": item.primary_kc_id,
        "bloom_level": item.bloom_level,
        "indikator_id": item.indikator_id,
        "jonassen_phase": item.jonassen_phase,
        "label_status": item.label_status,
        "difficulty_nominal": item.difficulty_nominal
    }


@router.get("/sessions/{session_id}/items-stats")
async def get_session_items_stats(session_id: str, db: AsyncSession = Depends(get_db)):
    """Lists every item answered in a session along with its success rate and response stats."""
    ses = await db.get(QuizSession, session_id)
    if not ses:
        raise HTTPException(status_code=404, detail=f"Sesi '{session_id}' tidak ditemukan.")

    stmt = (
        select(
            Interaction.item_id,
            func.count(Interaction.id).label("attempts"),
            func.sum(case((Interaction.response_result == 1, 1), else_=0)).label("correct_count"),
            func.sum(case((Interaction.is_rapid_guess == True, 1), else_=0)).label("rapid_guess_count"),
            func.sum(case((Interaction.hint_level_used > 0, 1), else_=0)).label("hint_count"),
            func.avg(Interaction.response_time_ms).label("avg_rt"),
        )
        .where(Interaction.session_id == session_id)
        .group_by(Interaction.item_id)
    )
    stat_rows = (await db.execute(stmt)).all()
    if not stat_rows:
        return {"session_id": session_id, "total_items": 0, "total_attempts": 0, "items": []}

    item_ids = [r.item_id for r in stat_rows]
    items_res = await db.execute(select(Item).where(Item.id.in_(item_ids)))
    item_map = {it.id: it for it in items_res.scalars().all()}
    kc_res = await db.execute(select(KnowledgeComponent.id, KnowledgeComponent.name))
    kc_names = {kid: name for kid, name in kc_res.all()}

    items_out = []
    total_attempts = 0
    for r in stat_rows:
        it = item_map.get(r.item_id)
        if not it:
            continue
        attempts = int(r.attempts or 0)
        correct = int(r.correct_count or 0)
        total_attempts += attempts
        items_out.append({
            "item_id": it.id,
            "prompt_text": it.prompt_text,
            "options": it.options or {},
            "correct_answer": it.correct_answer,
            "primary_kc_id": it.primary_kc_id,
            "primary_kc_name": kc_names.get(it.primary_kc_id, it.primary_kc_id),
            "bloom_level": it.bloom_level,
            "difficulty_nominal": it.difficulty_nominal,
            "is_calibration": bool(it.is_calibration),
            "attempts": attempts,
            "correct_count": correct,
            "success_rate": round(correct / attempts, 3) if attempts > 0 else 0.0,
            "rapid_guess_count": int(r.rapid_guess_count or 0),
            "hint_count": int(r.hint_count or 0),
            "avg_response_time_ms": int(round(r.avg_rt or 0)),
        })

    items_out.sort(key=lambda x: (x["success_rate"], -x["attempts"], x["item_id"]))
    return {
        "session_id": session_id,
        "total_items": len(items_out),
        "total_attempts": total_attempts,
        "items": items_out,
    }
