"""
LogiTrace (KM-08 / Tesis): builder & Aiken's V recap for the metacognitive validation sheets.

Builds in tesis/instrumen/ (and optionally a custom --out directory):
  lembar_validasi_metakognisi_voip.xlsx           template
  validasi/lembar_validasi_metakognisi_voip_P1.xlsx  rater P1 (Dosen Ahli)
  validasi/lembar_validasi_metakognisi_voip_P2.xlsx  rater P2 (Guru Mitra TKJ)

Usage (from apps/logitrace):
    python tools/tesis/build_validasi_metakognisi.py
    python tools/tesis/build_validasi_metakognisi.py --rekap path/P1.xlsx path/P2.xlsx --out hasil.xlsx
"""

import argparse
import json
import os
import sys

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
REPO = os.path.abspath(os.path.join(ROOT, "..", ".."))
sys.path.insert(0, ROOT)

from backend.app import metakognisi  # noqa: E402

VOIP_KCS = os.path.join(ROOT, "data", "voip", "kcs_voip.json")
VOIP_INDIKATOR = os.path.join(ROOT, "data", "voip", "indikator_voip.json")
DEFAULT_OUT = os.path.join(REPO, "tesis", "instrumen")

VERDICTS = [
    "Layak digunakan tanpa revisi",
    "Layak digunakan dengan revisi",
    "Tidak layak digunakan",
]

SCALE = [
    (4, "Sangat sesuai", "Butir jelas, tepat secara konstruk dan bahasa; tidak perlu revisi."),
    (3, "Sesuai", "Butir tepat; perbaikan redaksi kecil bila ada."),
    (2, "Kurang sesuai", "Butir perlu revisi substansi atau bahasa sebelum dipakai."),
    (1, "Tidak sesuai", "Butir tidak tepat / harus diganti."),
]

CONFIDENCE_ASPECTS = [
    ("K01", "Kejelasan redaksi pertanyaan keyakinan",
     f'"{metakognisi.CONFIDENCE_PROMPT["text"]}" — mudah dipahami siswa SMK tanpa makna ganda.'),
    ("K02", "Ketepatan skala 1–4 dan deskriptornya",
     "1 = Tidak yakin (menebak), 2 = Kurang yakin, 3 = Yakin, 4 = Sangat yakin (genap, tanpa titik tengah)."),
    ("K03", "Kesesuaian posisi (Bagian 3, sesudah jawaban & alasan)",
     "Ditempatkan setelah Bagian 1 dan Bagian 2 untuk menekan pengaruh terhadap pilihan jawaban (reaktivitas)."),
    ("K04", "Keterterapan untuk semua butir tes (20 target + 4 NEDV)",
     "Satu pertanyaan seragam cocok untuk mengukur kalibrasi absolut, bias, dan resolusi gamma lintas-butir target (serta kontrol CA & Bias pada 4 butir NEDV)."),
]

# Styles
FONT_TITLE = Font(name="Calibri", size=13, bold=True, color="FFFFFF")
FONT_HDR = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
FONT_BOLD = Font(name="Calibri", size=10, bold=True)
FONT_BODY = Font(name="Calibri", size=10)
FILL_NAVY = PatternFill("solid", fgColor="1E3A5F")
FILL_SLATE = PatternFill("solid", fgColor="2F5597")
FILL_SOFT = PatternFill("solid", fgColor="EEF3FA")
FILL_INPUT = PatternFill("solid", fgColor="FFFBE6")
THIN = Side(border_style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)


def _style_header(ws, row, cols):
    for c in range(1, cols + 1):
        cell = ws.cell(row=row, column=c)
        cell.font = FONT_HDR
        cell.fill = FILL_SLATE
        cell.alignment = CENTER
        cell.border = BORDER
    ws.row_dimensions[row].height = 26


def _add_score_validation(ws, col_letter, start_row, end_row):
    dv = DataValidation(type="whole", operator="between", formula1="1", formula2="4", allow_blank=True)
    dv.errorTitle = "Skor tidak valid"
    dv.error = "Masukkan bilangan bulat 1 sampai 4."
    ws.add_data_validation(dv)
    dv.add(f"{col_letter}{start_row}:{col_letter}{end_row}")


def build_workbook(out_path: str, rater_code: str = "") -> None:
    kcs = {k["id"]: k for k in json.load(open(VOIP_KCS, encoding="utf-8"))}
    ind_by_kc = {}
    for ind in json.load(open(VOIP_INDIKATOR, encoding="utf-8"))["indikator"]:
        ind_by_kc.setdefault(ind["kc_id"], []).append(ind)
    wb = Workbook()

    # 1. Petunjuk
    ws = wb.active
    ws.title = "Petunjuk"
    ws.merge_cells("A1:E1")
    ws["A1"] = "LEMBAR VALIDASI ISI INSTRUMEN METAKOGNISI (KM-08 — TESIS LANJUTAN LOGITRACE)"
    ws["A1"].font = FONT_TITLE
    ws["A1"].fill = FILL_NAVY
    ws["A1"].alignment = CENTER
    ws.row_dimensions[1].height = 30

    meta = [
        ("Instrumen", "Bagian 3 Keyakinan per Butir Tes (skala 1–4) + Penilaian Diri 9 KC VoIP (skala 1–4)"),
        ("Versi", metakognisi.VERSION),
        ("Konteks", "XI TKJ 1 SMKN 4 Bandung (39 siswa), Layanan VoIP TP 2.3, data penelitian lanjutan (tesis)"),
        ("Kode Penelaah (jangan diubah)", rater_code or "P1 / P2"),
        ("Nama & Gelar Penelaah", ""),
        ("Bidang Keahlian / Instansi", ""),
        ("Tanggal Penelaahan", ""),
    ]
    for i, (k, v) in enumerate(meta, start=2):
        ws.cell(row=i, column=1, value=k).font = FONT_BOLD
        ws.cell(row=i, column=1).fill = FILL_SOFT
        ws.cell(row=i, column=1).border = BORDER
        ws.merge_cells(start_row=i, start_column=2, end_row=i, end_column=5)
        c = ws.cell(row=i, column=2, value=v)
        c.font = FONT_BODY
        if i >= 6:
            c.fill = FILL_INPUT
        for col in range(2, 6):
            ws.cell(row=i, column=col).border = BORDER

    ws.cell(row=10, column=1, value="Pedoman Penilaian Skala 1–4 (Aiken's V, c = 4)").font = FONT_BOLD
    headers = ["Skor", "Kategori", "Deskripsi", "", ""]
    ws.merge_cells("C11:E11")
    for idx, h in enumerate(headers[:3], start=1):
        ws.cell(row=11, column=idx, value=h)
    _style_header(ws, 11, 5)
    for r_idx, (sc, cat, desc) in enumerate(SCALE, start=12):
        ws.merge_cells(start_row=r_idx, start_column=3, end_row=r_idx, end_column=5)
        ws.cell(row=r_idx, column=1, value=sc).alignment = CENTER
        ws.cell(row=r_idx, column=2, value=cat).alignment = WRAP
        ws.cell(row=r_idx, column=3, value=desc).alignment = WRAP
        for col in range(1, 6):
            ws.cell(row=r_idx, column=col).font = FONT_BODY
            ws.cell(row=r_idx, column=col).border = BORDER

    ws.cell(row=17, column=1, value="Catatan Analisis Validitas").font = FONT_BOLD
    ws.merge_cells("A18:E19")
    note = ws["A18"]
    note.value = (
        "Rumus Aiken's V = sum(r - 1) / [n * (c - 1)] dengan c = 4. Untuk n = 2 penelaah (1 dosen ahli + 1 guru mitra, "
        "selaras KM-03), nilai diskret V adalah 1,000 (4 & 4), 0,833 (4 & 3), 0,667 (3 & 3 atau 4 & 2), dan <= 0,500. "
        "Selaras KM-03, butir dengan V < 0,70 atau skor < 3 dari salah satu penelaah direvisi sebelum pelaksanaan "
        "12 Januari 2027 (dengan n = 2, lolos berarti pasangan (4, 4) atau (3, 4))."
    )
    note.font = FONT_BODY
    note.alignment = WRAP

    ws.cell(row=21, column=1, value="Keputusan Umum Kelayakan").font = FONT_BOLD
    ws.merge_cells("B21:E21")
    ws["B21"].fill = FILL_INPUT
    for col in range(1, 6):
        ws.cell(row=21, column=col).border = BORDER
    dv_v = DataValidation(type="list", formula1='"' + ",".join(VERDICTS) + '"', allow_blank=True)
    ws.add_data_validation(dv_v)
    dv_v.add("B21")

    ws.cell(row=22, column=1, value="Saran Umum Penelaah").font = FONT_BOLD
    ws.merge_cells("B22:E24")
    ws["B22"].fill = FILL_INPUT
    ws["B22"].alignment = WRAP
    for r in range(22, 25):
        for col in range(1, 6):
            ws.cell(row=r, column=col).border = BORDER

    for col, w in enumerate([30, 22, 24, 24, 24], start=1):
        ws.column_dimensions[get_column_letter(col)].width = w

    # 2. Butir Keyakinan (Bagian 3)
    ws_k = wb.create_sheet("Butir Keyakinan")
    ws_k.append(["Kode", "Aspek Penilaian", "Rincian Konstruksi Instrumen", "Skor (1-4)", "Komentar / Saran Revisi"])
    _style_header(ws_k, 1, 5)
    for idx, (code, aspect, detail) in enumerate(CONFIDENCE_ASPECTS, start=2):
        ws_k.append([code, aspect, detail, None, ""])
        ws_k.cell(row=idx, column=1).alignment = CENTER
        ws_k.cell(row=idx, column=2).alignment = WRAP
        ws_k.cell(row=idx, column=3).alignment = WRAP
        ws_k.cell(row=idx, column=4).alignment = CENTER
        ws_k.cell(row=idx, column=4).fill = FILL_INPUT
        ws_k.cell(row=idx, column=5).alignment = WRAP
        ws_k.cell(row=idx, column=5).fill = FILL_INPUT
        for c in range(1, 6):
            ws_k.cell(row=idx, column=c).font = FONT_BODY
            ws_k.cell(row=idx, column=c).border = BORDER
        ws_k.row_dimensions[idx].height = 42
    _add_score_validation(ws_k, "D", 2, 1 + len(CONFIDENCE_ASPECTS))
    for col, w in enumerate([10, 30, 52, 14, 38], start=1):
        ws_k.column_dimensions[get_column_letter(col)].width = w

    # 3. Penilaian Diri per KC (9 statements)
    ws_s = wb.create_sheet("Penilaian Diri KC")
    ws_s.append([
        "Kode", "KC, Indikator Rujukan & Cakupan Materi", "Pernyataan Penilaian Diri Siswa (skala 1–4)",
        "Skor (1-4)", "Komentar / Saran Revisi",
    ])
    _style_header(ws_s, 1, 5)
    for idx, it in enumerate(metakognisi.SELF_ITEMS, start=2):
        kc = kcs.get(it["kc_id"], {})
        inds = ind_by_kc.get(it["kc_id"], [])
        ind_text = "\n".join(f'• {i["id"]}: {i["rumusan"]}' for i in inds)
        ref = (
            f'{it["kode"]} — {kc.get("name", it["kc_id"])}\n'
            f'Cakupan: {kc.get("description", "")}'
            + (f'\nIndikator Rujukan:\n{ind_text}' if ind_text else "")
        )
        ws_s.append([it["kode"], ref, it["text"], None, ""])
        ws_s.cell(row=idx, column=1).alignment = CENTER
        ws_s.cell(row=idx, column=2).alignment = WRAP
        ws_s.cell(row=idx, column=3).alignment = WRAP
        ws_s.cell(row=idx, column=4).alignment = CENTER
        ws_s.cell(row=idx, column=4).fill = FILL_INPUT
        ws_s.cell(row=idx, column=5).alignment = WRAP
        ws_s.cell(row=idx, column=5).fill = FILL_INPUT
        for c in range(1, 6):
            ws_s.cell(row=idx, column=c).font = FONT_BODY
            ws_s.cell(row=idx, column=c).border = BORDER
        ws_s.row_dimensions[idx].height = 96
    _add_score_validation(ws_s, "D", 2, 1 + len(metakognisi.SELF_ITEMS))
    # Leave column A blank on legend rows so compute_aiken_recap() ignores them cleanly.
    legend_start = 3 + len(metakognisi.SELF_ITEMS)
    ws_s.cell(row=legend_start, column=2, value="Skala Penilaian Diri Siswa (SELF_SCALE, terpisah dari CRI tes)").font = FONT_BOLD
    ws_s.cell(row=legend_start, column=2).fill = FILL_SOFT
    ws_s.cell(row=legend_start, column=3, value="Deskriptor yang dilihat siswa").font = FONT_BOLD
    ws_s.cell(row=legend_start, column=3).fill = FILL_SOFT
    for col in (2, 3):
        ws_s.cell(row=legend_start, column=col).border = BORDER
        ws_s.cell(row=legend_start, column=col).alignment = WRAP
    for offset, (sc_val, sc_label) in enumerate(metakognisi.SELF_SCALE.items(), start=1):
        rr = legend_start + offset
        ws_s.cell(row=rr, column=2, value=f"Skor {sc_val}").alignment = CENTER
        ws_s.cell(row=rr, column=3, value=sc_label).alignment = WRAP
        for col in (2, 3):
            ws_s.cell(row=rr, column=col).font = FONT_BODY
            ws_s.cell(row=rr, column=col).border = BORDER
    for col, w in enumerate([10, 52, 50, 14, 36], start=1):
        ws_s.column_dimensions[get_column_letter(col)].width = w

    # 4. Ringkasan Kemajuan
    ws_r = wb.create_sheet("Kemajuan")
    ws_r.append(["Bagian", "Total Butir", "Terisi", "Rata-rata Skor"])
    _style_header(ws_r, 1, 4)
    ws_r.append(["Butir Keyakinan (Bagian 3)", len(CONFIDENCE_ASPECTS),
                 f"=COUNT('Butir Keyakinan'!D2:D{1 + len(CONFIDENCE_ASPECTS)})",
                 f"=IFERROR(AVERAGE('Butir Keyakinan'!D2:D{1 + len(CONFIDENCE_ASPECTS)}), \"\")"])
    ws_r.append(["Penilaian Diri 9 KC", len(metakognisi.SELF_ITEMS),
                 f"=COUNT('Penilaian Diri KC'!D2:D{1 + len(metakognisi.SELF_ITEMS)})",
                 f"=IFERROR(AVERAGE('Penilaian Diri KC'!D2:D{1 + len(metakognisi.SELF_ITEMS)}), \"\")"])
    for r in (2, 3):
        for c in range(1, 5):
            ws_r.cell(row=r, column=c).font = FONT_BODY
            ws_r.cell(row=r, column=c).border = BORDER
            ws_r.cell(row=r, column=c).alignment = CENTER if c > 1 else WRAP
    for col, w in enumerate([30, 14, 14, 18], start=1):
        ws_r.column_dimensions[get_column_letter(col)].width = w

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    wb.save(out_path)


def compute_aiken_recap(paths: list, min_v: float = 0.70) -> dict:
    """Read filled P1/P2 workbooks and compute Aiken's V (c=4) per item (no rater names stored)."""
    raters = []
    scores = {}  # (sheet, code) -> {rater_code: int}
    comments = {}
    for p in paths:
        wb = load_workbook(p, data_only=True)
        code = str(wb["Petunjuk"]["B5"].value or os.path.basename(p)).strip()
        raters.append(code)
        for sheet in ("Butir Keyakinan", "Penilaian Diri KC"):
            ws = wb[sheet]
            for row in ws.iter_rows(min_row=2, values_only=True):
                if not row[0]:
                    continue
                key = (sheet, str(row[0]).strip())
                val = row[3]
                if isinstance(val, (int, float)) and 1 <= int(val) <= 4:
                    scores.setdefault(key, {})[code] = int(val)
                if row[4]:
                    comments.setdefault(key, []).append(f"[{code}] {str(row[4]).strip()}")

    results = []
    n_raters = len(raters)
    for (sheet, item_code), rmap in scores.items():
        vals = [rmap[r] for r in raters if r in rmap]
        if len(vals) == n_raters and n_raters > 0:
            v = round(sum(x - 1 for x in vals) / (n_raters * 3), 4)
            all_ge3 = all(x >= 3 for x in vals)
            status = "lolos" if (v >= min_v and all_ge3) else "revisi"
        else:
            v, all_ge3, status = None, False, "belum lengkap"
        results.append({
            "sheet": sheet,
            "code": item_code,
            "scores": rmap,
            "aiken_v": v,
            "all_ge3": all_ge3,
            "status": status,
            "comments": " | ".join(comments.get((sheet, item_code), [])),
        })
    return {"raters": raters, "n_raters": n_raters, "min_v": min_v, "items": results}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=DEFAULT_OUT, help="Output directory (build) or .json/.md path (rekap)")
    ap.add_argument("--penelaah", nargs="+", default=["P1", "P2"], help="Rater codes to generate")
    ap.add_argument("--rekap", nargs="+", help="Filled .xlsx files to compute Aiken's V")
    args = ap.parse_args(argv)

    if args.rekap:
        recap = compute_aiken_recap(args.rekap)
        if args.out.endswith(".json"):
            os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
            json.dump(recap, open(args.out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print(f"Penelaah: {recap['raters']} | Total butir: {len(recap['items'])} | "
              f"Lolos: {sum(1 for x in recap['items'] if x['status'] == 'lolos')}")
        return

    tpl = os.path.join(args.out, "lembar_validasi_metakognisi_voip.xlsx")
    build_workbook(tpl, rater_code="")
    for r in args.penelaah:
        build_workbook(os.path.join(args.out, "validasi", f"lembar_validasi_metakognisi_voip_{r}.xlsx"), rater_code=r)
    print(f"Dibuat: {tpl} + {len(args.penelaah)} salinan penelaah ({', '.join(args.penelaah)})")


if __name__ == "__main__":
    main()
