"""
LogiTrace: metacognitive self-assessment (KM-08) and thesis data exports.

Endpoints:
- GET  /api/metakognisi/config                : active flag, confidence prompt, 9 KC statements (public)
- GET  /api/metakognisi/self/status/{code}    : availability & completion per kind (pre | post)
- POST /api/metakognisi/self/submit           : save 9 KC ratings (1-4), append-only, once per kind
- GET  /api/metakognisi/self/results          : completion counts only for teacher (no ratings shown)
- GET  /api/metakognisi/self/export.csv       : per-student self-assessment CSV for thesis analysis
- GET  /api/metakognisi/kt-export.csv         : current MasterySnapshot per student x KC (RM3)
- GET  /api/metakognisi/hints-export.csv      : hint_events + interaction context (RM4)
"""

import csv
import io
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .. import metakognisi
from ..auth import Principal, require_consented_student, require_teacher
from ..db.database import get_db
from ..db.models import (
    HintEvent,
    Interaction,
    Item,
    KnowledgeComponent,
    MasterySnapshot,
    SelfAssessment,
    Student,
    TestAttempt,
    TestSession,
)

router = APIRouter(prefix="/api/metakognisi", tags=["Metakognisi (KM-08)"])

KC_KODE = {it["kc_id"]: it["kode"] for it in metakognisi.SELF_ITEMS}


class SelfAssessmentSubmit(BaseModel):
    student_code: str
    kind: str = Field(..., pattern="^(pre|post)$")
    v01: int = Field(..., ge=1, le=4)
    v02: int = Field(..., ge=1, le=4)
    v03: int = Field(..., ge=1, le=4)
    v04: int = Field(..., ge=1, le=4)
    v05: int = Field(..., ge=1, le=4)
    v06: int = Field(..., ge=1, le=4)
    v07: int = Field(..., ge=1, le=4)
    v08: int = Field(..., ge=1, le=4)
    v09: int = Field(..., ge=1, le=4)
    duration_ms: Optional[int] = Field(default=None, ge=0)


async def _student(db: AsyncSession, code: str) -> Student:
    st = (await db.execute(select(Student).where(Student.anonymous_code == code))).scalar_one_or_none()
    if not st:
        raise HTTPException(status_code=404, detail=f"Siswa '{code}' tidak ditemukan")
    return st


async def _took_test(db: AsyncSession, student_id: str, kind: str) -> bool:
    row = await db.execute(
        select(TestAttempt.id)
        .join(TestSession, TestSession.id == TestAttempt.test_session_id)
        .where(TestAttempt.student_id == student_id, TestSession.kind == kind)
        .limit(1)
    )
    return row.first() is not None


async def _done(db: AsyncSession, student_id: str, kind: str) -> bool:
    row = await db.execute(
        select(SelfAssessment.id).where(
            SelfAssessment.student_id == student_id, SelfAssessment.kind == kind
        )
    )
    return row.first() is not None


@router.get("/config")
async def get_config():
    return metakognisi.config()


@router.get("/self/status/{student_code}")
async def self_status(
    student_code: str,
    db: AsyncSession = Depends(get_db),
    principal: Principal = Depends(require_consented_student),
):
    principal.assert_is_student(student_code)
    if not metakognisi.enabled():
        return {
            "enabled": False,
            "pre": {"available": False, "submitted": False},
            "post": {"available": False, "submitted": False},
        }
    st = await _student(db, student_code)
    out = {"enabled": True}
    for kind in ("pre", "post"):
        out[kind] = {
            "available": await _took_test(db, st.id, kind),
            "submitted": await _done(db, st.id, kind),
        }
    return out


@router.post("/self/submit")
async def self_submit(
    req: SelfAssessmentSubmit,
    db: AsyncSession = Depends(get_db),
    principal: Principal = Depends(require_consented_student),
):
    principal.assert_is_student(req.student_code)
    if not metakognisi.enabled():
        raise HTTPException(status_code=404, detail="Pengukuran metakognisi tidak aktif.")
    st = await _student(db, req.student_code)
    if not await _took_test(db, st.id, req.kind):
        raise HTTPException(status_code=409, detail="Penilaian diri dibuka setelah kamu mengerjakan tes.")
    if await _done(db, st.id, req.kind):
        raise HTTPException(status_code=409, detail="Penilaian diri sudah kamu isi. Terima kasih.")
    db.add(
        SelfAssessment(
            student_id=st.id,
            kind=req.kind,
            version=metakognisi.VERSION,
            v01=req.v01,
            v02=req.v02,
            v03=req.v03,
            v04=req.v04,
            v05=req.v05,
            v06=req.v06,
            v07=req.v07,
            v08=req.v08,
            v09=req.v09,
            duration_ms=req.duration_ms,
        )
    )
    await db.commit()
    return {"saved": True}


async def _self_rows(db: AsyncSession):
    res = await db.execute(
        select(SelfAssessment, Student.anonymous_code)
        .join(Student, Student.id == SelfAssessment.student_id)
        .order_by(Student.anonymous_code, SelfAssessment.kind)
    )
    return res.all()


@router.get("/self/results")
async def self_results(
    db: AsyncSession = Depends(get_db),
    _: Principal = Depends(require_teacher),
):
    """Completion counts only (KM-08): individual ratings/means are never displayed on teacher UI."""
    rows = await _self_rows(db)
    pre_codes = {code for r, code in rows if r.kind == "pre"}
    post_codes = {code for r, code in rows if r.kind == "post"}
    return {
        "enabled": metakognisi.enabled(),
        "version": metakognisi.VERSION,
        "n_pre": len(pre_codes),
        "n_post": len(post_codes),
        "n_both": len(pre_codes & post_codes),
    }


@router.get("/self/export.csv", response_class=PlainTextResponse)
async def export_self_csv(
    db: AsyncSession = Depends(get_db),
    _: Principal = Depends(require_teacher),
):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["student_code", "kind", "version", *metakognisi.SELF_IDS, "duration_ms", "submitted_at"])
    for r, code in await _self_rows(db):
        w.writerow([
            code, r.kind, r.version,
            r.v01, r.v02, r.v03, r.v04, r.v05, r.v06, r.v07, r.v08, r.v09,
            r.duration_ms, r.created_at.isoformat(),
        ])
    return PlainTextResponse(
        buf.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="penilaian_diri_kc_logitrace.csv"'},
    )


@router.get("/kt-export.csv", response_class=PlainTextResponse)
async def export_kt_csv(
    db: AsyncSession = Depends(get_db),
    _: Principal = Depends(require_teacher),
):
    """Final MasterySnapshot per student x active KC, plus formative accuracy per KC (RM3)."""
    snaps = (
        await db.execute(
            select(MasterySnapshot, Student.anonymous_code, KnowledgeComponent.name)
            .join(Student, Student.id == MasterySnapshot.student_id)
            .join(KnowledgeComponent, KnowledgeComponent.id == MasterySnapshot.kc_id)
            .where(KnowledgeComponent.is_active == True)  # noqa: E712
            .order_by(Student.anonymous_code, MasterySnapshot.kc_id)
        )
    ).all()
    # Formative accuracy per (student_id, kc_id) excluding rapid guesses for RM3 sensitivity check
    inter_rows = (
        await db.execute(
            select(
                Interaction.student_id,
                Item.primary_kc_id,
                Interaction.response_result,
                Interaction.is_rapid_guess,
            ).join(Item, Item.id == Interaction.item_id)
        )
    ).all()
    stats = {}
    for sid, kc_id, correct, rapid in inter_rows:
        st = stats.setdefault((sid, kc_id), [0, 0, 0])
        st[0] += 1
        if not rapid:
            st[1] += 1
            st[2] += int(correct)

    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow([
        "student_code", "kc_kode", "kc_id", "kc_name", "current_mastery", "kt_confidence",
        "formative_n", "formative_non_rg_n", "formative_accuracy", "last_updated_at",
    ])
    for snap, code, kc_name in snaps:
        tot, non_rg, corr = stats.get((snap.student_id, snap.kc_id), (0, 0, 0))
        acc = round(corr / non_rg, 4) if non_rg else ""
        w.writerow([
            code, KC_KODE.get(snap.kc_id, ""), snap.kc_id, kc_name,
            round(snap.current_mastery, 6), snap.confidence,
            tot, non_rg, acc, snap.last_updated_at.isoformat(),
        ])
    return PlainTextResponse(
        buf.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="kt_mastery_logitrace.csv"'},
    )


@router.get("/logs-export.csv", response_class=PlainTextResponse)
async def export_logs_csv(
    db: AsyncSession = Depends(get_db),
    _: Principal = Depends(require_teacher),
):
    """Per-interaction formative log with hint timing (RM4 behavioral metacognition indicators)."""
    students = {
        s.id: s.anonymous_code for s in (await db.execute(select(Student))).scalars().all()
    }
    items_kc = {
        it.id: it.primary_kc_id for it in (await db.execute(select(Item))).scalars().all()
    }
    interactions = (
        await db.execute(
            select(Interaction).order_by(Interaction.student_id, Interaction.session_number, Interaction.sequence_number)
        )
    ).scalars().all()
    hints = (
        await db.execute(select(HintEvent).order_by(HintEvent.created_at))
    ).scalars().all()

    hint_by_pair = {}
    for h in hints:
        hint_by_pair.setdefault((h.student_id, h.item_id), []).append(h)

    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow([
        "student_code", "session_number", "sequence_number", "item_id", "kc_id", "kc_kode",
        "response_result", "predicted_p", "mastery_before", "mastery_after",
        "response_time_ms", "server_elapsed_ms", "is_calibration", "is_rapid_guess",
        "hint_level_used", "hint_events_count", "max_hint_level_logged",
        "left_app_count", "away_ms_total", "created_at",
    ])
    for ix in interactions:
        kc_id = items_kc.get(ix.item_id, "")
        he = hint_by_pair.get((ix.student_id, ix.item_id), [])
        w.writerow([
            students.get(ix.student_id, ""), ix.session_number, ix.sequence_number,
            ix.item_id, kc_id, KC_KODE.get(kc_id, ""),
            ix.response_result, round(ix.predicted_p, 6),
            round(ix.mastery_before, 6), round(ix.mastery_after, 6),
            ix.response_time_ms, ix.server_elapsed_ms,
            int(ix.is_calibration), int(ix.is_rapid_guess),
            ix.hint_level_used, len(he), max((h.hint_level for h in he), default=0),
            ix.left_app_count, ix.away_ms_total, ix.created_at.isoformat(),
        ])
    return PlainTextResponse(
        buf.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="log_perilaku_logitrace.csv"'},
    )
