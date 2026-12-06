"""
WP10 / I6: short questionnaire after the pre-test (3 items) and after the post-test (item 3 again).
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

from backend.app import content_bank  # noqa: E402
from backend.app.db.database import AsyncSessionLocal, init_db  # noqa: E402
from backend.app.db.models import AngketResponse, Student  # noqa: E402
from backend.app.db.seeder import seed_database  # noqa: E402
from backend.app.main import app  # noqa: E402

VOIP = content_bank._cached("prepost", "voip")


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
    code = f"ang_{uuid.uuid4().hex[:6]}"
    async with AsyncSessionLocal() as s:
        s.add(Student(anonymous_code=code, class_rombel="XI TKJ 1"))
        await s.commit()
    return code


@pytest.mark.asyncio
async def test_angket_pre_and_post_flow():
    code = await _student()
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        q = (await c.get("/api/angket/questions/pre")).json()
        assert [i["id"] for i in q["items"]] == ["q1", "q2", "q3"]
        assert [i["id"] for i in (await c.get("/api/angket/questions/post")).json()["items"]] == ["q3"]

        r = await c.post("/api/angket/submit", json={"student_code": code, "kind": "pre", "q1": "a", "q3": 2})
        assert r.status_code == 409  # no pre-test yet
        pre = (await c.post("/api/tests", json={"kind": "pre"})).json()
        await c.post("/api/tests/join", json={"student_code": code, "code": pre["code"]})
        st = (await c.get(f"/api/angket/status/{code}")).json()
        assert st["pre"] == {"available": True, "submitted": False} and st["post"]["available"] is False

        r = await c.post("/api/angket/submit", json={"student_code": code, "kind": "pre", "q3": 2})
        assert r.status_code == 422  # q1 required for the pre-test questionnaire
        r = await c.post("/api/angket/submit", json={"student_code": code, "kind": "pre", "q1": "z", "q3": 2})
        assert r.status_code == 422
        r = await c.post("/api/angket/submit", json={"student_code": code, "kind": "pre", "q1": "a", "q2": "f",
                                                     "q2_other": "  Guru lebih jelas  ", "q3": 2})
        assert r.status_code == 200 and r.json() == {"saved": True}
        r = await c.post("/api/angket/submit", json={"student_code": code, "kind": "pre", "q1": "b", "q3": 5})
        assert r.status_code == 409

        r = await c.post("/api/angket/submit", json={"student_code": code, "kind": "post", "q3": 4})
        assert r.status_code == 409  # no post-test yet
        post = (await c.post("/api/tests", json={"kind": "post"})).json()
        await c.post("/api/tests/join", json={"student_code": code, "code": post["code"]})
        r = await c.post("/api/angket/submit", json={"student_code": code, "kind": "post", "q1": "c", "q3": 4})
        assert r.status_code == 200

        res = (await c.get("/api/angket/results")).json()
        assert res["q1"]["a"] >= 1 and res["q2"]["f"] >= 1
        text = (await c.get("/api/angket/export.csv")).text
        rows = {r["kind"]: r for r in csv.DictReader(io.StringIO(text)) if r["student_code"] == code}
        assert rows["pre"]["q2_other"] == "Guru lebih jelas" and rows["pre"]["q3"] == "2"
        assert rows["post"]["q1"] == "" and rows["post"]["q3"] == "4"  # post keeps item 3 only

    async with AsyncSessionLocal() as db:
        resp = (await db.execute(select(AngketResponse).join(Student)
                                 .where(Student.anonymous_code == code, AngketResponse.kind == "pre"))).scalar_one()
        resp.q3 = 5
        with pytest.raises(PermissionError):
            await db.commit()
