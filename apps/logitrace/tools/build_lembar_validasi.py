"""
LogiTrace: expert content-validation sheet for Aiken's V (KM-03, WP3).

One workbook per reviewer. Each item gets one score, 1-4, for how well it fits its indicator
(content correct, key correct, matches the indicator and level). Language clarity and distractor
quality are written as comments. tools/aiken_v.py reads the filled workbooks back.

Usage (from apps/logitrace):
    python tools/build_lembar_validasi.py                   # blank template
    python tools/build_lembar_validasi.py --penelaah P1 P2  # one copy per reviewer code (1 dosen, 1 guru)

Output: docs/lembar_validasi_pakar_voip.xlsx (template) and docs/validasi/lembar_validasi_pakar_voip_<kode>.xlsx.
Filled sheets hold reviewers' names: keep them in docs/validasi_terisi/ (git-ignored), never commit them.
"""

import argparse
import json
import os

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
VOIP = os.path.join(ROOT, "data", "voip")
SHEET_VERSION = "v1-2026-12"

SCORE_COL = "Skor kesesuaian (1-4)"
SHEET_BANK = "Bank Formatif"
SHEET_A = "Tes Bentuk A"
SHEET_B = "Tes Bentuk B"
SHEET_EQ = "Kesetaraan A-B"
EQ_COL = "Setara? (Ya/Tidak)"

PHASE = {
    "SYMPTOM_RECOGNITION": "1. Pengenalan gejala",
    "PROBLEM_SPACE_CONSTRUCTION": "2. Konstruksi ruang masalah",
    "FAULT_HYPOTHESIS_GENERATION": "3. Perumusan hipotesis",
    "HYPOTHESIS_TESTING_EVALUATION": "4. Pengujian hipotesis",
    "CORRECTIVE_ACTION_VERIFICATION": "5. Tindakan korektif & verifikasi",
    "NEDV_CONTROL": "Kontrol NEDV (fiber optik)",
}
DIFF = {1: "Mudah", 2: "Sedang", 3: "Sulit"}

HEAD_FILL = PatternFill("solid", fgColor="1F4E78")
HEAD_FONT = Font(bold=True, color="FFFFFF")
FILL_IN = PatternFill("solid", fgColor="FFF2CC")
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(horizontal="center", vertical="top", wrap_text=True)

SCALE = [
    (4, "Sangat sesuai", "Isi materi benar, kunci tepat, butir mengukur indikator dan level kognitif yang dituju; layak dipakai tanpa perubahan."),
    (3, "Sesuai", "Butir mengukur indikator dengan benar; perlu perbaikan kecil (kata, satuan, kejelasan) yang tidak mengubah isi."),
    (2, "Kurang sesuai", "Butir hanya sebagian mengukur indikator, level kognitifnya tidak tepat, atau ada pengecoh yang juga benar; perlu revisi isi."),
    (1, "Tidak sesuai", "Butir tidak mengukur indikator, isi materinya salah, atau kuncinya keliru; perlu diganti."),
]


def load(name):
    with open(os.path.join(VOIP, name), encoding="utf-8") as f:
        return json.load(f)


def options_text(opts):
    return "\n".join(f"{k}. {v}" for k, v in opts.items())


def table(ws, headers, rows, widths, fill_cols, score_cols=(), eq_cols=()):
    ws.append(headers)
    for c in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=c)
        cell.font, cell.fill, cell.alignment, cell.border = HEAD_FONT, HEAD_FILL, CENTER, BORDER
    for r in rows:
        ws.append(r)
    last = ws.max_row
    for row in ws.iter_rows(min_row=2, max_row=last, max_col=len(headers)):
        for cell in row:
            cell.border = BORDER
            name = headers[cell.column - 1]
            cell.alignment = CENTER if name in score_cols or name in eq_cols else WRAP
            if name in fill_cols:
                cell.fill = FILL_IN
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "C2"
    for name in score_cols:
        col = get_column_letter(headers.index(name) + 1)
        dv = DataValidation(type="whole", operator="between", formula1="1", formula2="4", allow_blank=True,
                            showErrorMessage=True, errorTitle="Skor 1-4",
                            error="Isi dengan angka 1, 2, 3, atau 4.")
        dv.add(f"{col}2:{col}{last}")
        ws.add_data_validation(dv)
    for name in eq_cols:
        col = get_column_letter(headers.index(name) + 1)
        dv = DataValidation(type="list", formula1='"Ya,Tidak"', allow_blank=True)
        dv.add(f"{col}2:{col}{last}")
        ws.add_data_validation(dv)


def build(path, reviewer_code=""):
    items = load("items_voip.json")
    test = load("pre_post_test_voip.json")
    ind = {i["id"]: i["rumusan"] for i in load("indikator_voip.json")["indikator"]}
    kcs = {k["id"]: f'{k.get("kode", "")} {k["name"]}'.strip() for k in load("kcs_voip.json")}
    form_a, form_b = test["form_a"], test["form_b"]
    b_by_pair = {it["pair_id"]: it for it in form_b}

    wb = Workbook()
    ws = wb.active
    ws.title = "Petunjuk"
    ws.column_dimensions["A"].width = 28
    ws.column_dimensions["B"].width = 26
    ws.column_dimensions["C"].width = 100
    rows = [
        ["Lembar Validasi Isi oleh Pakar — Instrumen LogiTrace, Layanan VoIP (TP 2.3)"],
        [f"Versi lembar: {SHEET_VERSION}. Kelas XI TKJ, SMK Negeri 4 Bandung."],
        [],
        ["Identitas penelaah"],
        ["Kode penelaah", reviewer_code],
        ["Nama dan gelar", ""],
        ["Bidang keahlian / jabatan", ""],
        ["Instansi", ""],
        ["Tanggal penelaahan", ""],
        [],
        ["Yang dinilai"],
        ["", f"{SHEET_BANK}: {len(items)} butir latihan formatif adaptif (pilihan ganda A-D)."],
        ["", f"{SHEET_A} dan {SHEET_B}: masing-masing {len(form_a)} butir tes troubleshooting dua tingkat "
             "(tingkat 1 jawaban A-D, tingkat 2 alasan 1-3), termasuk 4 butir kontrol NEDV (fiber optik)."],
        ["", f"{SHEET_EQ}: apakah setiap pasangan butir Bentuk A dan B mengukur hal yang sama dengan kesulitan setara."],
        [],
        ["Cara mengisi"],
        ["", f"Isi hanya sel berwarna kuning. Pada kolom \"{SCORE_COL}\" beri satu skor untuk kesesuaian butir dengan "
             "indikatornya: apakah isi materi benar, kuncinya tepat, dan butir mengukur indikator serta level kognitif "
             "yang tercantum."],
        ["", "Kejelasan bahasa dan berfungsinya pengecoh tidak diberi skor; tuliskan pada kolom komentar bila ada masalah. "
             "Saran perbaikan sangat membantu untuk butir dengan skor 1 atau 2."],
        [],
        ["Skala penilaian", "Kategori", "Keterangan"],
        *[[s, k, d] for s, k, d in SCALE],
        [],
        ["Pengolahan", "", "Skor dari 2 penelaah (1 dosen ahli [P1] dan 1 guru mitra TKJ [P2]; KM-03) diolah dengan koefisien Aiken's V: V = Σ(r − 1) / [n(c − 1)], "
                         "c = 4. Pada n = 2, nilai V hanya bernilai diskret (1,00 [4,4]; 0,833 [3,4]; 0,667 [3,3/4,2]; ≤ 0,500) dan dilaporkan secara deskriptif bersama kesepakatan penelaah; butir V < 0,70 ditelaah ulang/direvisi."],
        ["Kerahasiaan", "", "Identitas penelaah hanya dipakai untuk lampiran skripsi dan tidak dipublikasikan bersama data."],
    ]
    for r in rows:
        ws.append(r)
    for row in ws.iter_rows():
        for cell in row:
            cell.alignment = WRAP
    ws["A1"].font = Font(bold=True, size=14)
    for r in (4, 11, 16):
        ws.cell(row=r, column=1).font = Font(bold=True, size=12)
    for r in range(5, 10):
        ws.cell(row=r, column=1).font = Font(bold=True)
        ws.cell(row=r, column=2).fill = FILL_IN
        ws.cell(row=r, column=2).border = BORDER
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
    head = 20
    for c in range(1, 4):
        cell = ws.cell(row=head, column=c)
        cell.font, cell.fill, cell.border = HEAD_FONT, HEAD_FILL, BORDER
    for r in range(head + 1, head + 5):
        for c in range(1, 4):
            ws.cell(row=r, column=c).border = BORDER
        ws.cell(row=r, column=1).alignment = CENTER

    comments = ["Komentar kejelasan bahasa", "Komentar pengecoh", "Saran perbaikan"]
    rows = []
    for n, it in enumerate(items, start=1):
        rows.append([n, it["id"], kcs.get(it["primary_kc"], it["primary_kc"]),
                     f'{it["indikator_id"]}: {ind.get(it["indikator_id"], "")}',
                     f'{it["bloom_level"]} / {DIFF.get(it["difficulty"], it["difficulty"])}',
                     f'{it["prompt_text"]}\n\n{options_text(it["options"])}', it["correct_answer"],
                     "", "", "", ""])
    table(wb.create_sheet(SHEET_BANK),
          ["No", "ID", "KC", "Indikator", "Level / kesulitan", "Soal dan pilihan", "Kunci", SCORE_COL, *comments],
          rows, [5, 24, 18, 36, 12, 70, 7, 12, 28, 28, 28], fill_cols=[SCORE_COL, *comments], score_cols=[SCORE_COL])

    for name, form in ((SHEET_A, form_a), (SHEET_B, form_b)):
        rows = []
        for n, it in enumerate(form, start=1):
            rows.append([n, it["id"], it["pair_id"], PHASE.get(it["phase"], it["phase"]),
                         f'{it.get("indikator_id", "")}: {ind.get(it.get("indikator_id"), "")}'.strip(": "),
                         it.get("bloom_level", ""),
                         f'{it["prompt"]}\n\n{options_text(it["options"])}',
                         options_text(it["reasoning_options"]),
                         f'{it["correct_option"]} / {it["correct_reasoning"]}', "", "", "", ""])
        table(wb.create_sheet(name),
              ["No", "ID", "Pasangan", "Fase Jonassen", "Indikator", "Level", "Soal tingkat 1 (jawaban)",
               "Tingkat 2 (alasan)", "Kunci (jawaban / alasan)", SCORE_COL, *comments],
              rows, [5, 16, 9, 20, 32, 7, 60, 45, 10, 12, 26, 26, 26],
              fill_cols=[SCORE_COL, *comments], score_cols=[SCORE_COL])

    rows = []
    for a in form_a:
        b = b_by_pair[a["pair_id"]]
        rows.append([a["pair_id"], PHASE.get(a["phase"], a["phase"]), a["id"], a["prompt"], b["id"], b["prompt"], "", ""])
    table(wb.create_sheet(SHEET_EQ),
          ["Pasangan", "Fase", "ID Bentuk A", "Bentuk A", "ID Bentuk B", "Bentuk B", EQ_COL, "Catatan"],
          rows, [10, 20, 16, 55, 16, 55, 12, 30], fill_cols=[EQ_COL, "Catatan"], eq_cols=[EQ_COL])

    ws = wb.create_sheet("Kemajuan")
    ws.append(["Lembar", "Butir", "Sudah diberi skor", "Belum"])
    for name, n_items, col in ((SHEET_BANK, len(items), "H"), (SHEET_A, len(form_a), "J"),
                               (SHEET_B, len(form_b), "J"), (SHEET_EQ, len(form_a), "G")):
        r = ws.max_row + 1
        counter = f"COUNTA('{name}'!{col}2:{col}{n_items + 1})"
        ws.append([name, n_items, f"={counter}", f"=B{r}-C{r}"])
    for c in range(1, 5):
        cell = ws.cell(row=1, column=c)
        cell.font, cell.fill = HEAD_FONT, HEAD_FILL
        ws.column_dimensions[get_column_letter(c)].width = 20

    os.makedirs(os.path.dirname(path), exist_ok=True)
    wb.save(path)
    return path


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--penelaah", nargs="*", default=[], help="reviewer codes, e.g. P1 P2")
    ap.add_argument("--out-dir", default=os.path.join(ROOT, "docs"))
    args = ap.parse_args()
    print("Saved", build(os.path.join(args.out_dir, "lembar_validasi_pakar_voip.xlsx")))
    for code in args.penelaah:
        print("Saved", build(os.path.join(args.out_dir, "validasi", f"lembar_validasi_pakar_voip_{code}.xlsx"), code))


if __name__ == "__main__":
    main()
