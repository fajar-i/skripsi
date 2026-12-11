"""
LogiTrace: Prepare a self-contained VoIP demo database for validator evaluation.

Populates a separate database (never logitrace.db) with:
- 39 VoIP students (std_01..std_39), 9 VoIP KCs (V01..V09), and 108 VoIP items;
- Active quiz session with join code (default: VOIP26) and demo PIN (default: 1234);
- Fresh accounts std_01..std_03 so validators can walk through Login -> Consent -> Quiz/Test;
- Synthetic VoIP interactions, hints, rapid guesses, focus leave, pre/post tests, SUS, and angket
  on std_05..std_35 so the teacher dashboard displays realistic data immediately;
- Open Pre-Test Form A (PRET01) and Post-Test Form B (POST01) sittings for hands-on testing.

Usage (from apps/logitrace):
    python tools/prepare_demo_validator.py
    python tools/prepare_demo_validator.py --reset
"""

import argparse
import asyncio
import os
import random
import sys
from datetime import timedelta

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DEFAULT_DEMO_DB = os.path.join(ROOT, "demo_validator.db")


def _configure_env(db_path: str) -> str:
    """Set demo environment variables before importing backend modules."""
    abs_db = os.path.abspath(db_path)
    if os.path.basename(abs_db).lower() == "logitrace.db":
        raise SystemExit("Refusing to seed logitrace.db; use a separate demo database path.")
    db_url = f"sqlite+aiosqlite:///{abs_db.replace(os.sep, '/')}"
    os.environ["LOGITRACE_DB_URL"] = db_url
    os.environ["DATABASE_URL"] = db_url
    os.environ["LOGITRACE_BANK"] = "voip"
    os.environ["LOGITRACE_HINT_MODE"] = "pregenerated"
    os.environ["LOGITRACE_RTE"] = "on"
    os.environ["LOGITRACE_CONSENT"] = "on"
    os.environ["LOGITRACE_CLASS_SIZE"] = "39"
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)
    return abs_db


def _remove_sqlite_files(abs_db: str) -> None:
    """Delete an existing demo SQLite DB and its WAL sidecar files."""
    for suffix in ("", "-wal", "-shm"):
        target = abs_db + suffix
        if os.path.exists(target):
            os.remove(target)


async def _populate_async(
    seed: int = 42,
    class_code: str = "VOIP26",
    student_pin: str = "1234",
    pretest_code: str = "PRET01",
    posttest_code: str = "POST01",
) -> dict:
    """Seed VoIP demo state idempotently into the configured demo database."""
    from sqlalchemy import func, select

    from backend.app import auth, content_bank, sus
    from backend.app.consent import CONSENT_VERSION
    from backend.app.db.database import AsyncSessionLocal, init_db
    from backend.app.db.models import (
        AngketResponse,
        FocusEvent,
        HintEvent,
        Interaction,
        Item,
        KnowledgeComponent,
        MasterySnapshot,
        QuizSession,
        Student,
        StudentAttempt,
        SusResponse,
        TestAttempt,
        TestResponse,
        TestSession,
        utc_now,
    )
    from backend.app.db.seeder import seed_database
    from backend.app.engine.cognitive import calculate_predicted_p, update_mastery

    await init_db()
    rng = random.Random(seed)
    now = utc_now().replace(tzinfo=None)

    async with AsyncSessionLocal() as db:
        await seed_database(db)

        existing_ints = (await db.execute(select(func.count(Interaction.id)))).scalar_one()
        session_01 = await db.get(QuizSession, "session_01")
        if session_01 and session_01.join_code and existing_ints > 0:
            return {
                "already_prepared": True,
                "class_code": session_01.join_code,
                "interactions": existing_ints,
            }

        if session_01:
            session_01.join_code = class_code
            session_01.is_active = True

        students = (
            await db.execute(
                select(Student).where(Student.class_rombel == "XI TKJ 1").order_by(Student.anonymous_code)
            )
        ).scalars().all()
        items = (await db.execute(select(Item).where(Item.is_active == True).order_by(Item.id))).scalars().all()
        kcs = (
            await db.execute(select(KnowledgeComponent).where(KnowledgeComponent.is_active == True))
        ).scalars().all()
        kc_ids = [kc.id for kc in kcs]

        items_by_kc = {}
        for it in items:
            items_by_kc.setdefault(it.primary_kc_id, []).append(it)

        pin_hash = auth.hash_pin(student_pin)
        for idx, st in enumerate(students, start=1):
            st.pin_hash = pin_hash
            st.pin_set_at = now - timedelta(hours=2)
            # Keep std_01..std_03 completely fresh so validators can test Login -> Consent -> Quiz/Test.
            if idx >= 4 and not st.consent_at:
                st.consent_at = now - timedelta(hours=1, minutes=30)
                st.consent_version = CONSENT_VERSION

        snaps = (await db.execute(select(MasterySnapshot))).scalars().all()
        snap_map = {(s.student_id, s.kc_id): s for s in snaps}
        attempts = (
            await db.execute(select(StudentAttempt).where(StudentAttempt.session_id == "session_01"))
        ).scalars().all()
        attempt_map = {a.student_id: a for a in attempts}

        stuck_targets = {
            "std_08": "VOIP_SERVER_SETUP",
            "std_14": "VOIP_DIALPLAN",
            "std_21": "VOIP_CLIENT_REG",
        }
        rapid_students = {"std_09", "std_17"}
        hint_students = {"std_08", "std_12"}

        # Seed realistic VoIP activity for std_05..std_35 (31 students).
        counts = {"interactions": 0, "hints": 0, "tests": 0, "sus": 0, "angket": 0}
        base_time = now - timedelta(minutes=55)
        for idx, st in enumerate(students, start=1):
            if idx < 5 or idx > 35:
                continue
            att = attempt_map.get(st.id)
            if not att:
                continue

            is_completed = idx >= 26
            n_items = 20 if is_completed else rng.randint(6, 13)
            answered_ids = []
            seq = 0

            # Track local mastery per KC
            m_state = {kid: 0.25 for kid in kc_ids}
            stuck_kc = stuck_targets.get(st.anonymous_code)

            # Start with foundational KCs, plus stuck KC errors for Top-3 dashboard priority cards.
            chosen_kcs = list(kc_ids)
            rng.shuffle(chosen_kcs)
            for s_step in range(n_items):
                seq += 1
                if stuck_kc and s_step >= n_items - 3:
                    kid = stuck_kc
                    force_correct = False
                else:
                    kid = chosen_kcs[s_step % len(chosen_kcs)]
                    ability = 0.78 if is_completed else 0.56
                    force_correct = rng.random() < ability

                pool = items_by_kc[kid]
                kc_round = s_step // len(chosen_kcs)
                it = pool[(idx + kc_round) % len(pool)]
                m_before = m_state[kid]
                p_pred = calculate_predicted_p(m_before, it.difficulty_nominal)

                used_hint = st.anonymous_code in hint_students and s_step % 3 == 1
                is_rapid = st.anonymous_code in rapid_students and s_step >= n_items - 2
                result = 1 if force_correct else 0
                if is_rapid:
                    result = 1 if rng.random() < 0.25 else 0
                    m_after = m_before
                    elapsed = rng.randint(950, 1900)
                else:
                    m_after = update_mastery(m_before, result, it.difficulty_nominal, used_hint=used_hint)
                    elapsed = rng.randint(9000, 28000)

                m_state[kid] = m_after
                if result == 1:
                    choice = it.correct_answer
                else:
                    wrong = [opt for opt in ("A", "B", "C", "D") if opt != it.correct_answer]
                    choice = rng.choice(wrong)

                t_item = base_time + timedelta(seconds=seq * 42 + idx * 5)
                hint_lvl = rng.choice([1, 2, 3]) if used_hint else 0
                left_cnt = 1 if (st.anonymous_code == "std_15" and seq == 2) else 0
                away_ms = 18500 if left_cnt else 0

                db.add(
                    Interaction(
                        student_id=st.id,
                        item_id=it.id,
                        session_id="session_01",
                        session_number=1,
                        sequence_number=seq,
                        response_result=result,
                        student_choice=choice,
                        predicted_p=round(p_pred, 4),
                        mastery_before=round(m_before, 4),
                        mastery_after=round(m_after, 4),
                        response_time_ms=elapsed,
                        hint_level_used=hint_lvl,
                        is_calibration=(seq <= 4),
                        is_rapid_guess=is_rapid,
                        rte_threshold_ms=5000 if is_rapid else 4500,
                        server_elapsed_ms=elapsed,
                        left_app_count=left_cnt,
                        away_ms_total=away_ms,
                        created_at=t_item,
                    )
                )
                counts["interactions"] += 1
                answered_ids.append(it.id)

                if used_hint:
                    db.add(
                        HintEvent(
                            student_id=st.id,
                            item_id=it.id,
                            session_id="session_01",
                            hint_level=hint_lvl,
                            source="llm_deepseek",
                            created_at=t_item - timedelta(seconds=8),
                        )
                    )
                    counts["hints"] += 1

                if left_cnt:
                    db.add(
                        FocusEvent(
                            student_id=st.id,
                            session_id="session_01",
                            item_id=it.id,
                            left_at=t_item - timedelta(seconds=24),
                            returned_at=t_item - timedelta(seconds=6),
                            away_ms=18500,
                            client_away_ms=18400,
                        )
                    )

            for kid, val in m_state.items():
                snap = snap_map.get((st.id, kid))
                if snap:
                    snap.current_mastery = round(val, 4)
                    snap.confidence = "high" if val != 0.25 else "low"
                    snap.last_updated_at = now - timedelta(minutes=10)

            att.status = "COMPLETED" if is_completed else "IN_PROGRESS"
            att.current_sequence = seq
            att.answered_item_ids = answered_ids
            att.started_at = base_time
            if is_completed:
                att.completed_at = base_time + timedelta(minutes=28)
                att.final_mastery = round(sum(m_state.values()) / len(m_state), 3)

        # Open 1 Pre-Test (Form A) and 1 Post-Test (Form B) sitting so validators can test immediately.
        pre_session = TestSession(
            class_rombel="XI TKJ 1",
            kind="pre",
            form="A",
            code=pretest_code,
            duration_minutes=40,
            is_open=True,
            opened_at=now - timedelta(hours=1),
        )
        post_session = TestSession(
            class_rombel="XI TKJ 1",
            kind="post",
            form="B",
            code=posttest_code,
            duration_minutes=40,
            is_open=True,
            opened_at=now - timedelta(minutes=45),
        )
        db.add_all([pre_session, post_session])
        await db.flush()

        prepost = content_bank.load_prepost("voip")
        form_a = prepost.get("form_a", [])
        form_b = prepost.get("form_b", [])

        # Seed finished pre-test & angket on std_10..std_29; finished post-test + SUS on std_26..std_35
        for idx, st in enumerate(students, start=1):
            if 10 <= idx <= 29 and form_a:
                att_pre = TestAttempt(
                    test_session_id=pre_session.id,
                    student_id=st.id,
                    form="A",
                    status="FINISHED",
                    started_at=now - timedelta(minutes=50),
                    deadline_at=now - timedelta(minutes=10),
                    finished_at=now - timedelta(minutes=22),
                )
                db.add(att_pre)
                await db.flush()
                counts["tests"] += 1
                for item in form_a:
                    t1_ok = rng.random() < (0.35 if item.get("phase") == "NEDV_CONTROL" else 0.45)
                    t2_ok = rng.random() < (0.30 if item.get("phase") == "NEDV_CONTROL" else 0.40)
                    db.add(
                        TestResponse(
                            attempt_id=att_pre.id,
                            student_id=st.id,
                            item_id=item["id"],
                            pair_id=item.get("pair_id"),
                            phase=item.get("phase"),
                            is_nedv=(item.get("phase") == "NEDV_CONTROL"),
                            choice=item["correct_option"] if t1_ok else rng.choice([c for c in ("A", "B", "C", "D") if c != item["correct_option"]]),
                            reason=str(item["correct_reasoning"]) if t2_ok else rng.choice([r for r in ("1", "2", "3") if r != str(item["correct_reasoning"])]),
                            tier1_correct=t1_ok,
                            tier2_correct=t2_ok,
                            score=int(t1_ok) + int(t2_ok),
                            response_time_ms=rng.randint(15000, 45000),
                            server_elapsed_ms=rng.randint(15500, 45500),
                        )
                    )
                db.add(
                    AngketResponse(
                        student_id=st.id,
                        kind="pre",
                        version="lampiran6-v1",
                        q1=rng.choice(["a", "b", "c", "d"]),
                        q2=rng.choice(["a", "b", "e"]),
                        q3=rng.randint(2, 4),
                    )
                )
                counts["angket"] += 1

            if 26 <= idx <= 35 and form_b:
                att_post = TestAttempt(
                    test_session_id=post_session.id,
                    student_id=st.id,
                    form="B",
                    status="FINISHED",
                    started_at=now - timedelta(minutes=40),
                    deadline_at=now,
                    finished_at=now - timedelta(minutes=12),
                )
                db.add(att_post)
                await db.flush()
                counts["tests"] += 1
                for item in form_b:
                    nedv = item.get("phase") == "NEDV_CONTROL"
                    t1_ok = rng.random() < (0.35 if nedv else 0.78)
                    t2_ok = rng.random() < (0.30 if nedv else 0.74)
                    db.add(
                        TestResponse(
                            attempt_id=att_post.id,
                            student_id=st.id,
                            item_id=item["id"],
                            pair_id=item.get("pair_id"),
                            phase=item.get("phase"),
                            is_nedv=nedv,
                            choice=item["correct_option"] if t1_ok else rng.choice([c for c in ("A", "B", "C", "D") if c != item["correct_option"]]),
                            reason=str(item["correct_reasoning"]) if t2_ok else rng.choice([r for r in ("1", "2", "3") if r != str(item["correct_reasoning"])]),
                            tier1_correct=t1_ok,
                            tier2_correct=t2_ok,
                            score=int(t1_ok) + int(t2_ok),
                            response_time_ms=rng.randint(14000, 38000),
                            server_elapsed_ms=rng.randint(14500, 38500),
                        )
                    )
                db.add(
                    AngketResponse(
                        student_id=st.id,
                        kind="post",
                        version="lampiran6-v1",
                        q3=rng.randint(4, 5),
                    )
                )
                counts["angket"] += 1
                ans = [rng.choice([4, 5]) if q % 2 == 0 else rng.choice([1, 2]) for q in range(10)]
                db.add(
                    SusResponse(
                        student_id=st.id,
                        version=sus.SUS_VERSION,
                        score=sus.sus_score(ans),
                        duration_ms=rng.randint(60000, 140000),
                        **{f"q{i}": a for i, a in enumerate(ans, start=1)},
                    )
                )
                counts["sus"] += 1

        await db.commit()
        return {
            "already_prepared": False,
            "class_code": class_code,
            "pretest_code": pretest_code,
            "posttest_code": posttest_code,
            "students_seeded": len(students),
            **counts,
        }


def prepare_demo_db(
    db_path: str = DEFAULT_DEMO_DB,
    reset: bool = False,
    seed: int = 42,
    class_code: str = "VOIP26",
    student_pin: str = "1234",
    pretest_code: str = "PRET01",
    posttest_code: str = "POST01",
) -> dict:
    """Configure environment for an isolated demo DB and populate VoIP demo state."""
    abs_db = _configure_env(db_path)
    if reset:
        _remove_sqlite_files(abs_db)
    summary = asyncio.run(
        _populate_async(
            seed=seed,
            class_code=class_code,
            student_pin=student_pin,
            pretest_code=pretest_code,
            posttest_code=posttest_code,
        )
    )
    summary["db_path"] = abs_db
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare VoIP demo database for validator evaluation.")
    parser.add_argument("--db", default=DEFAULT_DEMO_DB, help="Target SQLite path (never logitrace.db)")
    parser.add_argument("--reset", action="store_true", help="Overwrite existing demo database")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    result = prepare_demo_db(
        db_path=args.db,
        reset=args.reset,
        seed=args.seed,
        class_code=os.getenv("DEMO_CLASS_CODE", "VOIP26"),
        student_pin=os.getenv("DEMO_STUDENT_PIN", "1234"),
        pretest_code=os.getenv("DEMO_PRETEST_CODE", "PRET01"),
        posttest_code=os.getenv("DEMO_POSTTEST_CODE", "POST01"),
    )
    print(f"Demo DB ready: {result}")


if __name__ == "__main__":
    main()
