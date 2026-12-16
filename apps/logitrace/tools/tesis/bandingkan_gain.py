"""
LogiTrace Tesis (KM-08 / KM-09) — RM2: Comparison of troubleshooting vs metacognitive gains.

Compares standardized paired effect sizes (Cohen's dz) for:
- Troubleshooting reasoning (target score sum, identical to skripsi; respects KM-07 dropped items)
- Metacognitive calibration accuracy (1 - |c' - y|, primary binary and sensitivity continuous)

Because both outcomes come from the same n=39 students, the difference Delta_dz = dz_TS - dz_MK is
estimated with a paired student-level bootstrap 95% CI (resampling students simultaneously for both
competencies). Also computes Pearson/Spearman correlation between Delta_TS and Delta_MK, and a
CRI-style 2x2 diagnostic breakdown (tahu benar, tebakan beruntung, kurang tahu, miskonsepsi yakin salah).

Usage (from apps/logitrace):
    python tools/tesis/bandingkan_gain.py --pre pre.csv --post post.csv [--keputusan pre_dec.json] [--out out.json]
"""

import argparse
import json
import os
import sys
from typing import Dict, List, Optional, Set

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from tools.tesis._common import (  # noqa: E402
    BOOT_SEED,
    bootstrap_ci,
    cohens_dz,
    load_dropped_ids,
    load_test_csv,
    paired_summary,
    safe_corr,
    sha256_file,
)
from tools.tesis.kalibrasi import student_calibration  # noqa: E402


def _cri_quadrants(rows: List[dict]) -> Dict[str, int]:
    """CRI-style 2x2 breakdown on target items with confidence rating (Hasan et al., 1999):
    high confidence = 3 or 4; correct = score == 2.
    """
    counts = {
        "tahu_benar": 0,           # correct & high conf (3-4)
        "tebakan_beruntung": 0,    # correct & low conf (1-2)
        "kurang_tahu": 0,          # incorrect (<2) & low conf (1-2)
        "miskonsepsi_yakin": 0,    # incorrect (<2) & high conf (3-4)
    }
    for r in rows:
        if r["is_nedv"] or r["confidence"] is None:
            continue
        ok = r["score"] == 2
        hi = r["confidence"] >= 3
        if ok and hi:
            counts["tahu_benar"] += 1
        elif ok and not hi:
            counts["tebakan_beruntung"] += 1
        elif (not ok) and (not hi):
            counts["kurang_tahu"] += 1
        else:
            counts["miskonsepsi_yakin"] += 1
    return counts


def _compare_pair(ts_pre: np.ndarray, ts_post: np.ndarray, mk_pre: np.ndarray, mk_post: np.ndarray, seed: int) -> dict:
    dz_ts = cohens_dz(ts_pre, ts_post)
    dz_mk = cohens_dz(mk_pre, mk_post)
    diff_dz = (dz_ts - dz_mk) if (dz_ts is not None and dz_mk is not None) else None

    def _boot_diff(idx):
        a = cohens_dz(ts_pre[idx], ts_post[idx])
        b = cohens_dz(mk_pre[idx], mk_post[idx])
        return (a - b) if (a is not None and b is not None) else None

    lo, hi = bootstrap_ci(_boot_diff, int(ts_pre.size), seed=seed)
    return {
        "dz_troubleshooting": round(dz_ts, 4) if dz_ts is not None else None,
        "dz_metakognisi": round(dz_mk, 4) if dz_mk is not None else None,
        "delta_dz_ts_minus_mk": round(diff_dz, 4) if diff_dz is not None else None,
        "delta_dz_ci95": [lo, hi],
        "ci_excludes_zero": bool(lo is not None and hi is not None and (lo > 0 or hi < 0)),
        "corr_delta_ts_vs_delta_mk": safe_corr(ts_post - ts_pre, mk_post - mk_pre, seed=seed + 5),
        "corr_post_ts_vs_post_mk": safe_corr(ts_post, mk_post, seed=seed + 6),
    }


def analyze_gain_comparison(
    pre_csv: str,
    post_csv: str,
    keputusan_path: Optional[str] = None,
    exclude_students: Optional[Set[str]] = None,
) -> dict:
    dropped_items, dropped_pairs = load_dropped_ids(keputusan_path)
    pre_map = load_test_csv(pre_csv, dropped_items, dropped_pairs, exclude_students)
    post_map = load_test_csv(post_csv, dropped_items, dropped_pairs, exclude_students)
    paired_codes = sorted(set(pre_map) & set(post_map))

    ts_pre_l, ts_post_l = [], []
    ca_bin_pre, ca_bin_post = [], []
    ca_cont_pre, ca_cont_post = [], []
    abs_bias_pre, abs_bias_post = [], []
    cri_pre_tot = {"tahu_benar": 0, "tebakan_beruntung": 0, "kurang_tahu": 0, "miskonsepsi_yakin": 0}
    cri_post_tot = {"tahu_benar": 0, "tebakan_beruntung": 0, "kurang_tahu": 0, "miskonsepsi_yakin": 0}
    per_student = []

    for code in paired_codes:
        pre_rows, post_rows = pre_map[code], post_map[code]
        ts_a = sum(r["score"] for r in pre_rows if not r["is_nedv"])
        ts_b = sum(r["score"] for r in post_rows if not r["is_nedv"])
        cal_a = student_calibration(pre_rows, nedv=False, continuous=False)
        cal_b = student_calibration(post_rows, nedv=False, continuous=False)
        cal_ca = student_calibration(pre_rows, nedv=False, continuous=True)
        cal_cb = student_calibration(post_rows, nedv=False, continuous=True)
        if cal_a["cal_accuracy"] is None or cal_b["cal_accuracy"] is None:
            continue
        ts_pre_l.append(ts_a)
        ts_post_l.append(ts_b)
        ca_bin_pre.append(cal_a["cal_accuracy"])
        ca_bin_post.append(cal_b["cal_accuracy"])
        ca_cont_pre.append(cal_ca["cal_accuracy"])
        ca_cont_post.append(cal_cb["cal_accuracy"])
        # Negative absolute bias so higher = closer to zero bias (aligned direction with troubleshooting)
        abs_bias_pre.append(-abs(cal_a["bias"]))
        abs_bias_post.append(-abs(cal_b["bias"]))
        qa, qb = _cri_quadrants(pre_rows), _cri_quadrants(post_rows)
        for k in cri_pre_tot:
            cri_pre_tot[k] += qa[k]
            cri_post_tot[k] += qb[k]
        per_student.append({
            "student_code": code,
            "ts_pre": ts_a, "ts_post": ts_b, "delta_ts": ts_b - ts_a,
            "ca_pre": cal_a["cal_accuracy"], "ca_post": cal_b["cal_accuracy"],
            "delta_ca": round(cal_b["cal_accuracy"] - cal_a["cal_accuracy"], 6),
            "bias_pre": cal_a["bias"], "bias_post": cal_b["bias"],
            "cri_pre": qa, "cri_post": qb,
        })

    ts_a_arr = np.asarray(ts_pre_l, dtype=float)
    ts_b_arr = np.asarray(ts_post_l, dtype=float)
    ca_a_arr = np.asarray(ca_bin_pre, dtype=float)
    ca_b_arr = np.asarray(ca_bin_post, dtype=float)

    return {
        "script": os.path.basename(__file__),
        "script_sha256": sha256_file(__file__),
        "inputs": {
            "pre_csv": pre_csv,
            "post_csv": post_csv,
            "keputusan_path": keputusan_path,
            "dropped_items": sorted(dropped_items),
            "dropped_pairs": sorted(dropped_pairs),
        },
        "n_paired": len(per_student),
        "troubleshooting_summary": paired_summary(ts_a_arr, ts_b_arr, seed=BOOT_SEED + 100),
        "calibration_accuracy_binary_summary": paired_summary(ca_a_arr, ca_b_arr, seed=BOOT_SEED + 110),
        "comparison_primary_binary": _compare_pair(ts_a_arr, ts_b_arr, ca_a_arr, ca_b_arr, seed=BOOT_SEED + 120),
        "comparison_sensitivity_continuous": _compare_pair(
            ts_a_arr, ts_b_arr,
            np.asarray(ca_cont_pre, dtype=float), np.asarray(ca_cont_post, dtype=float),
            seed=BOOT_SEED + 140,
        ),
        "comparison_bias_reduction": _compare_pair(
            ts_a_arr, ts_b_arr,
            np.asarray(abs_bias_pre, dtype=float), np.asarray(abs_bias_post, dtype=float),
            seed=BOOT_SEED + 160,
        ),
        "cri_breakdown_totals": {"pre": cri_pre_tot, "post": cri_post_tot},
        "per_student": per_student,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pre", required=True)
    ap.add_argument("--post", required=True)
    ap.add_argument("--keputusan")
    ap.add_argument("--exclude", nargs="*", default=[])
    ap.add_argument("--out")
    args = ap.parse_args(argv)

    res = analyze_gain_comparison(args.pre, args.post, args.keputusan, set(args.exclude))
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        json.dump(res, open(args.out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    c = res["comparison_primary_binary"]
    print(f"RM2 Perbandingan (n={res['n_paired']}) | dz_TS={c['dz_troubleshooting']} vs dz_MK={c['dz_metakognisi']} | "
          f"Delta_dz={c['delta_dz_ts_minus_mk']} CI95={c['delta_dz_ci95']} | "
          f"r(dTS, dMK)={c['corr_delta_ts_vs_delta_mk']['pearson_r']}")


if __name__ == "__main__":
    main()
