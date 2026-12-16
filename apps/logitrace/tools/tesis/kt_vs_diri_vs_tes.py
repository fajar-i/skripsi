"""
LogiTrace Tesis (KM-08 / KM-09) — RM3: Triangulation of three mastery assessments per KC.

Compares three assessments of the 9 VoIP knowledge components (V01-V09) at the end of the intervention:
  1. KT mastery estimate (kt_mastery_logitrace.csv -> current_mastery in [0, 1])
  2. Student self-assessment (penilaian_diri_kc_logitrace.csv, kind='post', (r-1)/3 in [0, 1])
  3. Post-test proportion score per KC (from post-test CSV mapped via pre_post_test_voip.json)
     + sensitivity comparator: formative non-rapid-guess accuracy per KC (formative_accuracy)
     because the 20-item post-test only has 2-3 items per KC (low per-KC test reliability).

Computes:
- Per-KC means, SDs, pairwise correlations (KT vs Self, KT vs Test, Self vs Test, plus Formative),
  and 3-source ICC(2,1) / ICC(C,1) across students.
- Within-student profile convergence across the 9 KCs (mean & median within-student r/rho and ICC).
- Paired pre-to-post shift in student self-assessment per KC and overall.

Usage (from apps/logitrace):
    python tools/tesis/kt_vs_diri_vs_tes.py --post post.csv --self self.csv --kt kt.csv [--keputusan pre_dec.json] [--out out.json]
"""

import argparse
import csv
import json
import os
import sys
from typing import Dict, List, Optional, Set

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from backend.app import metakognisi  # noqa: E402
from tools.tesis._common import (  # noqa: E402
    BOOT_SEED,
    icc_two_way,
    load_dropped_ids,
    load_test_csv,
    load_test_items,
    paired_summary,
    safe_corr,
    sha256_file,
)

KC_ORDER = [it["kode"] for it in metakognisi.SELF_ITEMS]
KC_ID_TO_KODE = {it["kc_id"]: it["kode"] for it in metakognisi.SELF_ITEMS}
KC_COL = {it["kode"]: it["id"] for it in metakognisi.SELF_ITEMS}


def _load_self_csv(path: str, exclude: Set[str]) -> Dict[str, Dict[str, Dict[str, float]]]:
    """Return {kind: {student_code: {V01..V09: normalized (r-1)/3}}}."""
    out: Dict[str, Dict[str, Dict[str, float]]] = {"pre": {}, "post": {}}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            code = (row.get("student_code") or "").strip()
            kind = (row.get("kind") or "").strip()
            if not code or code in exclude or kind not in out:
                continue
            vals = {}
            for kode in KC_ORDER:
                raw = row.get(KC_COL[kode])
                if raw is not None and str(raw).strip() != "":
                    vals[kode] = (int(raw) - 1) / 3.0
            out[kind][code] = vals
    return out


def _load_kt_csv(path: str, exclude: Set[str]):
    """Return (kt_mastery, formative_acc) each as {student_code: {V01..V09: float}}."""
    kt: Dict[str, Dict[str, float]] = {}
    fmt: Dict[str, Dict[str, float]] = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            code = (row.get("student_code") or "").strip()
            if not code or code in exclude:
                continue
            kode = (row.get("kc_kode") or "").strip() or KC_ID_TO_KODE.get((row.get("kc_id") or "").strip(), "")
            if kode not in KC_ORDER:
                continue
            kt.setdefault(code, {})[kode] = float(row["current_mastery"])
            raw_acc = (row.get("formative_accuracy") or "").strip()
            if raw_acc != "":
                fmt.setdefault(code, {})[kode] = float(raw_acc)
    return kt, fmt


def _post_test_by_kc(post_csv: str, dropped_items: Set[str], dropped_pairs: Set[str], exclude: Set[str]):
    _, form_b = load_test_items()
    responses = load_test_csv(post_csv, dropped_items, dropped_pairs, exclude)
    out: Dict[str, Dict[str, float]] = {}
    items_per_kc: Dict[str, int] = {k: 0 for k in KC_ORDER}
    for it in form_b.values():
        if it.get("phase") == "NEDV_CONTROL":
            continue
        if it["id"] in dropped_items or it.get("pair_id") in dropped_pairs:
            continue
        kode = KC_ID_TO_KODE.get(it.get("primary_kc") or it.get("primary_kc_id", ""), "")
        if kode:
            items_per_kc[kode] += 1

    for code, rows in responses.items():
        sums: Dict[str, List[float]] = {}
        for r in rows:
            if r["is_nedv"]:
                continue
            it = form_b.get(r["item_id"], {})
            kode = KC_ID_TO_KODE.get(it.get("primary_kc") or it.get("primary_kc_id", ""), "")
            if kode:
                sums.setdefault(kode, []).append(r["score"] / 2.0)
        out[code] = {kode: sum(vs) / len(vs) for kode, vs in sums.items() if vs}
    return out, items_per_kc


def analyze_convergence(
    post_csv: str,
    self_csv: str,
    kt_csv: str,
    keputusan_path: Optional[str] = None,
    exclude_students: Optional[Set[str]] = None,
) -> dict:
    exclude = exclude_students or set()
    dropped_items, dropped_pairs = load_dropped_ids(keputusan_path)
    self_data = _load_self_csv(self_csv, exclude)
    kt_map, fmt_map = _load_kt_csv(kt_csv, exclude)
    test_map, items_per_kc = _post_test_by_kc(post_csv, dropped_items, dropped_pairs, exclude)

    common_students = sorted(set(self_data["post"]) & set(kt_map) & set(test_map))

    # 1. Pre-to-post shift in self-assessment overall & per KC
    self_paired = sorted(set(self_data["pre"]) & set(self_data["post"]))
    self_shift_overall = paired_summary(
        [float(np.mean([self_data["pre"][c][k] for k in KC_ORDER if k in self_data["pre"][c]])) for c in self_paired],
        [float(np.mean([self_data["post"][c][k] for k in KC_ORDER if k in self_data["post"][c]])) for c in self_paired],
        seed=BOOT_SEED + 200,
    ) if self_paired else {"n": 0}

    # 2. Per-KC convergence across students
    per_kc = {}
    for idx, kode in enumerate(KC_ORDER):
        s_codes = [c for c in common_students if kode in self_data["post"][c] and kode in kt_map[c] and kode in test_map[c]]
        kt_v = [kt_map[c][kode] for c in s_codes]
        sf_v = [self_data["post"][c][kode] for c in s_codes]
        ts_v = [test_map[c][kode] for c in s_codes]
        mat = np.column_stack([kt_v, sf_v, ts_v]) if len(s_codes) >= 2 else np.empty((0, 3))

        f_codes = [c for c in s_codes if kode in fmt_map.get(c, {})]
        fmt_v = [fmt_map[c][kode] for c in f_codes]
        fmt_mat = np.column_stack([[kt_map[c][kode] for c in f_codes],
                                   [self_data["post"][c][kode] for c in f_codes],
                                   fmt_v]) if len(f_codes) >= 2 else np.empty((0, 3))

        per_kc[kode] = {
            "n_students": len(s_codes),
            "post_test_items_in_kc": items_per_kc.get(kode, 0),
            "means": {
                "kt": round(float(np.mean(kt_v)), 4) if kt_v else None,
                "self_post": round(float(np.mean(sf_v)), 4) if sf_v else None,
                "post_test": round(float(np.mean(ts_v)), 4) if ts_v else None,
                "formative_acc": round(float(np.mean(fmt_v)), 4) if fmt_v else None,
            },
            "corr_kt_vs_self": safe_corr(kt_v, sf_v, seed=BOOT_SEED + 210 + idx),
            "corr_kt_vs_test": safe_corr(kt_v, ts_v, seed=BOOT_SEED + 220 + idx),
            "corr_self_vs_test": safe_corr(sf_v, ts_v, seed=BOOT_SEED + 230 + idx),
            "icc_3source_test": icc_two_way(mat) if mat.size else {"n": 0, "k": 3, "icc_2_1": None, "icc_c_1": None},
            "icc_3source_formative": icc_two_way(fmt_mat) if fmt_mat.size else {"n": 0, "k": 3, "icc_2_1": None, "icc_c_1": None},
        }

    # 3. Within-student profile convergence across the 9 KCs
    within = []
    for c in common_students:
        ks = [k for k in KC_ORDER if k in self_data["post"][c] and k in kt_map[c] and k in test_map[c]]
        if len(ks) < 3:
            continue
        kt_p = [kt_map[c][k] for k in ks]
        sf_p = [self_data["post"][c][k] for k in ks]
        ts_p = [test_map[c][k] for k in ks]
        icc_s = icc_two_way(np.column_stack([kt_p, sf_p, ts_p]))
        within.append({
            "student_code": c,
            "n_kcs": len(ks),
            "r_kt_self": safe_corr(kt_p, sf_p)["pearson_r"],
            "rho_kt_self": safe_corr(kt_p, sf_p)["spearman_rho"],
            "r_kt_test": safe_corr(kt_p, ts_p)["pearson_r"],
            "r_self_test": safe_corr(sf_p, ts_p)["pearson_r"],
            "icc_2_1": icc_s["icc_2_1"],
            "icc_c_1": icc_s["icc_c_1"],
            "mean_self_minus_kt": round(float(np.mean(np.array(sf_p) - np.array(kt_p))), 4),
        })

    def _agg(field: str) -> dict:
        vs = [w[field] for w in within if w[field] is not None]
        if not vs:
            return {"n": 0, "mean": None, "median": None, "sd": None}
        return {
            "n": len(vs),
            "mean": round(float(np.mean(vs)), 4),
            "median": round(float(np.median(vs)), 4),
            "sd": round(float(np.std(vs, ddof=1)), 4) if len(vs) > 1 else None,
        }

    # 4. Overall student-level mean convergence (averaging across the 9 KCs per student)
    st_kt = [float(np.mean([kt_map[c][k] for k in KC_ORDER if k in kt_map[c]])) for c in common_students]
    st_sf = [float(np.mean([self_data["post"][c][k] for k in KC_ORDER if k in self_data["post"][c]])) for c in common_students]
    st_ts = [float(np.mean([test_map[c][k] for k in KC_ORDER if k in test_map[c]])) for c in common_students]
    overall_mat = np.column_stack([st_kt, st_sf, st_ts]) if len(common_students) >= 2 else np.empty((0, 3))

    return {
        "script": os.path.basename(__file__),
        "script_sha256": sha256_file(__file__),
        "inputs": {"post_csv": post_csv, "self_csv": self_csv, "kt_csv": kt_csv, "keputusan_path": keputusan_path},
        "n_common_students": len(common_students),
        "self_assessment_pre_post_overall": self_shift_overall,
        "overall_student_level": {
            "corr_kt_vs_self": safe_corr(st_kt, st_sf, seed=BOOT_SEED + 260),
            "corr_kt_vs_test": safe_corr(st_kt, st_ts, seed=BOOT_SEED + 261),
            "corr_self_vs_test": safe_corr(st_sf, st_ts, seed=BOOT_SEED + 262),
            "icc_3source": icc_two_way(overall_mat) if overall_mat.size else {"n": 0, "k": 3, "icc_2_1": None, "icc_c_1": None},
        },
        "within_student_profile_summary": {
            "r_kt_self": _agg("r_kt_self"),
            "rho_kt_self": _agg("rho_kt_self"),
            "r_kt_test": _agg("r_kt_test"),
            "r_self_test": _agg("r_self_test"),
            "icc_2_1": _agg("icc_2_1"),
            "mean_self_minus_kt": _agg("mean_self_minus_kt"),
        },
        "per_kc": per_kc,
        "within_student": within,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--post", required=True)
    ap.add_argument("--self", dest="self_csv", required=True)
    ap.add_argument("--kt", required=True)
    ap.add_argument("--keputusan")
    ap.add_argument("--exclude", nargs="*", default=[])
    ap.add_argument("--out")
    args = ap.parse_args(argv)

    res = analyze_convergence(args.post, args.self_csv, args.kt, args.keputusan, set(args.exclude))
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        json.dump(res, open(args.out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    ov = res["overall_student_level"]
    print(f"RM3 Konvergensi (n={res['n_common_students']}) | "
          f"r(KT,Self)={ov['corr_kt_vs_self']['pearson_r']} | "
          f"r(KT,Test)={ov['corr_kt_vs_test']['pearson_r']} | "
          f"r(Self,Test)={ov['corr_self_vs_test']['pearson_r']} | "
          f"ICC(2,1)={ov['icc_3source']['icc_2_1']}")


if __name__ == "__main__":
    main()
