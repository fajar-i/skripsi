"""
LogiTrace: teacher review of RAG-generated hints (the human step of the RAG pipeline).

  export  data/voip/rag/hints_rag_voip.json -> docs/telaah_petunjuk_rag_voip.xlsx
          one row per (item, level) with the stem, the generated hint, the guard result,
          the retrieved sources, and yellow columns: Keputusan (Setuju/Revisi/Tolak), Teks revisi, Skor 1-4.
  import  reads the filled workbook back. An item becomes "ditinjau_guru" when all three levels are
          decided and none is rejected; revised texts replace the generated text and are re-checked by
          the leakage guard. Scores are kept for the hint-quality evaluation (E2).

Usage:
    python tools/rag_review.py export
    python tools/rag_review.py import [--file docs/telaah_petunjuk_rag_voip.xlsx]
"""

import argparse
import json
import os
import sys
from datetime import datetime, timezone

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, APP)

from backend.app import content_bank  # noqa: E402
from backend.app.rag.guardrails import AnswerLeakageGuard  # noqa: E402

HINTS = os.path.join(APP, "data", "voip", "rag", "hints_rag_voip.json")
XLSX = os.path.join(APP, "docs", "telaah_petunjuk_rag_voip.xlsx")
HEAD = ["item_id", "Tingkat", "KC", "Soal", "Petunjuk hasil RAG", "Guard", "Sumber retrieval",
        "Keputusan (Setuju/Revisi/Tolak)", "Teks revisi", "Skor mutu 1-4", "Catatan"]
REVIEW_COLS = HEAD[7:]
LEVEL_NAME = {"1": "1 - arahkan perhatian", "2": "2 - langkah antara", "3": "3 - kerangka berpikir"}


def export(path=XLSX):
    doc = json.load(open(HINTS, encoding="utf-8"))
    items = {i["id"]: i for i in content_bank.load_items("voip")}
    wb = Workbook()
    ws = wb.active
    ws.title = "Telaah petunjuk"
    ws.append(HEAD)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="1F4E78")
    n = 0
    for iid, rec in doc["items"].items():
        if rec.get("status") == "gagal":
            continue
        for lvl in ("1", "2", "3"):
            h = rec["hints"][lvl]
            ws.append([iid, LEVEL_NAME[lvl], rec["kc_id"], items[iid]["prompt_text"], h["text"], h["guard"],
                       ", ".join(rec["retrieved"]), "", "", "", ""])
            n += 1
    widths = [26, 18, 18, 60, 60, 16, 30, 16, 40, 10, 25]
    for i, w in enumerate(widths):
        ws.column_dimensions[chr(65 + i)].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
            if HEAD[c.column - 1] in REVIEW_COLS:
                c.fill = PatternFill("solid", fgColor="FFF2CC")
    ws.freeze_panes = "A2"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    wb.save(path)
    print(f"{n} baris -> {path}")


def do_import(path=XLSX):
    doc = json.load(open(HINTS, encoding="utf-8"))
    items = {i["id"]: i for i in content_bank.load_items("voip")}
    guard = AnswerLeakageGuard()
    ws = load_workbook(path).active
    decided = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        iid, lvl_name, *_rest = row
        if not iid or iid not in doc["items"]:
            continue
        lvl = str(lvl_name)[0]
        decision = (row[7] or "").strip().lower()
        revised, score, note = (row[8] or "").strip(), row[9], row[10]
        h = doc["items"][iid]["hints"][lvl]
        if decision.startswith("rev") and revised:
            it = items[iid]
            ok, reason = guard.check_leakage(revised, it["options"][it["correct_answer"]], list(it["options"].values()))
            h.update({"text_ai": h.get("text_ai", h["text"]), "text": revised, "guard": "ok" if ok else reason})
        h.update({"keputusan": decision or None, "skor": score, "catatan": note})
        decided.setdefault(iid, {})[lvl] = decision
    changed = 0
    for iid, levels in decided.items():
        rec = doc["items"][iid]
        complete = len(levels) == 3 and all(d for d in levels.values())
        rejected = any(d.startswith("tolak") for d in levels.values())
        new = "ditolak_guru" if rejected else ("ditinjau_guru" if complete else rec["status"])
        if new != rec["status"]:
            rec["status"], rec["reviewed_at"] = new, datetime.now(timezone.utc).isoformat(timespec="seconds")
            changed += 1
    with open(HINTS, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"{changed} butir berubah status. Runtime memakai butir berstatus ditinjau_guru dengan guard ok.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["export", "import"])
    ap.add_argument("--file", default=XLSX)
    a = ap.parse_args()
    export(a.file) if a.action == "export" else do_import(a.file)


if __name__ == "__main__":
    main()
