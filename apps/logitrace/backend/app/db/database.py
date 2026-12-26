"""
LogiTrace: Database Connection & Async Session Manager.
SQLite by default; any SQLAlchemy async URL via LOGITRACE_DB_URL / DATABASE_URL.
"""

import os
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine
)
from sqlalchemy import event
from sqlalchemy.orm import declarative_base

# Default to local SQLite dev database if LOGITRACE_DB_URL / DATABASE_URL is not set
DATABASE_URL = (
    os.getenv("LOGITRACE_DB_URL")
    or os.getenv("DATABASE_URL")
    or f"sqlite+aiosqlite:///{os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'logitrace.db'))}"
)

# SQLite foreign key enforcement
connect_args = {"check_same_thread": False} if "sqlite" in DATABASE_URL else {}

if "sqlite" in DATABASE_URL:
    # 39 phones write at once during the pre-test: wait for the write lock instead of failing.
    connect_args["timeout"] = 30

engine: AsyncEngine = create_async_engine(
    DATABASE_URL,
    echo=False,
    future=True,
    connect_args=connect_args
)

if "sqlite" in DATABASE_URL:
    @event.listens_for(engine.sync_engine, "connect")
    def _sqlite_pragmas(dbapi_connection, _record):
        """WAL lets readers (teacher dashboard) run while a student's answer is written; busy_timeout
        queues concurrent writers instead of raising 'database is locked' (tools/uji_beban.py)."""
        cur = dbapi_connection.cursor()
        cur.execute("PRAGMA journal_mode=WAL")
        cur.execute("PRAGMA synchronous=NORMAL")
        cur.execute("PRAGMA busy_timeout=30000")
        cur.close()

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)

Base = declarative_base()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for providing database session to FastAPI routers."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


# Columns added after the first schema version: (table, column, SQL type).
_ADDED_COLUMNS = [
    ("items", "indikator_id", "VARCHAR(16)"),
    ("items", "bloom_level", "VARCHAR(4)"),
    ("items", "jonassen_phase", "VARCHAR(48)"),
    ("items", "label_status", "VARCHAR(32)"),
    ("students", "pin_hash", "VARCHAR(160)"),
    ("students", "pin_set_at", "DATETIME"),
    ("students", "device_token_hash", "VARCHAR(64)"),
    ("students", "device_login_at", "DATETIME"),
    ("quiz_sessions", "join_code", "VARCHAR(8)"),
    ("kc", "is_active", "BOOLEAN NOT NULL DEFAULT 1"),
    ("items", "hint_item", "TEXT"),
    ("student_attempts", "current_item_id", "VARCHAR(64)"),
    ("student_attempts", "current_item_served_at", "DATETIME"),
    ("interactions", "is_rapid_guess", "BOOLEAN NOT NULL DEFAULT 0"),
    ("interactions", "rte_threshold_ms", "INTEGER"),
    ("interactions", "server_elapsed_ms", "INTEGER"),
    ("interactions", "left_app_count", "INTEGER NOT NULL DEFAULT 0"),
    ("interactions", "away_ms_total", "INTEGER NOT NULL DEFAULT 0"),
    ("students", "consent_at", "DATETIME"),
    ("students", "consent_version", "VARCHAR(32)"),
    ("test_responses", "confidence", "INTEGER"),  # KM-08
    ("quiz_sessions", "allowed_kc_ids", "JSON"),  # KM-10: per-meeting cumulative KC gate
]

# Columns removed from the model that old databases still carry. They must be dropped because
# the ORM no longer writes them: tolt_dimension was NOT NULL, so every new item insert failed.
# (TOLT labels are archived in old/data_tolt.) Needs SQLite >= 3.35 for DROP COLUMN.
_DROPPED_COLUMNS = [
    ("items", "tolt_dimension"),
]


def _migrate_sqlite(sync_conn) -> None:
    """Lightweight migration for existing SQLite dev databases (add new columns, drop removed ones)."""
    from sqlalchemy import inspect, text

    insp = inspect(sync_conn)
    tables = set(insp.get_table_names())
    for table, column, sql_type in _ADDED_COLUMNS:
        if table in tables and column not in {c["name"] for c in insp.get_columns(table)}:
            sync_conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {column} {sql_type}"))
    for table, column in _DROPPED_COLUMNS:
        if table in tables and column in {c["name"] for c in inspect(sync_conn).get_columns(table)}:
            sync_conn.execute(text(f"ALTER TABLE {table} DROP COLUMN {column}"))


async def init_db() -> None:
    """Initializes tables in database and applies additive column migrations."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        if "sqlite" in DATABASE_URL:
            await conn.run_sync(_migrate_sqlite)
