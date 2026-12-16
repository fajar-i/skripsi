"""
LogiTrace Tesis (KM-08 / KM-09) — RM4: Behavioral metacognitive indicators from formative logs.

Extracts per-student help-seeking and effort-regulation indicators during LogiTrace practice
(log_perilaku_logitrace.csv) and correlates them (Spearman rho + bootstrap 95% CI) with
calibration change (Delta_CA) and post-test calibration/bias from RM1 (kalibrasi.py).
No SEM / path model is fitted because n = 39 (KM-09).

Indicators per student:
- total_non_rg_items       : engaged practice volume (non-rapid-guess interactions)
- hint_rate                : fraction of non-RG items where any hint was used
- mean_hint_level          : average hint level (1-3) on items where a hint was used
- adaptive_hint_ratio      : fraction of hint uses occurring when mastery_before < 0.60 (needed help)
- post_error_hint_rate     : fraction of next-item interactions using a hint after an incorrect answer
- rapid_guess_rate         : fraction of all interactions flagged as rapid guesses (RTE)
- focus_leave_rate         : mean left_app_count per interaction

Usage (from apps/logitrace):
    python tools/tesis/indikator_log.py --logs logs.csv --pre pre.csv --post post.csv [--keputusan pre_dec.json] [--out out.json]
"""

import argparse
import csv
import json
import os
import sys
from typing import Dict, List, Optional, Set

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from tools.tesis._common import BOOT_SEED, safe_corr, sha256_file  # noqa: E402
from tools.tesis.kalibrasi import analyze_calibration  # noqa: E402

INDICATORS = [
    "total_non_rg_items",
    "hint_rate",
    "mean_hint_level",
    "adaptive_hint_ratio",
    "post_error_hint_rate",
    "rapid_guess_rate",
    "focus_leave_rate",
]


def extract_behavioral_indicators(logs_csv: str, exclude: Optional[Set[str]] = None) -> Dict[str, dict]:
    exclude = exclude or set()
    by_student: Dict[str, List[dict]] = {}
    with open(logs_csv, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            code = (row.get("student_code") or "").strip()
            if not code or code in exclude:
                continue
            by_student.setdefault(code, []).append({
                "session_number": int(row.get("session_number") or 1),
                "sequence_number": int(row.get("sequence_number") or 0),
                "response_result": int(row.get("response_result") or 0),
                "mastery_before": float(row.get("mastery_before") or 0.25),
                "is_rapid_guess": int(row.get("is_rapid_guess") or 0) == 1,
                "hint_level_used": int(row.get("hint_level_used") or 0),
                "left_app_count": int(row.get("left_app_count") or 0),
            })

    out: Dict[str, dict] = {}
    for code, rows in by_student.items():
        rows.sort(key=lambda r: (r["session_number"], r["sequence_number"]))
        n_all = len(rows)
        non_rg = [r for r in rows if not r["is_rapid_guess"]]
        n_non_rg = len(non_rg)
        hinted = [r for r in non_rg if r["hint_level_used"] > 0]
        adaptive_hints = [r for r in hinted if r["mastery_before"] < 0.60]

        # Post-error hint rate: among interactions immediately following an error in the same session
        post_err_total = 0
        post_err_hint = 0
        for prev, curr in zip(rows, rows[1:]):
            if prev["session_number"] == curr["session_number"] and (not prev["is_rapid_guess"]) and prev["response_result"] == 0:
                post_err_total += 1
                if curr["hint_level_used"] > 0:
                    post_err_hint += 1

        out[code] = {
            "total_interactions": n_all,
            "total_non_rg_items": n_non_rg,
            "hint_rate": round(len(hinted) / n_non_rg, 4) if n_non_rg else None,
            "mean_hint_level": round(sum(r["hint_level_used"] for r in hinted) / len(hinted), 4) if hinted else None,
            "adaptive_hint_ratio": round(len(adaptive_hints) / len(hinted), 4) if hinted else None,
            "post_error_hint_rate": round(post_err_hint / post_err_total, 4) if post_err_total else None,
            "rapid_guess_rate": round(sum(1 for r in rows if r["is_rapid_guess"]) / n_all, 4) if n_all else None,
            "focus_leave_rate": round(sum(r["left_app_count"] for r in rows) / n_all, 4) if n_all else None,
        }
    return out


def analyze_log_correlations(
    logs_csv: str,
    pre_csv: str,
    post_csv: str,
    keputusan_path: Optional[str] = None,
    exclude_students: Optional[Set[str]] = None,
) -> dict:
    exclude = exclude_students or set()
    behav = extract_behavioral_indicators(logs_csv, exclude)
    cal = analyze_calibration(pre_csv, post_csv, keputusan_path, exclude)

    joined = []
    for st in cal["per_student"]:
        code = st["student_code"]
        if code not in behav:
            continue
        pre_ca = st["pre_binary"]["cal_accuracy"]
        post_ca = st["post_binary"]["cal_accuracy"]
        post_bias = st["post_binary"]["bias"]
        if pre_ca is None or post_ca is None:
            continue
        joined.append({
            "student_code": code,
            "delta_cal_accuracy": round(post_ca - pre_ca, 6),
            "post_cal_accuracy": post_ca,
            "post_bias": post_bias,
            "post_profile": st["post_profile"],
            **behav[code],
        })

    correlations = {}
    for idx, ind in enumerate(INDICATORS):
        sub = [r for r in joined if r[ind] is not None]
        xs = [r[ind] for r in sub]
        correlations[ind] = {
            "vs_delta_cal_accuracy": safe_corr(xs, [r["delta_cal_accuracy"] for r in sub], seed=BOOT_SEED + 300 + idx),
            "vs_post_cal_accuracy": safe_corr(xs, [r["post_cal_accuracy"] for r in sub], seed=BOOT_SEED + 320 + idx),
            "vs_post_bias": safe_corr(xs, [r["post_bias"] for r in sub], seed=BOOT_SEED + 340 + idx),
        }

    return {
        "script": os.path.basename(__file__),
        "script_sha256": sha256_file(__file__),
        "inputs": {"logs_csv": logs_csv, "pre_csv": pre_csv, "post_csv": post_csv, "keputusan_path": keputusan_path},
        "n_joined_students": len(joined),
        "correlations": correlations,
        "per_student": joined,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--logs", required=True)
    ap.add_argument("--pre", required=True)
    ap.add_argument("--post", required=True)
    ap.add_argument("--keputusan")
    ap.add_argument("--exclude", nargs="*", default=[])
    ap.add_argument("--out")
    args = ap.parse_args(argv)

    res = analyze_log_correlations(args.logs, args.pre, args.post, args.keputusan, set(args.exclude))
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        json.dump(res, open(args.out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"RM4 Indikator Log (n={res['n_joined_students']})")
    for k, v in res["correlations"].items():
        c = v["vs_delta_cal_accuracy"]
        print(f"  {k:22s}: rho={c['spearman_rho']} (p={c['spearman_p']}, n={c['n']})")


if __name__ == "__main__":
    main()
