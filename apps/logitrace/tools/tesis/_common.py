"""Shared frozen statistical helpers for LogiTrace thesis analysis scripts (KM-08 / KM-09)."""

import csv
import hashlib
import json
import math
import os
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Set, Tuple

import numpy as np
from scipy import stats

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TEST_JSON = os.path.join(ROOT, "data", "voip", "pre_post_test_voip.json")
KCS_JSON = os.path.join(ROOT, "data", "voip", "kcs_voip.json")

BOOT_SEED = 20270112
BOOT_RESAMPLES = 5000


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_test_items() -> Tuple[Dict[str, dict], Dict[str, dict]]:
    """Return (form_a_map, form_b_map) keyed by item_id."""
    data = json.load(open(TEST_JSON, encoding="utf-8"))
    return (
        {it["id"]: it for it in data["form_a"]},
        {it["id"]: it for it in data["form_b"]},
    )


def load_dropped_ids(keputusan_path: Optional[str]) -> Tuple[Set[str], Set[str]]:
    """Read KM-07 pre-test decision JSON and return (dropped_item_ids, dropped_pair_ids)."""
    if not keputusan_path:
        return set(), set()
    dec = json.load(open(keputusan_path, encoding="utf-8"))
    dropped_items: Set[str] = set()
    dropped_pairs: Set[str] = set()
    # Support both structures produced by tools/analisis_butir_prepost.py
    for key in ("gugur_item_ids", "butir_gugur", "dropped_items"):
        val = dec.get(key)
        if isinstance(val, list):
            for x in val:
                if isinstance(x, str):
                    dropped_items.add(x)
                elif isinstance(x, dict):
                    if x.get("item_id"):
                        dropped_items.add(x["item_id"])
                    if x.get("pair_id"):
                        dropped_pairs.add(x["pair_id"])
    keputusan = dec.get("keputusan") if isinstance(dec.get("keputusan"), dict) else {}
    for x in keputusan.get("digugurkan", []) or []:
        if isinstance(x, str):
            dropped_items.add(x)
        elif isinstance(x, dict):
            if x.get("item_id"):
                dropped_items.add(x["item_id"])
            if x.get("pair_id"):
                dropped_pairs.add(x["pair_id"])
    for p in dec.get("gugur_pair_ids", []) or keputusan.get("pasangan_gugur", []) or []:
        if isinstance(p, str):
            dropped_pairs.add(p)
    return dropped_items, dropped_pairs


def load_test_csv(
    csv_path: str,
    dropped_items: Optional[Set[str]] = None,
    dropped_pairs: Optional[Set[str]] = None,
    exclude_students: Optional[Set[str]] = None,
) -> Dict[str, List[dict]]:
    """Load pre/post test CSV grouped by student_code, tagging dropped items."""
    dropped_items = dropped_items or set()
    dropped_pairs = dropped_pairs or set()
    exclude_students = exclude_students or set()
    by_student: Dict[str, List[dict]] = {}
    with open(csv_path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            code = (row.get("student_code") or "").strip()
            if not code or code in exclude_students:
                continue
            item_id = (row.get("item_id") or "").strip()
            pair_id = (row.get("pair_id") or "").strip()
            is_nedv = str(row.get("is_nedv", "0")).strip() in ("1", "True", "true")
            if (not is_nedv) and (item_id in dropped_items or (pair_id and pair_id in dropped_pairs)):
                continue
            raw_conf = (row.get("confidence") or "").strip()
            conf = int(raw_conf) if raw_conf.isdigit() and 1 <= int(raw_conf) <= 4 else None
            by_student.setdefault(code, []).append({
                "item_id": item_id,
                "pair_id": pair_id,
                "phase": (row.get("phase") or "").strip(),
                "is_nedv": is_nedv,
                "score": int(row["score"]),
                "tier1_correct": str(row.get("tier1_correct", "0")).strip() in ("1", "True", "true"),
                "tier2_correct": str(row.get("tier2_correct", "0")).strip() in ("1", "True", "true"),
                "confidence": conf,
            })
    return by_student


def cohens_dz(pre: Sequence[float], post: Sequence[float]) -> Optional[float]:
    arr = np.asarray(post, dtype=float) - np.asarray(pre, dtype=float)
    if arr.size < 2:
        return None
    sd = float(np.std(arr, ddof=1))
    if sd == 0.0:
        return None
    return float(np.mean(arr) / sd)


def bootstrap_ci(
    stat_fn: Callable[[np.ndarray], Optional[float]],
    n: int,
    n_resamples: int = BOOT_RESAMPLES,
    seed: int = BOOT_SEED,
    alpha: float = 0.05,
) -> Tuple[Optional[float], Optional[float]]:
    """Deterministic percentile bootstrap CI over student indices 0..n-1."""
    if n < 2:
        return None, None
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(n_resamples):
        idx = rng.integers(0, n, size=n)
        v = stat_fn(idx)
        if v is not None and math.isfinite(v):
            vals.append(v)
    if len(vals) < max(50, n_resamples // 10):
        return None, None
    lo, hi = np.percentile(vals, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    return round(float(lo), 4), round(float(hi), 4)


def paired_summary(pre: Sequence[float], post: Sequence[float], seed: int = BOOT_SEED) -> dict:
    """Paired pre-post summary: mean/SD, diff, paired t, Wilcoxon, Cohen's dz + 95% bootstrap CI."""
    a = np.asarray(pre, dtype=float)
    b = np.asarray(post, dtype=float)
    n = int(a.size)
    if n == 0:
        return {"n": 0}
    diff = b - a
    mean_diff = float(np.mean(diff))
    sd_diff = float(np.std(diff, ddof=1)) if n > 1 else None
    dz = cohens_dz(a, b)
    t_stat, t_p = (None, None)
    if n >= 2 and sd_diff and sd_diff > 0:
        tr = stats.ttest_rel(b, a)
        t_stat, t_p = round(float(tr.statistic), 4), round(float(tr.pvalue), 6)
    w_stat, w_p = (None, None)
    nz = diff[diff != 0]
    if nz.size >= 1:
        try:
            wr = stats.wilcoxon(b, a, zero_method="wilcox")
            w_stat, w_p = round(float(wr.statistic), 4), round(float(wr.pvalue), 6)
        except ValueError:
            pass
    diff_lo, diff_hi = bootstrap_ci(lambda idx: float(np.mean(diff[idx])), n, seed=seed)
    dz_lo, dz_hi = bootstrap_ci(lambda idx: cohens_dz(a[idx], b[idx]), n, seed=seed + 1)
    return {
        "n": n,
        "pre_mean": round(float(np.mean(a)), 4),
        "pre_sd": round(float(np.std(a, ddof=1)), 4) if n > 1 else None,
        "post_mean": round(float(np.mean(b)), 4),
        "post_sd": round(float(np.std(b, ddof=1)), 4) if n > 1 else None,
        "mean_diff": round(mean_diff, 4),
        "sd_diff": round(sd_diff, 4) if sd_diff is not None else None,
        "diff_ci95": [diff_lo, diff_hi],
        "t_stat": t_stat,
        "t_p": t_p,
        "wilcoxon_stat": w_stat,
        "wilcoxon_p": w_p,
        "cohens_dz": round(dz, 4) if dz is not None else None,
        "dz_ci95": [dz_lo, dz_hi],
    }


def icc_two_way(matrix: np.ndarray) -> dict:
    """Shrout & Fleiss (1979) ICC(2,1) (absolute agreement) and ICC(C,1) (consistency).

    matrix shape: (n_targets, k_raters), finite floats, n >= 2, k >= 2.
    """
    x = np.asarray(matrix, dtype=float)
    n, k = x.shape
    if n < 2 or k < 2:
        return {"n": n, "k": k, "icc_2_1": None, "icc_c_1": None}
    grand = float(np.mean(x))
    row_means = np.mean(x, axis=1)
    col_means = np.mean(x, axis=0)
    ss_r = k * float(np.sum((row_means - grand) ** 2))
    ss_c = n * float(np.sum((col_means - grand) ** 2))
    ss_t = float(np.sum((x - grand) ** 2))
    ss_e = ss_t - ss_r - ss_c
    ms_r = ss_r / (n - 1)
    ms_c = ss_c / (k - 1)
    ms_e = ss_e / ((n - 1) * (k - 1))
    denom_a = ms_r + (k - 1) * ms_e + k * (ms_c - ms_e) / n
    denom_c = ms_r + (k - 1) * ms_e
    icc_a = (ms_r - ms_e) / denom_a if denom_a > 0 else None
    icc_c = (ms_r - ms_e) / denom_c if denom_c > 0 else None
    return {
        "n": int(n),
        "k": int(k),
        "icc_2_1": round(float(icc_a), 4) if icc_a is not None else None,
        "icc_c_1": round(float(icc_c), 4) if icc_c is not None else None,
    }


def safe_corr(x: Sequence[float], y: Sequence[float], seed: int = BOOT_SEED, n_resamples: int = BOOT_RESAMPLES) -> dict:
    """Pearson r and Spearman rho with vectorized bootstrap 95% CI; handles zero variance."""
    a = np.asarray(x, dtype=float)
    b = np.asarray(y, dtype=float)
    n = int(a.size)
    if n < 3 or np.std(a) == 0 or np.std(b) == 0:
        return {"n": n, "pearson_r": None, "pearson_p": None, "spearman_rho": None, "spearman_p": None,
                "spearman_ci95": [None, None]}
    pr = stats.pearsonr(a, b)
    sr = stats.spearmanr(a, b)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(n_resamples, n))
    ra = stats.rankdata(a[idx], axis=1)
    rb = stats.rankdata(b[idx], axis=1)
    ra -= ra.mean(axis=1, keepdims=True)
    rb -= rb.mean(axis=1, keepdims=True)
    denom = np.sqrt(np.sum(ra * ra, axis=1) * np.sum(rb * rb, axis=1))
    valid = denom > 0
    if int(np.sum(valid)) >= max(50, n_resamples // 10):
        rhos = np.sum(ra[valid] * rb[valid], axis=1) / denom[valid]
        lo_v, hi_v = np.percentile(rhos, [2.5, 97.5])
        lo, hi = round(float(lo_v), 4), round(float(hi_v), 4)
    else:
        lo, hi = None, None
    return {
        "n": n,
        "pearson_r": round(float(pr.statistic), 4),
        "pearson_p": round(float(pr.pvalue), 6),
        "spearman_rho": round(float(sr.statistic), 4),
        "spearman_p": round(float(sr.pvalue), 6),
        "spearman_ci95": [lo, hi],
    }
