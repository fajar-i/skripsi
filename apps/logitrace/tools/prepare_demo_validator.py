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
    os.environ["LOGITRACE_METAKOGNISI"] = "on"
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

    from backend.app import auth, content_bank, metakognisi, sus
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
        SelfAssessment,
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
        active_existing = (
            await db.execute(
                select(QuizSession).where(
                    QuizSession.class_rombel == "XI TKJ 1",
                    QuizSession.is_active == True,
                )
            )
        ).scalars().first()
        if active_existing and active_existing.join_code and existing_ints > 0:
            return {
                "already_prepared": True,
                "class_code": active_existing.join_code,
                "interactions": existing_ints,
            }

        presets = content_bank.meeting_presets("voip")
        sessions_by_num = {}
        for p in presets:
            s_obj = await db.get(QuizSession, p["id"])
            if s_obj:
                s_obj.title = p["title"]
                s_obj.session_number = p["session_number"]
                s_obj.max_items = p["max_items"]
                s_obj.allowed_kc_ids = list(p["allowed_kc_ids"])
                s_obj.is_active = (p["session_number"] == 4)
                s_obj.join_code = class_code if p["session_number"] == 4 else f"P{p['session_number']}VOIP"
                s_obj.created_at = now - timedelta(days=(4 - p["session_number"]) * 7)
                sessions_by_num[p["session_number"]] = s_obj
        await db.flush()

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

        cal_items = sorted([it for it in items if it.is_calibration], key=lambda x: (x.difficulty_nominal, x.id))
        non_cal_by_kc = {}
        for it in items:
            if not it.is_calibration:
                non_cal_by_kc.setdefault(it.primary_kc_id, []).append(it)

        pin_hash = auth.hash_pin(student_pin)
        for idx, st in enumerate(students, start=1):
            st.pin_hash = pin_hash
            st.pin_set_at = now - timedelta(days=21, hours=2)
            # Keep std_01..std_03 completely fresh so validators can test Login -> Consent -> Quiz/Test.
            if idx >= 4 and not st.consent_at:
                st.consent_at = now - timedelta(days=21, hours=1)
                st.consent_version = CONSENT_VERSION

        snaps = (await db.execute(select(MasterySnapshot))).scalars().all()
        snap_map = {(s.student_id, s.kc_id): s for s in snaps}

        all_attempts = (
            await db.execute(
                select(StudentAttempt).where(
                    StudentAttempt.session_id.in_([s.id for s in sessions_by_num.values()])
                )
            )
        ).scalars().all()
        attempt_map = {(a.student_id, a.session_id): a for a in all_attempts}

        stuck_targets_p4 = {
            "std_08": "VOIP_SERVER_SETUP",
            "std_14": "VOIP_DIALPLAN",
            "std_21": "VOIP_TROUBLESHOOT",
        }
        rapid_students = {"std_09", "std_17"}
        hint_students = {"std_08", "std_12"}

        # Seed realistic progressive 4-meeting VoIP activity (KM-10) for std_05..std_35 (31 students).
        # P1 (V01-V04, completed), P2 (V01-V05, completed), P3 (V01-V07, completed), P4 (V01-V09, active).
        counts = {
            "interactions": 0, "hints": 0, "tests": 0, "sus": 0, "angket": 0,
            "self_assessments": 0, "praktik_materials": 0, "sessions": len(sessions_by_num),
        }
        final_mastery_by_student = {}
        for idx, st in enumerate(students, start=1):
            if idx < 5 or idx > 35:
                continue

            m_state = {kid: 0.25 for kid in kc_ids}
            used_item_ids = set()
            is_high_group = idx >= 26
            base_ability = 0.78 if is_high_group else 0.58

            for p in presets:
                snum = p["session_number"]
                sess = sessions_by_num[snum]
                att = attempt_map.get((st.id, sess.id))
                if not att:
                    continue

                is_p4 = (snum == 4)
                is_completed = (not is_p4) or is_high_group
                n_items = sess.max_items if is_completed else rng.randint(6, 10)
                base_time = (
                    now - timedelta(minutes=45)
                    if is_p4
                    else now - timedelta(days=(4 - snum) * 7, minutes=50)
                )

                focus_kcs = list(p["focus_kc_ids"])
                allowed_kcs = list(p["allowed_kc_ids"])
                stuck_kc = stuck_targets_p4.get(st.anonymous_code) if is_p4 else None

                answered_ids = []
                seq = 0
                for s_step in range(n_items):
                    seq += 1
                    # P1 serves the 6 real calibration items (all in V01-V04) once per student.
                    if snum == 1 and s_step < len(cal_items):
                        it = cal_items[s_step]
                        kid = it.primary_kc_id
                    else:
                        if stuck_kc and s_step >= n_items - 3:
                            kid = stuck_kc
                        elif s_step < int(n_items * 0.75):
                            kid = focus_kcs[(idx + s_step) % len(focus_kcs)]
                        else:
                            kid = allowed_kcs[(idx + s_step) % len(allowed_kcs)]

                        pool = [cand for cand in non_cal_by_kc.get(kid, []) if cand.id not in used_item_ids]
                        if not pool:
                            for alt_kc in allowed_kcs:
                                pool = [cand for cand in non_cal_by_kc.get(alt_kc, []) if cand.id not in used_item_ids]
                                if pool:
                                    kid = alt_kc
                                    break
                        if not pool:
                            break
                        it = pool[(idx + s_step) % len(pool)]

                    used_item_ids.add(it.id)
                    m_before = m_state[kid]
                    p_pred = calculate_predicted_p(m_before, it.difficulty_nominal)

                    force_correct = (False if (stuck_kc and kid == stuck_kc and s_step >= n_items - 3)
                                     else (rng.random() < base_ability))
                    used_hint = st.anonymous_code in hint_students and s_step % 3 == 1
                    is_rapid = is_p4 and st.anonymous_code in rapid_students and s_step >= n_items - 2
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
                    left_cnt = 1 if (is_p4 and st.anonymous_code == "std_15" and seq == 2) else 0
                    away_ms = 18500 if left_cnt else 0

                    db.add(
                        Interaction(
                            student_id=st.id,
                            item_id=it.id,
                            session_id=sess.id,
                            session_number=snum,
                            sequence_number=seq,
                            response_result=result,
                            student_choice=choice,
                            predicted_p=round(p_pred, 4),
                            mastery_before=round(m_before, 4),
                            mastery_after=round(m_after, 4),
                            response_time_ms=elapsed,
                            hint_level_used=hint_lvl,
                            is_calibration=bool(it.is_calibration),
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
                                session_id=sess.id,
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
                                session_id=sess.id,
                                item_id=it.id,
                                left_at=t_item - timedelta(seconds=24),
                                returned_at=t_item - timedelta(seconds=6),
                                away_ms=18500,
                                client_away_ms=18400,
                            )
                        )

                att.status = "COMPLETED" if is_completed else "IN_PROGRESS"
                att.current_sequence = len(answered_ids)
                att.answered_item_ids = answered_ids
                att.started_at = base_time
                if is_completed:
                    att.completed_at = base_time + timedelta(minutes=19)
                    scoped_vals = [m_state[k] for k in allowed_kcs]
                    att.final_mastery = round(sum(scoped_vals) / len(scoped_vals), 3)

            for kid, val in m_state.items():
                snap = snap_map.get((st.id, kid))
                if snap:
                    snap.current_mastery = round(val, 4)
                    snap.confidence = "high" if val != 0.25 else "low"
                    snap.last_updated_at = now - timedelta(minutes=10)
            final_mastery_by_student[st.id] = dict(m_state)

        # Open 1 Pre-Test (Form A) and 1 Post-Test (Form B) sitting so validators can test immediately.
        pre_session = TestSession(
            class_rombel="XI TKJ 1",
            kind="pre",
            form="A",
            code=pretest_code,
            duration_minutes=45,
            is_open=True,
            opened_at=now - timedelta(hours=1),
        )
        post_session = TestSession(
            class_rombel="XI TKJ 1",
            kind="post",
            form="B",
            code=posttest_code,
            duration_minutes=45,
            is_open=True,
            opened_at=now - timedelta(minutes=45),
        )
        db.add_all([pre_session, post_session])
        await db.flush()

        prepost = content_bank.load_prepost("voip")
        form_a = prepost.get("form_a", [])
        form_b = prepost.get("form_b", [])

        def _confidence_rating(score: int, is_post: bool, bias_profile: int) -> int:
            """Synthesize realistic 1-4 CRI confidence ratings (KM-08) across profiles."""
            if is_post:
                base = 4 if score == 2 else (2 if score == 1 else 1)
                if bias_profile > 0:
                    val = base + rng.choice([0, 1])
                elif bias_profile < 0:
                    val = base - rng.choice([0, 1])
                else:
                    val = base + rng.choice([-1, 0, 0, 1])
            else:
                # Pre-test tends to be noisier / slightly overconfident on unfamiliar items
                base = 3 if score == 2 else (2 if score == 1 else rng.choice([1, 2, 3]))
                val = base + (1 if bias_profile > 0 and rng.random() < 0.4 else 0)
            return max(1, min(4, val))

        def _self_rating_from_mastery(m_val: float, bias_profile: int) -> int:
            raw = 1 + int(round(max(0.0, min(1.0, m_val)) * 3))
            if bias_profile > 0 and rng.random() < 0.35:
                raw += 1
            elif bias_profile < 0 and rng.random() < 0.35:
                raw -= 1
            return max(1, min(4, raw))

        # Seed finished pre-test + confidence + pre self-assessment + angket on std_10..std_35 (26 students),
        # and finished post-test + confidence + post self-assessment + angket + SUS on std_26..std_35 (10 paired).
        for idx, st in enumerate(students, start=1):
            bias_profile = 1 if idx % 3 == 0 else (-1 if idx % 3 == 1 else 0)
            if 10 <= idx <= 35 and form_a:
                att_pre = TestAttempt(
                    test_session_id=pre_session.id,
                    student_id=st.id,
                    form="A",
                    status="FINISHED",
                    started_at=now - timedelta(days=21, minutes=50),
                    deadline_at=now - timedelta(days=21, minutes=5),
                    finished_at=now - timedelta(days=21, minutes=18),
                )
                db.add(att_pre)
                await db.flush()
                counts["tests"] += 1
                for item in form_a:
                    t1_ok = rng.random() < (0.35 if item.get("phase") == "NEDV_CONTROL" else 0.45)
                    t2_ok = rng.random() < (0.30 if item.get("phase") == "NEDV_CONTROL" else 0.40)
                    sc = int(t1_ok) + int(t2_ok)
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
                            score=sc,
                            confidence=_confidence_rating(sc, is_post=False, bias_profile=bias_profile),
                            response_time_ms=rng.randint(15000, 45000),
                            server_elapsed_ms=rng.randint(15500, 45500),
                        )
                    )
                db.add(
                    SelfAssessment(
                        student_id=st.id,
                        kind="pre",
                        version=metakognisi.VERSION,
                        duration_ms=rng.randint(45000, 110000),
                        **{it["id"]: rng.randint(1, 3) for it in metakognisi.SELF_ITEMS},
                    )
                )
                counts["self_assessments"] += 1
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
                    started_at=now - timedelta(minutes=42),
                    deadline_at=now + timedelta(minutes=3),
                    finished_at=now - timedelta(minutes=12),
                )
                db.add(att_post)
                await db.flush()
                counts["tests"] += 1
                for item in form_b:
                    nedv = item.get("phase") == "NEDV_CONTROL"
                    t1_ok = rng.random() < (0.35 if nedv else 0.78)
                    t2_ok = rng.random() < (0.30 if nedv else 0.74)
                    sc = int(t1_ok) + int(t2_ok)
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
                            score=sc,
                            confidence=_confidence_rating(sc, is_post=True, bias_profile=bias_profile),
                            response_time_ms=rng.randint(14000, 38000),
                            server_elapsed_ms=rng.randint(14500, 38500),
                        )
                    )
                stu_m = final_mastery_by_student.get(st.id, {})
                db.add(
                    SelfAssessment(
                        student_id=st.id,
                        kind="post",
                        version=metakognisi.VERSION,
                        duration_ms=rng.randint(40000, 95000),
                        **{
                            it["id"]: _self_rating_from_mastery(stu_m.get(it["kc_id"], 0.65), bias_profile)
                            for it in metakognisi.SELF_ITEMS
                        },
                    )
                )
                counts["self_assessments"] += 1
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

        # Auto-import Stasiun Praktik materials (LKPD 1-4, PPT P1-P4, Bahan Ajar) when running on the local demo DB
        if os.environ.get("LOGITRACE_DEMO_INJECT_PRAKTIK", "1") != "0":
            try:
                from backend.app.routers.session_materials import (
                    MODUL_AJAR_PRESETS,
                    get_modul_ajar_dir,
                    inject_modul_ajar_for_session,
                )

                if get_modul_ajar_dir().exists():
                    for snum, sess in sorted(sessions_by_num.items()):
                        if snum in MODUL_AJAR_PRESETS:
                            res_inj = await inject_modul_ajar_for_session(db, sess, dry_run=False)
                            counts["praktik_materials"] += int(res_inj.get("added", 0))
            except Exception:
                pass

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
