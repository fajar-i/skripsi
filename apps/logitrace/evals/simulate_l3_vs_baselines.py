"""LogiTrace In-Silico Simulation: L3 Engine vs. BKT, Elo, and Heuristic Baselines.

Generates N synthetic vocational students aligned with the real VoIP 9-KC DAG,
108-item bank (including 6 calibration items), 4 weekly sessions (7-day spacing),
and 4-option guessing/slip noise. Evaluates:
  1. Post-calibration one-step-ahead prediction (Accuracy, Brier Score, ROC-AUC, Log-Loss)
     against standard 4-parameter BKT, Elo, difficulty-only, and running base rate.
  2. Latent KC mastery recovery (Pearson r and MAE vs. synthetic ground truth).
  3. Structural safeguards (ablation): weekly 7-day decay DAG re-lock rate
     (before vs. after hysteresis) and premature V09 capstone exposure on weak
     students (old unanswered fallback vs. progressive DAG barrier), plus honest
     diagnostics (tutor false-positive rate under guessing & Guttman asymmetry).

Usage:
    cd apps/logitrace
    python evals/simulate_l3_vs_baselines.py [--students 200] [--seed 2027]
"""

import argparse
import json
import math
import os
import random
import statistics
import sys
from datetime import datetime, timezone
from typing import Dict, List, Set

import numpy as np
from sklearn.metrics import roc_auc_score

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from backend.app import content_bank  # noqa: E402
from backend.app.engine.calibration import (  # noqa: E402
    CALIBRATION_TOTAL_ITEMS,
    INITIAL_PRIOR_M,
    CalibrationItem,
    CalibrationManager,
)
from backend.app.engine.cognitive import (  # noqa: E402
    THETA_MAP,
    apply_temporal_decay,
    calculate_predicted_p,
    logit,
    sigmoid,
    update_mastery,
)
from backend.app.engine.zpd_selector import ItemCandidate, ZPDSelector  # noqa: E402
from evals.e3_predictive_accuracy import (  # noqa: E402
    BKT_P_G,
    BKT_P_L0,
    BKT_P_S,
    _bkt_predict,
    _bkt_update,
)

OUT_DIR = os.path.join(HERE, "results")

ELO_PRIOR_LOGIT = logit(INITIAL_PRIOR_M)
ELO_K = 0.50


def _clip(p: float) -> float:
    return min(max(float(p), 1e-6), 1.0 - 1e-6)


def _metrics(y_true: List[int], probs: List[float]) -> Dict[str, float]:
    y = np.asarray(y_true, dtype=float)
    p = np.asarray([_clip(v) for v in probs], dtype=float)
    acc = float(np.mean((p >= 0.5).astype(float) == y))
    brier = float(np.mean((p - y) ** 2))
    logloss = float(-np.mean(y * np.log(p) + (1.0 - y) * np.log(1.0 - p)))
    auc = float(roc_auc_score(y, p)) if len(set(y_true)) > 1 else 0.5
    return {
        "accuracy": round(acc, 4),
        "brier": round(brier, 4),
        "log_loss": round(logloss, 4),
        "roc_auc": round(auc, 4),
    }


def _old_select_without_fixes(
    selector: ZPDSelector,
    candidates: List[ItemCandidate],
    student_mastery: Dict[str, float],
    answered_item_ids: Set[str],
    last_kc_id: str | None,
    session_answered_ids: Set[str],
) -> ItemCandidate | None:
    """Reproduces the pre-fix ZPD selector (no hysteresis + `eligible = unanswered` fallback)."""
    unanswered = [
        it for it in candidates
        if it.id not in answered_item_ids and not it.is_calibration
    ]
    if not unanswered:
        return None
    eligible = [
        it for it in unanswered
        if all(student_mastery.get(p, 0.25) >= 0.60 for p in selector.prerequisites.get(it.primary_kc, set()))
    ]
    if not eligible:
        eligible = unanswered
    touched_kcs = {it.primary_kc for it in candidates if it.id in session_answered_ids}
    zpd = []
    for it in eligible:
        p_hat = calculate_predicted_p(student_mastery.get(it.primary_kc, 0.25), it.difficulty)
        if 0.60 <= p_hat <= 0.85:
            zpd.append((selector.calculate_penalty_score(p_hat, it.primary_kc, last_kc_id, touched_kcs), it))
    if zpd:
        zpd.sort(key=lambda x: x[0])
        return zpd[0][1]
    relaxed = [
        (
            selector.calculate_penalty_score(
                calculate_predicted_p(student_mastery.get(it.primary_kc, 0.25), it.difficulty),
                it.primary_kc,
                last_kc_id,
                touched_kcs,
            ),
            it,
        )
        for it in eligible
    ]
    relaxed.sort(key=lambda x: x[0])
    return relaxed[0][1]


def run_simulation(
    n_students: int = 200,
    n_sessions: int = 4,
    items_per_session: int = 8,
    session_gap_days: float = 7.0,
    seed: int = 2027,
) -> Dict:
    rng = random.Random(seed)
    np_rng = np.random.default_rng(seed)

    dag = content_bank.load_dag("voip")
    items = content_bank.load_items("voip")
    kc_ids = content_bank.kc_ids("voip")
    selector = ZPDSelector(dag["edges"])
    cal_mgr = CalibrationManager(kc_ids)

    candidates = [
        ItemCandidate(
            id=it["id"],
            primary_kc=it["primary_kc"],
            difficulty=it["difficulty"],
            is_calibration=bool(it["is_calibration"]),
        )
        for it in items
    ]
    cal_candidates = [
        CalibrationItem(id=it["id"], primary_kc=it["primary_kc"], difficulty=it["difficulty"], is_calibration=True)
        for it in items
        if it.get("is_calibration")
    ]
    item_by_id = {it["id"]: it for it in items}
    topo_kcs = sorted(kc_ids, key=lambda k: selector.kc_depth.get(k, 0))

    y_all: List[int] = []
    probs: Dict[str, List[float]] = {
        "logitrace_l3": [],
        "bkt_prior": [],
        "elo_adaptive": [],
        "difficulty_only": [],
        "class_base_rate": [],
    }
    true_m_pairs, l3_m_pairs, bkt_m_pairs, elo_m_pairs = [], [], [], []

    # Diagnostic counters
    relock_candidates = 0
    relocked_without_hyst = 0
    relocked_with_hyst = 0
    tutor_eligible_checks = 0
    tutor_false_positives = 0

    # Struggling-cohort premature V09 check (students with latent theta <= -0.75)
    weak_students = 0
    weak_v09_old = 0
    weak_v09_new = 0

    total_correct_seen = 0
    total_obs_seen = 0

    for _ in range(n_students):
        aptitude = float(np_rng.normal(0.0, 1.0))
        latent_z: Dict[str, float] = {}
        for kc in topo_kcs:
            parents = selector.prerequisites.get(kc, set())
            parent_mean = statistics.fmean(latent_z[p] for p in parents) if parents else aptitude
            latent_z[kc] = 0.65 * parent_mean + 0.35 * aptitude + float(np_rng.normal(0.0, 0.55))

        raw_m = cal_mgr.initialize_student_mastery()
        bkt_l = {kc: BKT_P_L0 for kc in kc_ids}
        elo_theta = {kc: ELO_PRIOR_LOGIT for kc in kc_ids}

        answered_ids: Set[str] = set()
        answered_cal_ids: Set[str] = set()
        last_kc: str | None = None

        # Parallel shadow trajectory on identical weak students to compare fallback rule (ii)
        is_weak = aptitude <= -0.75
        if is_weak:
            weak_students += 1
        old_raw_m = cal_mgr.initialize_student_mastery()
        old_answered: Set[str] = set()
        old_last_kc: str | None = None

        for sess_idx in range(n_sessions):
            session_answered: Set[str] = set()
            old_session_answered: Set[str] = set()
            days_elapsed = session_gap_days if sess_idx > 0 else 0.0

            # Read-time decayed mastery entering the weekly session
            decayed_m = {
                kc: apply_temporal_decay(raw_m[kc], days_elapsed) for kc in kc_ids
            }
            old_decayed_m = {
                kc: apply_temporal_decay(old_raw_m[kc], days_elapsed) for kc in kc_ids
            }
            if sess_idx > 0:
                for kc in kc_ids:
                    if raw_m[kc] >= 0.60:
                        relock_candidates += 1
                        if decayed_m[kc] < 0.60:
                            relocked_without_hyst += 1
                        if not (decayed_m[kc] >= 0.60 or (raw_m[kc] >= 0.60 and decayed_m[kc] >= 0.50)):
                            relocked_with_hyst += 1

            # Mild weekly growth across practicing sessions
            true_m = {
                kc: sigmoid(latent_z[kc] + 0.25 * sess_idx) for kc in kc_ids
            }

            for _step in range(items_per_session):
                # Item selection (calibration first once across all sessions, then adaptive ZPD)
                chosen_id: str | None = None
                is_cal = len(answered_cal_ids) < CALIBRATION_TOTAL_ITEMS
                if is_cal:
                    cal_it = cal_mgr.get_next_calibration_item(cal_candidates, answered_cal_ids)
                    if cal_it:
                        chosen_id = cal_it.id
                if chosen_id is None:
                    cand = selector.select_next_item(
                        candidates,
                        decayed_m,
                        answered_ids,
                        last_kc_id=last_kc,
                        allow_relaxation=True,
                        session_answered_item_ids=session_answered,
                        persisted_mastery=raw_m,
                    )
                    if cand is None:
                        break
                    chosen_id = cand.id

                it = item_by_id[chosen_id]
                kc = it["primary_kc"]
                diff = it["difficulty"]

                # Simulate realistic 4-option MC student response (guess=0.25, slip=0.10)
                p_irt = sigmoid(logit(true_m[kc]) + THETA_MAP[diff])
                p_true = 0.25 + (1.0 - 0.25 - 0.10) * p_irt
                y = 1 if rng.random() < p_true else 0
                used_hint = (not is_cal) and (rng.random() < (0.35 if p_true < 0.55 else 0.10))

                # Evaluate post-calibration predictions BEFORE updating on this interaction
                if not is_cal:
                    p_l3 = calculate_predicted_p(decayed_m[kc], diff)
                    p_bkt = _bkt_predict(bkt_l[kc])
                    p_elo = sigmoid(elo_theta[kc] + THETA_MAP[diff])
                    p_diff = sigmoid(THETA_MAP[diff])
                    p_base = (total_correct_seen / total_obs_seen) if total_obs_seen > 0 else 0.5

                    y_all.append(y)
                    probs["logitrace_l3"].append(p_l3)
                    probs["bkt_prior"].append(p_bkt)
                    probs["elo_adaptive"].append(p_elo)
                    probs["difficulty_only"].append(p_diff)
                    probs["class_base_rate"].append(p_base)

                # Track running class base rate cleanly (causal, no future leak)
                total_obs_seen += 1
                total_correct_seen += y

                # Update all models online
                new_m = update_mastery(decayed_m[kc], y, diff, used_hint=used_hint)
                decayed_m[kc] = new_m
                raw_m[kc] = new_m
                bkt_l[kc] = _bkt_update(bkt_l[kc], y)
                elo_p = sigmoid(elo_theta[kc] + THETA_MAP[diff])
                elo_theta[kc] += ELO_K * (y - elo_p)

                answered_ids.add(chosen_id)
                session_answered.add(chosen_id)
                if is_cal:
                    answered_cal_ids.add(chosen_id)
                last_kc = kc

                # Track premature V09 diagnostic on weak students (comparing old vs new selector on same responses)
                if is_weak:
                    if is_cal:
                        old_cand_id = chosen_id
                    else:
                        old_cand = _old_select_without_fixes(
                            selector, candidates, old_decayed_m, old_answered, old_last_kc, old_session_answered
                        )
                        old_cand_id = old_cand.id if old_cand else chosen_id
                        if item_by_id[old_cand_id]["primary_kc"] == "VOIP_TROUBLESHOOT" and not all(
                            old_raw_m[p] >= 0.60 for p in selector.prerequisites["VOIP_TROUBLESHOOT"]
                        ):
                            weak_v09_old += 1
                        if kc == "VOIP_TROUBLESHOOT" and not selector.are_prerequisites_met(
                            "VOIP_TROUBLESHOOT", decayed_m, raw_m
                        ):
                            weak_v09_new += 1

                    o_it = item_by_id[old_cand_id]
                    o_kc = o_it["primary_kc"]
                    o_diff = o_it["difficulty"]
                    o_p = 0.25 + 0.65 * sigmoid(logit(true_m[o_kc]) + THETA_MAP[o_diff])
                    o_y = y if old_cand_id == chosen_id else (1 if rng.random() < o_p else 0)
                    o_new = update_mastery(old_decayed_m[o_kc], o_y, o_diff, used_hint=False)
                    old_decayed_m[o_kc] = o_new
                    old_raw_m[o_kc] = o_new
                    old_answered.add(old_cand_id)
                    old_session_answered.add(old_cand_id)
                    old_last_kc = o_kc

            # Record end-of-last-session latent recovery and false-positive tutor eligibility
            if sess_idx == n_sessions - 1:
                for kc in kc_ids:
                    if any(item_by_id[iid]["primary_kc"] == kc for iid in answered_ids):
                        true_m_pairs.append(true_m[kc])
                        l3_m_pairs.append(raw_m[kc])
                        bkt_m_pairs.append(bkt_l[kc])
                        elo_m_pairs.append(sigmoid(elo_theta[kc]))
                        tutor_eligible_checks += 1
                        if raw_m[kc] >= 0.70 and true_m[kc] < 0.45:
                            tutor_false_positives += 1

    def _recovery(pred: List[float]) -> Dict[str, float]:
        t = np.asarray(true_m_pairs)
        p = np.asarray(pred)
        r = float(np.corrcoef(t, p)[0, 1]) if len(t) > 1 else 0.0
        mae = float(np.mean(np.abs(t - p)))
        return {"pearson_r": round(r, 4), "mae": round(mae, 4), "n_kc_obs": len(pred)}

    return {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "config": {
            "n_students": n_students,
            "n_sessions": n_sessions,
            "items_per_session": items_per_session,
            "session_gap_days": session_gap_days,
            "seed": seed,
            "item_bank": "voip_108",
            "guess_prob": 0.25,
            "slip_prob": 0.10,
            "elo_k": ELO_K,
            "bkt_priors": {"L0": BKT_P_L0, "T": 0.15, "G": BKT_P_G, "S": BKT_P_S},
        },
        "n_post_calibration_predictions": len(y_all),
        "positive_rate": round(sum(y_all) / len(y_all), 4),
        "predictive_metrics": {name: _metrics(y_all, p) for name, p in probs.items()},
        "latent_mastery_recovery": {
            "logitrace_l3": _recovery(l3_m_pairs),
            "bkt_prior": _recovery(bkt_m_pairs),
            "elo_adaptive": _recovery(elo_m_pairs),
        },
        "ablation_and_bounds": {
            "weekly_7day_relock": {
                "eligible_parent_checks": relock_candidates,
                "relocked_without_hysteresis": relocked_without_hyst,
                "relocked_with_hysteresis": relocked_with_hyst,
                "relock_rate_without": round(relocked_without_hyst / max(1, relock_candidates), 4),
                "relock_rate_with": round(relocked_with_hyst / max(1, relock_candidates), 4),
            },
            "premature_capstone_v09_weak_cohort": {
                "weak_students": weak_students,
                "v09_exposures_old_fallback": weak_v09_old,
                "v09_exposures_progressive_barrier": weak_v09_new,
            },
            "tutor_overpromotion_under_guessing": {
                "measured_kc_states": tutor_eligible_checks,
                "false_positives_m_ge_070_true_lt_045": tutor_false_positives,
                "false_positive_rate": round(tutor_false_positives / max(1, tutor_eligible_checks), 4),
            },
            "guttman_2step_boundary": {
                "easy_ok_then_hard_fail": round(update_mastery(update_mastery(0.25, 1, 1), 0, 3), 5),
                "easy_fail_then_hard_ok": round(update_mastery(update_mastery(0.25, 0, 1), 1, 3), 5),
            },
        },
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--students", type=int, default=200)
    ap.add_argument("--seed", type=int, default=2027)
    args = ap.parse_args()

    res = run_simulation(n_students=args.students, seed=args.seed)
    os.makedirs(OUT_DIR, exist_ok=True)
    out_path = os.path.join(OUT_DIR, "sim_l3_vs_baselines.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2)
    print(f"Wrote {out_path}")
    print(json.dumps({
        "n_obs": res["n_post_calibration_predictions"],
        "predictive": res["predictive_metrics"],
        "recovery": res["latent_mastery_recovery"],
        "ablation": res["ablation_and_bounds"],
    }, indent=2))


if __name__ == "__main__":
    main()
