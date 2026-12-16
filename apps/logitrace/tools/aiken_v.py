"""
LogiTrace: Aiken's V from filled expert-validation sheets (KM-03, WP3).

    V = sum(r_i - lo) / [n (c - 1)],  lo = 1, c = 4 categories, n = reviewers who scored the item.

Reads the workbooks made by tools/build_lembar_validasi.py after reviewers filled them in, and writes
a report with reviewer codes only (no names):
  Ringkasan, Bank per butir, Bank per KC, Bank per indikator, Tes per butir, Tes per pasangan,
  Komentar (every comment with the reviewer code, for revising items).

An item passes when V >= --min-v (0.70, KM-03) and every reviewer scored it. With only two reviewers
V is reported descriptively (Aiken's significance table needs more raters).

Usage (from apps/logitrace):
    python tools/aiken_v.py                                   # all xlsx in docs/validasi_terisi/
    python tools/aiken_v.py a.xlsx b.xlsx c.xlsx --out docs/hasil_aiken_v_voip.xlsx
    python tools/aiken_v.py --mark     # also set label_status = divalidasi_pakar on passing items
"""

import argparse
import glob
import json
import os
import sys
from collections import OrderedDict, defaultdict
from statistics import mean

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_lembar_validasi import (EQ_COL, SCORE_COL, SHEET_A, SHEET_B, SHEET_BANK,  # noqa: E402
                                   SHEET_EQ)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
VOIP = os.path.join(ROOT, "data", "voip")
LO, C = 1, 4
MARK_STATUS = "divalidasi_pakar"
COMMENT_COLS = ("Komentar kejelasan bahasa", "Komentar pengecoh", "Saran perbaikan")


def aiken_v(scores, lo=LO, c=C):
    """Aiken's V for one item; None when nobody scored it."""
    if not scores:
        return None
    return sum(s - lo for s in scores) / (len(scores) * (c - 1))


# ------------------------------------------------------------------------------ reading ----
def _rows(ws):
    header = [c.value for c in ws[1]]
    for row in ws.iter_rows(min_row=2, values_only=True):
        if any(v not in (None, "") for v in row):
            yield dict(zip(header, row))


def _score(value):
    if value in (None, ""):
        return None
    try:
        f = float(str(value).strip().replace(",", "."))
    except ValueError:
        return "invalid"
    return int(f) if f.is_integer() and LO <= f <= C else "invalid"


def read_sheet(path):
    """-> (reviewer code, {sheet: {item_id: score}}, {pair: Ya/Tidak}, comments list, warnings list)"""
    wb = load_workbook(path, data_only=True)
    code = str(wb["Petunjuk"]["B5"].value or "").strip() or os.path.splitext(os.path.basename(path))[0]
    scores, comments, warnings = {}, [], []
    for sheet in (SHEET_BANK, SHEET_A, SHEET_B):
        scores[sheet] = {}
        for row in _rows(wb[sheet]):
            iid = row.get("ID")
            if not iid:
                continue
            s = _score(row.get(SCORE_COL))
            if s == "invalid":
                warnings.append(f"{code}: {sheet} {iid}: skor '{row.get(SCORE_COL)}' bukan 1-4, diabaikan")
            elif s is not None:
                scores[sheet][iid] = s
            for col in COMMENT_COLS:
                text = row.get(col)
                if text not in (None, ""):
                    comments.append((sheet, iid, code, col, str(text).strip()))
    equiv = {}
    for row in _rows(wb[SHEET_EQ]):
        v = str(row.get(EQ_COL) or "").strip().capitalize()
        if v in ("Ya", "Tidak"):
            equiv[row["Pasangan"]] = v
        if row.get("Catatan") not in (None, ""):
            comments.append((SHEET_EQ, row["Pasangan"], code, "Catatan", str(row["Catatan"]).strip()))
    return code, scores, equiv, comments, warnings


# ---------------------------------------------------------------------------- analysis -----
def analyse(sheets, min_v):
    items = json.load(open(os.path.join(VOIP, "items_voip.json"), encoding="utf-8"))
    test = json.load(open(os.path.join(VOIP, "pre_post_test_voip.json"), encoding="utf-8"))
    codes = [s[0] for s in sheets]
    if len(set(codes)) != len(codes):
        raise SystemExit(f"Kode penelaah ganda: {codes}. Isi sel B5 lembar Petunjuk dengan kode berbeda.")

    def per_item(sheet, iid):
        by = OrderedDict((code, sc[sheet].get(iid)) for code, sc, *_ in sheets)
        given = [v for v in by.values() if v is not None]
        v = aiken_v(given)
        complete = len(given) == len(sheets)
        status = ("belum dinilai" if v is None else
                  "lolos" if v >= min_v and complete else
                  "revisi" if v < min_v else "skor belum lengkap")
        return by, len(given), v, status

    bank = []
    for it in items:
        by, n, v, st = per_item(SHEET_BANK, it["id"])
        bank.append({"id": it["id"], "kc": it["primary_kc"], "indikator": it["indikator_id"],
                     "scores": by, "n": n, "v": v, "status": st})
    tests = []
    for sheet, form in ((SHEET_A, test["form_a"]), (SHEET_B, test["form_b"])):
        for it in form:
            by, n, v, st = per_item(sheet, it["id"])
            tests.append({"id": it["id"], "form": sheet[-1], "pair": it["pair_id"], "phase": it["phase"],
                          "nedv": it["phase"] == "NEDV_CONTROL", "scores": by, "n": n, "v": v, "status": st})
    pairs = []
    by_pair = defaultdict(dict)
    for t in tests:
        by_pair[t["pair"]][t["form"]] = t
    for pair, ab in by_pair.items():
        votes = [eq.get(pair) for _, _, eq, *_ in sheets]
        ya = sum(1 for x in votes if x == "Ya")
        rated = sum(1 for x in votes if x)
        a, b = ab.get("A"), ab.get("B")
        pairs.append({"pair": pair, "phase": a["phase"], "v_a": a["v"], "v_b": b["v"],
                      "both_pass": a["status"] == "lolos" and b["status"] == "lolos",
                      "setara_ya": ya, "setara_dinilai": rated,
                      "setara": rated > 0 and ya == rated})
    return codes, bank, tests, pairs


def group_means(rows, key):
    groups = OrderedDict()
    for r in rows:
        groups.setdefault(r[key], []).append(r)
    out = []
    for k, rs in groups.items():
        vs = [r["v"] for r in rs if r["v"] is not None]
        out.append({key: k, "butir": len(rs), "rerata_v": mean(vs) if vs else None,
                    "min_v": min(vs) if vs else None, "revisi": sum(r["status"] == "revisi" for r in rs)})
    return out


# ------------------------------------------------------------------------------ output -----
HEAD = PatternFill("solid", fgColor="1F4E78")
BAD = PatternFill("solid", fgColor="F8CBAD")


def _sheet(wb, title, headers, rows, status_col=None):
    ws = wb.create_sheet(title)
    ws.append(headers)
    for c in ws[1]:
        c.font, c.fill = Font(bold=True, color="FFFFFF"), HEAD
    for r in rows:
        ws.append([round(x, 3) if isinstance(x, float) else x for x in r])
        if status_col is not None and r[status_col] not in ("lolos", True, "Ya"):
            for c in ws[ws.max_row]:
                c.fill = BAD
    for i, h in enumerate(headers, start=1):
        ws.column_dimensions[get_column_letter(i)].width = max(10, min(60, len(str(h)) + 4))
    ws.freeze_panes = "B2"
    return ws


def write_report(path, codes, bank, tests, pairs, comments, min_v):
    wb = Workbook()
    ws = wb.active
    ws.title = "Ringkasan"

    def summary(rows):
        vs = [r["v"] for r in rows if r["v"] is not None]
        both_ge3 = sum(
            len([v for v in r["scores"].values() if v is not None]) >= 2
            and all(v >= 3 for v in r["scores"].values() if v is not None)
            for r in rows
        )
        return [len(rows), sum(r["status"] == "lolos" for r in rows), sum(r["status"] == "revisi" for r in rows),
                sum(r["status"] in ("belum dinilai", "skor belum lengkap") for r in rows),
                both_ge3, round(mean(vs), 3) if vs else None, round(min(vs), 3) if vs else None]

    lines = [["Aiken's V — validitas isi instrumen LogiTrace VoIP"],
             [f"Penelaah: {', '.join(codes)} (n = {len(codes)}); c = {C}; batas V ≥ {min_v:.2f} (KM-03)"],
             ["Rumus: V = Σ(r − 1) / [n(c − 1)]" + ("; dua penelaah (1 dosen, 1 guru): V dilaporkan deskriptif beserta kesepakatan skor ≥ 3" if len(codes) < 3 else "")],
             [],
             ["Instrumen", "Butir", "Lolos (V ≥ batas)", "Revisi (V < batas)", "Belum lengkap", "Semua penelaah ≥ 3", "Rerata V", "V terendah"],
             ["Bank formatif", *summary(bank)],
             ["Tes target (A+B)", *summary([t for t in tests if not t["nedv"]])],
             ["Tes NEDV (A+B)", *summary([t for t in tests if t["nedv"]])],
             [],
             ["Pasangan A-B lolos keduanya", sum(p["both_pass"] for p in pairs), "dari", len(pairs)],
             ["Pasangan dinilai setara oleh semua penelaah", sum(p["setara"] for p in pairs), "dari", len(pairs)]]
    if len(codes) == 2:
        all_rows = bank + tests
        lines.extend([
            [],
            ["Distribusi nilai diskret V pada n = 2 (c = 4)", "Jumlah butir", "Keterangan"],
            ["V = 1,000 (skor 4 & 4)", sum(1 for r in all_rows if r["v"] is not None and abs(r["v"] - 1.0) < 1e-6), "Lolos mutlak"],
            ["V = 0,833 (skor 3 & 4)", sum(1 for r in all_rows if r["v"] is not None and abs(r["v"] - 5 / 6) < 1e-6), "Lolos (V ≥ 0,70)"],
            ["V = 0,667 (skor 3 & 3 atau 4 & 2)", sum(1 for r in all_rows if r["v"] is not None and abs(r["v"] - 2 / 3) < 1e-6), "Ditandai revisi oleh ambang 0,70"],
            ["V ≤ 0,500", sum(1 for r in all_rows if r["v"] is not None and r["v"] <= 0.5001), "Wajib revisi substansial"],
        ])
    for line in lines:
        ws.append(line)
    ws["A1"].font = Font(bold=True, size=13)
    for c in ws[5]:
        c.font, c.fill = Font(bold=True, color="FFFFFF"), HEAD
    ws.column_dimensions["A"].width = 42

    _sheet(wb, "Bank per butir", ["ID", "KC", "Indikator", *codes, "n", "V", "Status"],
           [[r["id"], r["kc"], r["indikator"], *r["scores"].values(), r["n"], r["v"], r["status"]] for r in bank],
           status_col=5 + len(codes))
    _sheet(wb, "Bank per KC", ["KC", "Butir", "Rerata V", "V terendah", "Perlu revisi"],
           [[g["kc"], g["butir"], g["rerata_v"], g["min_v"], g["revisi"]] for g in group_means(bank, "kc")])
    _sheet(wb, "Bank per indikator", ["Indikator", "Butir", "Rerata V", "V terendah", "Perlu revisi"],
           [[g["indikator"], g["butir"], g["rerata_v"], g["min_v"], g["revisi"]] for g in group_means(bank, "indikator")])
    _sheet(wb, "Tes per butir", ["ID", "Bentuk", "Pasangan", "Fase", "NEDV", *codes, "n", "V", "Status"],
           [[t["id"], t["form"], t["pair"], t["phase"], "ya" if t["nedv"] else "", *t["scores"].values(),
             t["n"], t["v"], t["status"]] for t in tests], status_col=7 + len(codes))
    _sheet(wb, "Tes per pasangan", ["Pasangan", "Fase", "V Bentuk A", "V Bentuk B", "Keduanya lolos",
                                    "Penelaah: setara", "Penelaah menilai", "Setara (semua)"],
           [[p["pair"], p["phase"], p["v_a"], p["v_b"], "ya" if p["both_pass"] else "tidak",
             p["setara_ya"], p["setara_dinilai"], "ya" if p["setara"] else "tidak"] for p in pairs])
    _sheet(wb, "Komentar", ["Lembar", "Butir/pasangan", "Penelaah", "Jenis", "Komentar"], comments)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    wb.save(path)


def mark_passing(bank, tests):
    """label_status = divalidasi_pakar for items that passed; nothing else in the JSON changes."""
    passed = {r["id"] for r in bank + tests if r["status"] == "lolos"}
    changed = 0
    for name, lists in (("items_voip.json", None), ("pre_post_test_voip.json", ("form_a", "form_b"))):
        path = os.path.join(VOIP, name)
        data = json.load(open(path, encoding="utf-8"))
        seq = data if lists is None else [it for k in lists for it in data[k]]
        for it in seq:
            if it["id"] in passed and it.get("label_status") != MARK_STATUS:
                it["label_status"] = MARK_STATUS
                changed += 1
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
    return changed


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*", help="filled sheets (default: docs/validasi_terisi/*.xlsx)")
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "hasil_aiken_v_voip.xlsx"))
    ap.add_argument("--min-v", type=float, default=0.70)
    ap.add_argument("--mark", action="store_true", help="set label_status of passing items in the JSON files")
    args = ap.parse_args(argv)

    files = args.files or sorted(glob.glob(os.path.join(ROOT, "docs", "validasi_terisi", "*.xlsx")))
    files = [f for f in files if not os.path.basename(f).startswith("~$")]
    if len(files) < 2:
        raise SystemExit(f"Butuh lembar dari minimal 2 penelaah; ditemukan {len(files)}.")
    sheets = [read_sheet(f) for f in files]
    for *_, warnings in sheets:
        for w in warnings:
            print("PERINGATAN", w)
    codes, bank, tests, pairs = analyse(sheets, args.min_v)
    comments = [c for s in sheets for c in s[3]]
    write_report(args.out, codes, bank, tests, pairs, comments, args.min_v)

    def line(label, rows):
        vs = [r["v"] for r in rows if r["v"] is not None]
        fails = [r["id"] for r in rows if r["status"] == "revisi"]
        todo = sum(r["status"] in ("belum dinilai", "skor belum lengkap") for r in rows)
        print(f"{label}: {len(rows)} butir, rerata V = {mean(vs):.3f}" if vs else f"{label}: belum ada skor",
              f"| revisi {len(fails)} | belum lengkap {todo}")
        if fails:
            print("   V <", f"{args.min_v:.2f}:", ", ".join(fails))

    print(f"Penelaah: {', '.join(codes)}")
    line("Bank formatif", bank)
    line("Tes target", [t for t in tests if not t["nedv"]])
    line("Tes NEDV", [t for t in tests if t["nedv"]])
    print(f"Pasangan A-B lolos keduanya: {sum(p['both_pass'] for p in pairs)}/{len(pairs)}; "
          f"setara menurut semua penelaah: {sum(p['setara'] for p in pairs)}/{len(pairs)}")
    print("Laporan:", args.out)
    if args.mark:
        print(f"label_status '{MARK_STATUS}' ditetapkan pada {mark_passing(bank, tests)} butir. "
              "Jalankan validator bank dan tes setelah ini.")
    return codes, bank, tests, pairs


if __name__ == "__main__":
    main()
