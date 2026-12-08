"""
WP5: SUS questionnaire — Brooke scoring, Bangor interpretation, gate after the post-test, one answer set
per student, append-only, teacher summary/CSV, offline scorer.
"""

import csv
import io
import os
import sys
import uuid

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "tools")))

from backend.app import content_bank, sus  # noqa: E402
from backend.app.db.database import AsyncSessionLocal, init_db  # noqa: E402
from backend.app.db.models import Student, SusResponse  # noqa: E402
from backend.app.db.seeder import seed_database  # noqa: E402
from backend.app.main import app  # noqa: E402
import sus_skor  # noqa: E402

VOIP = content_bank._cached("prepost", "voip")


def test_brooke_scoring_and_interpretation():
    assert sus.sus_score([5, 1] * 5) == 100.0
    assert sus.sus_score([1, 5] * 5) == 0.0
    assert sus.sus_score([3] * 10) == 50.0
    assert sus.sus_score([4, 2, 4, 2, 4, 2, 4, 2, 4, 2]) == 75.0
    assert sus.sus_score([5, 2, 4, 1, 4, 2, 5, 1, 4, 3]) == 82.5  # (4+3+3+4+3+3+4+4+3+2) * 2.5
    with pytest.raises(ValueError):
        sus.sus_score([3] * 9)
    with pytest.raises(ValueError):
        sus.sus_score([0] + [3] * 9)
    assert sus.acceptability(71) == "acceptable" and sus.acceptability(70) == "marginal"
    assert sus.acceptability(49.9) == "not acceptable"
    assert sus.adjective(68) == "Good" and sus.adjective(90) == "Best Imaginable" and sus.adjective(50) == "OK"
    s = sus.summarize([70.0, 80.0, 60.0])
    assert s["mean"] == 70.0 and s["meets_target"] is True and s["n"] == 3
    assert len(sus.ITEMS) == 10


@pytest.fixture(autouse=True)
async def _db():
    await init_db()
    async with AsyncSessionLocal() as session:
        await seed_database(session)


@pytest.fixture(autouse=True)
def _setup(monkeypatch):
    from backend.app.auth import Principal, require_student, require_teacher, require_teacher_or_student
    monkeypatch.setattr(content_bank, "load_prepost", lambda bank=None: VOIP)
    wildcard = Principal(is_teacher=True, wildcard=True)
    app.dependency_overrides[require_teacher] = lambda: wildcard
    app.dependency_overrides[require_student] = lambda: Principal(wildcard=True)
    app.dependency_overrides[require_teacher_or_student] = lambda: wildcard
    yield
    app.dependency_overrides.clear()


async def _student():
    code = f"sus_{uuid.uuid4().hex[:6]}"
    async with AsyncSessionLocal() as s:
        s.add(Student(anonymous_code=code, class_rombel="XI TKJ 1"))
        await s.commit()
    return code


@pytest.mark.asyncio
async def test_sus_after_posttest_once_and_teacher_summary():
    code, other = await _student(), await _student()
    answers = [4, 2, 4, 2, 4, 2, 4, 2, 4, 2]
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        q = (await c.get("/api/sus/questions")).json()
        assert len(q["items"]) == 10 and q["scale"]["1"] == "Sangat tidak setuju"

        assert (await c.get(f"/api/sus/status/{code}")).json() == {"submitted": False, "available": False}
        r = await c.post("/api/sus/submit", json={"student_code": code, "answers": answers})
        assert r.status_code == 409 and "tes akhir" in r.json()["detail"]

        # A pre-test attempt does not open the questionnaire; a post-test attempt does.
        pre = (await c.post("/api/tests", json={"kind": "pre"})).json()
        await c.post("/api/tests/join", json={"student_code": code, "code": pre["code"]})
        assert (await c.get(f"/api/sus/status/{code}")).json()["available"] is False
        post = (await c.post("/api/tests", json={"kind": "post"})).json()
        await c.post("/api/tests/join", json={"student_code": code, "code": post["code"]})
        assert (await c.get(f"/api/sus/status/{code}")).json()["available"] is True

        r = await c.post("/api/sus/submit", json={"student_code": code, "answers": [3] * 9})
        assert r.status_code == 422
        r = await c.post("/api/sus/submit", json={"student_code": code, "answers": [6] + [3] * 9})
        assert r.status_code == 422
        r = await c.post("/api/sus/submit", json={"student_code": code, "answers": answers, "duration_ms": 120000})
        assert r.status_code == 200 and r.json() == {"saved": True}  # no score shown to the student
        r = await c.post("/api/sus/submit", json={"student_code": code, "answers": [5, 1] * 5})
        assert r.status_code == 409
        assert (await c.get(f"/api/sus/status/{code}")).json()["submitted"] is True

        res = (await c.get("/api/sus/results")).json()
        row = next(s for s in res["students"] if s["student_code"] == code)
        assert row["score"] == 75.0 and row["acceptability"] == "acceptable" and row["adjective"] == "Good"
        assert other not in {s["student_code"] for s in res["students"]}

        text = (await c.get("/api/sus/export.csv")).text
        rows = [r for r in csv.DictReader(io.StringIO(text)) if r["student_code"] == code]
        assert len(rows) == 1 and rows[0]["q1"] == "4" and float(rows[0]["score"]) == 75.0

    async with AsyncSessionLocal() as db:
        resp = (await db.execute(select(SusResponse).join(Student).where(Student.anonymous_code == code))).scalar_one()
        resp.score = 100.0
        with pytest.raises(PermissionError):
            await db.commit()


def test_offline_scorer_recomputes_from_answers(tmp_path):
    p = tmp_path / "sus.csv"
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["student_code", *[f"q{i}" for i in range(1, 11)], "score"])
        w.writerow(["std_01", 5, 1, 5, 1, 5, 1, 5, 1, 5, 1, 0])     # wrong 'score' column is ignored
        w.writerow(["std_02", 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, ""])
        w.writerow(["std_03", 4, 2, 4, 2, 4, 2, 4, 2, 4, "", ""])   # incomplete -> not counted
        w.writerow(["std_04", 1, 5, 1, 5, 1, 5, 1, 5, 1, 5, ""])
    res, base = sus_skor.run(str(p), exclude=["std_04"], out_dir=str(tmp_path))
    s = res["ringkasan"]
    assert s["n"] == 2 and s["mean"] == 75.0 and s["meets_target"] is True
    assert [r["score"] for r in res["siswa"]] == [100.0, 50.0]
    assert any("std_03" in m for m in res["masalah"])
    assert os.path.exists(base + ".md")
