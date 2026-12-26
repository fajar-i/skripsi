"""
LogiTrace: summarize filled media/subject-matter validation sheets (WP10, instrument I4).

For each sheet type (media = LORI, materi = VoIP), per indicator and per aspect:
  mean score (1-4), percentage = mean / 4 x 100, category by equal-width intervals
  (81.25-100 sangat layak; 62.5-81.25 layak; 43.75-62.5 kurang layak; 25-43.75 tidak layak),
  and Aiken's V across validators (V = sum(r - 1) / [n (c - 1)], c = 4).
Validator names are never copied into the output; codes only.

Usage (from apps/logitrace):
    python tools/rekap_validasi_ahli.py terisi_V1_media.xlsx terisi_V2_media.xlsx terisi_V1_materi.xlsx ...
    python tools/rekap_validasi_ahli.py          # all xlsx in docs/instrumen_nontes/validasi_terisi/
Output: evals/results/validasi_ahli_<media|materi>_<YYYYMMDD_HHMM>.json and .md
"""

import argparse
import glob
import json
import os
from collections import OrderedDict
from datetime import datetime
from statistics import mean

from openpyxl import load_workbook

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DEFAULT_DIR = os.path.join(ROOT, "docs", "instrumen_nontes", "validasi_terisi")
OUT_DIR = os.path.join(ROOT, "evals", "results")
MIN_AIKEN_V = 0.70  # KM-03 threshold for n=2, c=4


def category(pct):
    if pct is None:
        return None
    if pct > 81.25:
        return "sangat layak"
    if pct > 62.5:
        return "layak"
    if pct > 43.75:
        return "kurang layak"
    return "tidak layak"


def aiken(scores, lo=1, c=4):
    return sum(s - lo for s in scores) / (len(scores) * (c - 1)) if scores else None


def read(path):
    wb = load_workbook(path, data_only=True)
    title = str(wb["Petunjuk"]["A1"].value or "")
    kind = "media" if "Media" in title else "materi" if "Materi" in title else None
    if kind is None:
        raise SystemExit(f"{os.path.basename(path)}: bukan lembar validasi ahli media/materi")
    code = str(wb["Petunjuk"]["B5"].value or "").strip() or os.path.splitext(os.path.basename(path))[0]
    rows, warnings = [], []
    ws = wb["Penilaian"]
    for no, aspect, indicator, score, note in ws.iter_rows(min_row=2, max_col=5, values_only=True):
        if no is None:
            continue
        val = None
        if score not in (None, ""):
            try:
                val = int(float(str(score).replace(",", ".")))
                if val not in (1, 2, 3, 4):
                    raise ValueError
            except ValueError:
                warnings.append(f"{code}: indikator {no} skor '{score}' bukan 1-4, diabaikan")
                val = None
        rows.append({"no": no, "aspek": aspect, "indikator": indicator, "skor": val,
                     "catatan": str(note).strip() if note not in (None, "") else None})
    ks = wb["Kesimpulan"]
    return kind, {"kode": code, "baris": rows, "kesimpulan": ks["B1"].value, "saran": ks["B2"].value,
                  "peringatan": warnings}


def summarize(sheets):
    codes = [s["kode"] for s in sheets]
    indicators = []
    for i, base in enumerate(sheets[0]["baris"]):
        scores = OrderedDict((s["kode"], s["baris"][i]["skor"]) for s in sheets)
        given = [v for v in scores.values() if v is not None]
        m = mean(given) if given else None
        indicators.append({"no": base["no"], "aspek": base["aspek"], "indikator": base["indikator"],
                           "skor": scores, "rerata": None if m is None else round(m, 3),
                           "persen": None if m is None else round(m / 4 * 100, 2),
                           "V": None if not given else round(aiken(given), 3),
                           "lengkap": len(given) == len(sheets)})
    aspects = OrderedDict()
    for ind in indicators:
        aspects.setdefault(ind["aspek"], []).append(ind)
    by_aspect = []
    for name, inds in aspects.items():
        allv = [v for ind in inds for v in ind["skor"].values() if v is not None]
        m = mean(allv) if allv else None
        by_aspect.append({"aspek": name, "indikator": len(inds),
                          "rerata": None if m is None else round(m, 3),
                          "persen": None if m is None else round(m / 4 * 100, 2),
                          "kategori": category(None if m is None else m / 4 * 100),
                          "V": None if not allv else round(aiken(allv), 3)})
    allv = [v for ind in indicators for v in ind["skor"].values() if v is not None]
    m = mean(allv) if allv else None
    total = {"rerata": None if m is None else round(m, 3), "persen": None if m is None else round(m / 4 * 100, 2),
             "kategori": category(None if m is None else m / 4 * 100), "V": None if not allv else round(aiken(allv), 3)}
    notes = [(s["kode"], r["no"], r["catatan"]) for s in sheets for r in s["baris"] if r["catatan"]]
    low = [
        i for i in indicators
        if (i["rerata"] is not None and i["rerata"] < 3)
        or (i["V"] is not None and i["V"] < MIN_AIKEN_V)
    ]
    return {"validator": codes, "keseluruhan": total, "per_aspek": by_aspect, "per_indikator": indicators,
            "perlu_tindak_lanjut": [{"no": i["no"], "indikator": i["indikator"], "rerata": i["rerata"], "V": i["V"]} for i in low],
            "kesimpulan": {s["kode"]: s["kesimpulan"] for s in sheets},
            "saran": {s["kode"]: s["saran"] for s in sheets if s["saran"]},
            "catatan_indikator": notes, "peringatan": [w for s in sheets for w in s["peringatan"]]}


def fmt(x, nd=2):
    return "–" if x is None else f"{x:.{nd}f}".replace(".", ",")


def write(kind, res, out_dir, now):
    os.makedirs(out_dir, exist_ok=True)
    base = os.path.join(out_dir, f"validasi_ahli_{kind}_{now:%Y%m%d_%H%M}")
    with open(base + ".json", "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    t = res["keseluruhan"]
    md = [f"# Rekap validasi ahli {kind}", "",
          f"Validator: {', '.join(res['validator'])}. Keseluruhan: rerata {fmt(t['rerata'])} "
          f"({fmt(t['persen'])} %, {t['kategori']}), Aiken's V {fmt(t['V'], 3)}.", "",
          "| Aspek | Indikator | Rerata | % | Kategori | V |", "|---|---|---|---|---|---|"]
    md += [f"| {a['aspek']} | {a['indikator']} | {fmt(a['rerata'])} | {fmt(a['persen'])} | {a['kategori']} | {fmt(a['V'], 3)} |"
           for a in res["per_aspek"]]
    md += ["", "## Kesimpulan validator", ""] + [f"- {k}: {v or '(kosong)'}" for k, v in res["kesimpulan"].items()]
    low = res.get("perlu_tindak_lanjut") or [
        i for i in res["per_indikator"]
        if (i["rerata"] is not None and i["rerata"] < 3) or (i["V"] is not None and i["V"] < MIN_AIKEN_V)
    ]
    if low:
        md += ["", "## Indikator perlu ditindaklanjuti (rerata < 3 atau Aiken's V < 0,70)", ""]
        md += [f"- {i['no']}. {i['indikator']} (rerata {fmt(i['rerata'])}, V {fmt(i['V'], 3)})" for i in low]
    if res["catatan_indikator"]:
        md += ["", "## Catatan validator", ""] + [f"- {c} · indikator {n}: {t}" for c, n, t in res["catatan_indikator"]]
    if res["peringatan"]:
        md += ["", "## Peringatan", ""] + [f"- {w}" for w in res["peringatan"]]
    with open(base + ".md", "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    return base


def run(files, out_dir=OUT_DIR, now=None):
    now = now or datetime.now()
    grouped = {}
    for p in files:
        kind, data = read(p)
        grouped.setdefault(kind, []).append(data)
    out = {}
    for kind, sheets in grouped.items():
        res = summarize(sheets)
        out[kind] = (res, write(kind, res, out_dir, now))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*")
    ap.add_argument("--out-dir", default=OUT_DIR)
    args = ap.parse_args(argv)
    files = args.files or sorted(glob.glob(os.path.join(DEFAULT_DIR, "*.xlsx")))
    files = [f for f in files if not os.path.basename(f).startswith("~$")]
    if not files:
        raise SystemExit("Tidak ada lembar terisi.")
    for kind, (res, base) in run(files, args.out_dir).items():
        t = res["keseluruhan"]
        print(f"{kind}: {len(res['validator'])} validator, rerata {fmt(t['rerata'])} ({fmt(t['persen'])} %, "
              f"{t['kategori']}), V {fmt(t['V'], 3)} -> {base}.md")
        for w in res["peringatan"]:
            print("PERINGATAN", w)
    return 0


if __name__ == "__main__":
    main()
