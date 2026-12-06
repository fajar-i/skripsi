"""
LogiTrace: System Usability Scale questionnaire (WP5).

Shown to the student right after the post-test (closing of the last meeting, modul ajar). The server
refuses SUS answers from a student without a post-test attempt, accepts one answer set per student,
and scores it (Brooke, 1996). The student sees no score; the teacher sees the class summary.
"""

import csv
import io
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .. import sus
from ..auth import Principal, require_consented_student, require_teacher
from ..db.database import get_db
from ..db.models import Student, SusResponse, TestAttempt, TestSession

router = APIRouter(prefix="/api/sus", tags=["SUS"])


class SusSubmit(BaseModel):
    student_code: str
    answers: List[int] = Field(..., min_length=10, max_length=10)
    duration_ms: Optional[int] = Field(default=None, ge=0)


async def _student(db: AsyncSession, code: str) -> Student:
    st = (await db.execute(select(Student).where(Student.anonymous_code == code))).scalar_one_or_none()
    if not st:
        raise HTTPException(status_code=404, detail=f"Siswa '{code}' tidak ditemukan")
    return st


async def _has_posttest(db: AsyncSession, student_id: str) -> bool:
    row = await db.execute(
        select(TestAttempt.id).join(TestSession, TestSession.id == TestAttempt.test_session_id)
        .where(TestAttempt.student_id == student_id, TestSession.kind == "post").limit(1))
    return row.first() is not None


@router.get("/questions")
async def questions():
    return {"version": sus.SUS_VERSION, "items": sus.ITEMS, "scale": sus.SCALE}


@router.get("/status/{student_code}")
async def status(student_code: str, db: AsyncSession = Depends(get_db),
                 principal: Principal = Depends(require_consented_student)):
    principal.assert_is_student(student_code)
    st = await _student(db, student_code)
    done = (await db.execute(select(SusResponse.id).where(SusResponse.student_id == st.id))).first() is not None
    return {"submitted": done, "available": await _has_posttest(db, st.id)}


@router.post("/submit")
async def submit(req: SusSubmit, db: AsyncSession = Depends(get_db),
                 principal: Principal = Depends(require_consented_student)):
    principal.assert_is_student(req.student_code)
    st = await _student(db, req.student_code)
    if any(a not in sus.SCALE for a in req.answers):
        raise HTTPException(status_code=422, detail="Setiap pernyataan dijawab dengan skala 1-5.")
    if not await _has_posttest(db, st.id):
        raise HTTPException(status_code=409, detail="Angket dibuka setelah kamu mengerjakan tes akhir.")
    if (await db.execute(select(SusResponse.id).where(SusResponse.student_id == st.id))).first():
        raise HTTPException(status_code=409, detail="Angket sudah kamu isi. Terima kasih.")
    db.add(SusResponse(student_id=st.id, version=sus.SUS_VERSION, score=sus.sus_score(req.answers),
                       duration_ms=req.duration_ms, **{f"q{i}": a for i, a in enumerate(req.answers, start=1)}))
    await db.commit()
    return {"saved": True}


async def _rows(db: AsyncSession):
    res = await db.execute(select(SusResponse, Student.anonymous_code)
                           .join(Student, Student.id == SusResponse.student_id)
                           .order_by(Student.anonymous_code))
    return res.all()


@router.get("/results")
async def results(db: AsyncSession = Depends(get_db), _: Principal = Depends(require_teacher)):
    rows = await _rows(db)
    return {
        "summary": sus.summarize([r.score for r, _ in rows]),
        "target_mean": sus.TARGET_MEAN,
        "students": [{"student_code": code, "score": r.score, "acceptability": sus.acceptability(r.score),
                      "adjective": sus.adjective(r.score)} for r, code in rows],
    }


@router.get("/export.csv", response_class=PlainTextResponse)
async def export_csv(db: AsyncSession = Depends(get_db), _: Principal = Depends(require_teacher)):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["student_code", "version", *[f"q{i}" for i in range(1, 11)], "score", "duration_ms", "submitted_at"])
    for r, code in await _rows(db):
        w.writerow([code, r.version, *[getattr(r, f"q{i}") for i in range(1, 11)], r.score, r.duration_ms,
                    r.created_at.isoformat()])
    return PlainTextResponse(buf.getvalue(), media_type="text/csv",
                             headers={"Content-Disposition": 'attachment; filename="sus_logitrace.csv"'})
