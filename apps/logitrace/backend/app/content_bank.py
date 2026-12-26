"""
LogiTrace: active content bank (KCs, prerequisite DAG, items, hints).

The runtime serves one bank at a time, chosen with the LOGITRACE_BANK environment variable:
  voip      TP 2.3 Layanan VoIP (default; intervention material from January 2027)
  nirkabel  TP 2.1-2.2 Jaringan nirkabel (original 180-item bank)

Everything that used to read data/l1_knowledge_base or data/l2_item_bank directly now asks this
module, so switching banks is one variable. The seeder marks KCs and items outside the active bank
as inactive instead of deleting them, so interaction logs and mastery history stay intact.
"""

import json
import logging
import os
from functools import lru_cache
from typing import Dict, List, Optional

logger = logging.getLogger("content_bank")

DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "data"))

BANKS: Dict[str, Dict[str, Optional[str]]] = {
    "voip": {
        "label": "Layanan Voice over IP (TP 2.3)",
        "session_title": "Sesi 1: Evaluasi Formatif Adaptif (Layanan VoIP - TP 2.3)",
        "kcs": "voip/kcs_voip.json",
        "dag": "voip/dag_voip.json",
        "items": "voip/items_voip.json",
        "indikator": "voip/indikator_voip.json",
        "hints_kc": "voip/hints_voip.json",
        "hints_indikator": "voip/hints_indikator_voip.json",
        "kb": "voip/kb/kb_voip.json",
        "hints_rag": "voip/rag/hints_rag_voip.json",
        "prepost": "voip/pre_post_test_voip.json",
    },
    "nirkabel": {
        "label": "Instalasi dan Perawatan Jaringan Nirkabel (TP 2.1-2.2)",
        "session_title": "Sesi 1: Evaluasi Formatif Adaptif (Instalasi Jaringan Nirkabel - TP 2.1 & 2.2)",
        "kcs": "l1_knowledge_base/kcs.json",
        "dag": "l1_knowledge_base/dag_prerequisites.json",
        "items": "l2_item_bank/items_adaptive_180.json",
        "indikator": "l1_knowledge_base/indikator.json",
        "hints_kc": "fallback_hints/static_hints.json",
        "hints_indikator": None,
        "kb": None,
        "hints_rag": None,
        "prepost": "l2_item_bank/troubleshooting_test_parallel.json",
    },
}
DEFAULT_BANK = "voip"


def active_bank_name() -> str:
    name = os.getenv("LOGITRACE_BANK", DEFAULT_BANK).strip().lower()
    if name not in BANKS:
        logger.warning(f"Unknown LOGITRACE_BANK '{name}', falling back to '{DEFAULT_BANK}'")
        name = DEFAULT_BANK
    return name


def bank_path(key: str, bank: Optional[str] = None) -> Optional[str]:
    rel = BANKS[bank or active_bank_name()].get(key)
    return os.path.join(DATA_DIR, rel) if rel else None


def bank_setting(key: str, bank: Optional[str] = None) -> Optional[str]:
    return BANKS[bank or active_bank_name()].get(key)


def _load(key: str, bank: Optional[str], default):
    path = bank_path(key, bank)
    if not path or not os.path.exists(path):
        return default
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=None)
def _cached(key: str, bank: str):
    defaults = {"kcs": [], "dag": {"edges": []}, "items": [], "indikator": {"indikator": []},
                "hints_kc": {}, "hints_indikator": {}, "kb": [], "hints_rag": {"items": {}},
                "prepost": {"form_a": [], "form_b": [], "administration": {}}}
    return _load(key, bank, defaults[key])


def load_kcs(bank: Optional[str] = None) -> List[dict]:
    return _cached("kcs", bank or active_bank_name())


def load_dag(bank: Optional[str] = None) -> dict:
    return _cached("dag", bank or active_bank_name())


def load_items(bank: Optional[str] = None) -> List[dict]:
    return _cached("items", bank or active_bank_name())


def load_kc_hints(bank: Optional[str] = None) -> Dict[str, Dict[str, str]]:
    return _cached("hints_kc", bank or active_bank_name())


def load_indicator_hints(bank: Optional[str] = None) -> Dict[str, Dict[str, str]]:
    return _cached("hints_indikator", bank or active_bank_name())


def load_kb(bank: Optional[str] = None) -> List[dict]:
    return _cached("kb", bank or active_bank_name())


def load_rag_hints(bank: Optional[str] = None) -> dict:
    """RAG-generated hints per item (tools/rag_pregenerate.py). Only reviewed hints are served."""
    return _cached("hints_rag", bank or active_bank_name())


def load_prepost(bank: Optional[str] = None) -> dict:
    """Pre/post troubleshooting test (two-tier, parallel forms A and B)."""
    return _cached("prepost", bank or active_bank_name())


def kc_ids(bank: Optional[str] = None) -> List[str]:
    return [kc["id"] for kc in load_kcs(bank)]


def dag_edges(bank: Optional[str] = None) -> List[Dict[str, str]]:
    return load_dag(bank).get("edges", [])


def kc_meta(bank: Optional[str] = None) -> List[dict]:
    """KC list for the teacher dashboard: id, code, short label, full name, in bank order."""
    out = []
    for n, kc in enumerate(load_kcs(bank), start=1):
        out.append({
            "id": kc["id"],
            "code": kc.get("kode") or f"{n:02d}",
            "short": kc.get("short") or kc["name"].split()[0],
            "name": kc["name"],
        })
    return out


# Fixed 4-meeting curriculum progression for VoIP (TP 2.3), cumulative prerequisite-closed (KM-10).
VOIP_MEETING_PRESETS: List[dict] = [
    {
        "id": "session_01",
        "session_number": 1,
        "title": "Pertemuan 1: Konsep VoIP, SIP/SCCP, & Simulasi Cisco",
        "short_label": "P1 (V01–V04)",
        "focus_kc_ids": ["VOIP_CONCEPT", "VOIP_SIGNALING", "VOIP_NETWORK", "VOIP_SIM_CISCO"],
        "allowed_kc_ids": ["VOIP_CONCEPT", "VOIP_SIGNALING", "VOIP_NETWORK", "VOIP_SIM_CISCO"],
        "max_items": 12,
    },
    {
        "id": "session_02",
        "session_number": 2,
        "title": "Pertemuan 2: Jaringan VoIP & Server Softswitch DHCP",
        "short_label": "P2 (V01–V05)",
        "focus_kc_ids": ["VOIP_NETWORK", "VOIP_SERVER_SETUP"],
        "allowed_kc_ids": [
            "VOIP_CONCEPT", "VOIP_SIGNALING", "VOIP_NETWORK", "VOIP_SIM_CISCO",
            "VOIP_SERVER_SETUP",
        ],
        "max_items": 12,
    },
    {
        "id": "session_03",
        "session_number": 3,
        "title": "Pertemuan 3: Extension, Dial Plan Asterisk, & Registrasi Klien",
        "short_label": "P3 (V01–V07)",
        "focus_kc_ids": ["VOIP_DIALPLAN", "VOIP_CLIENT_REG"],
        "allowed_kc_ids": [
            "VOIP_CONCEPT", "VOIP_SIGNALING", "VOIP_NETWORK", "VOIP_SIM_CISCO",
            "VOIP_SERVER_SETUP", "VOIP_DIALPLAN", "VOIP_CLIENT_REG",
        ],
        "max_items": 12,
    },
    {
        "id": "session_04",
        "session_number": 4,
        "title": "Pertemuan 4: Kualitas Suara (WinMTR) & Troubleshooting Berlapis",
        "short_label": "P4 (V01–V09)",
        "focus_kc_ids": ["VOIP_QOS", "VOIP_TROUBLESHOOT"],
        "allowed_kc_ids": [
            "VOIP_CONCEPT", "VOIP_SIGNALING", "VOIP_NETWORK", "VOIP_SIM_CISCO",
            "VOIP_SERVER_SETUP", "VOIP_DIALPLAN", "VOIP_CLIENT_REG",
            "VOIP_QOS", "VOIP_TROUBLESHOOT",
        ],
        "max_items": 12,
    },
]


def meeting_presets(bank: Optional[str] = None) -> List[dict]:
    """Fixed per-meeting KC presets for the active content bank (empty for legacy bank)."""
    if (bank or active_bank_name()) == "voip":
        return [dict(p, allowed_kc_ids=list(p["allowed_kc_ids"]), focus_kc_ids=list(p["focus_kc_ids"]))
                for p in VOIP_MEETING_PRESETS]
    return []
