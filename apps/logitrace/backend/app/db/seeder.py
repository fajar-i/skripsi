"""
LogiTrace: Database Seeder Script.
Seeds the active content bank (see app/content_bank.py) and the anonymous students of XI TKJ 1
(39 by default; LOGITRACE_CLASS_SIZE overrides).
"""

import json
import logging
import os
import sys
from typing import Dict, List
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .database import AsyncSessionLocal, init_db
from .models import Student, KnowledgeComponent, Item, MasterySnapshot, ClassRoom, QuizSession, StudentAttempt
from ..content_bank import active_bank_name, bank_setting, load_items, load_kcs, meeting_presets

logger = logging.getLogger("seeder")


DEFAULT_CLASS_SIZE = 39  # XI TKJ 1, SMKN 4 Bandung (intervention class, January 2027)


def class_size() -> int:
    try:
        return max(1, int(os.getenv("LOGITRACE_CLASS_SIZE", DEFAULT_CLASS_SIZE)))
    except ValueError:
        return DEFAULT_CLASS_SIZE

async def seed_database(session: AsyncSession) -> Dict[str, int]:
    counts = {"kcs": 0, "items": 0, "students": 0, "snapshots": 0, "deactivated_kcs": 0, "deactivated_items": 0}
    bank = active_bank_name()
    logger.info(f"Seeding content bank '{bank}'")

    # 1. Seed Knowledge Components of the active bank
    kcs_data = load_kcs(bank)
    bank_kc_ids = {kc["id"] for kc in kcs_data}
    for kc_dict in kcs_data:
        existing = await session.get(KnowledgeComponent, kc_dict["id"])
        if not existing:
            session.add(KnowledgeComponent(
                id=kc_dict["id"],
                name=kc_dict["name"],
                description=kc_dict.get("description", ""),
                prerequisites=kc_dict.get("prerequisites", []),
                is_active=True,
            ))
            counts["kcs"] += 1
        else:
            existing.is_active = True
    await session.flush()

    # 2. Seed items of the active bank
    items_data = load_items(bank)
    bank_item_ids = {it["id"] for it in items_data}
    for item_dict in items_data:
        existing = await session.get(Item, item_dict["id"])
        if not existing:
            session.add(Item(
                id=item_dict["id"],
                primary_kc_id=item_dict["primary_kc"],
                prompt_text=item_dict["prompt_text"],
                options=item_dict["options"],
                correct_answer=item_dict["correct_answer"],
                difficulty_nominal=item_dict["difficulty"],
                indikator_id=item_dict.get("indikator_id"),
                bloom_level=item_dict.get("bloom_level"),
                jonassen_phase=item_dict.get("jonassen_phase"),
                label_status=item_dict.get("label_status", "draf_ai"),
                is_calibration=item_dict.get("is_calibration", False),
                is_active=True,
                explanation=item_dict.get("explanation", ""),
                hint_item=item_dict.get("hint_item"),
            ))
            counts["items"] += 1
        else:
            existing.is_active = True
            if existing.bloom_level is None:
                # Backfill kisi-kisi metadata on databases created before the schema change
                existing.indikator_id = item_dict.get("indikator_id")
                existing.bloom_level = item_dict.get("bloom_level")
                existing.jonassen_phase = item_dict.get("jonassen_phase")
                existing.label_status = item_dict.get("label_status", "draf_ai")
            if existing.hint_item is None and item_dict.get("hint_item"):
                existing.hint_item = item_dict["hint_item"]
    await session.flush()

    # 2b. Deactivate KCs and items from other banks (kept, never deleted: logs reference them)
    for kc_obj in (await session.execute(select(KnowledgeComponent))).scalars().all():
        if kc_obj.id not in bank_kc_ids and kc_obj.is_active:
            kc_obj.is_active = False
            counts["deactivated_kcs"] += 1
    for item_obj in (await session.execute(select(Item))).scalars().all():
        if item_obj.id not in bank_item_ids and item_obj.is_active:
            item_obj.is_active = False
            counts["deactivated_items"] += 1
    await session.flush()

    # 3. Seed anonymous students std_01 .. std_NN (class_size())
    # Query all KC IDs for initial mastery snapshots
    kc_stmt = select(KnowledgeComponent.id).where(KnowledgeComponent.is_active == True)
    kc_result = await session.execute(kc_stmt)
    all_kc_ids = [row[0] for row in kc_result.all()]

    for i in range(1, class_size() + 1):
        student_code = f"std_{i:02d}"
        stmt = select(Student).where(Student.anonymous_code == student_code)
        res = await session.execute(stmt)
        student_obj = res.scalar_one_or_none()

        if not student_obj:
            student_obj = Student(
                anonymous_code=student_code,
                class_rombel="XI TKJ 1"
            )
            session.add(student_obj)
            await session.flush()
            counts["students"] += 1

            # Seed initial mastery snapshots (m = 0.25, confidence = low)
            for kc_id in all_kc_ids:
                snapshot = MasterySnapshot(
                    student_id=student_obj.id,
                    kc_id=kc_id,
                    current_mastery=0.25,
                    confidence="low"
                )
                session.add(snapshot)
                counts["snapshots"] += 1

    # 4. Seed Classroom & Default Quiz Session (Google Classroom standard)
    cls_stmt = select(ClassRoom).where(ClassRoom.name == "XI TKJ 1")
    cls_res = await session.execute(cls_stmt)
    classroom = cls_res.scalar_one_or_none()
    if not classroom:
        classroom = ClassRoom(
            name="XI TKJ 1",
            subject="Teknologi Jaringan Kabel dan Nirkabel",
            teacher_name="Guru TKJ XI"
        )
        session.add(classroom)
        await session.flush()

    presets = meeting_presets(bank)
    seeded_sessions: List[QuizSession] = []
    if presets:
        # Seed fixed canonical meetings for the VoIP bank (P1 active by default, P2-P4 scheduled; KM-10)
        any_existing = (
            await session.execute(select(QuizSession).where(QuizSession.class_rombel == "XI TKJ 1"))
        ).scalars().all()
        has_active = any(s.is_active for s in any_existing)
        for idx, preset in enumerate(presets):
            sess_obj = await session.get(QuizSession, preset["id"])
            if not sess_obj:
                sess_obj = QuizSession(
                    id=preset["id"],
                    classroom_id=classroom.id,
                    class_rombel="XI TKJ 1",
                    title=preset["title"],
                    session_number=preset["session_number"],
                    max_items=preset["max_items"],
                    allowed_kc_ids=list(preset["allowed_kc_ids"]),
                    is_active=(idx == 0 and not has_active),
                )
                session.add(sess_obj)
                await session.flush()
            elif sess_obj.allowed_kc_ids is None and preset["id"] == "session_01" and not any_existing:
                sess_obj.allowed_kc_ids = list(preset["allowed_kc_ids"])
            seeded_sessions.append(sess_obj)
    else:
        sess_stmt = select(QuizSession).where(QuizSession.id == "session_01")
        sess_res = await session.execute(sess_stmt)
        default_session = sess_res.scalar_one_or_none()
        if not default_session:
            default_session = QuizSession(
                id="session_01",
                classroom_id=classroom.id,
                class_rombel="XI TKJ 1",
                title=bank_setting("session_title", bank),
                session_number=1,
                max_items=20,
                allowed_kc_ids=None,
                is_active=True
            )
            session.add(default_session)
            await session.flush()
        seeded_sessions.append(default_session)

    # Seed student attempts for all seeded sessions if not existing
    all_stds_stmt = select(Student).where(Student.class_rombel == "XI TKJ 1")
    all_stds_res = await session.execute(all_stds_stmt)
    all_class_stds = all_stds_res.scalars().all()

    for target_sess in seeded_sessions:
        existing_att_ids = {
            row[0]
            for row in (
                await session.execute(
                    select(StudentAttempt.student_id).where(StudentAttempt.session_id == target_sess.id)
                )
            ).all()
        }
        for st in all_class_stds:
            if st.id not in existing_att_ids:
                session.add(
                    StudentAttempt(
                        student_id=st.id,
                        session_id=target_sess.id,
                        status="NOT_STARTED",
                        current_sequence=0,
                        answered_item_ids=[]
                    )
                )

    await session.commit()
    return counts


async def main():
    await init_db()
    async with AsyncSessionLocal() as session:
        counts = await seed_database(session)
        print(f"Seeded: {counts}")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
