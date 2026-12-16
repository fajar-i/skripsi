"""
LogiTrace: pre-test / post-test (two-tier troubleshooting test, parallel forms A and B).

Design (master/catatan_keputusan_metodologis.md, KM-01/KM-02; proposal §2.8.5):
- The teacher opens a test sitting (pre -> Form A, post -> Form B for every student) and shares a code.
- Students answer one item per screen: tier 1 (option A-D) then tier 2 (reason 1-3). No hints, no
  right/wrong feedback, no scores shown to the student. Item and option order are fixed as in the
  instrument so both forms stay parallel and distractor analysis stays clean.
- Score per item: 2 = both tiers correct, 1 = exactly one tier correct, 0 = none/empty.
  Target items (20, max 40) and NEDV control items (4, max 8) are reported separately.
- Timer runs per attempt from the student's start; answers after the deadline or after the teacher
  closes the sitting are rejected. Responses are append-only; response time is measured by the server.
- KM-08 (thesis): when LOGITRACE_METAKOGNISI is on, each item also asks a confidence rating (1-4,
  part 3). It is stored and exported (last CSV column) but never scored, shown, or used by the skripsi
  item analysis.
"""

import csv
import io
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from .. import content_bank, metakognisi
from ..auth import Principal, new_class_code, require_consented_student, require_teacher
from ..db.database import get_db
from ..db.models import FocusEvent, Student, TestAttempt, TestResponse, TestSession, utc_now

router = APIRouter(prefix="/api/tests", tags=["Pre/Post Test"])

DEFAULT_DURATION = 40
MIN_AWAY_MS = 3_000
FORM_KEY = {"A": "form_a", "B": "form_b"}


# ------------------------------------------------------------------------------- helpers ----
def _aware(dt: Optional[datetime]) -> Optional[datetime]:
    if dt is None:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def form_items(form: str) -> List[dict]:
    return content_bank.load_prepost().get(FORM_KEY[form], [])


def item_map(form: str) -> Dict[str, dict]:
    return {it["id"]: it for it in form_items(form)}


def is_nedv(item: dict) -> bool:
    return item.get("phase") == "NEDV_CONTROL"


def score_two_tier(item: dict, choice: Optional[str], reason: Optional[str]) -> tuple:
    t1 = bool(choice) and choice.strip().upper() == item["correct_option"]
    t2 = bool(reason) and str(reason).strip() == str(item["correct_reasoning"])
    return t1, t2, int(t1) + int(t2)


def form_for(kind: str) -> str:
    assignment = content_bank.load_prepost().get("administration", {}).get("form_assignment") or {}
    return assignment.get(kind, "A" if kind == "pre" else "B")


def present(item: dict, number: int) -> dict:
    """Public view of an item: never includes the answer key or the correct reason."""
    return {
        "item_id": item["id"],
        "number": number,
        "prompt": item["prompt"],
        "options": item["options"],
        "reasoning_options": item["reasoning_options"],
    }


async def _student(db: AsyncSession, code: str) -> Student:
    st = (await db.execute(select(Student).where(Student.anonymous_code == code))).scalar_one_or_none()
    if not st:
        raise HTTPException(status_code=404, detail=f"Siswa '{code}' tidak ditemukan")
    return st


async def _answered_ids(db: AsyncSession, attempt_id: str) -> List[str]:
    rows = await db.execute(select(TestResponse.item_id).where(TestResponse.attempt_id == attempt_id))
    return [r[0] for r in rows.all()]


async def _expire_if_needed(db: AsyncSession, attempt: TestAttempt, session: TestSession) -> None:
    if attempt.status != "IN_PROGRESS":
        return
    now = utc_now()
    if now >= _aware(attempt.deadline_at):
        attempt.status, attempt.finished_at = "TIMED_OUT", now
    elif not session.is_open:
        attempt.status, attempt.finished_at = "CLOSED", now


async def _state(db: AsyncSession, attempt: TestAttempt, session: TestSession) -> dict:
    """Current state for the student; serves (and time-stamps) the next unanswered item."""
    await _expire_if_needed(db, attempt, session)
    items = form_items(attempt.form)
    answered = set(await _answered_ids(db, attempt.id))
    nxt = None
    if attempt.status == "IN_PROGRESS":
        for n, it in enumerate(items, start=1):
            if it["id"] not in answered:
                nxt = present(it, n)
                break
        if nxt is None:
            attempt.status, attempt.finished_at = "FINISHED", utc_now()
        elif attempt.current_item_id != nxt["item_id"]:
            attempt.current_item_id = nxt["item_id"]
            attempt.current_item_served_at = utc_now()
    await db.commit()
    remaining = max(0, int((_aware(attempt.deadline_at) - utc_now()).total_seconds()))
    return {
        "attempt_id": attempt.id,
        "kind": session.kind,
        "form": attempt.form,
        "status": attempt.status,
        "finished": attempt.status != "IN_PROGRESS",
        "total_items": len(items),
        "answered": len(answered),
        "remaining_seconds": remaining if attempt.status == "IN_PROGRESS" else 0,
        "item": nxt,
        "confidence_prompt": metakognisi.confidence_prompt(),
    }


async def _own_attempt(db: AsyncSession, attempt_id: str, student_code: str, principal: Principal):
    principal.assert_is_student(student_code)
    student = await _student(db, student_code)
    attempt = await db.get(TestAttempt, attempt_id)
    if not attempt or attempt.student_id != student.id:
        raise HTTPException(status_code=404, detail="Percobaan tes tidak ditemukan")
    session = await db.get(TestSession, attempt.test_session_id)
    return student, attempt, session


# ------------------------------------------------------------------------------ teacher -----
class CreateTestRequest(BaseModel):
    kind: str = Field(..., pattern="^(pre|post)$")
    duration_minutes: Optional[int] = Field(default=None, ge=5, le=120)
    class_rombel: str = "XI TKJ 1"


def _session_view(s: TestSession, counts: Dict[str, int]) -> dict:
    return {
        "id": s.id, "kind": s.kind, "form": s.form, "code": s.code, "is_open": s.is_open,
        "duration_minutes": s.duration_minutes, "class_rombel": s.class_rombel,
        "opened_at": _aware(s.opened_at).isoformat(), "closed_at": _aware(s.closed_at).isoformat() if s.closed_at else None,
        "total_items": len(form_items(s.form)),
        "started": counts.get("started", 0), "finished": counts.get("finished", 0),
    }


async def _counts(db: AsyncSession, session_id: str) -> Dict[str, int]:
    rows = (await db.execute(select(TestAttempt.status).where(TestAttempt.test_session_id == session_id))).all()
    return {"started": len(rows), "finished": sum(1 for (st,) in rows if st != "IN_PROGRESS")}


@router.get("")
async def list_tests(db: AsyncSession = Depends(get_db), _: Principal = Depends(require_teacher)):
    sessions = (await db.execute(select(TestSession).order_by(desc(TestSession.created_at)))).scalars().all()
    return [_session_view(s, await _counts(db, s.id)) for s in sessions]


@router.post("")
async def create_test(req: CreateTestRequest, db: AsyncSession = Depends(get_db),
                      _: Principal = Depends(require_teacher)):
    form = form_for(req.kind)
    if not form_items(form):
        raise HTTPException(status_code=400, detail="Bank aktif tidak memiliki instrumen pre/post")
    # Only one open sitting per kind at a time, so a code can never point to the wrong test.
    for s in (await db.execute(select(TestSession).where(TestSession.kind == req.kind,
                                                         TestSession.is_open == True))).scalars().all():
        s.is_open, s.closed_at = False, utc_now()
    admin = content_bank.load_prepost().get("administration", {})
    code = new_class_code(6)
    while (await db.execute(select(TestSession).where(TestSession.code == code))).scalar_one_or_none():
        code = new_class_code(6)
    s = TestSession(kind=req.kind, form=form, code=code, class_rombel=req.class_rombel,
                    duration_minutes=req.duration_minutes or admin.get("duration_minutes") or DEFAULT_DURATION)
    db.add(s)
    await db.commit()
    return _session_view(s, {})


@router.post("/{session_id}/close")
async def close_test(session_id: str, db: AsyncSession = Depends(get_db), _: Principal = Depends(require_teacher)):
    s = await db.get(TestSession, session_id)
    if not s:
        raise HTTPException(status_code=404, detail="Sesi tes tidak ditemukan")
    s.is_open, s.closed_at = False, utc_now()
    await db.commit()
    return _session_view(s, await _counts(db, s.id))


@router.post("/{session_id}/reopen")
async def reopen_test(session_id: str, db: AsyncSession = Depends(get_db), _: Principal = Depends(require_teacher)):
    s = await db.get(TestSession, session_id)
    if not s:
        raise HTTPException(status_code=404, detail="Sesi tes tidak ditemukan")
    s.is_open, s.closed_at = True, None
    await db.commit()
    return _session_view(s, await _counts(db, s.id))


async def _rows(db: AsyncSession, session_id: str):
    s = await db.get(TestSession, session_id)
    if not s:
        raise HTTPException(status_code=404, detail="Sesi tes tidak ditemukan")
    attempts = (await db.execute(select(TestAttempt).where(TestAttempt.test_session_id == session_id))).scalars().all()
    students = {st.id: st.anonymous_code for st in (await db.execute(select(Student))).scalars().all()}
    responses = (await db.execute(select(TestResponse).where(
        TestResponse.attempt_id.in_([a.id for a in attempts] or [""])))).scalars().all()
    return s, attempts, students, responses


@router.get("/{session_id}/results")
async def test_results(session_id: str, db: AsyncSession = Depends(get_db), _: Principal = Depends(require_teacher)):
    s, attempts, students, responses = await _rows(db, session_id)
    by_attempt: Dict[str, List[TestResponse]] = {}
    for r in responses:
        by_attempt.setdefault(r.attempt_id, []).append(r)
    out = []
    for a in attempts:
        rs = by_attempt.get(a.id, [])
        out.append({
            "student_code": students.get(a.student_id), "status": a.status, "form": a.form,
            "answered": len(rs),
            "target_score": sum(r.score for r in rs if not r.is_nedv),
            "nedv_score": sum(r.score for r in rs if r.is_nedv),
            "left_app_count": sum(r.left_app_count for r in rs),
            # KM-08: only how many ratings were given; the ratings themselves are not shown to teachers.
            "confidence_answered": sum(1 for r in rs if r.confidence is not None),
        })
    out.sort(key=lambda x: x["student_code"] or "")
    items = form_items(s.form)
    return {"session": _session_view(s, await _counts(db, s.id)),
            "max_target": 2 * sum(1 for it in items if not is_nedv(it)),
            "max_nedv": 2 * sum(1 for it in items if is_nedv(it)),
            "metakognisi": metakognisi.enabled(),
            "students": out}


@router.get("/{session_id}/export.csv", response_class=PlainTextResponse)
async def export_csv(session_id: str, db: AsyncSession = Depends(get_db), _: Principal = Depends(require_teacher)):
    s, attempts, students, responses = await _rows(db, session_id)
    att = {a.id: a for a in attempts}
    items = item_map(s.form)
    buf = io.StringIO()
    w = csv.writer(buf)
    # "confidence" (KM-08) is appended as the LAST column so the frozen skripsi item analysis, which reads
    # columns by name, sees exactly the same data as before.
    w.writerow(["student_code", "kind", "form", "item_id", "pair_id", "phase", "is_nedv", "choice",
                "correct_option", "reason", "correct_reasoning", "tier1_correct", "tier2_correct", "score",
                "response_time_ms", "server_elapsed_ms", "left_app_count", "away_ms_total", "answered_at",
                "confidence"])
    for r in sorted(responses, key=lambda r: (students.get(r.student_id) or "", r.created_at)):
        it = items.get(r.item_id, {})
        w.writerow([students.get(r.student_id), s.kind, att[r.attempt_id].form, r.item_id, r.pair_id, r.phase,
                    int(r.is_nedv), r.choice, it.get("correct_option"), r.reason, it.get("correct_reasoning"),
                    int(r.tier1_correct), int(r.tier2_correct), r.score, r.response_time_ms, r.server_elapsed_ms,
                    r.left_app_count, r.away_ms_total, _aware(r.created_at).isoformat(),
                    "" if r.confidence is None else r.confidence])
    return PlainTextResponse(buf.getvalue(), media_type="text/csv",
                             headers={"Content-Disposition": f'attachment; filename="tes_{s.kind}_{s.form}_{s.code}.csv"'})


# ------------------------------------------------------------------------------ student -----
class JoinRequest(BaseModel):
    student_code: str
    code: str


class AnswerRequest(BaseModel):
    student_code: str
    item_id: str
    choice: Optional[str] = Field(default=None, pattern="^[A-Da-d]$")
    reason: Optional[str] = Field(default=None, pattern="^[1-3]$")
    response_time_ms: Optional[int] = Field(default=None, ge=0)
    confidence: Optional[int] = Field(default=None, ge=1, le=4)  # KM-08, part 3


class StudentOnly(BaseModel):
    student_code: str


@router.post("/join")
async def join_test(req: JoinRequest, db: AsyncSession = Depends(get_db),
                    principal: Principal = Depends(require_consented_student)):
    principal.assert_is_student(req.student_code)
    student = await _student(db, req.student_code)
    session = (await db.execute(select(TestSession).where(
        TestSession.code == req.code.strip().upper()))).scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Kode tes tidak dikenal")
    attempt = (await db.execute(select(TestAttempt).where(
        TestAttempt.test_session_id == session.id, TestAttempt.student_id == student.id))).scalar_one_or_none()
    if attempt is None:
        if not session.is_open:
            raise HTTPException(status_code=409, detail="Tes sudah ditutup guru")
        now = utc_now()
        attempt = TestAttempt(test_session_id=session.id, student_id=student.id, form=session.form,
                              started_at=now, deadline_at=now + timedelta(minutes=session.duration_minutes))
        db.add(attempt)
        await db.flush()
    return await _state(db, attempt, session)


@router.post("/attempts/{attempt_id}/state")
async def attempt_state(attempt_id: str, req: StudentOnly, db: AsyncSession = Depends(get_db),
                        principal: Principal = Depends(require_consented_student)):
    _, attempt, session = await _own_attempt(db, attempt_id, req.student_code, principal)
    return await _state(db, attempt, session)


@router.post("/attempts/{attempt_id}/answer")
async def answer_item(attempt_id: str, req: AnswerRequest, db: AsyncSession = Depends(get_db),
                      principal: Principal = Depends(require_consented_student)):
    student, attempt, session = await _own_attempt(db, attempt_id, req.student_code, principal)
    await _expire_if_needed(db, attempt, session)
    if attempt.status != "IN_PROGRESS":
        await db.commit()
        raise HTTPException(status_code=409, detail={"TIMED_OUT": "Waktu tes habis",
                                                     "CLOSED": "Tes sudah ditutup guru"}.get(attempt.status,
                                                                                            "Tes sudah selesai"))
    if req.item_id != attempt.current_item_id:
        raise HTTPException(status_code=409, detail="Butir ini bukan butir yang sedang ditampilkan")
    if req.item_id in await _answered_ids(db, attempt.id):
        raise HTTPException(status_code=409, detail="Butir ini sudah dijawab")
    item = item_map(attempt.form)[req.item_id]
    t1, t2, score = score_two_tier(item, req.choice, req.reason)

    now = utc_now()
    served = _aware(attempt.current_item_served_at)
    server_ms = int((now - served).total_seconds() * 1000) if served else None
    left, away_total = 0, 0
    fe = select(FocusEvent).where(FocusEvent.student_id == student.id, FocusEvent.item_id == item["id"])
    if served:
        fe = fe.where(FocusEvent.left_at >= attempt.current_item_served_at)
    for ev in (await db.execute(fe)).scalars().all():
        if ev.away_ms is not None:
            away = ev.away_ms
        elif ev.returned_at is not None:
            away = ev.client_away_ms or 0
        else:
            away = int((now - _aware(ev.left_at)).total_seconds() * 1000)
        if away >= MIN_AWAY_MS:
            left, away_total = left + 1, away_total + away

    db.add(TestResponse(
        attempt_id=attempt.id, student_id=student.id, item_id=item["id"], pair_id=item.get("pair_id"),
        phase=item.get("phase"), is_nedv=is_nedv(item),
        choice=req.choice.upper() if req.choice else None, reason=req.reason,
        tier1_correct=t1, tier2_correct=t2, score=score,
        response_time_ms=req.response_time_ms, server_elapsed_ms=server_ms,
        left_app_count=left, away_ms_total=away_total,
        confidence=req.confidence if metakognisi.enabled() else None,
    ))
    attempt.current_item_id, attempt.current_item_served_at = None, None
    await db.flush()
    return await _state(db, attempt, session)


@router.post("/attempts/{attempt_id}/finish")
async def finish_attempt(attempt_id: str, req: StudentOnly, db: AsyncSession = Depends(get_db),
                         principal: Principal = Depends(require_consented_student)):
    _, attempt, session = await _own_attempt(db, attempt_id, req.student_code, principal)
    if attempt.status == "IN_PROGRESS":
        attempt.status, attempt.finished_at = "FINISHED", utc_now()
    await db.commit()
    return await _state(db, attempt, session)
