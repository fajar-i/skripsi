"""
Unit tests for E1 (semantic mapping validity) and E4 (RAG reproducibility & guardrails).
"""

import json
import os
import sys

import pytest

EVALS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "evals"))
if EVALS not in sys.path:
    sys.path.insert(0, EVALS)

import e1_semantic_mapping as e1  # noqa: E402
import e4_rag_reliability as e4  # noqa: E402


def test_e1_kappa_metrics():
    assert e1.cohen_kappa(["A", "B", "A", "B"], ["A", "B", "A", "B"]) == pytest.approx(1.0)
    assert e1.cohen_kappa(["A", "A", "B", "B"], ["A", "B", "A", "B"]) == pytest.approx(0.0)
    assert e1.quadratic_weighted_kappa(["C1", "C2", "C4"], ["C1", "C2", "C4"], e1.BLOOM_ORDER) == pytest.approx(1.0)
    # Near-miss on ordinal scale has higher quadratic weighted kappa than unweighted kappa
    y_t = ["C1", "C2", "C3", "C4", "C5", "C2"]
    y_p = ["C2", "C2", "C4", "C4", "C5", "C3"]
    assert e1.quadratic_weighted_kappa(y_t, y_p, e1.BLOOM_ORDER) > e1.cohen_kappa(y_t, y_p)
    assert "hampir sempurna" in e1.landis_koch(0.95)
    assert "substansial" in e1.landis_koch(0.75)


def test_e1_evaluate_and_only_validated_filter(tmp_path):
    items = [
        {
            "id": "IT_1",
            "primary_kc": "V01",
            "indikator_id": "IND-V01.1",
            "jonassen_phase": "identifikasi_masalah",
            "bloom_level": "C2",
            "difficulty": 1,
            "label_status": "divalidasi_pakar",
        },
        {
            "id": "IT_2",
            "primary_kc": "V02",
            "indikator_id": "IND-V02.1",
            "jonassen_phase": "analisis_penyebab",
            "bloom_level": "C4",
            "difficulty": 2,
            "label_status": "draf_ai",
        },
    ]
    labels_doc = {
        "meta": {"provider": "deepseek", "model": "deepseek-chat", "updated_at": "2026-12-25"},
        "items": {
            "IT_1": {
                "label": {
                    "kc_id": "V01",
                    "indikator_id": "IND-V01.1",
                    "jonassen_phase": "identifikasi_masalah",
                    "bloom_level": "C2",
                    "difficulty": 1,
                }
            },
            "IT_2": {
                "label": {
                    "kc_id": "V02",
                    "indikator_id": "IND-V02.1",
                    "jonassen_phase": "analisis_penyebab",
                    "bloom_level": "C3",
                    "difficulty": 2,
                }
            },
        },
    }

    res_all = e1.evaluate_e1(items, labels_doc, only_validated=False)
    assert res_all["n_paired_items"] == 2
    assert res_all["dimensions"]["kc_id"]["cohen_kappa"] == pytest.approx(1.0)
    assert res_all["dimensions"]["bloom_level"]["exact_matches"] == 1
    assert len(res_all["dimensions"]["bloom_level"]["mismatches"]) == 1

    res_val = e1.evaluate_e1(items, labels_doc, only_validated=True)
    assert res_val["n_selected_items"] == 1
    assert res_val["n_paired_items"] == 1
    assert res_val["dimensions"]["bloom_level"]["accuracy"] == 1.0

    # CLI smoke test into tmp_path
    items_f = tmp_path / "items.json"
    labels_f = tmp_path / "labels.json"
    items_f.write_text(json.dumps(items), encoding="utf-8")
    labels_f.write_text(json.dumps(labels_doc), encoding="utf-8")
    rc = e1.main(["--items", str(items_f), "--labels", str(labels_f), "--out-dir", str(tmp_path / "out")])
    assert rc == 0
    md_files = list((tmp_path / "out").glob("e1_semantic_mapping_*.md"))
    assert len(md_files) == 1
    assert "Evaluasi E1" in md_files[0].read_text(encoding="utf-8")


def test_e4_offline_reliability_and_guardrails(tmp_path):
    res = e4.evaluate_e4(bank="voip")
    gc = res["guard_corpus"]
    assert gc["rag_hints_checked"] == 324
    assert gc["rag_hints_failed"] == 0
    assert gc["static_pairs_checked"] == 648
    assert gc["static_pairs_failed"] == 0

    ag = res["adversarial_guard"]
    assert ag["detection_rate_pct"] == 100.0
    assert ag["false_positives"] == []

    ps = res["pii_scrubber"]
    assert ps["redaction_rate_pct"] == 100.0
    assert ps["leaked"] == []

    bm = res["bm25_reproducibility"]
    assert bm["n_items"] == 9
    assert bm["consistency_pct"] == 100.0

    md = e4.render_markdown(res)
    assert "324/324" in md and "648/648" in md and "PASS" in md

    rc = e4.main(["--out-dir", str(tmp_path)])
    assert rc == 0
    assert len(list(tmp_path.glob("e4_rag_reliability_*.json"))) == 1
