"""
Rapid-guess detection (response-time effort): thresholds, mastery protection, dashboard listing.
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
from backend.app.db.models import Interaction, MasterySnapshot, Student, StudentAttempt, utc_now  # noqa: E402
from backend.app.db.seeder import seed_database  # noqa: E402
from backend.app.engine import rte  # noqa: E402
from backend.app.main import app  # noqa: E402


# ---------------------------------------------------------------- unit ----

def test_threshold_scales_with_item_length_and_is_clamped():
    short = rte.threshold_ms("Port SIP adalah", {"A": "5060", "B": "2000", "C": "53", "D": "80"})
    long_text = " ".join(["kata"] * 120)
    long_ = rte.threshold_ms(long_text, {"A": "x", "B": "y", "C": "z", "D": "w"})
    assert short == rte.MIN_MS
    assert long_ == rte.MAX_MS
    mid = rte.threshold_ms(" ".join(["kata"] * 46), {"A": "a", "B": "b", "C": "c", "D": "d"})
    assert mid == int(0.30 * 50 * 60_000 / 200)  # 50 words -> 4.5 s


def test_server_time_wins_over_client_time():
    assert rte.effective_response_ms(client_ms=20_000, server_ms=900) == 900
    assert rte.effective_response_ms(client_ms=1_500, server_ms=None) == 1_500


def test_rte_share_and_switch(monkeypatch):
    assert rte.response_time_effort([False, False, True, False]) == 0.75
    assert rte.response_time_effort([]) is None
    monkeypatch.setenv("LOGITRACE_RTE", "on")
    assert rte.is_rapid_guess(1_000, 3_000)
    monkeypatch.setenv("LOGITRACE_RTE", "off")
    assert not rte.is_rapid_guess(1_000, 3_000)


# ---------------------------------------------------------------- API ----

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


async def _age_current_item(student_id: str, seconds: int):
    """Pretend the current item was served `seconds` ago (the student took time to read it)."""
    async with AsyncSessionLocal() as s:
        att = (await s.execute(select(StudentAttempt).where(StudentAttempt.student_id == student_id))).scalars().first()
        att.current_item_served_at = utc_now() - timedelta(seconds=seconds)
        await s.commit()


@pytest.mark.asyncio
async def test_rapid_guess_is_flagged_and_does_not_move_mastery(monkeypatch):
    monkeypatch.setenv("LOGITRACE_RTE", "on")
    code = f"rte_{uuid.uuid4().hex[:6]}"
    async with AsyncSessionLocal() as s:
        st = Student(anonymous_code=code, class_rombel="XI TKJ 1")
        s.add(st)
        await s.commit()
        sid = st.id

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        # 1) instant answer, even though the client claims it took 30 s -> rapid guess
        item = (await c.get(f"/api/quiz/{code}/next")).json()
        res = (await c.post("/api/quiz/submit", json={
            "student_code": code, "item_id": item["item_id"], "choice": "A",
            "response_time_ms": 30_000, "used_hint": False, "hint_level": 0})).json()
        assert res["is_rapid_guess"] is True
        assert res["mastery_after"] == res["mastery_before"]
        async with AsyncSessionLocal() as s:
            snap = (await s.execute(select(MasterySnapshot).where(
                MasterySnapshot.student_id == sid, MasterySnapshot.kc_id == item["primary_kc"]))).scalar_one_or_none()
            assert snap is None or snap.confidence == "low"  # no measured mastery from a guess
            row = (await s.execute(select(Interaction).where(
                Interaction.student_id == sid, Interaction.item_id == item["item_id"]))).scalar_one()
            assert row.is_rapid_guess is True and row.rte_threshold_ms >= rte.MIN_MS
            assert row.server_elapsed_ms is not None and row.server_elapsed_ms < row.rte_threshold_ms

        # 2) a second instant answer -> the student appears on the dashboard
        item2 = (await c.get(f"/api/quiz/{code}/next")).json()
        res2 = (await c.post("/api/quiz/submit", json={
            "student_code": code, "item_id": item2["item_id"], "choice": "B",
            "response_time_ms": 0, "used_hint": False, "hint_level": 0})).json()
        assert res2["is_rapid_guess"] is True
        state = (await c.get("/api/teacher/ambient")).json()
        listed = {r["student_code"]: r for r in state["rapid_guess_students"]}
        assert code in listed and listed[code]["recent_rapid"] == 2
        assert state["class_rte"] is not None and state["class_rte"] < 1

        # 3) an answer given after reading -> counted normally
        item3 = (await c.get(f"/api/quiz/{code}/next")).json()
        await _age_current_item(sid, seconds=40)
        res3 = (await c.post("/api/quiz/submit", json={
            "student_code": code, "item_id": item3["item_id"], "choice": "A",
            "response_time_ms": 1_000, "used_hint": False, "hint_level": 0})).json()
        assert res3["is_rapid_guess"] is False
        assert res3["mastery_after"] != res3["mastery_before"]


@pytest.mark.asyncio
async def test_reloading_an_item_does_not_reset_its_clock(monkeypatch):
    monkeypatch.setenv("LOGITRACE_RTE", "on")
    code = f"rte_{uuid.uuid4().hex[:6]}"
    async with AsyncSessionLocal() as s:
        st = Student(anonymous_code=code, class_rombel="XI TKJ 1")
        s.add(st)
        await s.commit()
        sid = st.id
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        first = (await c.get(f"/api/quiz/{code}/next")).json()
        await _age_current_item(sid, seconds=40)
        again = (await c.get(f"/api/quiz/{code}/next")).json()  # page reload shows the same item
        assert again["item_id"] == first["item_id"]
        res = (await c.post("/api/quiz/submit", json={
            "student_code": code, "item_id": first["item_id"], "choice": "A",
            "response_time_ms": 0, "used_hint": False, "hint_level": 0})).json()
        assert res["is_rapid_guess"] is False
