"""
LogiTrace Tesis (KM-08 / KM-09) — RM1: Metacognitive calibration (pre-test vs post-test).

Measures (Schraw, 2009):
- Primary (binary correctness): y = 1 if score == 2 else 0; c' = (confidence - 1) / 3 in [0, 1].
- Sensitivity (continuous polytomous): y = score / 2 in {0, 0.5, 1}.
- Absolute accuracy error (AA): mean(|c' - y|); Calibration accuracy index (CA) = 1 - AA (higher = better).
- Signed bias: mean(c' - y) in [-1, 1] (> 0 overconfident, < 0 underconfident).
- Resolution (Goodman-Kruskal gamma): (Nc - Nd) / (Nc + Nd) over pairs with y_i != y_j and c'_i != c'_j.
  Undefined (None) when Nc + Nd == 0; excluded ONLY from gamma summary and count is reported (KM-09).
- Missing confidence ratings are omitted from the calibration denominator (never treated as 0).
- Items dropped by the frozen skripsi rule (KM-02 / KM-07) are excluded via --keputusan.
- Post-test calibration profile (for RM5 purposeful interview sampling):
    Bias > +0.10 -> terlalu_yakin; Bias < -0.10 -> kurang_yakin; |Bias| <= 0.10 -> akurat.

Usage (from apps/logitrace):
    python tools/tesis/kalibrasi.py --pre pre.csv --post post.csv [--keputusan pre_dec.json] [--out out.json]
"""

import argparse
import json
import os
import sys
from typing import Dict, List, Optional, Set

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from tools.tesis._common import (  # noqa: E402
    BOOT_SEED,
    load_dropped_ids,
    load_test_csv,
    paired_summary,
    sha256_file,
)

PROFILE_THRESHOLD = 0.10


def goodman_kruskal_gamma(ys: List[float], cs: List[float]) -> Optional[float]:
    """Compute Goodman-Kruskal gamma across all pairs (i, j) with i < j."""
    nc = 0
    nd = 0
    m = len(ys)
    for i in range(m):
        yi, ci = ys[i], cs[i]
        for j in range(i + 1, m):
            dy = yi - ys[j]
            dc = ci - cs[j]
            if dy == 0 or dc == 0:
                continue
            if dy * dc > 0:
                nc += 1
            else:
                nd += 1
    if nc + nd == 0:
        return None
    return (nc - nd) / (nc + nd)


def classify_profile(bias: Optional[float]) -> Optional[str]:
    if bias is None:
        return None
    if bias > PROFILE_THRESHOLD:
        return "terlalu_yakin"
    if bias < -PROFILE_THRESHOLD:
        return "kurang_yakin"
    return "akurat"


def student_calibration(rows: List[dict], *, nedv: bool = False, continuous: bool = False) -> dict:
    """Compute calibration metrics for one student on target (nedv=False) or NEDV (nedv=True) items."""
    subset = [r for r in rows if r["is_nedv"] is nedv and r["confidence"] is not None]
    if not subset:
        return {
            "n_rated": 0, "abs_error": None, "cal_accuracy": None,
            "bias": None, "gamma": None, "mean_conf_norm": None, "mean_perf": None,
        }
    ys = [(r["score"] / 2.0) if continuous else (1.0 if r["score"] == 2 else 0.0) for r in subset]
    cs = [(r["confidence"] - 1) / 3.0 for r in subset]
    abs_err = sum(abs(c - y) for c, y in zip(cs, ys)) / len(subset)
    bias = sum(c - y for c, y in zip(cs, ys)) / len(subset)
    gamma = goodman_kruskal_gamma(ys, cs)
    return {
        "n_rated": len(subset),
        "abs_error": round(abs_err, 6),
        "cal_accuracy": round(1.0 - abs_err, 6),
        "bias": round(bias, 6),
        "gamma": round(gamma, 6) if gamma is not None else None,
        "mean_conf_norm": round(sum(cs) / len(cs), 6),
        "mean_perf": round(sum(ys) / len(ys), 6),
    }


def analyze_calibration(
    pre_csv: str,
    post_csv: str,
    keputusan_path: Optional[str] = None,
    exclude_students: Optional[Set[str]] = None,
) -> dict:
    dropped_items, dropped_pairs = load_dropped_ids(keputusan_path)
    pre_map = load_test_csv(pre_csv, dropped_items, dropped_pairs, exclude_students)
    post_map = load_test_csv(post_csv, dropped_items, dropped_pairs, exclude_students)
    paired_codes = sorted(set(pre_map) & set(post_map))

    per_student = []
    for code in paired_codes:
        pre_bin = student_calibration(pre_map[code], nedv=False, continuous=False)
        post_bin = student_calibration(post_map[code], nedv=False, continuous=False)
        pre_cont = student_calibration(pre_map[code], nedv=False, continuous=True)
        post_cont = student_calibration(post_map[code], nedv=False, continuous=True)
        pre_nedv = student_calibration(pre_map[code], nedv=True, continuous=False)
        post_nedv = student_calibration(post_map[code], nedv=True, continuous=False)
        per_student.append({
            "student_code": code,
            "pre_binary": pre_bin,
            "post_binary": post_bin,
            "pre_continuous": pre_cont,
            "post_continuous": post_cont,
            "pre_nedv": pre_nedv,
            "post_nedv": post_nedv,
            "post_profile": classify_profile(post_bin["bias"]),
        })

    def _paired_metric(key_pre: str, key_post: str, field: str, seed_offset: int) -> dict:
        pairs = [
            (s[key_pre][field], s[key_post][field])
            for s in per_student
            if s[key_pre][field] is not None and s[key_post][field] is not None
        ]
        summary = paired_summary([a for a, _ in pairs], [b for _, b in pairs], seed=BOOT_SEED + seed_offset)
        summary["excluded_undefined_n"] = len(per_student) - len(pairs)
        return summary

    profiles: Dict[str, List[str]] = {"terlalu_yakin": [], "akurat": [], "kurang_yakin": []}
    for s in per_student:
        p = s["post_profile"]
        if p in profiles:
            profiles[p].append(s["student_code"])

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
        "n_paired_students": len(paired_codes),
        "primary_binary_target": {
            "abs_error": _paired_metric("pre_binary", "post_binary", "abs_error", 0),
            "cal_accuracy": _paired_metric("pre_binary", "post_binary", "cal_accuracy", 10),
            "bias": _paired_metric("pre_binary", "post_binary", "bias", 20),
            "gamma": _paired_metric("pre_binary", "post_binary", "gamma", 30),
        },
        "sensitivity_continuous_target": {
            "abs_error": _paired_metric("pre_continuous", "post_continuous", "abs_error", 40),
            "cal_accuracy": _paired_metric("pre_continuous", "post_continuous", "cal_accuracy", 50),
            "bias": _paired_metric("pre_continuous", "post_continuous", "bias", 60),
            "gamma": _paired_metric("pre_continuous", "post_continuous", "gamma", 70),
        },
        "control_nedv_binary": {
            "cal_accuracy": _paired_metric("pre_nedv", "post_nedv", "cal_accuracy", 80),
            "bias": _paired_metric("pre_nedv", "post_nedv", "bias", 90),
        },
        "post_profiles": {
            "threshold_abs_bias": PROFILE_THRESHOLD,
            "counts": {k: len(v) for k, v in profiles.items()},
            "students_by_profile": profiles,
        },
        "per_student": per_student,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pre", required=True, help="Pre-test CSV export")
    ap.add_argument("--post", required=True, help="Post-test CSV export")
    ap.add_argument("--keputusan", help="KM-07 pre-test decision JSON (optional)")
    ap.add_argument("--exclude", nargs="*", default=[], help="Student codes to exclude")
    ap.add_argument("--out", help="Output JSON path")
    args = ap.parse_args(argv)

    res = analyze_calibration(args.pre, args.post, args.keputusan, set(args.exclude))
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        json.dump(res, open(args.out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    ca = res["primary_binary_target"]["cal_accuracy"]
    bi = res["primary_binary_target"]["bias"]
    gm = res["primary_binary_target"]["gamma"]
    print(f"RM1 Kalibrasi (n={res['n_paired_students']}) | "
          f"CA: {ca.get('pre_mean')} -> {ca.get('post_mean')} (dz={ca.get('cohens_dz')}) | "
          f"Bias: {bi.get('pre_mean')} -> {bi.get('post_mean')} | "
          f"Gamma (n={gm.get('n')}, excl={gm.get('excluded_undefined_n')}): {gm.get('pre_mean')} -> {gm.get('post_mean')}")


if __name__ == "__main__":
    main()
