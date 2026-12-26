"""
KM-08 (thesis follow-up): confidence rating on pre/post-test items (part 3), 9-KC self-assessment,
CSV exports (self, KT snapshot, behavior logs), LOGITRACE_METAKOGNISI toggle, consent v2 re-prompt,
and regression check that the frozen skripsi item analysis (tools/analisis_butir_prepost.py) produces
identical output with the extra 'confidence' column.
"""

import csv
import hashlib
import io
import os
import sys
import uuid
from datetime import datetime, timezone

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app import consent as consent_mod  # noqa: E402
from backend.app import content_bank, metakognisi  # noqa: E402
from backend.app.db.database import AsyncSessionLocal, init_db  # noqa: E402
from backend.app.db.models import SelfAssessment, Student, TestResponse  # noqa: E402
from backend.app.db.seeder import seed_database  # noqa: E402
from backend.app.main import app  # noqa: E402
from tools import analisis_butir_prepost as frozen_ab  # noqa: E402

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
    monkeypatch.setenv("LOGITRACE_METAKOGNISI", "on")
    wildcard = Principal(is_teacher=True, wildcard=True)
    app.dependency_overrides[require_teacher] = lambda: wildcard
    app.dependency_overrides[require_student] = lambda: Principal(wildcard=True)
    app.dependency_overrides[require_teacher_or_student] = lambda: wildcard
    yield
    app.dependency_overrides.clear()


async def _new_student():
    code = f"mk_{uuid.uuid4().hex[:6]}"
    async with AsyncSessionLocal() as s:
        s.add(Student(anonymous_code=code, class_rombel="XI TKJ 1"))
        await s.commit()
    return code


def _client():
    return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")


@pytest.mark.asyncio
async def test_confidence_on_test_and_frozen_item_analysis(tmp_path):
    codes = [await _new_student() for _ in range(4)]
    async with _client() as c:
        pre = (await c.post("/api/tests", json={"kind": "pre"})).json()
        for idx, code in enumerate(codes):
            st = (await c.post("/api/tests/join", json={"student_code": code, "code": pre["code"]})).json()
            assert st["confidence_prompt"] is not None
            assert set(st["confidence_prompt"]["scale"].keys()) == {"1", "2", "3", "4"}
            # Invalid confidence (out of 1..4) is rejected with 422
            bad = await c.post(
                f"/api/tests/attempts/{st['attempt_id']}/answer",
                json={"student_code": code, "item_id": st["item"]["item_id"], "choice": "A", "reason": "1", "confidence": 5},
            )
            assert bad.status_code == 422
            n = 0
            while not st["finished"]:
                it = st["item"]
                truth = KEY[it["item_id"]]
                # Vary accuracy across students so item stats have variance
                correct = (n + idx) % 2 == 0
                choice = truth["correct_option"] if correct else ("B" if truth["correct_option"] != "B" else "A")
                reason = truth["correct_reasoning"] if correct else ("2" if truth["correct_reasoning"] != "2" else "1")
                # Last student omits confidence on item 0 to test nullable missing value
                conf = None if (idx == 3 and n == 0) else ((n + idx) % 4) + 1
                payload = {"student_code": code, "item_id": it["item_id"], "choice": choice, "reason": reason}
                if conf is not None:
                    payload["confidence"] = conf
                r = await c.post(f"/api/tests/attempts/{st['attempt_id']}/answer", json=payload)
                assert r.status_code == 200
                st = r.json()
                n += 1

        # Teacher results exposes only completion count, never confidence mean or calibration
        res = (await c.get(f"/api/tests/{pre['id']}/results")).json()
        assert res["metakognisi"] is True
        by_code = {row["student_code"]: row for row in res["students"]}
        assert by_code[codes[0]]["confidence_answered"] == 24
        assert by_code[codes[3]]["confidence_answered"] == 23
        for row in res["students"]:
            assert "confidence_mean" not in row and "calibration" not in row

        # Export CSV: confidence is the LAST column
        csv_text = (await c.get(f"/api/tests/{pre['id']}/export.csv")).text
        rows = list(csv.reader(io.StringIO(csv_text)))
        assert rows[0][-1] == "confidence"

        # Frozen skripsi item analysis script must give identical output with or without confidence column
        p_with = tmp_path / "with_conf.csv"
        p_without = tmp_path / "without_conf.csv"
        p_with.write_text(csv_text, encoding="utf-8")
        buf = io.StringIO()
        w = csv.writer(buf)
        for row in rows:
            w.writerow(row[:-1])
        p_without.write_text(buf.getvalue(), encoding="utf-8")

        form, items = frozen_ab.load_form("pre")
        r1, w1 = frozen_ab.load_responses(str(p_with), "pre", form, items, set())
        r2, w2 = frozen_ab.load_responses(str(p_without), "pre", form, items, set())
        assert r1 == r2 and w1 == w2
        s1 = frozen_ab.item_statistics(sorted(r1), items, r1)
        s2 = frozen_ab.item_statistics(sorted(r2), items, r2)
        assert s1 == s2

        # Verify frozen script SHA-256 was not altered
        sha = hashlib.sha256(open(frozen_ab.__file__, "rb").read()).hexdigest()
        assert sha.startswith("800414fb4f85f235")


@pytest.mark.asyncio
async def test_self_assessment_flow_and_exports():
    code = await _new_student()
    async with _client() as c:
        cfg = (await c.get("/api/metakognisi/config")).json()
        assert cfg["enabled"] is True and len(cfg["self_assessment"]["items"]) == 9
        assert "subtext" in cfg["confidence"] and "paling membuatmu ragu" in cfg["confidence"]["subtext"]
        assert cfg["self_assessment"]["scale"] != cfg["confidence"]["scale"]
        assert all("menebak" not in v.lower() for v in cfg["self_assessment"]["scale"].values())

        # Refused before taking the test
        body = {"student_code": code, "kind": "pre", **{f"v0{i}": 2 for i in range(1, 10)}, "duration_ms": 12000}
        assert (await c.post("/api/metakognisi/self/submit", json=body)).status_code == 409

        # Start pre-test -> pre self-assessment becomes available
        pre = (await c.post("/api/tests", json={"kind": "pre"})).json()
        await c.post("/api/tests/join", json={"student_code": code, "code": pre["code"]})
        st = (await c.get(f"/api/metakognisi/self/status/{code}")).json()
        assert st["enabled"] is True and st["pre"] == {"available": True, "submitted": False}
        assert st["post"] == {"available": False, "submitted": False}

        # Invalid rating 5 rejected
        bad = dict(body, v01=5)
        assert (await c.post("/api/metakognisi/self/submit", json=bad)).status_code == 422

        # Valid pre submission
        assert (await c.post("/api/metakognisi/self/submit", json=body)).status_code == 200
        # Duplicate rejected
        assert (await c.post("/api/metakognisi/self/submit", json=body)).status_code == 409

        # Post-test -> post self-assessment
        post = (await c.post("/api/tests", json={"kind": "post"})).json()
        await c.post("/api/tests/join", json={"student_code": code, "code": post["code"]})
        post_body = {"student_code": code, "kind": "post", **{f"v0{i}": 3 for i in range(1, 10)}}
        assert (await c.post("/api/metakognisi/self/submit", json=post_body)).status_code == 200

        # Teacher results returns ONLY completion counts
        summary = (await c.get("/api/metakognisi/self/results")).json()
        assert set(summary.keys()) == {"enabled", "version", "n_pre", "n_post", "n_both"}
        assert summary["n_pre"] >= 1 and summary["n_post"] >= 1 and summary["n_both"] >= 1

        # CSV exports return valid headers
        self_csv = list(csv.DictReader(io.StringIO((await c.get("/api/metakognisi/self/export.csv")).text)))
        mine = [r for r in self_csv if r["student_code"] == code]
        assert len(mine) == 2 and {r["kind"] for r in mine} == {"pre", "post"}

        kt_text = (await c.get("/api/metakognisi/kt-export.csv")).text
        assert kt_text.splitlines()[0].startswith("student_code,kc_kode,kc_id,kc_name,current_mastery")
        logs_text = (await c.get("/api/metakognisi/logs-export.csv")).text
        assert logs_text.splitlines()[0].startswith("student_code,session_number,sequence_number,item_id")

    # Append-only guard on SelfAssessment
    async with AsyncSessionLocal() as s:
        row = (await s.execute(select(SelfAssessment).limit(1))).scalar_one()
        row.v01 = 4
        with pytest.raises(PermissionError):
            await s.commit()
        await s.rollback()


@pytest.mark.asyncio
async def test_toggle_off_restores_pure_skripsi_flow(monkeypatch):
    monkeypatch.setenv("LOGITRACE_METAKOGNISI", "off")
    assert metakognisi.enabled() is False
    code = await _new_student()
    async with _client() as c:
        pre = (await c.post("/api/tests", json={"kind": "pre"})).json()
        st = (await c.post("/api/tests/join", json={"student_code": code, "code": pre["code"]})).json()
        assert st["confidence_prompt"] is None
        r = await c.post(
            f"/api/tests/attempts/{st['attempt_id']}/answer",
            json={"student_code": code, "item_id": st["item"]["item_id"], "choice": "A", "reason": "1", "confidence": 4},
        )
        assert r.status_code == 200
        # Even if a client sends confidence while toggle is off, it is stored as NULL
        async with AsyncSessionLocal() as s:
            tr = (await s.execute(
                select(TestResponse).where(TestResponse.attempt_id == st["attempt_id"])
            )).scalar_one()
            assert tr.confidence is None
        st_self = (await c.get(f"/api/metakognisi/self/status/{code}")).json()
        assert st_self["enabled"] is False and st_self["pre"]["available"] is False


@pytest.mark.asyncio
async def test_consent_v2_reprompts_v1_student(monkeypatch):
    from backend.app import auth as auth_mod
    from backend.app.db.models import QuizSession

    monkeypatch.setenv("LOGITRACE_CONSENT", "on")
    app.dependency_overrides.clear()
    tag = uuid.uuid4().hex[:6]
    rombel = f"MK_{tag}"
    code = f"mkc_{tag}"
    join_code = f"MK{tag[:4].upper()}"
    # Isolated class so we never add a second active QuizSession to XI TKJ 1
    async with AsyncSessionLocal() as s:
        s.add(Student(
            anonymous_code=code,
            class_rombel=rombel,
            consent_at=datetime(2026, 12, 6, 8, 0, tzinfo=timezone.utc),
            consent_version="v1-2026-12",
            pin_hash=auth_mod.hash_pin("1234"),
        ))
        s.add(QuizSession(
            title=f"Sesi Uji Consent {tag}", class_rombel=rombel, session_number=1,
            is_active=True, join_code=join_code,
        ))
        await s.commit()

    async with _client() as c:
        doc = (await c.get("/api/auth/consent")).json()
        assert doc["version"] == "v2-2027-01"
        assert "tesis" in doc["sections"][0]["body"].lower()
        login = await c.post("/api/auth/student/login", json={
            "student_code": code, "pin": "1234", "class_code": join_code,
        })
        assert login.status_code == 200
        assert login.json()["consent_current"] is False
        # Blocked until re-consenting to v2
        blocked = await c.get(f"/api/quiz/{code}/next")
        assert blocked.status_code == 403 and blocked.json()["detail"] == "CONSENT_REQUIRED"
        # Re-consent updates to v2
        ok = await c.post("/api/auth/student/consent", json={"agree": True})
        assert ok.status_code == 200
        updated = ok.json()
        assert updated["consent_version"] == consent_mod.CONSENT_VERSION
        assert updated["consent_current"] is True
