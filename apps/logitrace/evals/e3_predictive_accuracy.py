"""LogiTrace E3 Evaluation: Post-Calibration Predictive Accuracy on Real DB Logs.

Evaluates L3 deterministic mastery predictions (Interaction.predicted_p) across
all post-calibration valid (non-rapid-guess) interactions against four sequential
training-free / prior-based baselines without future leakage:
  1. Class Base Rate (cumulative online proportion)
  2. Student Running Accuracy (student's cumulative prior accuracy)
  3. Difficulty-Only (logistic theta_d prior, ignoring student mastery)
  4. Standard 4-Parameter BKT (literature priors, online per KC)

Reports Accuracy, Brier Score, ROC-AUC with student-level cluster bootstrap 95% CIs,
student-level paired comparisons (Wilcoxon & paired t-test, valid under within-student
clustering), and pooled McNemar's test (annotated as supplementary).

Usage:
    cd apps/logitrace
    python evals/e3_predictive_accuracy.py --db logitrace.db [--max-postcal 14] [--exclude std_07]
"""

import argparse
import json
import os
import sqlite3
import sys
from collections import defaultdict
from datetime import datetime
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np
from scipy import stats
from sklearn.metrics import roc_auc_score

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from backend.app.engine.cognitive import THETA_MAP, sigmoid  # noqa: E402

OUT_DIR = os.path.join(ROOT, "evals", "results")

# Standard literature priors for non-trained BKT reference baseline (Corbett & Anderson, 1994)
BKT_P_L0 = 0.25
BKT_P_T = 0.15
BKT_P_G = 0.25
BKT_P_S = 0.10


def load_interactions_from_db(
    db_path: str,
    class_rombel: str = "XI TKJ 1",
    exclude: Iterable[str] = (),
) -> List[Dict]:
    """Load chronological student interactions joined with item metadata from SQLite."""
    exclude_set = set(exclude)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            """
            SELECT
                s.anonymous_code AS student_code,
                i.id AS interaction_id,
                i.item_id,
                i.session_number,
                i.sequence_number,
                i.response_result,
                i.predicted_p,
                i.mastery_before,
                i.is_calibration,
                i.is_rapid_guess,
                i.created_at,
                it.primary_kc_id AS primary_kc,
                it.difficulty_nominal AS difficulty
            FROM interactions i
            JOIN students s ON s.id = i.student_id
            JOIN items it ON it.id = i.item_id
            WHERE s.class_rombel = ?
            ORDER BY i.created_at ASC, i.session_number ASC, i.sequence_number ASC, i.id ASC
            """,
            (class_rombel,),
        ).fetchall()
    finally:
        conn.close()

    return [dict(r) for r in rows if r["student_code"] not in exclude_set]


def _bkt_predict(p_l: float) -> float:
    return p_l * (1.0 - BKT_P_S) + (1.0 - p_l) * BKT_P_G


def _bkt_update(p_l: float, correct: int) -> float:
    if correct == 1:
        num = p_l * (1.0 - BKT_P_S)
        den = num + (1.0 - p_l) * BKT_P_G
    else:
        num = p_l * BKT_P_S
        den = num + (1.0 - p_l) * (1.0 - BKT_P_G)
    posterior = num / den if den > 0 else p_l
    return min(max(posterior + (1.0 - posterior) * BKT_P_T, 0.01), 0.99)


def _safe_auc(y_true: np.ndarray, probs: np.ndarray) -> Optional[float]:
    if len(np.unique(y_true)) < 2:
        return None
    return float(roc_auc_score(y_true, probs))


def _mcnemar_test(y_true: np.ndarray, pred_a: np.ndarray, pred_b: np.ndarray) -> Dict:
    a_ok = pred_a == y_true
    b_ok = pred_b == y_true
    b = int(np.sum(a_ok & ~b_ok))
    c = int(np.sum(~a_ok & b_ok))
    if b + c == 0:
        return {"b": b, "c": c, "chi2": 0.0, "p_value": 1.0}
    chi2 = ((abs(b - c) - 1.0) ** 2) / (b + c)
    p_val = float(1.0 - stats.chi2.cdf(chi2, df=1))
    return {"b": b, "c": c, "chi2": round(float(chi2), 4), "p_value": round(p_val, 6)}


def cluster_bootstrap_metrics(
    records: List[Dict],
    best_base_key: str,
    n_boot: int = 1000,
    seed: int = 42,
) -> Dict:
    """Student-level cluster bootstrap 95% CIs (resampling students, not rows)."""
    by_student: Dict[str, List[Dict]] = defaultdict(list)
    for rec in records:
        by_student[rec["student_code"]].append(rec)

    codes = sorted(by_student.keys())
    if len(codes) < 2:
        return {}

    rng = np.random.default_rng(seed)
    accs, briers, aucs, deltas = [], [], [], []
    for _ in range(n_boot):
        sampled_codes = rng.choice(codes, size=len(codes), replace=True)
        sample = [r for code in sampled_codes for r in by_student[code]]
        y = np.array([r["y_true"] for r in sample], dtype=int)
        p_lt = np.array([r["p_logitrace"] for r in sample], dtype=float)
        p_bs = np.array([r[f"p_{best_base_key}"] for r in sample], dtype=float)
        pred_lt = (p_lt >= 0.5).astype(int)
        pred_bs = (p_bs >= 0.5).astype(int)

        acc_lt = float(np.mean(pred_lt == y))
        acc_bs = float(np.mean(pred_bs == y))
        accs.append(acc_lt * 100.0)
        deltas.append((acc_lt - acc_bs) * 100.0)
        briers.append(float(np.mean((p_lt - y) ** 2)))
        auc = _safe_auc(y, p_lt)
        if auc is not None:
            aucs.append(auc)

    def ci95(vals: Sequence[float]) -> Optional[List[float]]:
        if not vals:
            return None
        return [round(float(np.percentile(vals, 2.5)), 4), round(float(np.percentile(vals, 97.5)), 4)]

    return {
        "n_clusters": len(codes),
        "n_boot": n_boot,
        "accuracy_pct_ci95": ci95(accs),
        "accuracy_delta_pp_ci95": ci95(deltas),
        "brier_ci95": ci95(briers),
        "auc_ci95": ci95(aucs),
    }


def evaluate_e3_records(
    rows: List[Dict],
    max_postcal_per_student: Optional[int] = None,
    n_boot: int = 1000,
    seed: int = 42,
) -> Dict:
    """Run sequential E3 predictive evaluation from chronological interaction dicts."""
    class_correct = 0
    class_total = 0
    stu_correct: Dict[str, int] = defaultdict(int)
    stu_total: Dict[str, int] = defaultdict(int)
    bkt_m: Dict[Tuple[str, str], float] = {}
    postcal_count: Dict[str, int] = defaultdict(int)

    eval_records: List[Dict] = []
    excluded_calibration = 0
    excluded_rapid = 0

    for row in rows:
        code = row["student_code"]
        kc = row["primary_kc"]
        diff = int(row.get("difficulty") or 2)
        y = int(row["response_result"])
        is_cal = bool(row["is_calibration"])
        is_rapid = bool(row["is_rapid_guess"])

        if is_rapid:
            excluded_rapid += 1
            continue

        # Strictly online prior predictions before updating on current outcome y
        p_base = (class_correct / class_total) if class_total > 0 else 0.5
        p_run = (stu_correct[code] / stu_total[code]) if stu_total[code] > 0 else 0.5
        p_diff = sigmoid(THETA_MAP.get(diff, 0.0))
        curr_bkt = bkt_m.get((code, kc), BKT_P_L0)
        p_bkt = _bkt_predict(curr_bkt)

        # Update sequential state for all valid (including calibration warm-up) items
        class_correct += y
        class_total += 1
        stu_correct[code] += y
        stu_total[code] += 1
        bkt_m[(code, kc)] = _bkt_update(curr_bkt, y)

        if is_cal:
            excluded_calibration += 1
            continue

        postcal_count[code] += 1
        if max_postcal_per_student is not None and postcal_count[code] > max_postcal_per_student:
            continue

        eval_records.append(
            {
                "student_code": code,
                "y_true": y,
                "p_logitrace": float(row["predicted_p"]),
                "p_base_rate": p_base,
                "p_running_accuracy": p_run,
                "p_difficulty_only": p_diff,
                "p_bkt_prior": p_bkt,
            }
        )

    if not eval_records:
        return {
            "status": "NO_DATA",
            "message": "Tidak ada observasi pasca-kalibrasi non-rapid-guess.",
            "excluded_calibration": excluded_calibration,
            "excluded_rapid_guess": excluded_rapid,
        }

    y_true = np.array([r["y_true"] for r in eval_records], dtype=int)
    model_keys = ["logitrace", "base_rate", "running_accuracy", "difficulty_only", "bkt_prior"]
    metrics: Dict[str, Dict] = {}
    preds_map: Dict[str, np.ndarray] = {}

    for key in model_keys:
        probs = np.array([r[f"p_{key}"] for r in eval_records], dtype=float)
        preds = (probs >= 0.5).astype(int)
        preds_map[key] = preds
        acc = float(np.mean(preds == y_true)) * 100.0
        brier = float(np.mean((probs - y_true) ** 2))
        auc = _safe_auc(y_true, probs)
        metrics[key] = {
            "accuracy_pct": round(acc, 2),
            "brier_score": round(brier, 4),
            "auc": None if auc is None else round(auc, 4),
        }

    proposal_baselines = ("base_rate", "running_accuracy", "difficulty_only")
    best_prop_key = max(proposal_baselines, key=lambda k: metrics[k]["accuracy_pct"])
    best_all_key = max(model_keys[1:], key=lambda k: metrics[k]["accuracy_pct"])

    delta_vs_prop = metrics["logitrace"]["accuracy_pct"] - metrics[best_prop_key]["accuracy_pct"]

    # Student-level paired accuracy comparison (cluster-independent unit = student)
    stu_eval: Dict[str, List[Dict]] = defaultdict(list)
    for r in eval_records:
        stu_eval[r["student_code"]].append(r)

    stu_lt_acc, stu_base_acc = [], []
    for code in sorted(stu_eval.keys()):
        recs = stu_eval[code]
        yt = np.array([x["y_true"] for x in recs])
        plt = np.array([x["p_logitrace"] >= 0.5 for x in recs], dtype=int)
        pbs = np.array([x[f"p_{best_prop_key}"] >= 0.5 for x in recs], dtype=int)
        stu_lt_acc.append(float(np.mean(plt == yt)) * 100.0)
        stu_base_acc.append(float(np.mean(pbs == yt)) * 100.0)

    stu_diffs = np.array(stu_lt_acc) - np.array(stu_base_acc)
    if len(stu_diffs) >= 2 and np.std(stu_diffs, ddof=1) > 0:
        t_stat, t_p = stats.ttest_rel(stu_lt_acc, stu_base_acc)
        w_stat, w_p = stats.wilcoxon(stu_diffs)
    else:
        t_stat, t_p, w_stat, w_p = 0.0, 1.0, 0.0, 1.0

    mcnemar_pooled = _mcnemar_test(y_true, preds_map["logitrace"], preds_map[best_prop_key])
    mcnemar_pooled["note"] = (
        "Uji McNemar pooled tidak mengoreksi korelasi dalam-siswa; jadikan uji level siswa "
        "dan cluster bootstrap 95% CI sebagai acuan inferensi utama."
    )

    ci_cluster = cluster_bootstrap_metrics(eval_records, best_prop_key, n_boot=n_boot, seed=seed)

    return {
        "evaluation": "E3: Akurasi Prediksi Pasca-Kalibrasi LogiTrace L3",
        "scope": "all_post_calibration" if max_postcal_per_student is None else f"max_{max_postcal_per_student}_post_cal",
        "n_students": len(stu_eval),
        "n_observations": len(eval_records),
        "excluded_calibration": excluded_calibration,
        "excluded_rapid_guess": excluded_rapid,
        "models": metrics,
        "best_proposal_baseline": best_prop_key,
        "best_all_baseline": best_all_key,
        "accuracy_advantage_vs_best_proposal_pp": round(delta_vs_prop, 2),
        "target_advantage_pp": 5.0,
        "student_level_paired_test": {
            "n_students": len(stu_eval),
            "mean_student_delta_pp": round(float(np.mean(stu_diffs)), 2),
            "paired_t_stat": round(float(t_stat), 4),
            "paired_t_p": round(float(t_p), 6),
            "wilcoxon_stat": round(float(w_stat), 4),
            "wilcoxon_p": round(float(w_p), 6),
        },
        "mcnemar_pooled_supplementary": mcnemar_pooled,
        "cluster_bootstrap_ci95": ci_cluster,
    }


def _to_markdown(res: Dict) -> str:
    if res.get("status") == "NO_DATA":
        return f"# Evaluasi E3\n\n{res['message']}\n"
    lines = [
        "# Hasil Evaluasi E3 — Akurasi Prediksi Pasca-Kalibrasi",
        "",
        f"- **Cakupan:** `{res['scope']}` (`n = {res['n_students']}` siswa, `{res['n_observations']}` prediksi valid)",
        f"- **Eksklusi:** {res['excluded_calibration']} kalibrasi, {res['excluded_rapid_guess']} tebakan cepat (RTE)",
        f"- **Keunggulan vs baseline proposal terbaik (`{res['best_proposal_baseline']}`):** "
        f"**{res['accuracy_advantage_vs_best_proposal_pp']:+.2f} poin %**",
        "",
        "## Perbandingan Model",
        "",
        "| Model | Akurasi (%) | Brier Score | AUC |",
        "|---|---:|---:|---:|",
    ]
    for name, m in res["models"].items():
        auc_s = f"{m['auc']:.4f}" if m["auc"] is not None else "—"
        lines.append(f"| `{name}` | {m['accuracy_pct']:.2f} | {m['brier_score']:.4f} | {auc_s} |")

    sp = res["student_level_paired_test"]
    mc = res["mcnemar_pooled_supplementary"]
    lines.extend([
        "",
        "## Uji Signifikansi & Cluster Bootstrap (Level Siswa)",
        "",
        f"- **Selisih rata-rata per siswa (`n={sp['n_students']}`):** {sp['mean_student_delta_pp']:+.2f} poin % "
        f"(Paired t *p* = {sp['paired_t_p']:.4f}; Wilcoxon *p* = {sp['wilcoxon_p']:.4f})",
        f"- **Cluster Bootstrap 95% CI:** `{res['cluster_bootstrap_ci95']}`",
        f"- **McNemar Pooled (Pelengkap):** b={mc['b']}, c={mc['c']}, χ²={mc['chi2']}, p={mc['p_value']} "
        f"— *{mc['note']}*",
    ])
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description="LogiTrace E3 Predictive Accuracy Evaluation")
    parser.add_argument("--db", default=os.path.join(ROOT, "logitrace.db"), help="Path to SQLite DB")
    parser.add_argument("--rombel", default="XI TKJ 1", help="Class name")
    parser.add_argument("--max-postcal", type=int, default=None, help="Optional cap per student (e.g. 14 for items 7-20)")
    parser.add_argument("--exclude", nargs="*", default=[], help="Student codes to exclude")
    parser.add_argument("--n-boot", type=int, default=1000, help="Bootstrap iterations")
    parser.add_argument("--out-dir", default=OUT_DIR, help="Output directory")
    args = parser.parse_args()

    rows = load_interactions_from_db(args.db, class_rombel=args.rombel, exclude=args.exclude)
    res = evaluate_e3_records(rows, max_postcal_per_student=args.max_postcal, n_boot=args.n_boot)

    os.makedirs(args.out_dir, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_path = os.path.join(args.out_dir, f"e3_predictive_{stamp}.json")
    md_path = os.path.join(args.out_dir, f"e3_predictive_{stamp}.md")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2, ensure_ascii=False)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(_to_markdown(res))

    print(json.dumps(res, indent=2, ensure_ascii=False))
    print(f"\nSaved: {json_path}\nSaved: {md_path}")


if __name__ == "__main__":
    main()
