"""Tests for cross-session quiz calibration/deduplication and E3/E6 evaluation scripts."""

import os
import sqlite3
import sys
import uuid
import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from backend.app.auth import Principal, require_student, require_teacher, require_teacher_or_student  # noqa: E402
from backend.app.db.database import AsyncSessionLocal, init_db  # noqa: E402
from backend.app.db.models import Interaction, Item, QuizSession, Student  # noqa: E402
from backend.app.db.seeder import seed_database  # noqa: E402
from backend.app.engine.zpd_selector import ItemCandidate, ZPDSelector  # noqa: E402
from backend.app.main import app  # noqa: E402
from evals.e3_predictive_accuracy import evaluate_e3_records, load_interactions_from_db  # noqa: E402
from evals.e6_learning_impact import evaluate_e6, load_test_metadata  # noqa: E402
from evals.simulate_l3_vs_baselines import run_simulation  # noqa: E402


@pytest.fixture
async def clean_client_db():
    await init_db()
    async with AsyncSessionLocal() as session:
        await seed_database(session)
    wildcard = Principal(is_teacher=True, wildcard=True)
    app.dependency_overrides[require_teacher] = lambda: wildcard
    app.dependency_overrides[require_student] = lambda: Principal(wildcard=True)
    app.dependency_overrides[require_teacher_or_student] = lambda: wildcard
    try:
        yield
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_cross_session_calibration_not_repeated_and_items_deduplicated(clean_client_db):
    """Completing 6 calibration items in Session 1 skips calibration & prevents repeat items in Session 2."""
    tag = uuid.uuid4().hex[:6]
    rombel = f"MULTI_{tag}"
    code = f"mstd_{tag}"

    async with AsyncSessionLocal() as db:
        st = Student(anonymous_code=code, class_rombel=rombel)
        s1 = QuizSession(class_rombel=rombel, title=f"Pertemuan 1 {tag}", session_number=1, max_items=8, is_active=True)
        s2 = QuizSession(class_rombel=rombel, title=f"Pertemuan 2 {tag}", session_number=2, max_items=8, is_active=False)
        db.add_all([st, s1, s2])
        await db.commit()
        s1_id, s2_id, sid = s1.id, s2.id, st.id

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        s1_items = []
        for expected_seq in range(1, 9):
            res = await client.get(f"/api/quiz/{code}/next", params={"session_id": s1_id})
            assert res.status_code == 200
            q = res.json()
            assert q["sequence_number"] == expected_seq
            assert q["max_items"] == 8
            if expected_seq <= 6:
                assert q["is_calibration"] is True
            else:
                assert q["is_calibration"] is False
            sub = await client.post("/api/quiz/submit", json={
                "student_code": code,
                "item_id": q["item_id"],
                "choice": "A",
                "session_id": s1_id,
                "response_time_ms": 9000,
                "used_hint": False,
                "hint_level": 0,
            })
            assert sub.status_code == 200
            assert sub.json()["is_calibration"] == (expected_seq <= 6)
            s1_items.append(q["item_id"])

        # Switch active class assignment to Pertemuan 2
        act = await client.post(f"/api/sessions/{s2_id}/activate")
        assert act.status_code == 200

        s2_items = []
        for expected_seq in range(1, 9):
            res = await client.get(f"/api/quiz/{code}/next", params={"session_id": s2_id})
            assert res.status_code == 200
            q = res.json()
            assert q["sequence_number"] == expected_seq
            assert q["max_items"] == 8
            assert q["is_calibration"] is False, f"Calibration re-triggered on Session 2 item {expected_seq}"
            sub = await client.post("/api/quiz/submit", json={
                "student_code": code,
                "item_id": q["item_id"],
                "choice": "B",
                "session_id": s2_id,
                "response_time_ms": 9000,
                "used_hint": False,
                "hint_level": 0,
            })
            assert sub.status_code == 200
            assert sub.json()["is_calibration"] is False
            s2_items.append(q["item_id"])

        assert set(s1_items).isdisjoint(set(s2_items)), "Session 2 repeated items from Session 1"
        assert len(set(s1_items + s2_items)) == 16

    async with AsyncSessionLocal() as db:
        rows = (await db.execute(
            select(Interaction)
            .where(Interaction.student_id == sid)
            .order_by(Interaction.session_number, Interaction.sequence_number)
        )).scalars().all()
        assert len(rows) == 16
        assert sum(1 for r in rows if r.is_calibration) == 6
        assert all(not r.is_calibration for r in rows[6:])


@pytest.mark.asyncio
async def test_incomplete_calibration_resumes_cleanly_in_next_session(clean_client_db):
    """If only 4 calibration items finish in Session 1, Session 2 finishes the last 2 then moves to ZPD."""
    tag = uuid.uuid4().hex[:6]
    rombel = f"PART_{tag}"
    code = f"pstd_{tag}"

    async with AsyncSessionLocal() as db:
        st = Student(anonymous_code=code, class_rombel=rombel)
        s1 = QuizSession(class_rombel=rombel, title=f"P1 {tag}", session_number=1, max_items=4, is_active=True)
        s2 = QuizSession(class_rombel=rombel, title=f"P2 {tag}", session_number=2, max_items=6, is_active=False)
        db.add_all([st, s1, s2])
        await db.commit()
        s1_id, s2_id = s1.id, s2.id

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        s1_ids = []
        for _ in range(4):
            q = (await client.get(f"/api/quiz/{code}/next", params={"session_id": s1_id})).json()
            assert q["is_calibration"] is True
            s1_ids.append(q["item_id"])
            await client.post("/api/quiz/submit", json={
                "student_code": code, "item_id": q["item_id"], "choice": "A", "session_id": s1_id,
            })

        await client.post(f"/api/sessions/{s2_id}/activate")
        cal_flags = []
        s2_ids = []
        for _ in range(6):
            q = (await client.get(f"/api/quiz/{code}/next", params={"session_id": s2_id})).json()
            cal_flags.append(q["is_calibration"])
            s2_ids.append(q["item_id"])
            await client.post("/api/quiz/submit", json={
                "student_code": code, "item_id": q["item_id"], "choice": "A", "session_id": s2_id,
            })

        assert cal_flags == [True, True, False, False, False, False]
        assert set(s1_ids).isdisjoint(set(s2_ids))


def test_zpd_selector_uses_session_touched_kcs():
    """Untouched bonus (-0.05) should reflect the current session even when prior sessions are excluded."""
    selector = ZPDSelector([])
    candidates = [
        ItemCandidate(id="old_kc1", primary_kc="KC1", difficulty=2),
        ItemCandidate(id="new_kc1", primary_kc="KC1", difficulty=2),
        ItemCandidate(id="new_kc2", primary_kc="KC2", difficulty=2),
    ]
    mastery = {"KC1": 0.72, "KC2": 0.72}
    # KC1 was answered in Session 1 ("old_kc1"), not yet in Session 2 (session_answered_item_ids=set())
    picked_with_session_scope = selector.select_next_item(
        candidate_items=candidates,
        student_mastery=mastery,
        answered_item_ids={"old_kc1"},
        session_answered_item_ids=set(),
    )
    assert picked_with_session_scope is not None
    assert picked_with_session_scope.id == "new_kc1"

    # Once KC1 IS touched inside Session 2, KC2 wins due to the -0.05 untouched bonus
    picked_after_kc1_in_session = selector.select_next_item(
        candidate_items=candidates,
        student_mastery=mastery,
        answered_item_ids={"old_kc1"},
        session_answered_item_ids={"old_kc1"},
    )
    assert picked_after_kc1_in_session is not None
    assert picked_after_kc1_in_session.id == "new_kc2"


def test_e3_evaluation_and_sqlite_loader(tmp_path):
    """E3 evaluates post-cal valid items vs 4 baselines with student cluster bootstrap & SQLite read."""
    db_path = tmp_path / "e3_test.db"
    conn = sqlite3.connect(db_path)
    conn.executescript(
        """
        CREATE TABLE students (id TEXT PRIMARY KEY, anonymous_code TEXT, class_rombel TEXT);
        CREATE TABLE items (id TEXT PRIMARY KEY, primary_kc_id TEXT, difficulty_nominal INT, is_active INT);
        CREATE TABLE interactions (
            id TEXT PRIMARY KEY, student_id TEXT, item_id TEXT, session_number INT,
            sequence_number INT, response_result INT, predicted_p REAL, mastery_before REAL,
            is_calibration INT, is_rapid_guess INT, created_at TEXT
        );
        """
    )
    kcs = ["VOIP_CONCEPT", "VOIP_SIGNALING", "VOIP_NETWORK"]
    for i in range(25):
        diff = (i % 3) + 1
        conn.execute("INSERT INTO items VALUES (?, ?, ?, 1)", (f"IT_{i}", kcs[i % 3], diff))

    for s in range(1, 16):
        sid = f"u{s}"
        code = f"std_{s:02d}"
        conn.execute("INSERT INTO students VALUES (?, ?, 'XI TKJ 1')", (sid, code))
        ability = 0.85 if s % 2 == 0 else 0.20
        for step in range(1, 19):
            is_cal = 1 if step <= 6 else 0
            is_rapid = 1 if step == 18 else 0
            diff = 2
            p_pred = ability if not is_cal else 0.5
            y = 1 if (step % 5 != 0 and ability > 0.5) or (step % 4 == 0 and ability <= 0.5) else 0
            conn.execute(
                "INSERT INTO interactions VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (f"{sid}_{step}", sid, f"IT_{step}", 1 if step <= 10 else 2, step, y, p_pred, 0.5,
                 is_cal, is_rapid, f"2027-01-12T08:{step:02d}:00"),
            )
    conn.commit()
    conn.close()

    rows = load_interactions_from_db(str(db_path))
    assert len(rows) == 15 * 18
    res = evaluate_e3_records(rows, n_boot=100, seed=7)
    assert res["n_students"] == 15
    assert res["excluded_calibration"] == 15 * 6
    assert res["excluded_rapid_guess"] == 15
    assert res["n_observations"] == 15 * 11
    assert set(res["models"].keys()) == {"logitrace", "base_rate", "running_accuracy", "difficulty_only", "bkt_prior"}
    assert res["cluster_bootstrap_ci95"]["n_clusters"] == 15
    assert res["student_level_paired_test"]["n_students"] == 15


def test_e6_evaluation_ceiling_ngain_km07_drop_and_partial_dosage():
    """E6 handles pre==max_score ceiling cleanly, honors KM-07 dropped pairs, and computes partial dosage."""
    form_a, form_b = load_test_metadata()
    target_a = [it for it in form_a.values() if it["phase"] != "NEDV_CONTROL"]
    target_b = [it for it in form_b.values() if it["phase"] != "NEDV_CONTROL"]
    nedv_a = [it for it in form_a.values() if it["phase"] == "NEDV_CONTROL"]
    nedv_b = [it for it in form_b.values() if it["phase"] == "NEDV_CONTROL"]

    # Find pair_id of first SR item to simulate dropping 1 item pair under KM-07
    dropped_pair = next(it["pair_id"] for it in target_a if it["phase"] == "SYMPTOM_RECOGNITION")

    pre_map, post_map, dosage_map = {}, {}, {}
    for s in range(1, 13):
        code = f"std_{s:02d}"
        pre_map[code] = {}
        post_map[code] = {}
        for it in target_a:
            # Make std_01 hit full ceiling (score=2) on SYMPTOM_RECOGNITION at pre-test!
            if s == 1 and it["phase"] == "SYMPTOM_RECOGNITION":
                pre_map[code][it["id"]] = 2
            else:
                pre_map[code][it["id"]] = 1 if (s + len(it["id"])) % 3 == 0 else 0
        for it in target_b:
            if s == 1 and it["phase"] == "SYMPTOM_RECOGNITION":
                post_map[code][it["id"]] = 2
            else:
                post_map[code][it["id"]] = 2 if s >= 4 else 1
        for it in nedv_a:
            pre_map[code][it["id"]] = 1
        for it in nedv_b:
            post_map[code][it["id"]] = 1

        dosage_map[code] = {
            "valid_items_count": 20 + s * 2,
            "zpd_items_count": 12 + s,
            "hint_events_count": max(0, 8 - s // 2),
            "rte_share": 0.8 + s * 0.015,
            "final_avg_mastery": 0.4 + s * 0.04,
        }

    res = evaluate_e6(
        pre_map,
        post_map,
        form_a,
        form_b,
        dropped_pairs={dropped_pair},
        dosage_by_student=dosage_map,
    )
    assert res["n_paired_students"] == 12
    assert res["target_global"]["max_score"] == 38.0  # 20 - 1 dropped = 19 target items -> 38 max
    sr = res["jonassen_phase_profiles"]["SYMPTOM_RECOGNITION"]
    assert sr["max_score"] == 6.0  # 4 - 1 dropped = 3 items -> 6 max
    assert sr["individual_ngain"]["n_ceiling_excluded"] == 1  # std_01 excluded safely, no 0/0 NaN
    rm = res["rm_anova_5_phases"]
    assert rm["df1"] == 4
    assert 0.25 <= rm["epsilon_gg"] <= 1.0
    assert res["nedv_control"]["gain_mean"] == 0.0
    assert "partial_r_post_ctrl_pre" in res["dosage_response"]["behavioral_exposure"]["valid_items_count"]
    assert res["dosage_response"]["end_state_mastery_descriptive"] is not None


def test_simulation_script_eliminates_relock_and_premature_v09():
    """Synthetic simulation confirms hysteresis stops 7-day relock & barrier stops premature V09."""
    res = run_simulation(n_students=40, seed=2027)
    assert res["n_post_calibration_predictions"] == 40 * (4 * 8 - 6)
    ab = res["ablation_and_bounds"]
    assert ab["weekly_7day_relock"]["relocked_with_hysteresis"] == 0
    assert ab["premature_capstone_v09_weak_cohort"]["v09_exposures_progressive_barrier"] == 0


@pytest.mark.asyncio
async def test_session_allowed_kc_ids_blocks_future_topics_and_preserves_cross_session_mastery(clean_client_db):
    """KM-10: allowed_kc_ids restricts served items & ambient/summary metrics; P2 reset keeps P1 mastery."""
    from backend.app.db.models import KnowledgeComponent, MasterySnapshot

    tag = uuid.uuid4().hex[:6]
    rombel = f"SCOPE_{tag}"
    code = f"sstd_{tag}"

    async with AsyncSessionLocal() as db:
        active_kcs = (
            await db.execute(select(KnowledgeComponent.id).where(KnowledgeComponent.is_active == True).order_by(KnowledgeComponent.id))
        ).scalars().all()
        assert len(active_kcs) >= 4
        p1_kcs = active_kcs[:2]
        p2_kcs = active_kcs[:3]

        st = Student(anonymous_code=code, class_rombel=rombel)
        db.add(st)
        await db.flush()
        for kid in active_kcs:
            db.add(MasterySnapshot(student_id=st.id, kc_id=kid, current_mastery=0.25, confidence="low"))
        await db.commit()
        sid = st.id

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        # Create Session 1 strictly scoped to p1_kcs
        c1 = await client.post("/api/sessions", json={
            "title": f"Pertemuan 1 {tag}",
            "class_rombel": rombel,
            "session_number": 1,
            "max_items": 8,
            "allowed_kc_ids": p1_kcs,
        })
        assert c1.status_code == 200, c1.text
        s1_id = c1.json()["session_id"]
        assert c1.json()["allowed_kc_ids"] == p1_kcs

        # Reject unknown KC IDs cleanly
        bad = await client.post("/api/sessions", json={
            "title": "Bad KC",
            "class_rombel": rombel,
            "session_number": 1,
            "max_items": 8,
            "allowed_kc_ids": ["NON_EXISTENT_KC"],
        })
        assert bad.status_code == 400

        # Answer 6 items in Session 1 — EVERY served item MUST belong to p1_kcs
        served_kcs_s1 = set()
        for _ in range(6):
            q_res = await client.get(f"/api/quiz/{code}/next", params={"session_id": s1_id})
            assert q_res.status_code == 200
            q = q_res.json()
            assert q["primary_kc"] in p1_kcs, f"Out-of-scope KC leaked: {q['primary_kc']} not in {p1_kcs}"
            served_kcs_s1.add(q["primary_kc"])
            sub = await client.post("/api/quiz/submit", json={
                "student_code": code,
                "item_id": q["item_id"],
                "choice": "A",
                "session_id": s1_id,
                "response_time_ms": 9000,
                "used_hint": False,
                "hint_level": 0,
            })
            assert sub.status_code == 200

        # Update scope via PATCH
        patch_res = await client.patch(f"/api/sessions/{s1_id}/scope", json={
            "max_items": 10,
            "allowed_kc_ids": p1_kcs,
        })
        assert patch_res.status_code == 200
        assert patch_res.json()["max_items"] == 10

        # Snapshot P1 mastery before moving to Session 2
        async with AsyncSessionLocal() as db:
            snaps_before = {
                s.kc_id: s.current_mastery
                for s in (await db.execute(select(MasterySnapshot).where(MasterySnapshot.student_id == sid))).scalars().all()
            }

        # Create Session 2 (cumulative p2_kcs) and verify reset on Session 2 does NOT wipe Session 1 mastery
        c2 = await client.post("/api/sessions", json={
            "title": f"Pertemuan 2 {tag}",
            "class_rombel": rombel,
            "session_number": 2,
            "max_items": 12,
            "allowed_kc_ids": p2_kcs,
        })
        assert c2.status_code == 200
        s2_id = c2.json()["session_id"]

        rst = await client.post(f"/api/sessions/{s2_id}/reset-student/{code}")
        assert rst.status_code == 200
        assert rst.json()["mastery_reset"] is False

        async with AsyncSessionLocal() as db:
            snaps_after = {
                s.kc_id: s.current_mastery
                for s in (await db.execute(select(MasterySnapshot).where(MasterySnapshot.student_id == sid))).scalars().all()
            }
        assert snaps_after == snaps_before, "Resetting Session 2 must preserve Session 1 mastery snapshots"

        # Ambient endpoint reports allowed_kc_ids for scoped session
        amb = await client.get(f"/api/teacher/ambient?session_id={s2_id}")
        assert amb.status_code == 200
        assert amb.json()["allowed_kc_ids"] == p2_kcs
