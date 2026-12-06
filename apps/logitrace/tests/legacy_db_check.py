"""
Regression: a database created before the TOLT removal (items.tolt_dimension NOT NULL) must still
start and accept the VoIP bank. Run by tests/test_voip_bank.py in a subprocess. Prints "LEGACY OK".
"""

import asyncio
import os
import sqlite3
import sys
import tempfile

tmp = tempfile.mkdtemp(prefix="logitrace_legacy_")
path = os.path.join(tmp, "legacy.db")
url = "sqlite+aiosqlite:///" + path.replace("\\", "/")
os.environ.update({"DATABASE_URL": url, "LOGITRACE_DB_URL": url, "NINEROUTER_API_KEY": "", "DEEPSEEK_API_KEY": "",
                   "LOGITRACE_BANK": "voip"})

# Old schema: items table with the former NOT NULL tolt_dimension column and one wireless row
con = sqlite3.connect(path)
con.executescript("""
CREATE TABLE kc (id VARCHAR(64) PRIMARY KEY, name VARCHAR(255) NOT NULL, description TEXT,
                 prerequisites JSON NOT NULL, created_at DATETIME NOT NULL);
CREATE TABLE items (id VARCHAR(64) PRIMARY KEY, primary_kc_id VARCHAR(64) NOT NULL REFERENCES kc(id),
                    prompt_text TEXT NOT NULL, options JSON NOT NULL, correct_answer VARCHAR(8) NOT NULL,
                    difficulty_nominal INTEGER NOT NULL, tolt_dimension VARCHAR(64) NOT NULL,
                    is_calibration BOOLEAN NOT NULL, is_active BOOLEAN NOT NULL, explanation TEXT,
                    created_at DATETIME NOT NULL);
INSERT INTO kc VALUES ('WLAN_STANDARDS', 'Standar', '', '[]', '2026-01-01');
INSERT INTO items VALUES ('ITEM_OLD', 'WLAN_STANDARDS', 'old', '{"A":"a"}', 'A', 1, 'CONTROLLING', 0, 1, '', '2026-01-01');
""")
con.commit()
con.close()

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from backend.app.db.database import AsyncSessionLocal, init_db  # noqa: E402
from backend.app.db.seeder import seed_database  # noqa: E402


async def main():
    await init_db()
    async with AsyncSessionLocal() as s:
        counts = await seed_database(s)
    assert counts["items"] == 108, counts
    cols = [r[1] for r in sqlite3.connect(path).execute("pragma table_info(items)")]
    assert "tolt_dimension" not in cols and "hint_item" in cols, cols
    active_old = sqlite3.connect(path).execute("select is_active from items where id='ITEM_OLD'").fetchone()[0]
    assert active_old == 0
    print("LEGACY OK")


asyncio.run(main())
