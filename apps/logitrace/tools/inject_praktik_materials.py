"""
Inject own-authored LKPD, PPT, Bahan Ajar & Pendukung files from `modul_ajar/`
into LogiTrace's Stasiun Praktik (`session_materials`) idempotently.

Usage:
    python tools/inject_praktik_materials.py --dry-run
    python tools/inject_praktik_materials.py
    python tools/inject_praktik_materials.py --session-number 3
    python tools/inject_praktik_materials.py --class-rombel "XI TKJ 1"

Env overrides honored (same as backend):
    LOGITRACE_DB_URL         Target SQLite/SQLAlchemy DB URL
    LOGITRACE_UPLOAD_DIR     Target local uploads directory (default: uploads/praktik)
    LOGITRACE_MODUL_AJAR_DIR Source modul_ajar directory
"""

import argparse
import asyncio
import sys
from pathlib import Path
from typing import Optional

from sqlalchemy import select

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.db.database import AsyncSessionLocal, init_db
from backend.app.db.models import QuizSession
from backend.app.routers.session_materials import (
    MODUL_AJAR_PRESETS,
    get_modul_ajar_dir,
    get_upload_dir,
    inject_modul_ajar_for_session,
)


async def run_inject(
    dry_run: bool = False,
    session_number: Optional[int] = None,
    class_rombel: Optional[str] = None,
) -> int:
    await init_db()
    modul_dir = get_modul_ajar_dir()
    upload_dir = get_upload_dir()
    print(f"Sumber modul_ajar : {modul_dir}")
    print(f"Tujuan uploads    : {upload_dir}")
    if dry_run:
        print("Mode              : DRY RUN (tidak menulis file atau DB)")

    async with AsyncSessionLocal() as db:
        stmt = select(QuizSession).order_by(QuizSession.session_number, QuizSession.created_at)
        if session_number is not None:
            stmt = stmt.where(QuizSession.session_number == session_number)
        if class_rombel:
            stmt = stmt.where(QuizSession.class_rombel == class_rombel)
        res = await db.execute(stmt)
        sessions = res.scalars().all()

        if not sessions:
            print("Tidak ada sesi yang cocok ditemukan di database.")
            return 1

        total_added = 0
        total_skipped = 0
        total_missing = 0
        for ses in sessions:
            if ses.session_number not in MODUL_AJAR_PRESETS:
                print(f"[SKIP] Sesi {ses.session_number} ({ses.title}) — tidak ada preset (tersedia: 1–4)")
                continue
            summary = await inject_modul_ajar_for_session(db, ses, dry_run=dry_run)
            total_added += summary["added"]
            total_skipped += summary["skipped"]
            total_missing += summary["missing"]
            print(f"[Sesi {ses.session_number}] {ses.class_rombel} — {ses.title}")
            print(f"  -> {summary['message']}")
            for item in summary["items"]:
                print(f"     - {item['status']:>9} | {item['file']}")

        print(f"\nRingkasan total: added={total_added}, skipped={total_skipped}, missing={total_missing}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Inject LKPD, PPT & Bahan Ajar dari modul_ajar ke Stasiun Praktik.")
    parser.add_argument("--dry-run", action="store_true", help="Pratinjau saja tanpa menyalin file atau menulis DB.")
    parser.add_argument("--session-number", type=int, default=None, help="Hanya inject untuk nomor pertemuan tertentu (1–4).")
    parser.add_argument("--class-rombel", type=str, default=None, help='Filter rombel tertentu, mis. "XI TKJ 1".')
    args = parser.parse_args()
    return asyncio.run(run_inject(
        dry_run=args.dry_run,
        session_number=args.session_number,
        class_rombel=args.class_rombel,
    ))


if __name__ == "__main__":
    raise SystemExit(main())
