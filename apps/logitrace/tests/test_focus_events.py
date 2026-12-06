"""
Leaving the app (tab switch / other app) while a question is on screen.
"""

import os
import sys
import uuid
from datetime import timedelta

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app.db.database import AsyncSessionLocal, init_db  # noqa: E402
from backend.app.db.models import FocusEvent, Interaction, Student, utc_now  # noqa: E402
from backend.app.db.seeder import seed_database  # noqa: E402
from backend.app.main import app  # noqa: E402


@pytest.fixture(autouse=True)
async def _db():
    await init_db()
    async with AsyncSessionLocal() as session:
        await seed_database(session)


@pytest.fixture(autouse=True)
def _auth():
    from backend.app.auth import Principal, require_student, require_teacher, require_teacher_or_student
    wildcard = Principal(is_teacher=True, wildcard=True)
    app.dependency_overrides[require_teacher] = lambda: wildcard
    app.dependency_overrides[require_student] = lambda: Principal(wildcard=True)
    app.dependency_overrides[require_teacher_or_student] = lambda: wildcard
    yield
    app.dependency_overrides.clear()


async def _new_student():
    code = f"fe_{uuid.uuid4().hex[:6]}"
    async with AsyncSessionLocal() as s:
        st = Student(anonymous_code=code, class_rombel="XI TKJ 1")
        s.add(st)
        await s.commit()
        return code, st.id


async def _age_open_leave(student_id: str, seconds: int):
    """The student left `seconds` ago; the item had been on screen since before that."""
    from backend.app.db.models import StudentAttempt
    async with AsyncSessionLocal() as s:
        att = (await s.execute(select(StudentAttempt).where(StudentAttempt.student_id == student_id))).scalars().first()
        att.current_item_served_at = utc_now() - timedelta(seconds=seconds + 20)
        ev = (await s.execute(select(FocusEvent).where(FocusEvent.student_id == student_id,
                                                       FocusEvent.returned_at.is_(None)))).scalar_one()
        ev.left_at = utc_now() - timedelta(seconds=seconds)
        await s.commit()


@pytest.mark.asyncio
async def test_leave_is_measured_attached_to_answer_and_shown_to_teacher():
    code, sid = await _new_student()
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        item = (await c.get(f"/api/quiz/{code}/next")).json()
        sess = item["session_id"]

        r = await c.post("/api/quiz/focus", json={"student_code": code, "state": "hidden",
                                                  "item_id": item["item_id"], "session_id": sess})
        assert r.status_code == 200
        await _age_open_leave(sid, seconds=12)

        state = (await c.get("/api/teacher/ambient")).json()
        away_now = {a["student_code"]: a for a in state["app_leave_students"]}
        assert away_now[code]["is_away_now"] is True

        r = await c.post("/api/quiz/focus", json={"student_code": code, "state": "visible",
                                                  "item_id": item["item_id"], "session_id": sess,
                                                  "client_away_ms": 12_000})
        assert r.json()["away_ms"] >= 12_000  # server-measured

        res = await c.post("/api/quiz/submit", json={
            "student_code": code, "item_id": item["item_id"], "choice": "A",
            "response_time_ms": 20_000, "used_hint": False, "hint_level": 0})
        assert res.status_code == 200
        async with AsyncSessionLocal() as s:
            row = (await s.execute(select(Interaction).where(Interaction.student_id == sid))).scalar_one()
            assert row.left_app_count == 1 and row.away_ms_total >= 12_000

        state = (await c.get("/api/teacher/ambient")).json()
        entry = {a["student_code"]: a for a in state["app_leave_students"]}[code]
        assert entry["is_away_now"] is False
        assert entry["leave_count"] == 1 and entry["away_seconds_total"] >= 12


@pytest.mark.asyncio
async def test_short_glance_is_ignored_and_lost_beacon_uses_browser_time():
    code, sid = await _new_student()
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        item = (await c.get(f"/api/quiz/{code}/next")).json()
        sess = item["session_id"]
        # glance < 3 s: recorded, but not counted
        await c.post("/api/quiz/focus", json={"student_code": code, "state": "hidden",
                                              "item_id": item["item_id"], "session_id": sess})
        await c.post("/api/quiz/focus", json={"student_code": code, "state": "visible",
                                              "item_id": item["item_id"], "session_id": sess,
                                              "client_away_ms": 800})
        state = (await c.get("/api/teacher/ambient")).json()
        assert code not in {a["student_code"] for a in state["app_leave_students"]}

        # 'hidden' never arrived (phone froze the page): the browser's own measurement is kept
        r = await c.post("/api/quiz/focus", json={"student_code": code, "state": "visible",
                                                  "item_id": item["item_id"], "session_id": sess,
                                                  "client_away_ms": 9_000})
        assert r.json()["away_ms"] == 9_000
        state = (await c.get("/api/teacher/ambient")).json()
        entry = {a["student_code"]: a for a in state["app_leave_students"]}[code]
        assert entry["leave_count"] == 1 and entry["away_seconds_total"] == 9
