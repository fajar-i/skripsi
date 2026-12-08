"""
WP10: non-test instruments build, and the media/materi validation summary computes means, categories
and Aiken's V correctly without copying validators' names.
"""

import os
import sys

import pytest
from docx import Document
from openpyxl import load_workbook

TOOLS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "tools"))
sys.path.insert(0, TOOLS)

import build_instrumen_nontes as bi  # noqa: E402
import rekap_validasi_ahli as rv  # noqa: E402


def test_category_boundaries():
    assert rv.category(100) == "sangat layak" and rv.category(81.3) == "sangat layak"
    assert rv.category(81.25) == "layak" and rv.category(62.6) == "layak"
    assert rv.category(62.5) == "kurang layak" and rv.category(43.75) == "tidak layak"
    assert rv.aiken([4, 4, 3]) == pytest.approx(8 / 9)


def _fill(path, scores, verdict):
    wb = load_workbook(path)
    wb["Petunjuk"]["B6"] = "Nama Rahasia"
    ws = wb["Penilaian"]
    for r in range(2, ws.max_row + 1):
        ws.cell(row=r, column=4).value = scores(r - 1)
        if r == 2:
            ws.cell(row=r, column=5).value = "Perlu contoh lain"
    wb["Kesimpulan"]["B1"] = verdict
    wb.save(path)


def test_build_and_summarize(tmp_path):
    bi.main(["--penelaah", "V1", "V2", "--out-dir", str(tmp_path)])
    media = load_workbook(tmp_path / "lembar_validasi_ahli_media_lori.xlsx")
    n_media = sum(len(i) for _, i in bi.MEDIA)
    assert media["Penilaian"].max_row - 1 == n_media and len(bi.MEDIA) == 10
    materi = load_workbook(tmp_path / "lembar_validasi_ahli_materi_voip.xlsx")
    assert "Daftar KC" in materi.sheetnames and materi["Daftar KC"]["A2"].value == "V01"
    doc = Document(tmp_path / "lembar_observasi_keterlaksanaan.docx")
    assert len(doc.tables[1].rows) == len(bi.OBSERVASI) + 1
    doc = Document(tmp_path / "pedoman_wawancara_guru.docx")
    assert sum(1 for p in doc.paragraphs if p.text[:2].rstrip(".").isdigit()) >= 8

    v = tmp_path / "validasi"
    _fill(v / "lembar_validasi_ahli_media_lori_V1.xlsx", lambda n: 4, bi.VERDICTS[0])
    _fill(v / "lembar_validasi_ahli_media_lori_V2.xlsx", lambda n: 2 if n == 1 else 3, bi.VERDICTS[1])
    _fill(v / "lembar_validasi_ahli_materi_voip_V1.xlsx", lambda n: 4, bi.VERDICTS[0])
    _fill(v / "lembar_validasi_ahli_materi_voip_V2.xlsx", lambda n: "5" if n == 2 else 4, bi.VERDICTS[0])
    out = rv.run(sorted(str(p) for p in v.glob("*.xlsx")), out_dir=str(tmp_path / "hasil"))

    res, base = out["media"]
    assert res["validator"] == ["V1", "V2"]
    first = res["per_indikator"][0]
    assert first["skor"] == {"V1": 4, "V2": 2} and first["rerata"] == 3.0 and first["V"] == pytest.approx(0.667, abs=1e-3)
    total_scores = [4] * n_media + [2] + [3] * (n_media - 1)
    assert res["keseluruhan"]["rerata"] == pytest.approx(sum(total_scores) / len(total_scores), abs=1e-3)
    assert res["keseluruhan"]["kategori"] == "sangat layak"
    assert res["kesimpulan"] == {"V1": bi.VERDICTS[0], "V2": bi.VERDICTS[1]}
    text = open(base + ".md", encoding="utf-8").read() + open(base + ".json", encoding="utf-8").read()
    assert "Nama Rahasia" not in text and "Perlu contoh lain" in text

    res, _ = out["materi"]
    second = res["per_indikator"][1]
    assert second["skor"]["V2"] is None and not second["lengkap"]
    assert any("bukan 1-4" in w for w in res["peringatan"])
