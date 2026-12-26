"""Tests for 2-rater Aiken's V ('1 dosen 1 guru') and E2 stratified subsample + ICC(2,1)."""

import json
import sys
from pathlib import Path

import numpy as np
import pytest
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "evals"))

import aiken_v  # noqa: E402
import build_lembar_validasi as lembar  # noqa: E402
import e2_hint_quality as e2  # noqa: E402
import rag_review  # noqa: E402


def test_rag_review_subsample_stratification(tmp_path):
    out = tmp_path / "subsampel.xlsx"
    rag_review.export_subsample(str(out), per_kc=2)
    wb = load_workbook(out)
    assert wb.sheetnames[:2] == ["Telaah petunjuk", "Petunjuk"]
    ws = wb["Telaah petunjuk"]
    rows = list(ws.iter_rows(min_row=2, values_only=True))
    assert len(rows) == 54  # 9 KCs x 2 items x 3 levels
    kcs = {r[2] for r in rows}
    levels = {r[1][0] for r in rows}
    assert len(kcs) == 9
    assert levels == {"1", "2", "3"}
    # With per_kc=2, each KC must select one easy (difficulty=1) and one hard (difficulty=3) item
    items_by_id = {
        it["id"]: it for it in json.loads((ROOT / "data" / "voip" / "items_voip.json").read_text(encoding="utf-8"))
    }
    chosen_ids = sorted({r[0] for r in rows})
    chosen_diffs = [items_by_id[iid]["difficulty"] for iid in chosen_ids]
    assert chosen_diffs.count(1) == 9 and chosen_diffs.count(3) == 9 and chosen_diffs.count(2) == 0


def test_e2_icc_and_workbook_evaluation(tmp_path):
    # Shrout & Fleiss (1979) Table 2 classic 6x4 benchmark: published ICC(2,1) = 0.29, ICC(3,1)/C,1 = 0.71
    sf_mat = np.array([
        [9, 2, 5, 8],
        [6, 1, 3, 2],
        [8, 4, 6, 8],
        [7, 1, 2, 6],
        [10, 5, 6, 9],
        [6, 2, 4, 7],
    ], dtype=float)
    sf_res = e2.icc_2_1(sf_mat)
    assert sf_res["icc_2_1"] == pytest.approx(0.2898, abs=1e-3)
    assert sf_res["icc_c_1"] == pytest.approx(0.7148, abs=1e-3)

    # 2 raters with near-high agreement
    mat = np.array([
        [4, 4],
        [3, 4],
        [4, 3],
        [2, 2],
        [3, 3],
        [4, 4],
        [1, 2],
        [3, 3],
    ])
    res = e2.icc_2_1(mat)
    assert res["n_subjects"] == 8
    assert res["n_raters"] == 2
    assert res["icc_2_1"] == pytest.approx(0.7921, abs=1e-3)

    guru_xlsx = tmp_path / "guru.xlsx"
    dosen_xlsx = tmp_path / "dosen.xlsx"
    rag_review.export(str(guru_xlsx))
    rag_review.export_subsample(str(dosen_xlsx), per_kc=2)

    wb_d = load_workbook(dosen_xlsx)
    ws_d = wb_d["Telaah petunjuk"]
    dosen_scores = {}
    for idx, row in enumerate(ws_d.iter_rows(min_row=2)):
        sc = 4 if idx % 3 != 0 else (2 if idx % 6 == 0 else 3)
        row[7].value = "Setuju" if sc >= 3 else "Revisi"
        row[9].value = sc
        dosen_scores[(row[0].value, str(row[1].value)[0])] = sc
    wb_d.save(dosen_xlsx)

    wb_g = load_workbook(guru_xlsx)
    ws_g = wb_g["Telaah petunjuk"]
    for row in ws_g.iter_rows(min_row=2):
        key = (row[0].value, str(row[1].value)[0])
        sc = dosen_scores.get(key, 4)
        row[7].value = "Setuju" if sc >= 3 else "Revisi"
        row[9].value = sc
    wb_g.save(guru_xlsx)

    report = e2.evaluate_e2(guru_xlsx, dosen_xlsx, target_icc=0.70)
    assert report["guru_full_summary"]["total_rows"] == 324
    ir = report["subsample_inter_rater"]
    assert ir["paired_complete_rows"] == 54
    assert ir["icc_2_1"] == pytest.approx(1.0)
    assert ir["weighted_kappa_quadratic"] == pytest.approx(1.0)
    assert ir["meets_target_icc"] is True


def test_aiken_v_two_raters_discrete_summary(tmp_path, monkeypatch):
    voip_dir = tmp_path / "voip"
    voip_dir.mkdir()
    src_voip = ROOT / "data" / "voip"
    for name in ("items_voip.json", "pre_post_test_voip.json"):
        (voip_dir / name).write_text((src_voip / name).read_text(encoding="utf-8"), encoding="utf-8")
    monkeypatch.setattr(aiken_v, "VOIP", str(voip_dir))

    p1 = tmp_path / "P1.xlsx"
    p2 = tmp_path / "P2.xlsx"
    lembar.build(str(p1), "P1")
    lembar.build(str(p2), "P2")

    # Fill P1 & P2: make 2 items score (3, 3) -> V=0.667, remaining items (4, 4) -> V=1.000
    for path in (p1, p2):
        wb = load_workbook(path)
        for sname, col in ((lembar.SHEET_BANK, 8), (lembar.SHEET_A, 10), (lembar.SHEET_B, 10)):
            ws = wb[sname]
            for r in range(2, ws.max_row + 1):
                ws.cell(row=r, column=col).value = 3 if (sname == lembar.SHEET_BANK and r in (2, 3)) else 4
        ws_eq = wb[lembar.SHEET_EQ]
        for r in range(2, ws_eq.max_row + 1):
            ws_eq.cell(row=r, column=7).value = "Ya"
        wb.save(path)

    out_xlsx = tmp_path / "hasil_2.xlsx"
    codes, bank, *_ = aiken_v.main([str(p1), str(p2), "--out", str(out_xlsx)])
    assert codes == ["P1", "P2"]
    assert sum(r["status"] == "revisi" for r in bank) == 2
    assert sum(r["status"] == "lolos" for r in bank) == 106

    wb_out = load_workbook(out_xlsx)
    summary_text = "\n".join(str(c) for row in wb_out["Ringkasan"].iter_rows(values_only=True) for c in row if c is not None)
    assert "V = 0,667" in summary_text
    assert "Semua penelaah ≥ 3" in summary_text
