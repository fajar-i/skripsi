"""
LogiTrace: back up the class database safely, also while the server is running.

The database runs in WAL mode, so copying logitrace.db alone can miss the latest answers (they may
still sit in logitrace.db-wal). This uses SQLite's online backup API, which produces one consistent
file. Run it after every meeting and keep the copies off the laptop as well (flash disk).

Usage (from apps/logitrace):
    python tools/cadangkan_db.py                       # -> backups/logitrace_<YYYYMMDD_HHMM>.db
    python tools/cadangkan_db.py --db path/to.db --out-dir D:/cadangan
"""

import argparse
import os
import sqlite3
from datetime import datetime

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def default_db() -> str:
    url = os.getenv("LOGITRACE_DB_URL") or os.getenv("DATABASE_URL") or ""
    if url.startswith("sqlite"):
        return url.split("///", 1)[1]
    return os.path.join(ROOT, "logitrace.db")


def backup(db_path: str, out_dir: str) -> str:
    if not os.path.exists(db_path):
        raise SystemExit(f"Basis data tidak ditemukan: {db_path}")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, f"logitrace_{datetime.now():%Y%m%d_%H%M%S}.db")
    src = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    dst = sqlite3.connect(dest)
    try:
        src.backup(dst)
        dst.execute("PRAGMA journal_mode=DELETE")  # a single self-contained file
        ok = dst.execute("PRAGMA integrity_check").fetchone()[0]
        counts = {t: dst.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                  for t in ("students", "interactions", "test_responses", "sus_responses")
                  if dst.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (t,)).fetchone()}
    finally:
        src.close()
        dst.close()
    if ok != "ok":
        raise SystemExit(f"Pemeriksaan integritas cadangan gagal: {ok}")
    print("Cadangan:", dest)
    print("Isi:", ", ".join(f"{k} {v}" for k, v in counts.items()))
    return dest


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", default=default_db())
    ap.add_argument("--out-dir", default=os.path.join(ROOT, "backups"))
    args = ap.parse_args(argv)
    return backup(args.db, args.out_dir)


if __name__ == "__main__":
    main()
