"""
Tests for the VoIP content bank (TP 2.3), the runtime default.

The rest of the suite pins LOGITRACE_BANK=nirkabel (see conftest.py); these tests load the VoIP
bank explicitly, and run the API end-to-end check in a subprocess with LOGITRACE_BANK=voip.
"""

import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from backend.app import content_bank  # noqa: E402
from backend.app.engine.calibration import CalibrationItem, CalibrationManager  # noqa: E402
from backend.app.rag.hint_service import GENERIC_HINT, HintService  # noqa: E402


def _run(*args, timeout=180):
    env = {k: v for k, v in os.environ.items() if k not in ("LOGITRACE_BANK", "DATABASE_URL", "LOGITRACE_DB_URL")}
    return subprocess.run([sys.executable, *args], cwd=ROOT, env=env, capture_output=True,
                          text=True, encoding="utf-8", timeout=timeout)


def test_voip_bank_validators_pass():
    for script in ("data/voip/validate_voip_bank.py", "data/voip/validate_voip_prepost.py"):
        res = _run(script)
        assert res.returncode == 0, res.stdout[-2000:] + res.stderr[-2000:]
        assert "RESULT: PASS" in res.stdout


def test_voip_bank_shape():
    kcs = content_bank.load_kcs("voip")
    items = content_bank.load_items("voip")
    assert len(kcs) == 9 and len(items) == 108
    assert {it["primary_kc"] for it in items} == {k["id"] for k in kcs}
    assert all(k.get("short") for k in kcs)
    assert [m["id"] for m in content_bank.kc_meta("voip")] == [k["id"] for k in kcs]


def test_every_voip_item_gets_a_curated_hint_at_every_level():
    """No item falls back to the generic hint: indicator (L1/L3) or item (L2) hints are leak-safe."""
    svc = HintService.__new__(HintService)
    HintService.__init__(svc)
    svc.static_hints = content_bank.load_kc_hints("voip")
    svc.indicator_hints = content_bank.load_indicator_hints("voip")
    for it in content_bank.load_items("voip"):
        ans = it["options"][it["correct_answer"]]
        for level in (1, 2, 3):
            hint = svc.get_static_fallback_hint(it["primary_kc"], level, ans, it["options"],
                                                indikator_id=it["indikator_id"], item_hint=it["hint_item"])
            assert hint != GENERIC_HINT, (it["id"], level)
            if level == 2:
                assert hint == it["hint_item"], it["id"]
            else:
                assert hint == svc.indicator_hints[it["indikator_id"]][str(level)], (it["id"], level)


def test_voip_calibration_sequence():
    items = [CalibrationItem(id=it["id"], primary_kc=it["primary_kc"], difficulty=it["difficulty"],
                             is_calibration=it["is_calibration"])
             for it in content_bank.load_items("voip") if it["is_calibration"]]
    mgr = CalibrationManager(content_bank.kc_ids("voip"))
    answered, diffs, kcs = set(), [], set()
    while (nxt := mgr.get_next_calibration_item(items, answered)) is not None:
        answered.add(nxt.id)
        diffs.append(nxt.difficulty)
        kcs.add(nxt.primary_kc)
    assert diffs == [1, 1, 2, 2, 3, 3]
    assert len(kcs) >= 4
    assert kcs & set(content_bank.load_dag("voip")["roots"])


def test_legacy_database_with_tolt_column_accepts_voip_bank():
    res = _run("tests/legacy_db_check.py")
    assert res.returncode == 0 and "LEGACY OK" in res.stdout, res.stdout[-3000:] + res.stderr[-3000:]


def test_voip_api_end_to_end():
    res = _run("tests/voip_e2e_check.py", timeout=300)
    assert res.returncode == 0 and "E2E OK" in res.stdout, res.stdout[-3000:] + res.stderr[-3000:]
