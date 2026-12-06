"""
WP3: expert-validation sheets and Aiken's V (KM-03). Uses synthetic filled sheets in a temp folder;
the real data files are copied, never modified.
"""

import json
import os
import shutil
import sys

import pytest
from openpyxl import load_workbook

TOOLS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "tools"))
sys.path.insert(0, TOOLS)

import aiken_v  # noqa: E402
import build_lembar_validasi as lembar  # noqa: E402

VOIP = os.path.join(os.path.dirname(TOOLS), "data", "voip")
ITEMS = json.load(open(os.path.join(VOIP, "items_voip.json"), encoding="utf-8"))
TEST = json.load(open(os.path.join(VOIP, "pre_post_test_voip.json"), encoding="utf-8"))
WEAK = ITEMS[5]["id"]            # rated 2, 2, 1 -> V = 2/9
GAP = TEST["form_a"][3]["id"]    # P3 leaves it empty
BAD = TEST["form_b"][0]["id"]    # P2 writes 5 (invalid)


def test_formula():
    assert aiken_v.aiken_v([4, 4, 3]) == pytest.approx(8 / 9)
    assert aiken_v.aiken_v([4, 4]) == 1.0
    assert aiken_v.aiken_v([1, 1, 1]) == 0.0
    assert aiken_v.aiken_v([2, 2, 1]) == pytest.approx(2 / 9)
    assert aiken_v.aiken_v([]) is None


def _fill(path, code):
    wb = load_workbook(path)
    assert wb["Petunjuk"]["B5"].value == code
    wb["Petunjuk"]["B6"] = f"Nama {code}"
    for sheet, col in ((lembar.SHEET_BANK, 8), (lembar.SHEET_A, 10), (lembar.SHEET_B, 10)):
        ws = wb[sheet]
        assert ws.cell(row=1, column=col).value == lembar.SCORE_COL
        for r in range(2, ws.max_row + 1):
            iid = ws.cell(row=r, column=2).value
            score = 4
            if iid == WEAK:
                score = {"P1": 2, "P2": 2, "P3": 1}[code]
                ws.cell(row=r, column=col + 3).value = f"Saran dari {code}"
            if iid == GAP and code == "P3":
                score = None
            if iid == BAD and code == "P2":
                score = 5
            ws.cell(row=r, column=col).value = score
    ws = wb[lembar.SHEET_EQ]
    for r in range(2, ws.max_row + 1):
        ws.cell(row=r, column=7).value = "Tidak" if (ws.cell(row=r, column=1).value == "P01" and code == "P1") else "Ya"
    wb.save(path)


@pytest.fixture
def filled(tmp_path, monkeypatch):
    data = tmp_path / "voip"
    data.mkdir()
    for n in ("items_voip.json", "pre_post_test_voip.json"):
        shutil.copy(os.path.join(VOIP, n), data / n)
    monkeypatch.setattr(aiken_v, "VOIP", str(data))
    paths = []
    for code in ("P1", "P2", "P3"):
        p = str(tmp_path / f"terisi_{code}.xlsx")
        lembar.build(p, code)
        _fill(p, code)
        paths.append(p)
    return tmp_path, data, paths


def test_sheet_covers_all_items():
    wb_path = os.path.join(os.path.dirname(TOOLS), "docs", "lembar_validasi_pakar_voip.xlsx")
    if not os.path.exists(wb_path):
        pytest.skip("template not built")
    wb = load_workbook(wb_path)
    assert wb[lembar.SHEET_BANK].max_row - 1 == len(ITEMS) == 108
    assert wb[lembar.SHEET_A].max_row - 1 == wb[lembar.SHEET_B].max_row - 1 == 24
    assert wb[lembar.SHEET_EQ].max_row - 1 == 24


def test_report_flags_and_mark(filled, capsys):
    tmp, data, paths = filled
    out = str(tmp / "hasil.xlsx")
    codes, bank, tests, pairs = aiken_v.main([*paths, "--out", out, "--mark"])
    assert codes == ["P1", "P2", "P3"]

    weak = next(r for r in bank if r["id"] == WEAK)
    assert weak["v"] == pytest.approx(2 / 9) and weak["status"] == "revisi"
    assert sum(r["status"] == "lolos" for r in bank) == 107

    gap = next(t for t in tests if t["id"] == GAP)
    assert gap["n"] == 2 and gap["v"] == 1.0 and gap["status"] == "skor belum lengkap"
    bad = next(t for t in tests if t["id"] == BAD)
    assert bad["n"] == 2 and bad["status"] == "skor belum lengkap"
    assert "bukan 1-4" in capsys.readouterr().out

    p01 = next(p for p in pairs if p["pair"] == "P01")
    assert p01["setara_ya"] == 2 and p01["setara_dinilai"] == 3 and not p01["setara"]
    assert sum(p["setara"] for p in pairs) == 23

    wb = load_workbook(out)
    assert {"Ringkasan", "Bank per butir", "Bank per KC", "Bank per indikator", "Tes per butir",
            "Tes per pasangan", "Komentar"} <= set(wb.sheetnames)
    report_text = " ".join(str(c) for ws in wb for row in ws.iter_rows(values_only=True) for c in row if c)
    assert "Nama P1" not in report_text  # reviewers' names never reach the report
    assert "Saran dari P3" in report_text

    items = {it["id"]: it for it in json.load(open(data / "items_voip.json", encoding="utf-8"))}
    assert items[WEAK]["label_status"] == "draf_ai"
    assert sum(it["label_status"] == "divalidasi_pakar" for it in items.values()) == 107
    test = json.load(open(data / "pre_post_test_voip.json", encoding="utf-8"))
    status = {it["id"]: it["label_status"] for it in test["form_a"] + test["form_b"]}
    assert status[GAP] == status[BAD] == "draf_ai"
    assert sum(s == "divalidasi_pakar" for s in status.values()) == 46


def test_needs_two_reviewers(filled):
    _, _, paths = filled
    with pytest.raises(SystemExit):
        aiken_v.main([paths[0]])
