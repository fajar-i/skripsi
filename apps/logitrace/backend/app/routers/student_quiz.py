"""
LogiTrace: Student Adaptive Quiz Router.
Handles question delivery, answer submission with L3 updates, and Socratic hints.
"""

import json
import os
from datetime import timezone
from typing import Dict, List, Optional, Set
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import desc, func, select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from ..auth import Principal, require_consented_student, require_student
from ..db.database import get_db
from ..db.models import (
    Student,
    Item,
    KnowledgeComponent,
    Interaction,
    MasterySnapshot,
    AgentLog,
    QuizSession,
    StudentAttempt,
    HintEvent,
    FocusEvent,
    utc_now
)
from ..engine.cognitive import calculate_predicted_p, update_mastery, apply_temporal_decay
from ..engine.zpd_selector import ZPDSelector, ItemCandidate
from .. import content_bank
from ..engine import rte
from ..engine.calibration import CalibrationManager, CalibrationItem
from ..rag.hint_service import hint_service
from .teacher_ambient import ws_manager, compute_ambient_state
from ..schemas.quiz import (
    ItemPresentation,
    SubmitAnswerRequest,
    SubmitAnswerResponse,
    HintRequest,
    HintResponse,
    FocusEventRequest,
    FocusEventResponse,
)

router = APIRouter(prefix="/api/quiz", tags=["Student Quiz"])

# Leaves shorter than this (a glance at a notification, a mis-tap) are ignored in summaries.
MIN_AWAY_MS = 3_000


def _elapsed_ms(start, end) -> int:
    if start.tzinfo is None:
        end = end.replace(tzinfo=None)
    return max(0, int((end - start).total_seconds() * 1000))

# Load DAG edges and KC IDs for prerequisite gating & cold-start calibration
# (from the active content bank, see app/content_bank.py)
dag_edges = content_bank.dag_edges()
all_kc_ids = content_bank.kc_ids()

zpd_selector = ZPDSelector(dag_edges)
calibration_manager = CalibrationManager(all_kc_ids)


def _days_since(ts) -> float:
    """Elapsed days since a stored timestamp (SQLite returns naive datetimes = UTC)."""
    if ts is None:
        return 0.0
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=timezone.utc)
    return max(0.0, (utc_now() - ts).total_seconds() / 86400.0)


def _read_mastery(snapshot) -> float:
    """On-read Ebbinghaus decay: m(t) = m(t_last) * exp(-dt / tau)."""
    if snapshot is None:
        return 0.25
    return apply_temporal_decay(snapshot.current_mastery, _days_since(snapshot.last_updated_at))


SESSION_INACTIVE_DETAIL = "SESSION_INACTIVE: Sesi ini sudah tidak aktif. Kerjakan sesi yang sedang aktif."


async def _resolve_session(
    db: AsyncSession,
    student: Student,
    session_id: Optional[str],
    allow_completed_review: bool = False,
):
    """Resolve the session a student may work in.

    Only the class's active session accepts answers. An explicitly requested session that is
    inactive is rejected with 409, except (when allow_completed_review) for a student who already
    COMPLETED it and only wants to see the result screen.
    """
    if session_id:
        target_session = await db.get(QuizSession, session_id)
        if not target_session:
            raise HTTPException(status_code=404, detail=f"Session '{session_id}' not found")
        if target_session.class_rombel != student.class_rombel:
            raise HTTPException(status_code=403, detail="Sesi ini bukan untuk kelasmu.")
        if not target_session.is_active:
            if allow_completed_review:
                att_res = await db.execute(
                    select(StudentAttempt).where(
                        StudentAttempt.student_id == student.id,
                        StudentAttempt.session_id == target_session.id,
                    )
                )
                att = att_res.scalars().first()
                if att and att.status == "COMPLETED":
                    return target_session
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=SESSION_INACTIVE_DETAIL)
        return target_session

    sess_stmt = (
        select(QuizSession)
        .where(QuizSession.class_rombel == student.class_rombel, QuizSession.is_active == True)
        .order_by(desc(QuizSession.created_at))
    )
    sess_res = await db.execute(sess_stmt)
    return sess_res.scalars().first()


@router.get("/{student_code}/next", response_model=ItemPresentation)
async def get_next_question(
    student_code: str,
    session_id: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    principal: Principal = Depends(require_consented_student),
):
    """
    Fetches the next appropriate item for the student in the active session/assignment.
    Supports resuming in-progress evaluations or restarting cleanly per session.
    """
    principal.assert_is_student(student_code)

    # 1. Look up student
    stmt = select(Student).where(Student.anonymous_code == student_code)
    res = await db.execute(stmt)
    student = res.scalar_one_or_none()
    if not student:
        raise HTTPException(status_code=404, detail=f"Student '{student_code}' not found")

    # 2. Resolve the active QuizSession (inactive sessions: result screen only, if completed)
    target_session = await _resolve_session(db, student, session_id, allow_completed_review=True)

    # 3. Resolve or create StudentAttempt for this session, plus cross-session history
    attempt = None
    session_answered_ids: Set[str] = set()
    current_seq = 0
    max_items = target_session.max_items if target_session else 20
    sess_id = target_session.id if target_session else None

    hist_stmt = (
        select(Interaction.item_id, Interaction.is_calibration)
        .where(Interaction.student_id == student.id)
        .order_by(Interaction.created_at, Interaction.id)
    )
    hist_rows = (await db.execute(hist_stmt)).all()
    prior_answered_ids: Set[str] = {row[0] for row in hist_rows}

    if target_session:
        att_stmt = select(StudentAttempt).where(
            StudentAttempt.student_id == student.id,
            StudentAttempt.session_id == target_session.id
        )
        att_res = await db.execute(att_stmt)
        attempt = att_res.scalar_one_or_none()
        if not attempt:
            attempt = StudentAttempt(
                student_id=student.id,
                session_id=target_session.id,
                status="NOT_STARTED",
                current_sequence=0,
                answered_item_ids=[]
            )
            db.add(attempt)
            await db.flush()

        current_seq = attempt.current_sequence
        session_answered_ids = set(attempt.answered_item_ids or [])

        # Check if attempt is already completed
        if attempt.status == "COMPLETED" or current_seq >= max_items:
            return ItemPresentation(
                item_id="COMPLETED",
                sequence_number=max_items,
                is_calibration=False,
                primary_kc="NONE",
                kc_name="Sesi Selesai",
                difficulty=1,
                prompt_text="Anda telah menyelesaikan evaluasi pada sesi ini.",
                options={"A": "Selesai"},
                session_id=sess_id,
                max_items=max_items,
                is_completed=True
            )
    else:
        session_answered_ids = prior_answered_ids
        current_seq = len(prior_answered_ids)

    all_answered_ids = prior_answered_ids | session_answered_ids

    # Resolve optional per-meeting KC scope (KM-10): None = all active KCs in bank.
    allowed_kcs: Optional[Set[str]] = (
        set(target_session.allowed_kc_ids)
        if target_session and target_session.allowed_kc_ids
        else None
    )

    # If the student already has an unanswered item served in this session (e.g., page reload), return it directly.
    selected_item = None
    if attempt is not None and attempt.current_item_id and attempt.current_item_id not in all_answered_ids:
        existing_it = await db.get(Item, attempt.current_item_id)
        if existing_it and existing_it.is_active and (allowed_kcs is None or existing_it.primary_kc_id in allowed_kcs):
            selected_item = existing_it

    # 4. Cold-Start Calibration Phase (once per student across sessions, up to 6 calibration items)
    if not selected_item:
        cal_stmt = select(Item).where(Item.is_calibration == True, Item.is_active == True)
        if allowed_kcs is not None:
            cal_stmt = cal_stmt.where(Item.primary_kc_id.in_(allowed_kcs))
        calibration_items = (await db.execute(cal_stmt)).scalars().all()
        active_cal_ids = {item.id for item in calibration_items}
        answered_cal_ids = all_answered_ids & active_cal_ids
        cal_done_count = max(
            len(answered_cal_ids),
            sum(1 for item_id, is_cal in hist_rows if is_cal),
        )

        if calibration_manager.is_calibrating(cal_done_count) and len(answered_cal_ids) < len(active_cal_ids):
            cal_candidates = [
                CalibrationItem(
                    id=item.id,
                    primary_kc=item.primary_kc_id,
                    difficulty=item.difficulty_nominal,
                    is_calibration=item.is_calibration
                )
                for item in calibration_items
            ]
            chosen_cal = calibration_manager.get_next_calibration_item(cal_candidates, answered_cal_ids)
            if chosen_cal:
                selected_item = next((it for it in calibration_items if it.id == chosen_cal.id), None)

    # 5. Adaptive ZPD Phase (cross-session deduplication, current-session KC touch bonus, optional KC gate)
    if not selected_item:
        # Get current mastery snapshot
        snap_stmt = select(MasterySnapshot).where(MasterySnapshot.student_id == student.id)
        snap_res = await db.execute(snap_stmt)
        snapshots = snap_res.scalars().all()
        student_mastery = {s.kc_id: _read_mastery(s) for s in snapshots}
        persisted_mastery = {s.kc_id: s.current_mastery for s in snapshots}

        # Last KC answered
        last_int_stmt = (
            select(Interaction)
            .options(selectinload(Interaction.item))
            .where(Interaction.student_id == student.id)
            .order_by(desc(Interaction.created_at))
            .limit(1)
        )
        last_int_res = await db.execute(last_int_stmt)
        last_it = last_int_res.scalar_one_or_none()
        last_kc_id = last_it.item.primary_kc_id if last_it and last_it.item else None

        item_stmt = select(Item).where(Item.is_active == True)
        if allowed_kcs is not None:
            item_stmt = item_stmt.where(Item.primary_kc_id.in_(allowed_kcs))
        item_res = await db.execute(item_stmt)
        all_items = item_res.scalars().all()

        candidates = [
            ItemCandidate(
                id=item.id,
                primary_kc=item.primary_kc_id,
                difficulty=item.difficulty_nominal,
                is_calibration=item.is_calibration
            )
            for item in all_items
        ]

        chosen_candidate = zpd_selector.select_next_item(
            candidate_items=candidates,
            student_mastery=student_mastery,
            answered_item_ids=all_answered_ids,
            last_kc_id=last_kc_id,
            allow_relaxation=True,
            session_answered_item_ids=session_answered_ids,
            persisted_mastery=persisted_mastery,
        )

        if chosen_candidate:
            selected_item = next((it for it in all_items if it.id == chosen_candidate.id), None)

        if not selected_item:
            # Prefer remaining non-calibration active items (strictly inside session KC scope)
            for it in all_items:
                if it.id not in all_answered_ids and not it.is_calibration:
                    selected_item = it
                    break
            if not selected_item:
                for it in all_items:
                    if it.id not in all_answered_ids:
                        selected_item = it
                        break

    if not selected_item:
        if allowed_kcs is not None and attempt is not None:
            # All items within this meeting's KC scope are exhausted; finish cleanly without leaking future topics.
            attempt.status = "COMPLETED"
            attempt.completed_at = utc_now()
            await db.commit()
            return ItemPresentation(
                item_id="COMPLETED",
                sequence_number=current_seq,
                is_calibration=False,
                primary_kc="NONE",
                kc_name="Sesi Selesai",
                difficulty=1,
                prompt_text="Seluruh soal pada cakupan topik pertemuan ini telah selesai Anda kerjakan.",
                options={"A": "Selesai"},
                session_id=sess_id,
                max_items=max_items,
                is_completed=True
            )
        raise HTTPException(status_code=404, detail="No further items available in item bank")

    # Remember when this item was first served (server-side response time for rapid-guess detection).
    # Reloading the same item keeps the original time, so a reload cannot reset the clock.
    if attempt is not None and attempt.current_item_id != selected_item.id:
        attempt.current_item_id = selected_item.id
        attempt.current_item_served_at = utc_now()
        await db.commit()

    # Fetch KC name
    kc = await db.get(KnowledgeComponent, selected_item.primary_kc_id)
    kc_name = kc.name if kc else selected_item.primary_kc_id

    return ItemPresentation(
        item_id=selected_item.id,
        sequence_number=current_seq + 1,
        is_calibration=selected_item.is_calibration,
        primary_kc=selected_item.primary_kc_id,
        kc_name=kc_name,
        difficulty=selected_item.difficulty_nominal,
        prompt_text=selected_item.prompt_text,
        options=selected_item.options,
        session_id=sess_id,
        max_items=max_items,
        is_completed=False
    )


@router.post("/submit", response_model=SubmitAnswerResponse)
async def submit_answer(req: SubmitAnswerRequest, db: AsyncSession = Depends(get_db),
                        principal: Principal = Depends(require_consented_student)):
    principal.assert_is_student(req.student_code)
    """
    Evaluates response, deterministically updates cognitive mastery (< 1 ms),
    and records an append-only interaction audit row.
    """
    # 1. Load student and item
    stmt = select(Student).where(Student.anonymous_code == req.student_code)
    res = await db.execute(stmt)
    student = res.scalar_one_or_none()
    if not student:
        raise HTTPException(status_code=404, detail=f"Student '{req.student_code}' not found")

    item = await db.get(Item, req.item_id)
    if not item:
        raise HTTPException(status_code=404, detail=f"Item '{req.item_id}' not found")

    # 2. Resolve active QuizSession and StudentAttempt (answers into inactive sessions are rejected)
    target_session = await _resolve_session(db, student, req.session_id)

    attempt = None
    max_items = target_session.max_items if target_session else 20
    if target_session:
        att_stmt = select(StudentAttempt).where(
            StudentAttempt.student_id == student.id,
            StudentAttempt.session_id == target_session.id
        )
        att_res = await db.execute(att_stmt)
        attempt = att_res.scalar_one_or_none()
        if not attempt:
            attempt = StudentAttempt(
                student_id=student.id,
                session_id=target_session.id,
                status="IN_PROGRESS",
                current_sequence=0,
                answered_item_ids=[],
                started_at=utc_now()
            )
            db.add(attempt)
            await db.flush()
        elif attempt.status == "NOT_STARTED":
            attempt.status = "IN_PROGRESS"
            attempt.started_at = utc_now()

        seq_num = attempt.current_sequence + 1
    else:
        count_stmt = select(func.count(Interaction.id)).where(Interaction.student_id == student.id)
        count_res = await db.execute(count_stmt)
        past_count = count_res.scalar() or 0
        seq_num = past_count + 1

    is_calibration = bool(item.is_calibration)

    # 3. Retrieve current mastery for this KC
    snap_stmt = select(MasterySnapshot).where(
        MasterySnapshot.student_id == student.id,
        MasterySnapshot.kc_id == item.primary_kc_id
    )
    snap_res = await db.execute(snap_stmt)
    snapshot = snap_res.scalar_one_or_none()
    current_m = _read_mastery(snapshot)

    # 4. Check correctness
    is_correct = (req.choice.strip().upper() == item.correct_answer.strip().upper())
    result_binary = 1 if is_correct else 0

    # 5. Deterministic L3 Calculations (< 1 ms)
    # Hint usage is taken from the server-side hint log, not from the client flag.
    hint_stmt = select(func.max(HintEvent.hint_level)).where(
        HintEvent.student_id == student.id,
        HintEvent.item_id == item.id,
        HintEvent.session_id == (target_session.id if target_session else None),
    )
    max_hint_level = (await db.execute(hint_stmt)).scalar() or 0
    used_hint = max_hint_level > 0

    # 5b. Rapid-guess detection: server-measured time since the item was served
    server_ms = None
    if attempt is not None and attempt.current_item_id == item.id and attempt.current_item_served_at:
        served = attempt.current_item_served_at
        now = utc_now()
        if served.tzinfo is None:
            now = now.replace(tzinfo=None)
        server_ms = int((now - served).total_seconds() * 1000)
    response_ms = rte.effective_response_ms(req.response_time_ms, server_ms)
    rte_threshold = rte.threshold_ms(item.prompt_text, item.options)
    rapid_guess = rte.is_rapid_guess(response_ms, rte_threshold)

    p_hat = calculate_predicted_p(current_m, item.difficulty_nominal)
    if rapid_guess:
        new_m = current_m  # a guess made without reading says nothing about mastery
    else:
        new_m = update_mastery(
            current_m=current_m,
            response_result=result_binary,
            difficulty=item.difficulty_nominal,
            used_hint=used_hint
        )
    m_delta = new_m - current_m

    # 5c. Leaving the app while this item was on screen
    left_app_count, away_ms_total = 0, 0
    focus_stmt = select(FocusEvent).where(FocusEvent.student_id == student.id, FocusEvent.item_id == item.id)
    if attempt is not None and attempt.current_item_served_at:
        focus_stmt = focus_stmt.where(FocusEvent.left_at >= attempt.current_item_served_at)
    for ev in (await db.execute(focus_stmt)).scalars().all():
        if ev.away_ms is not None:
            away = ev.away_ms
        elif ev.returned_at is not None:          # 'hidden' beacon was lost: browser measurement
            away = ev.client_away_ms or 0
        else:                                     # still open (answered right after returning)
            away = _elapsed_ms(ev.left_at, utc_now())
        if away >= MIN_AWAY_MS:
            left_app_count += 1
            away_ms_total += away

    # 6. Append interaction to database (STRICTLY APPEND-ONLY)
    sess_id_val = target_session.id if target_session else None
    sess_num_val = target_session.session_number if target_session else 1

    interaction = Interaction(
        student_id=student.id,
        item_id=item.id,
        session_id=sess_id_val,
        session_number=sess_num_val,
        sequence_number=seq_num,
        response_result=result_binary,
        student_choice=req.choice.strip().upper(),
        predicted_p=round(p_hat, 4),
        mastery_before=round(current_m, 4),
        mastery_after=round(new_m, 4),
        response_time_ms=response_ms,
        hint_level_used=max_hint_level,
        is_calibration=is_calibration,
        is_rapid_guess=rapid_guess,
        rte_threshold_ms=rte_threshold,
        server_elapsed_ms=server_ms,
        left_app_count=left_app_count,
        away_ms_total=away_ms_total,
    )
    db.add(interaction)

    # 7. Update StudentAttempt progress
    is_completed = False
    if attempt:
        attempt.current_sequence = seq_num
        attempt.answered_item_ids = list(set((attempt.answered_item_ids or []) + [item.id]))
        attempt.current_item_id = None
        attempt.current_item_served_at = None
        if seq_num >= max_items:
            attempt.status = "COMPLETED"
            attempt.completed_at = utc_now()
            attempt.final_mastery = round(new_m, 4)
            is_completed = True

    # 8. Update mastery snapshot & estimate unmeasured KCs from prerequisite clusters (US-01)
    #    (skipped for rapid guesses: the estimate and its confidence stay as they were)
    if rapid_guess:
        pass
    elif snapshot:
        snapshot.current_mastery = round(new_m, 4)
        snapshot.confidence = "high"
        snapshot.last_updated_at = utc_now()
    else:
        new_snap = MasterySnapshot(
            student_id=student.id,
            kc_id=item.primary_kc_id,
            current_mastery=round(new_m, 4),
            confidence="high",
            last_updated_at=utc_now()
        )
        db.add(new_snap)
    await db.flush()

    # Estimate unmeasured KCs from prerequisite clusters and mark confidence='low'
    all_snaps_stmt = select(MasterySnapshot).where(MasterySnapshot.student_id == student.id)
    all_snaps_res = await db.execute(all_snaps_stmt)
    existing_snaps = {s.kc_id: s for s in all_snaps_res.scalars().all()}

    current_mastery_map = {kc_id: s.current_mastery for kc_id, s in existing_snaps.items()}
    measured_kcs = {kc_id for kc_id, s in existing_snaps.items() if s.confidence == "high"}
    estimations = calibration_manager.estimate_unmeasured_kcs(current_mastery_map, measured_kcs, dag_edges)

    for kc_id, est in estimations.items():
        if est["confidence"] == "low":
            if kc_id in existing_snaps:
                existing_snaps[kc_id].current_mastery = round(est["m"], 4)
                existing_snaps[kc_id].confidence = "low"
            else:
                db.add(
                    MasterySnapshot(
                        student_id=student.id,
                        kc_id=kc_id,
                        current_mastery=round(est["m"], 4),
                        confidence="low",
                        last_updated_at=utc_now()
                    )
                )

    await db.commit()

    # Broadcast real-time ambient telemetry update to connected teacher dashboards
    try:
        ambient_state = await compute_ambient_state(db)
        await ws_manager.broadcast_state(ambient_state.model_dump())
    except Exception:
        pass

    return SubmitAnswerResponse(
        is_correct=is_correct,
        correct_choice=item.correct_answer,
        explanation=item.explanation,
        predicted_p=round(p_hat, 4),
        mastery_before=round(current_m, 4),
        mastery_after=round(new_m, 4),
        mastery_delta=round(m_delta, 4),
        is_calibration=is_calibration,
        sequence_number=seq_num,
        is_completed=is_completed,
        session_id=sess_id_val,
        is_rapid_guess=rapid_guess,
    )


@router.post("/focus", response_model=FocusEventResponse)
async def record_focus_event(req: FocusEventRequest, db: AsyncSession = Depends(get_db),
                             principal: Principal = Depends(require_student)):
    """
    The student page reports when it is hidden (tab switch, other app, screen off) and visible again.
    'hidden' opens a row; 'visible' closes the latest open row with the server-measured time away.
    """
    principal.assert_is_student(req.student_code)
    student = (await db.execute(select(Student).where(Student.anonymous_code == req.student_code))).scalar_one_or_none()
    if not student:
        raise HTTPException(status_code=404, detail=f"Student '{req.student_code}' not found")

    now = utc_now()
    away_ms = None
    if req.state == "hidden":
        db.add(FocusEvent(student_id=student.id, session_id=req.session_id, item_id=req.item_id, left_at=now))
    else:
        open_ev = (await db.execute(
            select(FocusEvent)
            .where(FocusEvent.student_id == student.id, FocusEvent.returned_at.is_(None))
            .order_by(desc(FocusEvent.left_at)).limit(1)
        )).scalar_one_or_none()
        if open_ev:
            open_ev.returned_at = now
            open_ev.away_ms = _elapsed_ms(open_ev.left_at, now)
            open_ev.client_away_ms = req.client_away_ms
            away_ms = open_ev.away_ms
        elif req.client_away_ms is not None:
            # The 'hidden' beacon was lost (phone killed the request): keep the browser's measurement.
            db.add(FocusEvent(student_id=student.id, session_id=req.session_id, item_id=req.item_id,
                              left_at=now, returned_at=now, away_ms=None, client_away_ms=req.client_away_ms))
            away_ms = req.client_away_ms
    await db.commit()

    try:
        await ws_manager.broadcast_state((await compute_ambient_state(db)).model_dump())
    except Exception:
        pass
    return FocusEventResponse(recorded=True, away_ms=away_ms)


@router.post("/hint", response_model=HintResponse)
async def request_socratic_hint(req: HintRequest, db: AsyncSession = Depends(get_db),
                                principal: Principal = Depends(require_consented_student)):
    principal.assert_is_student(req.student_code)
    """
    Socratic hint (Agent T2) via the LLM provider with a hard 3.0 s deadline and static fallback.
    Every served hint is recorded in hint_events so the mastery update can apply h = 0.5.
    """
    stmt = select(Student).where(Student.anonymous_code == req.student_code)
    student = (await db.execute(stmt)).scalar_one_or_none()
    if not student:
        raise HTTPException(status_code=404, detail=f"Student '{req.student_code}' not found")

    item = await db.get(Item, req.item_id)
    if not item:
        raise HTTPException(status_code=404, detail=f"Item '{req.item_id}' not found")

    target_session = await _resolve_session(db, student, req.session_id)

    kc = await db.get(KnowledgeComponent, item.primary_kc_id)
    kc_name = kc.name if kc else item.primary_kc_id
    kc_desc = kc.description if kc else None

    correct_answer_text = item.options.get(item.correct_answer, item.correct_answer)

    hint_text, source, latency_ms, fallback_reason = await hint_service.generate_socratic_hint(
        kc_id=item.primary_kc_id,
        kc_name=kc_name,
        level=req.requested_level,
        prompt_text=item.prompt_text,
        correct_answer_text=correct_answer_text,
        options=item.options,
        kc_description=kc_desc,
        indikator_id=item.indikator_id,
        item_hint=item.hint_item,
        item_id=item.id,
    )

    db.add(HintEvent(
        student_id=student.id,
        item_id=item.id,
        session_id=target_session.id if target_session else None,
        hint_level=req.requested_level,
        source=source,
    ))
    db.add(AgentLog(
        trigger_type="T2",
        prompt_hash=None,
        model_id=hint_service.client.model_name if source.startswith("llm_") else "static_bank",
        raw_output=hint_text,
        is_accepted=source.startswith("llm_"),
        rejection_reason=(fallback_reason or "")[:255] or None,
        latency_ms=latency_ms
    ))
    await db.commit()

    return HintResponse(
        item_id=item.id,
        hint_level=req.requested_level,
        hint_text=hint_text,
        source=source,
        word_count=len(hint_text.split())
    )
