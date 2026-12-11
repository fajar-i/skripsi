"""
LogiTrace: Demo server entrypoint for temporary validator evaluation (local or cloud container).

Guarantees:
- Uses an isolated demo SQLite database (never logitrace.db)
- Auto-seeds VoIP demo accounts, active session (VOIP26), and open tests (PRET01 / POST01) on boot
- Isolates demo teacher password & signing key from classroom .env / teacher_password.txt
- Forces pregenerated hint mode (zero LLM API dependency or runtime cost)
- Runs uvicorn with 1 worker (--workers 1) as required by in-memory WebSocket/rate-limit state
"""

import os
import secrets
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

DEMO_CODE_ALPHABET = "abcdefghjkmnpqrstuvwxyz23456789"


def _read_or_create_demo_value(path: str, factory) -> str:
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            val = f.read().strip()
        if val:
            return val
    val = factory()
    with open(path, "w", encoding="utf-8") as f:
        f.write(val + "\n")
    return val


def main() -> None:
    db_path = os.getenv("DEMO_DB_PATH") or os.path.join(ROOT, "demo_validator.db")
    abs_db = os.path.abspath(db_path)
    if os.path.basename(abs_db).lower() == "logitrace.db":
        raise SystemExit("Refusing to run demo mode against logitrace.db.")

    os.environ["LOGITRACE_DB_URL"] = f"sqlite+aiosqlite:///{abs_db.replace(os.sep, '/')}"
    os.environ["DATABASE_URL"] = os.environ["LOGITRACE_DB_URL"]
    os.environ["LOGITRACE_BANK"] = "voip"
    os.environ["LOGITRACE_LLM_PROVIDER"] = "deepseek"
    os.environ["LOGITRACE_HINT_MODE"] = "pregenerated"
    os.environ["LOGITRACE_RTE"] = "on"
    os.environ["LOGITRACE_CONSENT"] = "on"
    os.environ["LOGITRACE_CLASS_SIZE"] = "39"
    # Keep classroom API keys & secrets completely isolated from demo processes.
    os.environ["DEEPSEEK_API_KEY"] = ""
    os.environ["NINEROUTER_API_KEY"] = ""

    demo_dir = os.path.dirname(abs_db) or ROOT
    if not os.getenv("LOGITRACE_SECRET_KEY"):
        os.environ["LOGITRACE_SECRET_KEY"] = _read_or_create_demo_value(
            os.path.join(demo_dir, ".demo_secret_key"),
            lambda: secrets.token_hex(32),
        )
    if not os.getenv("LOGITRACE_TEACHER_PASSWORD"):
        pw_file = os.path.join(demo_dir, "demo_teacher_password.txt")
        os.environ["LOGITRACE_TEACHER_PASSWORD"] = _read_or_create_demo_value(
            pw_file,
            lambda: "".join(secrets.choice(DEMO_CODE_ALPHABET) for _ in range(10)),
        )

    from tools.prepare_demo_validator import prepare_demo_db

    summary = prepare_demo_db(
        db_path=abs_db,
        reset=False,
        class_code=os.getenv("DEMO_CLASS_CODE", "VOIP26"),
        student_pin=os.getenv("DEMO_STUDENT_PIN", "1234"),
        pretest_code=os.getenv("DEMO_PRETEST_CODE", "PRET01"),
        posttest_code=os.getenv("DEMO_POSTTEST_CODE", "POST01"),
    )
    print(
        f"[LogiTrace Demo] DB={summary['db_path']} already_prepared={summary.get('already_prepared')} "
        f"class_code={summary.get('class_code')}"
    )

    import uvicorn

    port = int(os.getenv("PORT", "8000"))
    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=port, workers=1)


if __name__ == "__main__":
    main()
