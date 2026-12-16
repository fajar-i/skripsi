"""
LogiTrace E2 — Hint Quality & Inter-Rater Agreement Evaluation (ICC(2,1)).

Evaluates pedagogical quality of the 324 RAG-generated hints (108 items x 3 levels)
from the Guru Mitra workbook (`telaah_petunjuk_rag_voip.xlsx`) and computes
inter-rater reliability on the stratified subsample (54 hints = 18 items x 3 levels)
scored independently by Guru Mitra and Dosen Ahli (`telaah_petunjuk_rag_voip_subsampel_D1.xlsx`).

Reports:
  - Full 324-hint summary from Guru: Setuju/Revisi/Tolak counts, mean/SD score overall & per level.
  - Subsample agreement (n = 54 paired scores across k = 2 raters):
      * ICC(2,1): Two-way random-effects, single rater, absolute agreement + 95% CI
      * ICC(C,1): Two-way random-effects, single rater, consistency
      * Quadratic weighted Cohen's kappa (robust against ceiling/low-variance compression)
      * Exact agreement %, within-1 agreement %, and both-raters >= 3 agreement %

Usage (from apps/logitrace):
    python evals/e2_hint_quality.py --guru docs/telaah_petunjuk_rag_voip.xlsx --dosen docs/telaah_petunjuk_rag_voip_subsampel_D1.xlsx
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from openpyxl import load_workbook
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_GURU = ROOT / "docs" / "telaah_petunjuk_rag_voip.xlsx"
DEFAULT_DOSEN = ROOT / "docs" / "telaah_petunjuk_rag_voip_subsampel_D1.xlsx"
OUT_DIR = Path(__file__).resolve().parent / "results"


def _parse_score(val: Any) -> Optional[int]:
    if val in (None, ""):
        return None
    try:
        num = float(str(val).strip().replace(",", "."))
    except ValueError:
        return None
    if num.is_integer() and 1 <= int(num) <= 4:
        return int(num)
    return None


def read_review_workbook(path: Path) -> Dict[Tuple[str, str], Dict[str, Any]]:
    """Read `Telaah petunjuk` (or active) sheet into {(item_id, level): {...}}."""
    wb = load_workbook(path, data_only=True)
    ws = wb["Telaah petunjuk"] if "Telaah petunjuk" in wb.sheetnames else wb.active
    records: Dict[Tuple[str, str], Dict[str, Any]] = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row or not row[0]:
            continue
        iid = str(row[0]).strip()
        lvl = str(row[1] or "").strip()[0]
        kc = str(row[2] or "").strip()
        decision = str(row[7] or "").strip().lower()
        revised = str(row[8] or "").strip()
        score = _parse_score(row[9] if len(row) > 9 else None)
        records[(iid, lvl)] = {
            "item_id": iid,
            "level": lvl,
            "kc_id": kc,
            "decision": decision or None,
            "revised": revised,
            "score": score,
        }
    return records


def icc_2_1(matrix: np.ndarray) -> Dict[str, Any]:
    """Compute Shrout & Fleiss (1979) / McGraw & Wong (1996) ICC(2,1) & ICC(C,1) for n subjects x k raters."""
    arr = np.asarray(matrix, dtype=float)
    if arr.ndim != 2 or arr.shape[0] < 2 or arr.shape[1] < 2:
        raise ValueError("Butuh minimal 2 subjek dan 2 penilai untuk menghitung ICC.")
    n, k = arr.shape
    grand_mean = arr.mean()
    row_means = arr.mean(axis=1, keepdims=True)
    col_means = arr.mean(axis=0, keepdims=True)

    ss_total = float(np.sum((arr - grand_mean) ** 2))
    ss_rows = float(k * np.sum((row_means - grand_mean) ** 2))
    ss_cols = float(n * np.sum((col_means - grand_mean) ** 2))
    ss_err = float(ss_total - ss_rows - ss_cols)

    df_rows = n - 1
    df_cols = k - 1
    df_err = (n - 1) * (k - 1)

    ms_rows = ss_rows / df_rows
    ms_cols = ss_cols / df_cols
    ms_err = ss_err / df_err if df_err > 0 else 0.0

    denom_agree = ms_rows + (k - 1) * ms_err + (k * (ms_cols - ms_err) / n)
    denom_cons = ms_rows + (k - 1) * ms_err

    if ms_rows == 0.0 and ms_err == 0.0 and ms_cols == 0.0:
        return {
            "n_subjects": n,
            "n_raters": k,
            "icc_2_1": 1.0,
            "icc_2_1_ci95": [1.0, 1.0],
            "icc_c_1": 1.0,
            "note": "Seluruh nilai identik di semua subjek & penilai (varians nol).",
        }

    icc_agree = (ms_rows - ms_err) / denom_agree if denom_agree > 0 else 0.0
    icc_cons = (ms_rows - ms_err) / denom_cons if denom_cons > 0 else 0.0

    # McGraw & Wong (1996) Table 7 approximate F-based 95% CI for ICC(A,1)
    ci_low = ci_high = None
    if ms_err > 0 and 0.0 < icc_agree < 1.0:
        a = (k * icc_agree) / (n * (1.0 - icc_agree))
        b = 1.0 + (k * icc_agree * (n - 1)) / (n * (1.0 - icc_agree))
        num_v = (a * ms_cols + b * ms_err) ** 2
        den_v = ((a * ms_cols) ** 2) / max(1, df_cols) + ((b * ms_err) ** 2) / max(1, df_err)
        v = max(1.0, num_v / max(1e-12, den_v))
        f_u = float(stats.f.ppf(0.975, df_rows, v))
        f_l = float(stats.f.ppf(0.975, v, df_rows))
        denom_base = k * ms_cols + (k * n - k - n) * ms_err
        ci_low = float(n * (ms_rows - f_u * ms_err) / max(1e-12, f_u * denom_base + n * ms_rows))
        ci_high = float(n * (f_l * ms_rows - ms_err) / max(1e-12, denom_base + n * f_l * ms_rows))
    elif icc_agree >= 1.0:
        ci_low = ci_high = 1.0

    return {
        "n_subjects": n,
        "n_raters": k,
        "icc_2_1": round(float(icc_agree), 4),
        "icc_2_1_ci95": [round(ci_low, 4), round(ci_high, 4)] if ci_low is not None and ci_high is not None else None,
        "icc_c_1": round(float(icc_cons), 4),
        "ms_rows": round(ms_rows, 4),
        "ms_cols": round(ms_cols, 4),
        "ms_err": round(ms_err, 4),
    }


def quadratic_weighted_kappa(y1: List[int], y2: List[int], min_rating: int = 1, max_rating: int = 4) -> Optional[float]:
    n = len(y1)
    if n == 0:
        return None
    k = max_rating - min_rating + 1
    o_mat = np.zeros((k, k), dtype=float)
    w_mat = np.zeros((k, k), dtype=float)
    for a, b in zip(y1, y2):
        o_mat[a - min_rating, b - min_rating] += 1.0
    for i in range(k):
        for j in range(k):
            w_mat[i, j] = ((i - j) ** 2) / ((k - 1) ** 2)
    hist1 = o_mat.sum(axis=1)
    hist2 = o_mat.sum(axis=0)
    e_mat = np.outer(hist1, hist2) / n
    denom = float(np.sum(w_mat * e_mat))
    if denom == 0.0:
        return 1.0 if np.array_equal(y1, y2) else 0.0
    return round(float(1.0 - np.sum(w_mat * o_mat) / denom), 4)


def evaluate_e2(guru_path: Path, dosen_path: Path, target_icc: float = 0.70) -> Dict[str, Any]:
    guru_rec = read_review_workbook(guru_path)
    dosen_rec = read_review_workbook(dosen_path)

    dec_counts = Counter((r["decision"] or "belum_diisi") for r in guru_rec.values())
    guru_scores_all = [r["score"] for r in guru_rec.values() if r["score"] is not None]
    by_level: Dict[str, Dict[str, Any]] = {}
    for lvl in ("1", "2", "3"):
        lv_recs = [r for r in guru_rec.values() if r["level"] == lvl]
        lv_scores = [r["score"] for r in lv_recs if r["score"] is not None]
        by_level[lvl] = {
            "total": len(lv_recs),
            "scored": len(lv_scores),
            "mean_score": round(float(np.mean(lv_scores)), 3) if lv_scores else None,
            "sd_score": round(float(np.std(lv_scores, ddof=1)), 3) if len(lv_scores) > 1 else None,
        }

    paired_keys = sorted(k for k in dosen_rec if k in guru_rec and dosen_rec[k]["score"] is not None and guru_rec[k]["score"] is not None)
    if len(paired_keys) < 2:
        raise ValueError(f"Pasangan skor lengkap antara Guru dan Dosen minimal 2 baris; ditemukan {len(paired_keys)}.")

    g_pair = [int(guru_rec[k]["score"]) for k in paired_keys]
    d_pair = [int(dosen_rec[k]["score"]) for k in paired_keys]
    icc_res = icc_2_1(np.column_stack([g_pair, d_pair]))

    exact_agree = sum(a == b for a, b in zip(g_pair, d_pair)) / len(paired_keys)
    within1 = sum(abs(a - b) <= 1 for a, b in zip(g_pair, d_pair)) / len(paired_keys)
    both_ge3 = sum(a >= 3 and b >= 3 for a, b in zip(g_pair, d_pair)) / len(paired_keys)
    qwk = quadratic_weighted_kappa(g_pair, d_pair)

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "guru_full_summary": {
            "total_rows": len(guru_rec),
            "scored_rows": len(guru_scores_all),
            "mean_score": round(float(np.mean(guru_scores_all)), 3) if guru_scores_all else None,
            "sd_score": round(float(np.std(guru_scores_all, ddof=1)), 3) if len(guru_scores_all) > 1 else None,
            "decisions": dict(dec_counts),
            "by_level": by_level,
        },
        "subsample_inter_rater": {
            "dosen_rows": len(dosen_rec),
            "paired_complete_rows": len(paired_keys),
            "guru_subsample_mean": round(float(np.mean(g_pair)), 3),
            "dosen_subsample_mean": round(float(np.mean(d_pair)), 3),
            **icc_res,
            "target_icc": target_icc,
            "meets_target_icc": icc_res["icc_2_1"] >= target_icc,
            "weighted_kappa_quadratic": qwk,
            "exact_agreement_pct": round(exact_agree * 100, 2),
            "within_1_agreement_pct": round(within1 * 100, 2),
            "both_acceptable_ge3_pct": round(both_ge3 * 100, 2),
        },
    }


def write_outputs(report: Dict[str, Any], out_dir: Path = OUT_DIR) -> Tuple[Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    json_path = out_dir / f"e2_hint_quality_{stamp}.json"
    md_path = out_dir / f"e2_hint_quality_{stamp}.md"
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    g = report["guru_full_summary"]
    ir = report["subsample_inter_rater"]
    md_lines = [
        "# Hasil Evaluasi Jalur E2 — Mutu Petunjuk Sokratik RAG & ICC(2,1)",
        "",
        f"- **Telaah Guru (324 petunjuk):** skor rata-rata = `{g['mean_score']}` (SD = `{g['sd_score']}`), keputusan = `{g['decisions']}`",
        f"- **Subsampel Antar-Penilai (`n` = {ir['paired_complete_rows']} petunjuk × `k` = {ir['n_raters']} penilai [Guru & Dosen]):**",
        f"  - `ICC(2,1)` (*absolute agreement*) = **`{ir['icc_2_1']}`** (95% CI: `{ir['icc_2_1_ci95']}`; target $\\ge {ir['target_icc']}$ → `{'TERCAPAI' if ir['meets_target_icc'] else 'BELUM TERCAPAI'}`)",
        f"  - `ICC(C,1)` (*consistency*) = `{ir['icc_c_1']}`",
        f"  - *Quadratic Weighted κ* = `{ir['weighted_kappa_quadratic']}`",
        f"  - *Exact agreement* = `{ir['exact_agreement_pct']}%` · *Within-1* = `{ir['within_1_agreement_pct']}%` · *Both ≥ 3* = `{ir['both_acceptable_ge3_pct']}%`",
    ]
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    return json_path, md_path


def main(argv=None) -> Dict[str, Any]:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--guru", type=Path, default=DEFAULT_GURU)
    ap.add_argument("--dosen", type=Path, default=DEFAULT_DOSEN)
    ap.add_argument("--target-icc", type=float, default=0.70)
    ap.add_argument("--out-dir", type=Path, default=OUT_DIR)
    args = ap.parse_args(argv)

    report = evaluate_e2(args.guru, args.dosen, target_icc=args.target_icc)
    jp, mp = write_outputs(report, args.out_dir)
    ir = report["subsample_inter_rater"]
    print(f"E2 Paired={ir['paired_complete_rows']} | ICC(2,1)={ir['icc_2_1']} CI95={ir['icc_2_1_ci95']} | QWK={ir['weighted_kappa_quadratic']} | Output={jp}")
    return report


if __name__ == "__main__":
    main()
