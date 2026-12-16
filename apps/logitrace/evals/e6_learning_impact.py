"""LogiTrace E6 Evaluation: Learning Impact, 5-Phase Profile, NEDV, and Dosage-Response.

Operates on real pre-test (Form A) & post-test (Form B) CSV exports produced by
LogiTrace's teacher test panel, optionally applying frozen KM-07 dropped item pairs
from tools/analisis_butir_prepost.py and querying SQLite for behavioral dosage logs.

Key methodological safeguards built in:
  - Uses standardized score change proportion (delta% = (Post - Pre) / MaxPhaseScore)
    in One-Way RM-ANOVA + Mauchly sphericity / Greenhouse-Geisser / Huynh-Feldt / Friedman
    so phases remain comparable even if KM-07 drops 1 item, avoiding 0/0 ceiling NaN
    and negative Hake N-Gain distortion.
  - Reports both Aggregate Hake N-Gain and safe Individual N-Gain (flagging any
    ceiling pre == max_score cases explicitly).
  - Non-circular Dosage-Response: correlates behavioral exposure metrics (valid
    non-RTE items, ZPD-band items, hints, RTE share) with post-test & raw gain via
    bivariate correlations AND pre-test-controlled partial correlation (OLS residual),
    strictly separating final mastery m as a descriptive end-state variable.

Usage:
    cd apps/logitrace
    python evals/e6_learning_impact.py --pre-csv pre.csv --post-csv post.csv \
        [--keputusan evals/results/analisis_butir_pretest_*.json] [--db logitrace.db]
"""

import argparse
import csv
import json
import math
import os
import sqlite3
import sys
from collections import defaultdict
from datetime import datetime
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np
from scipy import stats

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

TEST_JSON = os.path.join(ROOT, "data", "voip", "pre_post_test_voip.json")
OUT_DIR = os.path.join(ROOT, "evals", "results")

TARGET_PHASES = [
    "SYMPTOM_RECOGNITION",
    "PROBLEM_SPACE_CONSTRUCTION",
    "FAULT_HYPOTHESIS_GENERATION",
    "HYPOTHESIS_TESTING_EVALUATION",
    "CORRECTIVE_ACTION_VERIFICATION",
]
NEDV_PHASE = "NEDV_CONTROL"


def load_test_metadata(test_json_path: str = TEST_JSON) -> Tuple[Dict[str, Dict], Dict[str, Dict]]:
    raw = json.load(open(test_json_path, encoding="utf-8"))
    form_a = {it["id"]: it for it in raw["form_a"]}
    form_b = {it["id"]: it for it in raw["form_b"]}
    return form_a, form_b


def load_dropped_pairs(keputusan_path: Optional[str]) -> set:
    if not keputusan_path:
        return set()
    data = json.load(open(keputusan_path, encoding="utf-8"))
    dropped = data.get("gugur") or data.get("dropped_pairs") or []
    out = set()
    for row in dropped:
        if isinstance(row, dict) and row.get("pair_id"):
            out.add(row["pair_id"])
        elif isinstance(row, str):
            out.add(row)
    return out


def load_test_csv(csv_path: str, expected_kind: str, expected_form: str, exclude: Iterable[str] = ()) -> Dict[str, Dict[str, int]]:
    excl = set(exclude)
    by_student: Dict[str, Dict[str, int]] = defaultdict(dict)
    with open(csv_path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row.get("kind") and row["kind"] != expected_kind:
                continue
            if row.get("form") and row["form"] != expected_form:
                continue
            code = row["student_code"]
            if code in excl:
                continue
            by_student[code][row["item_id"]] = int(row["score"])
    return dict(by_student)


def safe_individual_ngain(pre: np.ndarray, post: np.ndarray, max_score: float) -> Dict:
    denom = max_score - pre
    valid_mask = denom > 0
    excluded_ceiling = int(np.sum(~valid_mask))
    if np.sum(valid_mask) == 0:
        return {"mean": None, "sd": None, "n_valid": 0, "n_ceiling_excluded": excluded_ceiling}
    g = (post[valid_mask] - pre[valid_mask]) / denom[valid_mask]
    sd = float(np.std(g, ddof=1)) if len(g) > 1 else 0.0
    return {
        "mean": round(float(np.mean(g)), 4),
        "sd": round(sd, 4),
        "n_valid": int(len(g)),
        "n_ceiling_excluded": excluded_ceiling,
        "n_negative": int(np.sum(g < 0)),
    }


def paired_summary(pre: np.ndarray, post: np.ndarray, max_score: float) -> Dict:
    diff = post - pre
    n = len(diff)
    pre_m, post_m = float(np.mean(pre)), float(np.mean(post))
    diff_m = float(np.mean(diff))
    pre_sd = float(np.std(pre, ddof=1)) if n > 1 else 0.0
    post_sd = float(np.std(post, ddof=1)) if n > 1 else 0.0
    diff_sd = float(np.std(diff, ddof=1)) if n > 1 else 0.0

    dz = (diff_m / diff_sd) if diff_sd > 0 else 0.0
    # 95% CI around paired mean difference and Cohen's d_z (approx SE = sqrt(1/n + dz^2 / (2n)))
    se_dz = math.sqrt((1.0 / max(n, 1)) + (dz ** 2) / (2.0 * max(n, 1))) if n > 1 else 0.0
    dz_ci = [round(dz - 1.96 * se_dz, 4), round(dz + 1.96 * se_dz, 4)]

    if n >= 3 and diff_sd > 0:
        sh_stat, sh_p = stats.shapiro(diff)
        t_stat, t_p = stats.ttest_rel(post, pre)
        w_stat, w_p = stats.wilcoxon(diff)
    else:
        sh_stat, sh_p, t_stat, t_p, w_stat, w_p = 1.0, 1.0, 0.0, 1.0, 0.0, 1.0

    agg_ngain = ((post_m - pre_m) / (max_score - pre_m)) if max_score > pre_m else None

    return {
        "n": n,
        "max_score": max_score,
        "pre_mean": round(pre_m, 4),
        "pre_sd": round(pre_sd, 4),
        "post_mean": round(post_m, 4),
        "post_sd": round(post_sd, 4),
        "gain_mean": round(diff_m, 4),
        "gain_sd": round(diff_sd, 4),
        "cohens_dz": round(dz, 4),
        "cohens_dz_ci95": dz_ci,
        "aggregate_hake_ngain": None if agg_ngain is None else round(agg_ngain, 4),
        "individual_ngain": safe_individual_ngain(pre, post, max_score),
        "shapiro_gain_w": round(float(sh_stat), 4),
        "shapiro_gain_p": round(float(sh_p), 6),
        "paired_t": round(float(t_stat), 4),
        "paired_p": round(float(t_p), 6),
        "wilcoxon_stat": round(float(w_stat), 4),
        "wilcoxon_p": round(float(w_p), 6),
    }


def _orthonormal_helmert(k: int) -> np.ndarray:
    """k x (k - 1) orthonormal contrast matrix for Mauchly's sphericity test."""
    cols = []
    for j in range(1, k):
        col = np.zeros(k)
        col[:j] = 1.0
        col[j] = -float(j)
        col /= np.linalg.norm(col)
        cols.append(col)
    return np.column_stack(cols)


def one_way_rm_anova(y_matrix: np.ndarray) -> Dict:
    """Exact textbook One-Way Repeated Measures ANOVA + Mauchly + GG/HF + Friedman."""
    n, k = y_matrix.shape
    if n < 3 or k < 2:
        return {"error": "Minimal n >= 3 dan k >= 2 diperlukan untuk RM-ANOVA."}

    grand_mean = float(np.mean(y_matrix))
    subj_means = np.mean(y_matrix, axis=1, keepdims=True)
    cond_means = np.mean(y_matrix, axis=0, keepdims=True)

    ss_cond = float(n * np.sum((cond_means - grand_mean) ** 2))
    ss_subj = float(k * np.sum((subj_means - grand_mean) ** 2))
    ss_total = float(np.sum((y_matrix - grand_mean) ** 2))
    ss_err = max(ss_total - ss_cond - ss_subj, 0.0)

    df1 = k - 1
    df2 = (n - 1) * (k - 1)
    ms_cond = ss_cond / df1
    ms_err = ss_err / df2 if df2 > 0 else 0.0
    f_val = (ms_cond / ms_err) if ms_err > 0 else 0.0
    p_uncorr = float(stats.f.sf(f_val, df1, df2)) if ms_err > 0 else 1.0
    eta2_p = ss_cond / (ss_cond + ss_err) if (ss_cond + ss_err) > 0 else 0.0

    # Mauchly's test & GG/HF epsilon on orthonormal contrast covariance S_c
    C = _orthonormal_helmert(k)
    cov = np.cov(y_matrix, rowvar=False, ddof=1)
    S_c = C.T @ cov @ C
    p_dim = k - 1  # rank of contrasts
    tr_sc = float(np.trace(S_c))
    tr_sc2 = float(np.trace(S_c @ S_c))
    eps_gg = (tr_sc ** 2) / (p_dim * tr_sc2) if tr_sc2 > 0 else 1.0
    eps_gg = min(max(eps_gg, 1.0 / p_dim), 1.0)

    denom_hf = p_dim * (n - 1.0 - p_dim * eps_gg)
    eps_hf = min(1.0, max(eps_gg, ((n * p_dim * eps_gg) - 2.0) / denom_hf)) if denom_hf > 0 else 1.0

    det_sc = max(float(np.linalg.det(S_c)), 0.0)
    if tr_sc > 0 and det_sc > 0:
        W = det_sc / ((tr_sc / p_dim) ** p_dim)
        d_box = 1.0 - (2.0 * (p_dim ** 2) + p_dim + 2.0) / (6.0 * p_dim * (n - 1.0))
        chi2_mauchly = max(-(n - 1.0) * d_box * math.log(W), 0.0)
        df_mauchly = (p_dim * (p_dim + 1)) // 2 - 1
        p_mauchly = float(stats.chi2.sf(chi2_mauchly, df_mauchly)) if df_mauchly > 0 else 1.0
    else:
        W, chi2_mauchly, df_mauchly, p_mauchly = 0.0, 0.0, (p_dim * (p_dim + 1)) // 2 - 1, 1.0

    p_gg = float(stats.f.sf(f_val, df1 * eps_gg, df2 * eps_gg)) if ms_err > 0 else 1.0
    p_hf = float(stats.f.sf(f_val, df1 * eps_hf, df2 * eps_hf)) if ms_err > 0 else 1.0

    try:
        fried_stat, fried_p = stats.friedmanchisquare(*[y_matrix[:, j] for j in range(k)])
    except Exception:
        fried_stat, fried_p = 0.0, 1.0

    return {
        "n_subjects": n,
        "k_phases": k,
        "metric": "proportion_gain (Post - Pre) / MaxPhaseScore",
        "F": round(f_val, 4),
        "df1": df1,
        "df2": df2,
        "p_uncorrected": round(p_uncorr, 6),
        "partial_eta_sq": round(eta2_p, 4),
        "mauchly_W": round(float(W), 4),
        "mauchly_chi2": round(float(chi2_mauchly), 4),
        "mauchly_df": df_mauchly,
        "mauchly_p": round(p_mauchly, 6),
        "epsilon_gg": round(float(eps_gg), 4),
        "p_greenhouse_geisser": round(p_gg, 6),
        "epsilon_hf": round(float(eps_hf), 4),
        "p_huynh_feldt": round(p_hf, 6),
        "friedman_chi2": round(float(fried_stat), 4),
        "friedman_p": round(float(fried_p), 6),
    }


def _partial_corr(x: np.ndarray, y: np.ndarray, cov: np.ndarray) -> Tuple[float, float]:
    """Partial Pearson correlation r(x, y | cov) via OLS residualization (df = n - 3)."""
    n = len(x)
    if n < 4 or np.std(x, ddof=1) == 0 or np.std(y, ddof=1) == 0:
        return 0.0, 1.0
    A = np.column_stack([np.ones(n), cov])
    beta_x, *_ = np.linalg.lstsq(A, x, rcond=None)
    beta_y, *_ = np.linalg.lstsq(A, y, rcond=None)
    rx = x - A @ beta_x
    ry = y - A @ beta_y
    if np.std(rx, ddof=1) == 0 or np.std(ry, ddof=1) == 0:
        return 0.0, 1.0
    r = float(np.corrcoef(rx, ry)[0, 1])
    r = max(min(r, 0.999999), -0.999999)
    t_val = r * math.sqrt((n - 3) / (1.0 - r ** 2))
    p_val = float(2.0 * stats.t.sf(abs(t_val), df=n - 3))
    return r, p_val


def load_dosage_metrics_from_db(db_path: str, students: Sequence[str]) -> Dict[str, Dict]:
    """Extract behavioral exposure variables and end-state mastery per student from SQLite."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            """
            SELECT s.anonymous_code AS student_code,
                   i.is_calibration, i.is_rapid_guess, i.predicted_p, i.hint_level_used
            FROM interactions i
            JOIN students s ON s.id = i.student_id
            """
        ).fetchall()
        hint_rows = conn.execute(
            """
            SELECT s.anonymous_code AS student_code, COUNT(*) AS cnt
            FROM hint_events h
            JOIN students s ON s.id = h.student_id
            GROUP BY s.anonymous_code
            """
        ).fetchall()
        snap_rows = conn.execute(
            """
            SELECT s.anonymous_code AS student_code, AVG(m.current_mastery) AS avg_m
            FROM mastery_snapshot m
            JOIN students s ON s.id = m.student_id
            WHERE m.confidence = 'high'
            GROUP BY s.anonymous_code
            """
        ).fetchall()
    finally:
        conn.close()

    hint_map = {r["student_code"]: int(r["cnt"]) for r in hint_rows}
    snap_map = {r["student_code"]: float(r["avg_m"]) for r in snap_rows if r["avg_m"] is not None}

    by_stu: Dict[str, List[Dict]] = defaultdict(list)
    for r in rows:
        by_stu[r["student_code"]].append(dict(r))

    out = {}
    for code in students:
        recs = by_stu.get(code, [])
        total = len(recs)
        valid = [r for r in recs if not r["is_rapid_guess"]]
        zpd = [
            r for r in valid
            if not r["is_calibration"] and 0.60 <= float(r["predicted_p"]) <= 0.85
        ]
        out[code] = {
            "valid_items_count": len(valid),
            "zpd_items_count": len(zpd),
            "hint_events_count": hint_map.get(code, sum(1 for r in valid if r["hint_level_used"] > 0)),
            "rte_share": (len(valid) / total) if total > 0 else 0.0,
            "final_avg_mastery": snap_map.get(code),
        }
    return out


def compute_dosage_response(
    pre_scores: np.ndarray,
    post_scores: np.ndarray,
    dosage_list: List[Dict],
) -> Dict:
    """Correlate pure behavioral exposure metrics with post-test & gain (controlling pre-test)."""
    gain = post_scores - pre_scores
    exposure_vars = ["valid_items_count", "zpd_items_count", "hint_events_count", "rte_share"]
    results = {}

    for var in exposure_vars:
        x = np.array([float(d[var]) for d in dosage_list], dtype=float)
        if np.std(x, ddof=1) == 0:
            results[var] = {"constant": True}
            continue
        r_gain, p_gain = stats.pearsonr(x, gain)
        rho_gain, prho_gain = stats.spearmanr(x, gain)
        r_part_post, p_part_post = _partial_corr(x, post_scores, pre_scores)
        results[var] = {
            "mean": round(float(np.mean(x)), 3),
            "sd": round(float(np.std(x, ddof=1)), 3),
            "pearson_r_vs_gain": round(float(r_gain), 4),
            "pearson_p_vs_gain": round(float(p_gain), 6),
            "spearman_rho_vs_gain": round(float(rho_gain), 4),
            "spearman_p_vs_gain": round(float(prho_gain), 6),
            "partial_r_post_ctrl_pre": round(r_part_post, 4),
            "partial_p_post_ctrl_pre": round(p_part_post, 6),
        }

    # Report final_avg_mastery separately with explicit non-dosage warning
    m_vals = [d["final_avg_mastery"] for d in dosage_list]
    if all(v is not None for v in m_vals) and np.std(m_vals, ddof=1) > 0:
        m_arr = np.array(m_vals, dtype=float)
        r_m, p_m = _partial_corr(m_arr, post_scores, pre_scores)
        desc_m = {
            "note": "Bukan variabel dosis (end-state mastery berkorelasi endogen dengan kemampuan).",
            "mean": round(float(np.mean(m_arr)), 4),
            "partial_r_post_ctrl_pre": round(r_m, 4),
            "partial_p_post_ctrl_pre": round(p_m, 6),
        }
    else:
        desc_m = None

    return {
        "behavioral_exposure": results,
        "end_state_mastery_descriptive": desc_m,
    }


def evaluate_e6(
    pre_by_student: Dict[str, Dict[str, int]],
    post_by_student: Dict[str, Dict[str, int]],
    form_a_meta: Dict[str, Dict],
    form_b_meta: Dict[str, Dict],
    dropped_pairs: Optional[set] = None,
    dosage_by_student: Optional[Dict[str, Dict]] = None,
) -> Dict:
    dropped = dropped_pairs or set()
    common_students = sorted(set(pre_by_student.keys()) & set(post_by_student.keys()))
    if not common_students:
        return {"status": "NO_DATA", "message": "Tidak ada siswa berpasangan pre & post."}

    kept_a = [it for it in form_a_meta.values() if it["phase"] != NEDV_PHASE and it.get("pair_id") not in dropped]
    kept_b = [it for it in form_b_meta.values() if it["phase"] != NEDV_PHASE and it.get("pair_id") not in dropped]
    nedv_a = [it for it in form_a_meta.values() if it["phase"] == NEDV_PHASE]
    nedv_b = [it for it in form_b_meta.values() if it["phase"] == NEDV_PHASE]

    def sum_items(resp_map: Dict[str, Dict[str, int]], items_list: List[Dict], stu: str) -> float:
        return float(sum(resp_map[stu].get(it["id"], 0) for it in items_list))

    max_target = 2.0 * len(kept_a)
    pre_target = np.array([sum_items(pre_by_student, kept_a, s) for s in common_students])
    post_target = np.array([sum_items(post_by_student, kept_b, s) for s in common_students])
    global_summary = paired_summary(pre_target, post_target, max_target)

    # Phase breakdown + RM-ANOVA on proportion gain (Gain / MaxPhaseScore)
    phase_profiles = {}
    prop_gain_cols = []
    for ph in TARGET_PHASES:
        pa_items = [it for it in kept_a if it["phase"] == ph]
        pb_items = [it for it in kept_b if it["phase"] == ph]
        max_ph = 2.0 * len(pa_items)
        ph_pre = np.array([sum_items(pre_by_student, pa_items, s) for s in common_students])
        ph_post = np.array([sum_items(post_by_student, pb_items, s) for s in common_students])
        summary = paired_summary(ph_pre, ph_post, max_ph)
        prop_g = (ph_post - ph_pre) / max_ph if max_ph > 0 else np.zeros_like(ph_pre)
        summary["prop_gain_mean_pct"] = round(float(np.mean(prop_g)) * 100.0, 2)
        summary["prop_gain_sd_pct"] = round(float(np.std(prop_g, ddof=1)) * 100.0, 2) if len(prop_g) > 1 else 0.0
        phase_profiles[ph] = summary
        prop_gain_cols.append(prop_g)

    rm_anova = one_way_rm_anova(np.column_stack(prop_gain_cols))

    # NEDV control
    max_nedv = 2.0 * len(nedv_a)
    pre_nedv = np.array([sum_items(pre_by_student, nedv_a, s) for s in common_students])
    post_nedv = np.array([sum_items(post_by_student, nedv_b, s) for s in common_students])
    nedv_summary = paired_summary(pre_nedv, post_nedv, max_nedv)

    dosage_res = None
    if dosage_by_student is not None:
        dosage_res = compute_dosage_response(
            pre_target,
            post_target,
            [dosage_by_student[s] for s in common_students],
        )

    return {
        "evaluation": "E6: Dampak Belajar, Profil 5 Fase Jonassen, Kontrol NEDV, & Dosis-Respons",
        "n_paired_students": len(common_students),
        "dropped_pair_ids": sorted(dropped),
        "target_global": global_summary,
        "jonassen_phase_profiles": phase_profiles,
        "rm_anova_5_phases": rm_anova,
        "nedv_control": nedv_summary,
        "dosage_response": dosage_res,
    }


def _to_markdown(res: Dict) -> str:
    if res.get("status") == "NO_DATA":
        return f"# Evaluasi E6\n\n{res['message']}\n"
    g = res["target_global"]
    n_c = res["nedv_control"]
    rm = res["rm_anova_5_phases"]
    lines = [
        "# Hasil Evaluasi E6 — Dampak Belajar & Profil 5 Fase",
        "",
        f"- **Siswa berpasangan:** {res['n_paired_students']} · **Pasangan gugur (KM-07):** `{res['dropped_pair_ids']}`",
        f"- **Skor Target (`0..{int(g['max_score'])}`):** Pre = {g['pre_mean']:.2f} ± {g['pre_sd']:.2f} → "
        f"Post = {g['post_mean']:.2f} ± {g['post_sd']:.2f} (Gain = {g['gain_mean']:+.2f}, "
        f"Cohen's *d_z* = **{g['cohens_dz']:.2f}**, *p*_t = {g['paired_p']:.4f}, *p*_Wilcoxon = {g['wilcoxon_p']:.4f})",
        f"- **N-Gain Agregat Hake:** {g['aggregate_hake_ngain']} · **N-Gain Individual Rata-Rata:** "
        f"{g['individual_ngain']['mean']} (dikecualikan ceiling={g['individual_ngain']['n_ceiling_excluded']})",
        f"- **Kontrol NEDV (`0..{int(n_c['max_score'])}`):** Pre = {n_c['pre_mean']:.2f} → Post = {n_c['post_mean']:.2f} "
        f"(*p*_t = {n_c['paired_p']:.4f}, *p*_Wilcoxon = {n_c['wilcoxon_p']:.4f})",
        "",
        "## Profil 5 Fase Jonassen",
        "",
        "| Fase | Pre | Post | Gain Proporsi (%) | Cohen's *d_z* |",
        "|---|---:|---:|---:|---:|",
    ]
    for ph, m in res["jonassen_phase_profiles"].items():
        lines.append(
            f"| `{ph}` | {m['pre_mean']:.2f}/{int(m['max_score'])} | {m['post_mean']:.2f}/{int(m['max_score'])} | "
            f"{m['prop_gain_mean_pct']:+.2f}% | {m['cohens_dz']:.2f} |"
        )
    lines.extend([
        "",
        f"**RM-ANOVA (Proporsi Gain):** F({rm.get('df1')}, {rm.get('df2')}) = {rm.get('F')}, "
        f"Mauchly *p* = {rm.get('mauchly_p')}, GG *p* = {rm.get('p_greenhouse_geisser')}, "
        f"HF *p* = {rm.get('p_huynh_feldt')}, Friedman *p* = {rm.get('friedman_p')}.",
    ])
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description="LogiTrace E6 Learning Impact & Dosage Evaluation")
    parser.add_argument("--pre-csv", required=True, help="Path to pre-test CSV export (Form A)")
    parser.add_argument("--post-csv", required=True, help="Path to post-test CSV export (Form B)")
    parser.add_argument("--keputusan", default=None, help="Optional KM-07 keputusan JSON from analisis_butir_prepost.py")
    parser.add_argument("--db", default=None, help="Optional SQLite DB for behavioral dosage-response")
    parser.add_argument("--exclude", nargs="*", default=[], help="Student codes to exclude")
    parser.add_argument("--out-dir", default=OUT_DIR, help="Output directory")
    args = parser.parse_args()

    form_a_meta, form_b_meta = load_test_metadata()
    dropped = load_dropped_pairs(args.keputusan)
    pre_resp = load_test_csv(args.pre_csv, "pre", "A", exclude=args.exclude)
    post_resp = load_test_csv(args.post_csv, "post", "B", exclude=args.exclude)
    common = sorted(set(pre_resp.keys()) & set(post_resp.keys()))
    dosage = load_dosage_metrics_from_db(args.db, common) if args.db else None

    res = evaluate_e6(pre_resp, post_resp, form_a_meta, form_b_meta, dropped_pairs=dropped, dosage_by_student=dosage)
    os.makedirs(args.out_dir, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_path = os.path.join(args.out_dir, f"e6_impact_{stamp}.json")
    md_path = os.path.join(args.out_dir, f"e6_impact_{stamp}.md")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2, ensure_ascii=False)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(_to_markdown(res))

    print(json.dumps(res, indent=2, ensure_ascii=False))
    print(f"\nSaved: {json_path}\nSaved: {md_path}")


if __name__ == "__main__":
    main()
