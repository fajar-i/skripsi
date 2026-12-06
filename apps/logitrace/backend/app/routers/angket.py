"""
LogiTrace: short questionnaire "why students go straight to the teacher" (modul ajar Lampiran 6; I6).

After the pre-test: items 1-3. After the post-test: item 3 (self-efficacy, 1-5) again, then SUS.
The server refuses answers before the matching test was started, keeps one answer set per student per
test kind, and never shows results to students. Free text ("lainnya") stays on the server and is never
sent to an LLM.
"""

import csv
import io
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..auth import Principal, require_consented_student, require_teacher
from ..db.database import get_db
from ..db.models import AngketResponse, Student, TestAttempt, TestSession

router = APIRouter(prefix="/api/angket", tags=["Angket"])

VERSION = "lampiran6-v1"
Q1 = {"text": "Saat praktik macet, apa yang biasanya kamu lakukan pertama kali?",
      "options": {"a": "Bertanya ke guru", "b": "Bertanya ke teman", "c": "Membaca LKPD/jobsheet",
                  "d": "Mencari di internet/AI", "e": "Menunggu"}}
Q2 = {"text": "Bila kamu langsung bertanya ke guru, alasan utamanya:",
      "note": "Lewati bila kamu tidak pernah langsung bertanya ke guru.",
      "options": {"a": "Lebih cepat", "b": "Tidak tahu harus mencari di mana", "c": "Takut salah/merusak konfigurasi",
                  "d": "LKPD sulit dipahami", "e": "Sudah mencoba tetapi gagal", "f": "Lainnya"}}
Q3 = {"text": "Seberapa yakin kamu bisa memperbaiki sendiri kesalahan konfigurasi jaringan?",
      "scale": {1: "Tidak yakin", 2: "Kurang yakin", 3: "Cukup yakin", 4: "Yakin", 5: "Sangat yakin"}}


class AngketSubmit(BaseModel):
    student_code: str
    kind: str = Field(..., pattern="^(pre|post)$")
    q1: Optional[str] = Field(default=None, pattern="^[a-e]$")
    q2: Optional[str] = Field(default=None, pattern="^[a-f]$")
    q2_other: Optional[str] = Field(default=None, max_length=200)
    q3: int = Field(..., ge=1, le=5)


async def _student(db: AsyncSession, code: str) -> Student:
    st = (await db.execute(select(Student).where(Student.anonymous_code == code))).scalar_one_or_none()
    if not st:
        raise HTTPException(status_code=404, detail=f"Siswa '{code}' tidak ditemukan")
    return st


async def _took_test(db: AsyncSession, student_id: str, kind: str) -> bool:
    row = await db.execute(
        select(TestAttempt.id).join(TestSession, TestSession.id == TestAttempt.test_session_id)
        .where(TestAttempt.student_id == student_id, TestSession.kind == kind).limit(1))
    return row.first() is not None


async def _done(db: AsyncSession, student_id: str, kind: str) -> bool:
    row = await db.execute(select(AngketResponse.id).where(AngketResponse.student_id == student_id,
                                                           AngketResponse.kind == kind))
    return row.first() is not None


@router.get("/questions/{kind}")
async def questions(kind: str):
    if kind not in ("pre", "post"):
        raise HTTPException(status_code=404, detail="Jenis angket tidak dikenal")
    items = [{"id": "q1", **Q1}, {"id": "q2", **Q2}, {"id": "q3", **Q3}] if kind == "pre" else [{"id": "q3", **Q3}]
    return {"version": VERSION, "kind": kind, "items": items}


@router.get("/status/{student_code}")
async def status(student_code: str, db: AsyncSession = Depends(get_db),
                 principal: Principal = Depends(require_consented_student)):
    principal.assert_is_student(student_code)
    st = await _student(db, student_code)
    out = {}
    for kind in ("pre", "post"):
        out[kind] = {"available": await _took_test(db, st.id, kind), "submitted": await _done(db, st.id, kind)}
    return out


@router.post("/submit")
async def submit(req: AngketSubmit, db: AsyncSession = Depends(get_db),
                 principal: Principal = Depends(require_consented_student)):
    principal.assert_is_student(req.student_code)
    st = await _student(db, req.student_code)
    if req.kind == "pre" and not req.q1:
        raise HTTPException(status_code=422, detail="Pertanyaan 1 wajib dijawab.")
    if not await _took_test(db, st.id, req.kind):
        raise HTTPException(status_code=409, detail="Angket dibuka setelah kamu mengerjakan tes.")
    if await _done(db, st.id, req.kind):
        raise HTTPException(status_code=409, detail="Angket sudah kamu isi. Terima kasih.")
    other = (req.q2_other or "").strip() or None
    db.add(AngketResponse(
        student_id=st.id, kind=req.kind, version=VERSION, q3=req.q3,
        q1=req.q1 if req.kind == "pre" else None,
        q2=req.q2 if req.kind == "pre" else None,
        q2_other=other if req.kind == "pre" and req.q2 == "f" else None))
    await db.commit()
    return {"saved": True}


async def _rows(db: AsyncSession):
    res = await db.execute(select(AngketResponse, Student.anonymous_code)
                           .join(Student, Student.id == AngketResponse.student_id)
                           .order_by(Student.anonymous_code, AngketResponse.kind))
    return res.all()


@router.get("/results")
async def results(db: AsyncSession = Depends(get_db), _: Principal = Depends(require_teacher)):
    rows = await _rows(db)
    pre = [r for r, _ in rows if r.kind == "pre"]
    post = [r for r, _ in rows if r.kind == "post"]

    def counts(values, keys):
        return {k: sum(1 for v in values if v == k) for k in keys}

    q3_pre = {code: r.q3 for r, code in rows if r.kind == "pre"}
    q3_post = {code: r.q3 for r, code in rows if r.kind == "post"}
    paired = [(q3_pre[c], q3_post[c]) for c in q3_pre if c in q3_post]
    mean = lambda xs: round(sum(xs) / len(xs), 2) if xs else None  # noqa: E731
    return {
        "n_pre": len(pre), "n_post": len(post),
        "q1": counts([r.q1 for r in pre], Q1["options"]),
        "q2": counts([r.q2 for r in pre], Q2["options"]),
        "q2_kosong": sum(1 for r in pre if not r.q2),
        "q3_pre_mean": mean([r.q3 for r in pre]), "q3_post_mean": mean([r.q3 for r in post]),
        "q3_paired_n": len(paired),
        "q3_paired_mean_change": mean([b - a for a, b in paired]),
        "labels": {"q1": Q1["options"], "q2": Q2["options"]},
    }


@router.get("/export.csv", response_class=PlainTextResponse)
async def export_csv(db: AsyncSession = Depends(get_db), _: Principal = Depends(require_teacher)):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["student_code", "kind", "version", "q1", "q2", "q2_other", "q3", "submitted_at"])
    for r, code in await _rows(db):
        w.writerow([code, r.kind, r.version, r.q1, r.q2, r.q2_other, r.q3, r.created_at.isoformat()])
    return PlainTextResponse(buf.getvalue(), media_type="text/csv",
                             headers={"Content-Disposition": 'attachment; filename="angket_logitrace.csv"'})
