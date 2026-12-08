"""
LogiTrace: export the VoIP pre-test/post-test to Excel for teacher/expert review.

Usage:
    python data/voip/export_prepost_telaah.py [--out docs/tes_pre_post_voip_telaah.xlsx]

Sheets: Petunjuk, Kisi-kisi, Bentuk A, Bentuk B, Kesetaraan (A vs B side by side).
Yellow columns are filled in by reviewers.
"""

import argparse
import json
import os

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
PHASE = {
    "SYMPTOM_RECOGNITION": "1. Pengenalan gejala",
    "PROBLEM_SPACE_CONSTRUCTION": "2. Konstruksi ruang masalah",
    "FAULT_HYPOTHESIS_GENERATION": "3. Perumusan hipotesis",
    "HYPOTHESIS_TESTING_EVALUATION": "4. Pengujian hipotesis",
    "CORRECTIVE_ACTION_VERIFICATION": "5. Tindakan korektif & verifikasi",
    "NEDV_CONTROL": "Kontrol NEDV (fiber optik)",
}
HEAD_FILL = PatternFill("solid", fgColor="1F4E78")
HEAD_FONT = Font(bold=True, color="FFFFFF")
REVIEW_FILL = PatternFill("solid", fgColor="FFF2CC")
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")


def table(ws, headers, rows, widths, review=()):
    ws.append(headers)
    for c in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=c)
        cell.font, cell.fill, cell.alignment, cell.border = HEAD_FONT, HEAD_FILL, WRAP, BORDER
    for r in rows:
        ws.append(r)
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, max_col=len(headers)):
        for cell in row:
            cell.alignment, cell.border = WRAP, BORDER
            if headers[cell.column - 1] in review:
                cell.fill = REVIEW_FILL
    for i, w in enumerate(widths):
        ws.column_dimensions[chr(65 + i)].width = w
    ws.freeze_panes = "A2"


def item_text(it):
    opts = "\n".join(f"{k}. {v}" for k, v in it["options"].items())
    rs = "\n".join(f"{k}. {v}" for k, v in it["reasoning_options"].items())
    return f"{it['prompt']}\n\n{opts}", f"Alasan:\n{rs}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "tes_pre_post_voip_telaah.xlsx"))
    args = ap.parse_args()
    with open(os.path.join(HERE, "pre_post_test_voip.json"), encoding="utf-8") as f:
        test = json.load(f)
    a_items, b_items = test["form_a"], test["form_b"]
    b_by_pair = {it["pair_id"]: it for it in b_items}

    wb = Workbook()
    ws = wb.active
    ws.title = "Petunjuk"
    adm = test["administration"]
    sg = test["scoring_guide"]
    lines = [
        test["title"], f"Status: {test['status']}", f"Kerangka: {test['theoretical_framework']}", "",
        f"Pre-test: {adm['pretest']}. Post-test: {adm['posttest']}. Durasi: {adm['duration_minutes']} menit.",
        f"Pembagian bentuk: {adm['counterbalancing']}", f"Mode: {adm['mode']}", f"Aturan: {adm['overlap_rule']}", "",
        f"Penskoran ({sg['scale']}): 2 = {sg['rules']['2']}; 1 = {sg['rules']['1']}; 0 = {sg['rules']['0']}.",
        f"Butir target: {sg['score_ranges']['target_test_items']}. NEDV: {sg['score_ranges']['nedv_control_items']}.", "",
        "Cara menelaah: isi kolom kuning. Skor 1-4 (1 = tidak sesuai, 4 = sangat sesuai) untuk ketepatan materi, "
        "kejelasan bahasa, kesesuaian fase/level, dan kemasukakalan pengecoh. Lembar Kesetaraan menilai apakah "
        "pasangan A-B mengukur hal yang sama dengan tingkat kesulitan yang setara.",
    ]
    for line in lines:
        ws.append([line])
    ws.column_dimensions["A"].width = 140
    for row in ws.iter_rows():
        row[0].alignment = WRAP

    table(wb.create_sheet("Kisi-kisi"),
          ["Pasangan", "Fase Jonassen", "KC", "Indikator / TP", "Level", "Kesulitan", "Butir A", "Butir B"],
          [[it["pair_id"], PHASE[it["phase"]], it["primary_kc"], it["indikator_id"], it["bloom_level"],
            it["difficulty"], it["id"], b_by_pair[it["pair_id"]]["id"]] for it in a_items],
          [10, 30, 22, 14, 8, 10, 18, 18])

    review = ["Ketepatan materi (1-4)", "Kejelasan bahasa (1-4)", "Kesesuaian fase/level (1-4)",
              "Pengecoh masuk akal (1-4)", "Catatan penelaah"]
    for name, items in (("Bentuk A", a_items), ("Bentuk B", b_items)):
        rows = []
        for it in items:
            stem, rs = item_text(it)
            rows.append([it["id"], PHASE[it["phase"]], it["bloom_level"], stem, rs,
                         f"{it['correct_option']} / {it['correct_reasoning']}", "", "", "", "", ""])
        table(wb.create_sheet(name),
              ["ID", "Fase", "Level", "Soal (tier 1)", "Alasan (tier 2)", "Kunci", *review],
              rows, [16, 22, 7, 60, 60, 8, 12, 12, 12, 12, 30], review=review)

    rows = []
    for a in a_items:
        b = b_by_pair[a["pair_id"]]
        rows.append([a["pair_id"], PHASE[a["phase"]], a["prompt"], b["prompt"], "", ""])
    table(wb.create_sheet("Kesetaraan"),
          ["Pasangan", "Fase", "Bentuk A", "Bentuk B", "Setara? (Ya/Tidak)", "Catatan"],
          rows, [10, 24, 60, 60, 14, 30], review=["Setara? (Ya/Tidak)", "Catatan"])

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    wb.save(args.out)
    print(f"Saved {args.out}")


if __name__ == "__main__":
    main()
