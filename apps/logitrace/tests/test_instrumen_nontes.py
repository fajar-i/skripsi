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
    petunjuk_text = "\n".join(
        str(c) for row in materi["Petunjuk"].iter_rows(values_only=True) for c in row if c is not None
    )
    assert "> 81,25" in petunjuk_text and "V ≥ 0,70" in petunjuk_text
    kc_headers = [c.value for c in materi["Daftar KC"][1]]
    assert "Pertemuan (KM-10)" in kc_headers and "Bank (Butir)" in kc_headers and "Tes A/B (Butir)" in kc_headers
    kc_text = "\n".join(
        str(c) for row in materi["Daftar KC"].iter_rows(values_only=True) for c in row if c is not None
    )
    assert "13 Sisi DAG" in kc_text and "V04→V09" in kc_text and "V07→V08" in kc_text and "transitif" in kc_text
    doc = Document(tmp_path / "lembar_observasi_keterlaksanaan.docx")
    assert len(bi.OBSERVASI) == 18
    assert len(doc.tables[1].rows) == len(bi.OBSERVASI) + 1
    obs_text = "\n".join(c.text for row in doc.tables[1].rows for c in row.cells)
    assert "KM-10" in obs_text and "Penilaian Diri 9 KC (KM-08)" in obs_text
    doc = Document(tmp_path / "pedoman_wawancara_guru.docx")
    assert sum(1 for p in doc.paragraphs if p.text[:2].rstrip(".").isdigit()) >= 8
    waw_text = "\n".join(p.text for p in doc.paragraphs)
    assert "pembatasan topik soal per pertemuan" in waw_text and "KM-10" in waw_text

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
    flagged_nos = [f["no"] for f in res["perlu_tindak_lanjut"]]
    assert 1 in flagged_nos and 2 not in flagged_nos
    total_scores = [4] * n_media + [2] + [3] * (n_media - 1)
    assert res["keseluruhan"]["rerata"] == pytest.approx(sum(total_scores) / len(total_scores), abs=1e-3)
    assert res["keseluruhan"]["kategori"] == "sangat layak"
    assert res["kesimpulan"] == {"V1": bi.VERDICTS[0], "V2": bi.VERDICTS[1]}
    md_text = open(base + ".md", encoding="utf-8").read()
    text = md_text + open(base + ".json", encoding="utf-8").read()
    assert "Aiken's V < 0,70" in md_text
    assert "Nama Rahasia" not in text and "Perlu contoh lain" in text

    res, _ = out["materi"]
    second = res["per_indikator"][1]
    assert second["skor"]["V2"] is None and not second["lengkap"]
    assert any("bukan 1-4" in w for w in res["peringatan"])


def test_rekap_flags_aiken_v_below_threshold():
    sheets = [
        {
            "kode": "V1",
            "kesimpulan": "Layak",
            "saran": None,
            "peringatan": [],
            "baris": [
                {"no": 1, "aspek": "A", "indikator": "Skor 4 dan 2", "skor": 4, "catatan": None},
                {"no": 2, "aspek": "A", "indikator": "Skor 3 dan 3", "skor": 3, "catatan": None},
                {"no": 3, "aspek": "A", "indikator": "Skor 4 dan 3", "skor": 4, "catatan": None},
            ],
        },
        {
            "kode": "V2",
            "kesimpulan": "Layak",
            "saran": None,
            "peringatan": [],
            "baris": [
                {"no": 1, "aspek": "A", "indikator": "Skor 4 dan 2", "skor": 2, "catatan": None},
                {"no": 2, "aspek": "A", "indikator": "Skor 3 dan 3", "skor": 3, "catatan": None},
                {"no": 3, "aspek": "A", "indikator": "Skor 4 dan 3", "skor": 3, "catatan": None},
            ],
        },
    ]
    res = rv.summarize(sheets)
    flagged = [f["no"] for f in res["perlu_tindak_lanjut"]]
    assert flagged == [1, 2]
