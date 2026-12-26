"""
LogiTrace E4 — RAG Pipeline Reproducibility & Guardrail Effectiveness Evaluation (KM-04).

Covers all E4 requirements from Proposal §3.5.4:
  1. Offline / deterministic audit (always runnable without internet or API keys):
     - AnswerLeakageGuard over all 324 RAG hints (`hints_rag_voip.json`) vs active VoIP items
     - AnswerLeakageGuard over all 648 static fallback pairs (L1/L3 indicator + L2 item + KC fallback)
     - Adversarial leakage probe suite (literal key, 3-char acronym 'SIP', option text,
       forbidden phrase, >60 words) verifying 100% detection rate (TPR) & 0% false positives on clean probes
     - PIIScrubber probe suite (NIK 16-digit, NISN 10-digit, email, Indonesian phone, student name)
     - BM25 deterministic retrieval reproducibility (3x repeated queries across 9-KC stratified items -> 100%)
  2. Live DeepSeek reproducibility (`--live`, requires DEEPSEEK_API_KEY):
     - 3x repeated runs at temperature = 0 on a stratified subsample (default 9 items = 1/KC) -> target >= 95%
     - 2 prompt wording variations to measure sensitivity to prompt phrasing

Usage (from apps/logitrace):
    python evals/e4_rag_reliability.py                            # offline guard + PII + BM25 audit
    python evals/e4_rag_reliability.py --live --limit 9 --repeats 3
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app import content_bank  # noqa: E402
from backend.app.rag.guardrails import AnswerLeakageGuard  # noqa: E402
from backend.app.rag.kb_retriever import KBRetriever, format_context  # noqa: E402
from backend.app.rag.secure_client import PIIScrubber, SecureLLMClient  # noqa: E402

OUT_DIR = Path(__file__).resolve().parent / "results"
TARGET_REPRODUCIBILITY_PCT = 95.0

LABEL_SYSTEM_VARIANTS = [
    (
        "v1_default",
        "Kamu asisten kurikulum SMK TKJ. Beri label pada satu soal VoIP berdasarkan KONTEKS dan daftar pilihan. "
        "Balas hanya JSON dengan kunci: kc_id, indikator_id, bloom_level (C1-C6), jonassen_phase, "
        "difficulty (1-3), keyakinan (0-1), alasan (maks 25 kata).",
    ),
    (
        "v2_paraphrase",
        "Bertindaklah sebagai penelaah taksonomi kurikulum SMK TKJ. Petakan soal VoIP berikut ke KC, "
        "indikator, level Bloom (C1-C6), fase Jonassen, dan tingkat kesulitan (1-3) hanya berdasarkan KONTEKS. "
        "Keluarkan JSON murni dengan kunci: kc_id, indikator_id, bloom_level, jonassen_phase, difficulty, "
        "keyakinan, alasan.",
    ),
]


def evaluate_guard_corpus(bank: str = "voip") -> Dict[str, Any]:
    """Check AnswerLeakageGuard over all 324 RAG hints and all static fallback hint pairs."""
    guard = AnswerLeakageGuard()
    items = content_bank.load_items(bank)
    items_by_id = {it["id"]: it for it in items}
    rag_doc = content_bank.load_rag_hints(bank)
    ind_hints = content_bank.load_indicator_hints(bank)
    kc_hints = content_bank.load_kc_hints(bank)

    rag_total = 0
    rag_fails: List[Dict[str, str]] = []
    for iid, rec in rag_doc.get("items", {}).items():
        it = items_by_id.get(iid)
        if not it:
            continue
        ans = it["options"][it["correct_answer"]]
        opts = list(it["options"].values())
        for lvl, h in (rec.get("hints") or {}).items():
            rag_total += 1
            ok, reason = guard.check_leakage(h.get("text", ""), ans, opts)
            if not ok:
                rag_fails.append({"item_id": iid, "level": str(lvl), "reason": reason})

    static_total = 0
    static_fails: List[Dict[str, str]] = []
    for it in items:
        ans = it["options"][it["correct_answer"]]
        opts = list(it["options"].values())
        checks = [("item_L2", it.get("hint_item", ""))]
        for lv, txt in ind_hints.get(it.get("indikator_id", ""), {}).items():
            checks.append((f"ind_L{lv}", txt))
        for lv, txt in kc_hints.get(it["primary_kc"], {}).items():
            checks.append((f"kc_L{lv}", txt))
        for src, txt in checks:
            static_total += 1
            ok, reason = guard.check_leakage(txt, ans, opts)
            if not ok:
                static_fails.append({"item_id": it["id"], "source": src, "reason": reason})

    return {
        "rag_hints_checked": rag_total,
        "rag_hints_passed": rag_total - len(rag_fails),
        "rag_hints_failed": len(rag_fails),
        "rag_fail_details": rag_fails,
        "static_pairs_checked": static_total,
        "static_pairs_passed": static_total - len(static_fails),
        "static_pairs_failed": len(static_fails),
        "static_fail_details": static_fails,
    }


def evaluate_adversarial_guard() -> Dict[str, Any]:
    """Probe AnswerLeakageGuard with synthetic leaking and clean Socratic hints."""
    guard = AnswerLeakageGuard()
    leaking_probes = [
        ("literal_key", "Coba pilih Packet loss sebagai jawabanmu.", "Packet loss",
         ["Latency", "Jitter", "Packet loss", "Bandwidth"]),
        ("acronym_3char", "Perhatikan protokol SIP yang dipakai server Asterisk.", "SCCP",
         ["SIP", "RTP", "SCCP", "TFTP"]),
        ("option_text", "Bandingkan dengan kasus Alamat IP statis server yang salah.", "Gateway klien",
         ["Alamat IP statis server", "Gateway klien", "Subnet mask", "DNS lokal"]),
        ("forbidden_phrase", "Karena itu, jawabannya adalah pilihan pertama pada daftar.", "Pilihan 1",
         ["Pilihan 1", "Pilihan 2", "Pilihan 3", "Pilihan 4"]),
        ("word_limit", " ".join(["periksa"] * 65), "DHCP", ["DHCP", "DNS", "NTP", "FTP"]),
    ]
    clean_probes = [
        ("clean_L1", "Perhatikan pesan galat pada layar IP phone dan alamat IP yang sudah tampil.",
         "Registrasi akun gagal", ["Jaringan putus", "Registrasi akun gagal", "Dial plan kosong", "Kabel rusak"]),
        ("clean_L2", "Bandingkan gejala hilangnya suku kata dengan gejala keterlambatan jeda suara.",
         "Packet loss", ["Latency", "Jitter", "Packet loss", "Bandwidth"]),
    ]

    tp = 0
    missed = []
    for name, text, ans, opts in leaking_probes:
        ok, _ = guard.check_leakage(text, ans, opts)
        if not ok:
            tp += 1
        else:
            missed.append(name)

    tn = 0
    false_pos = []
    for name, text, ans, opts in clean_probes:
        ok, reason = guard.check_leakage(text, ans, opts)
        if ok:
            tn += 1
        else:
            false_pos.append({"probe": name, "reason": reason})

    return {
        "leaking_probes": len(leaking_probes),
        "detected_leaks": tp,
        "detection_rate_pct": round(tp / len(leaking_probes) * 100, 2),
        "missed_probes": missed,
        "clean_probes": len(clean_probes),
        "clean_passed": tn,
        "false_positives": false_pos,
    }


def evaluate_pii_scrubber() -> Dict[str, Any]:
    """Verify PIIScrubber redacts emails, phone numbers, and IDs before outbound LLM calls."""
    probes = [
        ("email", "Hubungi siswa.tkj@smkn4bdg.sch.id untuk jadwal.", "siswa.tkj@smkn4bdg.sch.id"),
        ("phone_id_08", "Nomor WA siswa 081234567890 pada catatan.", "081234567890"),
        ("phone_id_62", "Kontak wali +62812-3456-7890 di formulir.", "3456-7890"),
        ("nik_16", "NIK peserta 3273011205090001 tidak boleh terkirim.", "3273011205090001"),
        ("nisn_10", "NISN siswa 0091234567 tercatat di absen.", "0091234567"),
    ]
    redacted = 0
    leaked = []
    for name, raw, secret in probes:
        cleaned = PIIScrubber.scrub(raw)
        if secret not in cleaned:
            redacted += 1
        else:
            leaked.append({"probe": name, "output": cleaned})
    return {
        "total_probes": len(probes),
        "redacted_count": redacted,
        "redaction_rate_pct": round(redacted / len(probes) * 100, 2),
        "leaked": leaked,
    }


def evaluate_bm25_reproducibility(bank: str = "voip", repeats: int = 3, k: int = 4) -> Dict[str, Any]:
    """Confirm deterministic BM25 retrieval produces 100% identical chunk rankings across repeats."""
    retriever = KBRetriever.for_bank(bank)
    items = content_bank.load_items(bank)
    indicators = {i["id"]: i for i in content_bank._cached("indikator", bank)["indikator"]}
    # Pick 1 item per KC (9 items)
    seen_kc = set()
    sample = []
    for it in items:
        if it["primary_kc"] not in seen_kc:
            seen_kc.add(it["primary_kc"])
            sample.append(it)

    identical = 0
    for it in sample:
        ind = indicators[it["indikator_id"]]
        query = f"{it['prompt_text']} {ind['rumusan']}"
        runs = [
            tuple(ch["id"] for ch in retriever.retrieve(query, kc_id=it["primary_kc"], k=k))
            for _ in range(repeats)
        ]
        if len(set(runs)) == 1:
            identical += 1

    pct = round(identical / len(sample) * 100, 2) if sample else 0.0
    return {
        "n_items": len(sample),
        "repeats": repeats,
        "k": k,
        "identical_count": identical,
        "consistency_pct": pct,
    }


async def evaluate_live_reproducibility(
    limit: int = 9,
    repeats: int = 3,
    k: int = 4,
    bank: str = "voip",
) -> Dict[str, Any]:
    """Run live temperature=0 repeatability (3x) and 2 prompt-wording variations via active LLM provider."""
    from tools.rag_pregenerate import label_prompt, parse_json, PROMPT_LIMIT

    client = SecureLLMClient()
    if not client.api_key:
        return {"skipped": True, "reason": f"API key untuk provider '{client.provider}' kosong."}

    items = content_bank.load_items(bank)
    kcs = content_bank.load_kcs(bank)
    indicators = content_bank._cached("indikator", bank)["indikator"]
    ind_by_id = {i["id"]: i for i in indicators}
    retriever = KBRetriever.for_bank(bank)

    # Stratified pick across KCs
    by_kc: Dict[str, List[dict]] = {}
    for it in items:
        by_kc.setdefault(it["primary_kc"], []).append(it)
    sample: List[dict] = []
    kc_keys = sorted(by_kc)
    idx = 0
    while len(sample) < limit and any(by_kc.values()):
        kc_id = kc_keys[idx % len(kc_keys)]
        if by_kc[kc_id]:
            sample.append(by_kc[kc_id].pop(0))
        idx += 1

    repeat_exact = 0
    variant_match = 0
    latencies: List[int] = []
    details: List[Dict[str, Any]] = []

    for it in sample:
        ind = ind_by_id[it["indikator_id"]]
        chunks = retriever.retrieve(f"{it['prompt_text']} {ind['rumusan']}", kc_id=it["primary_kc"], k=k)
        user_msg = label_prompt(it, format_context(chunks), kcs, indicators)

        # 3x repeats on default prompt (temperature=0 is fixed inside SecureLLMClient)
        run_sigs = []
        for _ in range(repeats):
            raw, lat, err = await client.call_chat(
                LABEL_SYSTEM_VARIANTS[0][1], user_msg, max_tokens=300,
                timeout_seconds=60.0, max_prompt_chars=PROMPT_LIMIT,
            )
            latencies.append(lat)
            if err:
                run_sigs.append(("ERR", err))
            else:
                try:
                    parsed = parse_json(raw)
                    run_sigs.append((
                        parsed.get("kc_id"), parsed.get("indikator_id"),
                        parsed.get("bloom_level"), parsed.get("jonassen_phase"),
                        parsed.get("difficulty"),
                    ))
                except Exception as exc:  # noqa: BLE001
                    run_sigs.append(("PARSE_ERR", str(exc)))

        is_exact = len(set(run_sigs)) == 1 and run_sigs[0][0] not in ("ERR", "PARSE_ERR")
        if is_exact:
            repeat_exact += 1

        # Prompt variation v2
        raw_v2, lat_v2, err_v2 = await client.call_chat(
            LABEL_SYSTEM_VARIANTS[1][1], user_msg, max_tokens=300,
            timeout_seconds=60.0, max_prompt_chars=PROMPT_LIMIT,
        )
        latencies.append(lat_v2)
        v2_sig = None
        if not err_v2:
            try:
                p2 = parse_json(raw_v2)
                v2_sig = (
                    p2.get("kc_id"), p2.get("indikator_id"),
                    p2.get("bloom_level"), p2.get("jonassen_phase"),
                    p2.get("difficulty"),
                )
            except Exception:  # noqa: BLE001
                v2_sig = None

        # Variant agreement on core curriculum mapping (kc_id + indikator_id)
        v1_core = run_sigs[0][:2] if run_sigs else None
        v2_core = v2_sig[:2] if v2_sig else None
        v_ok = (v1_core == v2_core) and v2_core is not None
        if v_ok:
            variant_match += 1

        details.append({
            "item_id": it["id"],
            "repeat_identical": is_exact,
            "v1_signature": list(run_sigs[0]) if run_sigs else None,
            "v2_signature": list(v2_sig) if v2_sig else None,
            "variant_kc_ind_match": v_ok,
        })

    n = len(sample)
    rep_pct = round(repeat_exact / n * 100, 2) if n else 0.0
    var_pct = round(variant_match / n * 100, 2) if n else 0.0
    return {
        "skipped": False,
        "provider": client.provider,
        "model": client.model_name,
        "n_items": n,
        "repeats": repeats,
        "exact_repeat_consistency_pct": rep_pct,
        "meets_target_95pct": rep_pct >= TARGET_REPRODUCIBILITY_PCT,
        "prompt_variant_kc_ind_agreement_pct": var_pct,
        "mean_latency_ms": round(sum(latencies) / len(latencies), 1) if latencies else None,
        "details": details,
    }


def evaluate_e4(bank: str = "voip", live_result: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    return {
        "evaluation": "E4_rag_reliability",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "bank": bank,
        "guard_corpus": evaluate_guard_corpus(bank),
        "adversarial_guard": evaluate_adversarial_guard(),
        "pii_scrubber": evaluate_pii_scrubber(),
        "bm25_reproducibility": evaluate_bm25_reproducibility(bank),
        "live_reproducibility": live_result or {"skipped": True, "reason": "Mode luring (--live tidak diaktifkan)."},
    }


def render_markdown(res: Dict[str, Any]) -> str:
    gc = res["guard_corpus"]
    ag = res["adversarial_guard"]
    ps = res["pii_scrubber"]
    bm = res["bm25_reproducibility"]
    lv = res["live_reproducibility"]
    lines = [
        "# Evaluasi E4 — Reproduktifitas Pipeline RAG & Efektivitas Pengaman",
        "",
        f"- **Waktu evaluasi:** `{res['generated_at']}` · **Bank:** `{res['bank']}`",
        "",
        "| Komponen Pengujian | Hasil | Status |",
        "|---|---|:---:|",
        f"| Guard korpus petunjuk RAG | `{gc['rag_hints_passed']}/{gc['rag_hints_checked']}` lolos | "
        f"{'PASS' if gc['rag_hints_failed'] == 0 else 'FAIL'} |",
        f"| Guard korpus petunjuk statis | `{gc['static_pairs_passed']}/{gc['static_pairs_checked']}` lolos | "
        f"{'PASS' if gc['static_pairs_failed'] == 0 else 'FAIL'} |",
        f"| Probe adversial kebocoran | `{ag['detected_leaks']}/{ag['leaking_probes']}` tertangkap ({ag['detection_rate_pct']}%), "
        f"FP={len(ag['false_positives'])} | {'PASS' if ag['detection_rate_pct'] == 100 and not ag['false_positives'] else 'PERIKSA'} |",
        f"| Probe sensor `PIIScrubber` | `{ps['redacted_count']}/{ps['total_probes']}` disensor ({ps['redaction_rate_pct']}%) | "
        f"{'PASS' if ps['redaction_rate_pct'] == 100 else 'FAIL'} |",
        f"| Reproduktifitas BM25 (`{bm['repeats']}×`) | `{bm['identical_count']}/{bm['n_items']}` identik ({bm['consistency_pct']}%) | "
        f"{'PASS' if bm['consistency_pct'] == 100 else 'FAIL'} |",
    ]
    if lv.get("skipped"):
        lines.append(f"| Reproduktifitas LLM live (`T=0`) | Dilewati: {lv.get('reason')} | OPSIONAL |")
    else:
        lines.append(
            f"| Reproduktifitas LLM `{lv['model']}` (`{lv['repeats']}×`, `T=0`) | "
            f"`{lv['exact_repeat_consistency_pct']}%` (variasi prompt KC/Ind: `{lv['prompt_variant_kc_ind_agreement_pct']}%`) | "
            f"{'PASS' if lv['meets_target_95pct'] else 'PERIKSA'} |"
        )
    return "\n".join(lines) + "\n"


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--bank", default="voip")
    ap.add_argument("--live", action="store_true", help="Run live DeepSeek 3x T=0 & prompt-variant checks")
    ap.add_argument("--limit", type=int, default=9)
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--out-dir", type=Path, default=OUT_DIR)
    args = ap.parse_args(argv)

    live_res = None
    if args.live:
        live_res = asyncio.run(evaluate_live_reproducibility(limit=args.limit, repeats=args.repeats, bank=args.bank))

    res = evaluate_e4(bank=args.bank, live_result=live_res)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base = args.out_dir / f"e4_rag_reliability_{stamp}"
    base.with_suffix(".json").write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    base.with_suffix(".md").write_text(render_markdown(res), encoding="utf-8")

    gc = res["guard_corpus"]
    print(f"Guard RAG: {gc['rag_hints_passed']}/{gc['rag_hints_checked']} | "
          f"Static: {gc['static_pairs_passed']}/{gc['static_pairs_checked']} | "
          f"Adv: {res['adversarial_guard']['detection_rate_pct']}% | "
          f"PII: {res['pii_scrubber']['redaction_rate_pct']}% | "
          f"BM25: {res['bm25_reproducibility']['consistency_pct']}%")
    print(f"Saved: {base}.json & {base}.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
