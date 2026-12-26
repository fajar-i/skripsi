"""
LogiTrace E1 — Semantic Mapping Validity Evaluation (RAG Labels vs. Expert Consensus).

Evaluates agreement between offline RAG-generated item labels (`data/voip/rag/labels_rag_voip.json`)
and reference/expert-validated labels (`data/voip/items_voip.json`) across five dimensions:
  - kc_id            (nominal; Cohen's kappa, target >= 0.60)
  - indikator_id     (nominal; Cohen's kappa, target >= 0.60)
  - jonassen_phase   (nominal; Cohen's kappa)
  - bloom_level      (ordinal C1-C6; unweighted + quadratic weighted kappa)
  - difficulty       (ordinal 1-3; unweighted + quadratic weighted kappa)

Reports per-dimension exact agreement %, Cohen's kappa, Landis-Koch category, confusion matrix,
mismatched item list, and stale-label status (when items were revised after RAG generation).

Usage (from apps/logitrace):
    python evals/e1_semantic_mapping.py
    python evals/e1_semantic_mapping.py --only-validated   # restrict to label_status == 'divalidasi_pakar'
"""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ITEMS = ROOT / "data" / "voip" / "items_voip.json"
DEFAULT_LABELS = ROOT / "data" / "voip" / "rag" / "labels_rag_voip.json"
OUT_DIR = Path(__file__).resolve().parent / "results"

BLOOM_ORDER = ["C1", "C2", "C3", "C4", "C5", "C6"]
DIFF_ORDER = ["1", "2", "3"]
TARGET_KAPPA = 0.60


def cohen_kappa(y_true: Sequence[str], y_pred: Sequence[str]) -> Optional[float]:
    """Unweighted Cohen's kappa for nominal labels."""
    n = len(y_true)
    if n == 0 or len(y_pred) != n:
        return None
    po = sum(1 for a, b in zip(y_true, y_pred) if a == b) / n
    c_true = Counter(y_true)
    c_pred = Counter(y_pred)
    labels = set(c_true) | set(c_pred)
    pe = sum((c_true[k] / n) * (c_pred[k] / n) for k in labels)
    if abs(1.0 - pe) < 1e-12:
        return 1.0 if abs(1.0 - po) < 1e-12 else 0.0
    return (po - pe) / (1.0 - pe)


def quadratic_weighted_kappa(
    y_true: Sequence[str],
    y_pred: Sequence[str],
    order: Sequence[str],
) -> Optional[float]:
    """Quadratic weighted Cohen's kappa for ordered categories (e.g., Bloom C1-C6, difficulty 1-3)."""
    idx = {lbl: i for i, lbl in enumerate(order)}
    pairs = [(idx[a], idx[b]) for a, b in zip(y_true, y_pred) if a in idx and b in idx]
    n = len(pairs)
    m = len(order)
    if n == 0 or m < 2:
        return None
    obs = [[0.0] * m for _ in range(m)]
    r_sum = [0.0] * m
    c_sum = [0.0] * m
    for i, j in pairs:
        obs[i][j] += 1.0
        r_sum[i] += 1.0
        c_sum[j] += 1.0
    denom = float((m - 1) ** 2)
    o_w = 0.0
    e_w = 0.0
    for i in range(m):
        for j in range(m):
            w = ((i - j) ** 2) / denom
            o_w += w * (obs[i][j] / n)
            e_w += w * ((r_sum[i] / n) * (c_sum[j] / n))
    if abs(e_w) < 1e-12:
        return 1.0 if abs(o_w) < 1e-12 else 0.0
    return 1.0 - (o_w / e_w)


def landis_koch(kappa: Optional[float]) -> str:
    if kappa is None:
        return "tidak terdefinisi"
    if kappa < 0:
        return "buruk (< 0)"
    if kappa <= 0.20:
        return "sangat rendah (slight)"
    if kappa <= 0.40:
        return "cukup (fair)"
    if kappa <= 0.60:
        return "sedang (moderate)"
    if kappa <= 0.80:
        return "substansial (substantial)"
    return "hampir sempurna (almost perfect)"


def confusion_matrix_dict(y_true: Sequence[str], y_pred: Sequence[str]) -> Dict[str, Dict[str, int]]:
    cm: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for a, b in zip(y_true, y_pred):
        cm[str(a)][str(b)] += 1
    return {k: dict(sorted(v.items())) for k, v in sorted(cm.items())}


def evaluate_e1(
    items: List[Dict[str, Any]],
    labels_doc: Dict[str, Any],
    only_validated: bool = False,
) -> Dict[str, Any]:
    """Compare RAG labels against item bank reference/expert labels."""
    rag_items = labels_doc.get("items", {})
    status_counts = Counter(it.get("label_status", "unknown") for it in items)

    if only_validated:
        selected = [it for it in items if it.get("label_status") == "divalidasi_pakar"]
    else:
        selected = list(items)

    dimensions: List[Tuple[str, str, str, Optional[List[str]]]] = [
        ("kc_id", "primary_kc", "kc_id", None),
        ("indikator_id", "indikator_id", "indikator_id", None),
        ("jonassen_phase", "jonassen_phase", "jonassen_phase", None),
        ("bloom_level", "bloom_level", "bloom_level", BLOOM_ORDER),
        ("difficulty", "difficulty", "difficulty", DIFF_ORDER),
    ]

    dim_results: Dict[str, Any] = {}
    paired_ids: List[str] = []
    missing_rag_ids: List[str] = []
    for it in selected:
        iid = it["id"]
        rec = rag_items.get(iid)
        if not rec or not rec.get("label"):
            missing_rag_ids.append(iid)
        else:
            paired_ids.append(iid)

    items_by_id = {it["id"]: it for it in selected}
    for dim_name, ref_key, pred_key, order in dimensions:
        y_true: List[str] = []
        y_pred: List[str] = []
        mismatches: List[Dict[str, Any]] = []
        for iid in paired_ids:
            ref_val = str(items_by_id[iid].get(ref_key, "")).strip()
            pred_val = str(rag_items[iid]["label"].get(pred_key, "")).strip()
            y_true.append(ref_val)
            y_pred.append(pred_val)
            if ref_val != pred_val:
                mismatches.append({"item_id": iid, "reference": ref_val, "rag_predicted": pred_val})

        n = len(y_true)
        exact = sum(1 for a, b in zip(y_true, y_pred) if a == b)
        acc = round(exact / n, 4) if n else None
        k_val = cohen_kappa(y_true, y_pred)
        qw_val = quadratic_weighted_kappa(y_true, y_pred, order) if order else None

        dim_results[dim_name] = {
            "n": n,
            "exact_matches": exact,
            "accuracy": acc,
            "cohen_kappa": None if k_val is None else round(k_val, 4),
            "quadratic_weighted_kappa": None if qw_val is None else round(qw_val, 4),
            "interpretation": landis_koch(k_val),
            "meets_target_060": (k_val is not None and k_val >= TARGET_KAPPA),
            "confusion_matrix": confusion_matrix_dict(y_true, y_pred),
            "mismatches": mismatches,
        }

    return {
        "evaluation": "E1_semantic_mapping",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "only_validated": only_validated,
        "reference_status_counts": dict(status_counts),
        "rag_meta": labels_doc.get("meta", {}),
        "n_selected_items": len(selected),
        "n_paired_items": len(paired_ids),
        "missing_rag_ids": missing_rag_ids,
        "target_kappa": TARGET_KAPPA,
        "dimensions": dim_results,
    }


def render_markdown(res: Dict[str, Any]) -> str:
    lines = [
        "# Evaluasi E1 — Validitas Pemetaan Semantik Pipeline RAG",
        "",
        f"- **Waktu evaluasi:** `{res['generated_at']}`",
        f"- **Model RAG:** `{res['rag_meta'].get('provider', '?')}` / `{res['rag_meta'].get('model', '?')}` "
        f"(diperbarui: `{res['rag_meta'].get('updated_at', '?')}`)",
        f"- **Cakupan:** `{res['n_paired_items']}` / `{res['n_selected_items']}` butir "
        f"(status referensi: `{res['reference_status_counts']}`)",
        "",
        "| Dimensi | n | Akurasi | Cohen's κ | Weighted κ | Interpretasi | Target ≥ 0,60 |",
        "|---|---:|---:|---:|---:|---|:---:|",
    ]
    for dim, d in res["dimensions"].items():
        acc_s = "–" if d["accuracy"] is None else f"{d['accuracy'] * 100:.1f}%"
        k_s = "–" if d["cohen_kappa"] is None else f"{d['cohen_kappa']:.4f}"
        qw_s = "–" if d["quadratic_weighted_kappa"] is None else f"{d['quadratic_weighted_kappa']:.4f}"
        ok_s = "YA" if d["meets_target_060"] else "BELUM"
        lines.append(f"| `{dim}` | {d['n']} | {acc_s} | {k_s} | {qw_s} | {d['interpretation']} | {ok_s} |")

    if res["reference_status_counts"].get("divalidasi_pakar", 0) == 0:
        lines += [
            "",
            "> **Catatan:** Seluruh butir referensi masih berstatus draf (`draf_ai`). "
            "Setelah telaah pakar P1 & P2 selesai (`aiken_v.py --mark`), jalankan ulang "
            "`python tools/rag_pregenerate.py --task labels --overwrite` lalu jalankan kembali "
            "`python evals/e1_semantic_mapping.py --only-validated` untuk angka E1 final.",
        ]
    return "\n".join(lines) + "\n"


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--items", type=Path, default=DEFAULT_ITEMS)
    ap.add_argument("--labels", type=Path, default=DEFAULT_LABELS)
    ap.add_argument("--only-validated", action="store_true")
    ap.add_argument("--out-dir", type=Path, default=OUT_DIR)
    args = ap.parse_args(argv)

    items = json.loads(args.items.read_text(encoding="utf-8"))
    labels_doc = json.loads(args.labels.read_text(encoding="utf-8"))
    res = evaluate_e1(items, labels_doc, only_validated=args.only_validated)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base = args.out_dir / f"e1_semantic_mapping_{stamp}"
    base.with_suffix(".json").write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    base.with_suffix(".md").write_text(render_markdown(res), encoding="utf-8")

    for dim, d in res["dimensions"].items():
        print(f"{dim:16s} n={d['n']:3d} acc={d['accuracy']} kappa={d['cohen_kappa']} "
              f"qw_kappa={d['quadratic_weighted_kappa']} target={d['meets_target_060']}")
    print(f"Saved: {base}.json & {base}.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
