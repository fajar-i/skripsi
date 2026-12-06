"""
Pre-test / post-test mode (WP2): teacher opens a sitting, students answer the two-tier test,
scores 2/1/0, separate target and NEDV totals, no keys leaked, deadline and closing enforced,
responses append-only. Runs against the VoIP instrument (data/voip/pre_post_test_voip.json).
"""

import csv
import io
import os
import sys
import uuid
from datetime import timedelta

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app import content_bank  # noqa: E402
from backend.app.db.database import AsyncSessionLocal, init_db  # noqa: E402
from backend.app.db.models import Student, TestAttempt, TestResponse, utc_now  # noqa: E402
from backend.app.db.seeder import seed_database  # noqa: E402
from backend.app.main import app  # noqa: E402

VOIP = content_bank._cached("prepost", "voip")
KEY = {it["id"]: it for it in VOIP["form_a"] + VOIP["form_b"]}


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


async def _new_student():
    code = f"pp_{uuid.uuid4().hex[:6]}"
    async with AsyncSessionLocal() as s:
        s.add(Student(anonymous_code=code, class_rombel="XI TKJ 1"))
        await s.commit()
    return code


def _client():
    return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")


def _wrong(opts, right):
    return next(k for k in opts if k != right)


async def _answer(c, code, state, mode):
    """mode: 'both' -> 2, 'one' -> 1, 'none' -> 0."""
    item = state["item"]
    k = KEY[item["item_id"]]
    choice = k["correct_option"] if mode in ("both", "one") else _wrong(item["options"], k["correct_option"])
    reason = k["correct_reasoning"] if mode == "both" else _wrong(item["reasoning_options"], k["correct_reasoning"])
    r = await c.post(f"/api/tests/attempts/{state['attempt_id']}/answer",
                     json={"student_code": code, "item_id": item["item_id"], "choice": choice,
                           "reason": reason, "response_time_ms": 15000})
    assert r.status_code == 200, r.text
    return r.json()


@pytest.mark.asyncio
async def test_full_pre_then_post_flow_scores_and_forms():
    code = await _new_student()
    async with _client() as c:
        pre = (await c.post("/api/tests", json={"kind": "pre"})).json()
        assert pre["form"] == "A" and pre["duration_minutes"] == 40 and pre["total_items"] == 24
        assert len(pre["code"]) == 6

        state = (await c.post("/api/tests/join", json={"student_code": code, "code": pre["code"].lower()})).json()
        assert state["form"] == "A" and state["item"]["number"] == 1 and state["remaining_seconds"] > 2300
        assert [it["id"] for it in VOIP["form_a"]][0] == state["item"]["item_id"]

        # Pattern: first 10 items both tiers right, next 10 one tier, NEDV none -> 20 + 10 = 30 / 0.
        n = 0
        while not state["finished"]:
            mode = "both" if n < 10 else ("one" if n < 20 else "none")
            state = await _answer(c, code, state, mode)
            n += 1
        assert n == 24 and state["status"] == "FINISHED" and state["item"] is None

        res = (await c.get(f"/api/tests/{pre['id']}/results")).json()
        row = next(s for s in res["students"] if s["student_code"] == code)
        assert (row["target_score"], row["nedv_score"], row["answered"]) == (30, 0, 24)
        assert (res["max_target"], res["max_nedv"]) == (40, 8)

        # Opening the post-test closes nothing of the pre-test except by kind; form B for everyone.
        post = (await c.post("/api/tests", json={"kind": "post"})).json()
        assert post["form"] == "B"
        state = (await c.post("/api/tests/join", json={"student_code": code, "code": post["code"]})).json()
        assert state["form"] == "B" and state["item"]["item_id"] == VOIP["form_b"][0]["id"]

        # CSV has one row per response, anonymous code only.
        text = (await c.get(f"/api/tests/{pre['id']}/export.csv")).text
        rows = [r for r in csv.DictReader(io.StringIO(text)) if r["student_code"] == code]
        assert len(rows) == 24 and {r["form"] for r in rows} == {"A"}
        assert sum(int(r["score"]) for r in rows) == 30


@pytest.mark.asyncio
async def test_student_payload_never_contains_keys():
    code = await _new_student()
    async with _client() as c:
        t = (await c.post("/api/tests", json={"kind": "pre"})).json()
        state = (await c.post("/api/tests/join", json={"student_code": code, "code": t["code"]})).json()
        for _ in range(3):
            assert set(state["item"]) == {"item_id", "number", "prompt", "options", "reasoning_options"}
            body = str(state)
            assert "correct" not in body and "score" not in body and "tier" not in body
            state = await _answer(c, code, state, "both")


@pytest.mark.asyncio
async def test_rejects_wrong_item_repeat_and_resume_keeps_position():
    code = await _new_student()
    async with _client() as c:
        t = (await c.post("/api/tests", json={"kind": "pre"})).json()
        s1 = (await c.post("/api/tests/join", json={"student_code": code, "code": t["code"]})).json()
        first = s1["item"]["item_id"]
        s2 = await _answer(c, code, s1, "both")
        # Answering the same item again (or any item not on screen) is refused.
        r = await c.post(f"/api/tests/attempts/{s1['attempt_id']}/answer",
                         json={"student_code": code, "item_id": first, "choice": "A", "reason": "1"})
        assert r.status_code == 409
        # Re-joining (e.g. after a page reload) resumes the same attempt at item 2.
        s3 = (await c.post("/api/tests/join", json={"student_code": code, "code": t["code"]})).json()
        assert s3["attempt_id"] == s1["attempt_id"] and s3["item"]["item_id"] == s2["item"]["item_id"]
        assert s3["answered"] == 1


@pytest.mark.asyncio
async def test_empty_answer_scores_zero():
    code = await _new_student()
    async with _client() as c:
        t = (await c.post("/api/tests", json={"kind": "pre"})).json()
        s = (await c.post("/api/tests/join", json={"student_code": code, "code": t["code"]})).json()
        r = await c.post(f"/api/tests/attempts/{s['attempt_id']}/answer",
                         json={"student_code": code, "item_id": s["item"]["item_id"]})
        assert r.status_code == 200
    async with AsyncSessionLocal() as db:
        resp = (await db.execute(select(TestResponse).where(TestResponse.attempt_id == s["attempt_id"]))).scalar_one()
        assert resp.score == 0 and resp.server_elapsed_ms is not None


@pytest.mark.asyncio
async def test_deadline_and_closed_session_are_enforced():
    late, closed, newcomer = await _new_student(), await _new_student(), await _new_student()
    async with _client() as c:
        t = (await c.post("/api/tests", json={"kind": "pre"})).json()
        a = (await c.post("/api/tests/join", json={"student_code": late, "code": t["code"]})).json()
        b = (await c.post("/api/tests/join", json={"student_code": closed, "code": t["code"]})).json()

        async with AsyncSessionLocal() as db:
            att = await db.get(TestAttempt, a["attempt_id"])
            att.deadline_at = utc_now() - timedelta(seconds=1)
            await db.commit()
        r = await c.post(f"/api/tests/attempts/{a['attempt_id']}/answer",
                         json={"student_code": late, "item_id": a["item"]["item_id"], "choice": "A", "reason": "1"})
        assert r.status_code == 409 and "habis" in r.json()["detail"]

        await c.post(f"/api/tests/{t['id']}/close")
        r = await c.post(f"/api/tests/attempts/{b['attempt_id']}/answer",
                         json={"student_code": closed, "item_id": b["item"]["item_id"], "choice": "A", "reason": "1"})
        assert r.status_code == 409 and "ditutup" in r.json()["detail"]
        r = await c.post("/api/tests/join", json={"student_code": newcomer, "code": t["code"]})
        assert r.status_code == 409

        res = (await c.get(f"/api/tests/{t['id']}/results")).json()
        status = {s["student_code"]: s["status"] for s in res["students"]}
        assert status[late] == "TIMED_OUT" and status[closed] == "CLOSED"


@pytest.mark.asyncio
async def test_one_open_sitting_per_kind_and_unknown_code():
    async with _client() as c:
        first = (await c.post("/api/tests", json={"kind": "pre"})).json()
        second = (await c.post("/api/tests", json={"kind": "pre"})).json()
        listed = {s["id"]: s for s in (await c.get("/api/tests")).json()}
        assert listed[first["id"]]["is_open"] is False and listed[second["id"]]["is_open"] is True
        code = await _new_student()
        r = await c.post("/api/tests/join", json={"student_code": code, "code": "ZZZZZZ"})
        assert r.status_code == 404


@pytest.mark.asyncio
async def test_responses_are_append_only():
    code = await _new_student()
    async with _client() as c:
        t = (await c.post("/api/tests", json={"kind": "pre"})).json()
        s = (await c.post("/api/tests/join", json={"student_code": code, "code": t["code"]})).json()
        await _answer(c, code, s, "none")
    async with AsyncSessionLocal() as db:
        resp = (await db.execute(select(TestResponse).where(TestResponse.attempt_id == s["attempt_id"]))).scalar_one()
        resp.score = 2
        with pytest.raises(PermissionError):
            await db.commit()
