"""
End-to-end check of the VoIP content bank through the real API (run by tests/test_voip_bank.py
in a subprocess, because the active bank is fixed at import time).

Scenario: an existing database seeded with the wireless bank is re-seeded with LOGITRACE_BANK=voip.
Then a new student goes through calibration and the first adaptive item, requests hints at all
three levels, and the teacher endpoints are checked. Prints "E2E OK" on success.
"""

import asyncio
import os
import sys
import tempfile
import uuid

tmp = tempfile.mkdtemp(prefix="logitrace_voip_e2e_")
db_url = "sqlite+aiosqlite:///" + os.path.join(tmp, "e2e.db").replace("\\", "/")
os.environ["DATABASE_URL"] = db_url
os.environ["LOGITRACE_DB_URL"] = db_url
os.environ["NINEROUTER_API_KEY"] = ""
os.environ["DEEPSEEK_API_KEY"] = ""
os.environ["LOGITRACE_LLM_PROVIDER"] = "deepseek"
os.environ["NINEROUTER_API_URL"] = "http://127.0.0.1:9/v1/chat/completions"
os.environ["LOGITRACE_BANK"] = "voip"

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from httpx import ASGITransport, AsyncClient  # noqa: E402
from sqlalchemy import func, select  # noqa: E402

from backend.app import content_bank  # noqa: E402
from backend.app.auth import Principal, require_student, require_teacher, require_teacher_or_student  # noqa: E402
from backend.app.db.database import AsyncSessionLocal, init_db  # noqa: E402
from backend.app.db.models import Item, KnowledgeComponent, Student  # noqa: E402
from backend.app.db.seeder import seed_database  # noqa: E402
from backend.app.main import app  # noqa: E402
from backend.app.rag.hint_service import GENERIC_HINT  # noqa: E402


async def main():
    await init_db()
    # 1. old database: wireless bank
    os.environ["LOGITRACE_BANK"] = "nirkabel"
    async with AsyncSessionLocal() as s:
        await seed_database(s)
    # 2. switch to VoIP
    os.environ["LOGITRACE_BANK"] = "voip"
    async with AsyncSessionLocal() as s:
        counts = await seed_database(s)
        assert counts["items"] == 108 and counts["kcs"] == 9, counts
        assert counts["deactivated_items"] == 180 and counts["deactivated_kcs"] == 12, counts
        active_items = (await s.execute(select(func.count()).select_from(Item).where(Item.is_active == True))).scalar()
        active_kcs = (await s.execute(select(func.count()).select_from(KnowledgeComponent)
                                      .where(KnowledgeComponent.is_active == True))).scalar()
        assert active_items == 108 and active_kcs == 9, (active_items, active_kcs)
        code = f"voip_{uuid.uuid4().hex[:6]}"
        s.add(Student(anonymous_code=code, class_rombel="XI TKJ 1"))
        await s.commit()

    wildcard = Principal(is_teacher=True, wildcard=True)
    app.dependency_overrides[require_teacher] = lambda: wildcard
    app.dependency_overrides[require_student] = lambda: Principal(wildcard=True)
    app.dependency_overrides[require_teacher_or_student] = lambda: wildcard

    bank = {it["id"]: it for it in content_bank.load_items("voip")}
    ind_hints = content_bank.load_indicator_hints("voip")

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        # 3. calibration: 6 flagged VoIP items, difficulty 1,1,2,2,3,3, >= 4 KCs
        diffs, kcs = [], set()
        for n in range(1, 8):
            r = await c.get(f"/api/quiz/{code}/next")
            assert r.status_code == 200, r.text
            item = r.json()
            iid = item["item_id"]
            assert iid in bank, f"non-VoIP item served: {iid}"
            if n <= 6:
                assert item["is_calibration"] is True and bank[iid]["is_calibration"], iid
                diffs.append(bank[iid]["difficulty"])
                kcs.add(bank[iid]["primary_kc"])
            else:
                assert item["is_calibration"] is False, iid
                seventh = iid
            if n == 7:
                break
            choice = bank[iid]["correct_answer"] if n % 2 else "A"
            r = await c.post("/api/quiz/submit", json={
                "student_code": code, "item_id": iid, "choice": choice,
                "response_time_ms": 9000, "used_hint": False, "hint_level": 0})
            assert r.status_code == 200, r.text
        assert diffs == [1, 1, 2, 2, 3, 3], diffs
        assert len(kcs) >= 4, kcs

        # 4. hints for the adaptive item: L1/L3 from the indicator, L2 from the item, never generic
        it = bank[seventh]
        for level in (1, 2, 3):
            r = await c.post("/api/quiz/hint", json={"student_code": code, "item_id": seventh,
                                                     "requested_level": level})
            assert r.status_code == 200, r.text
            h = r.json()
            assert h["source"] == "fallback_static", h
            assert h["hint_text"] != GENERIC_HINT, (level, h)
            expected = it["hint_item"] if level == 2 else ind_hints[it["indikator_id"]][str(level)]
            assert h["hint_text"] == expected, (level, h["hint_text"], expected)

        # 5. teacher side shows only the 9 VoIP KCs
        r = await c.get("/api/teacher/kcs")
        assert r.status_code == 200 and r.json()["bank"] == "voip"
        assert [k["id"] for k in r.json()["kcs"]] == content_bank.kc_ids("voip")
        r = await c.get("/api/teacher/ambient")
        assert r.status_code == 200, r.text
        heat_kcs = {cell["kc_id"] for cell in r.json()["heatmap"]}
        assert heat_kcs <= set(content_bank.kc_ids("voip")), heat_kcs - set(content_bank.kc_ids("voip"))
    print("E2E OK")


asyncio.run(main())
