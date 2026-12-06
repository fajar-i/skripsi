"""
Test isolation for LogiTrace.

Runs before any backend module is imported:
- points the app at a throwaway SQLite file (tests never touch logitrace.db);
- blanks every LLM key so tests never call the network (LLM path -> fallback).
load_dotenv() does not override variables that are already set, so these win over .env.
"""

import os
import tempfile

_tmpdir = tempfile.mkdtemp(prefix="logitrace_test_")
_db_path = os.path.join(_tmpdir, "test.db").replace("\\", "/")

os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{_db_path}"
os.environ["LOGITRACE_DB_URL"] = os.environ["DATABASE_URL"]
os.environ["LOGITRACE_LLM_PROVIDER"] = "deepseek"
os.environ["DEEPSEEK_API_KEY"] = ""
os.environ["DEEPSEEK_API_URL"] = "http://127.0.0.1:9/chat/completions"
os.environ["NINEROUTER_API_KEY"] = ""
os.environ["NINEROUTER_API_URL"] = "http://127.0.0.1:9/v1/chat/completions"
# The engine/API regression tests were written against the wireless bank's KC ids, so they pin it.
# The runtime default is the VoIP bank; tests/test_voip_bank.py covers it (in a subprocess for the API).
os.environ["LOGITRACE_BANK"] = "nirkabel"
# Regression tests answer instantly; rapid-guess detection is switched on per test in tests/test_rte.py.
os.environ["LOGITRACE_RTE"] = "off"
# The LLM-path tests exercise live mode; tests/test_rag_pipeline.py covers the default pregenerated mode.
os.environ["LOGITRACE_HINT_MODE"] = "live"
