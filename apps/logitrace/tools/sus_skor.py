"""
LogiTrace: score SUS answers offline (Brooke, 1996; interpretation Bangor et al., 2008, 2009).

Input: CSV with columns student_code (or kode) and q1..q10 holding 1-5 — the teacher dashboard export
(/api/sus/export.csv) or a backup Google Form export renamed to the same columns. Scores are recomputed
from the answers, never taken from a 'score' column.

Usage (from apps/logitrace):
    python tools/sus_skor.py sus_logitrace.csv [--exclude std_07]
Output: evals/results/sus_<YYYYMMDD_HHMM>.json and .md
"""

import argparse
import csv
import json
import os
import sys
from datetime import datetime

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
from backend.app import sus  # noqa: E402

OUT_DIR = os.path.join(ROOT, "evals", "results")


def read(path, exclude=()):
    rows, problems = [], []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for n, row in enumerate(csv.DictReader(f), start=2):
            code = row.get("student_code") or row.get("kode") or f"baris_{n}"
            if code in exclude:
                continue
            try:
                answers = [int(str(row[f"q{i}"]).strip()) for i in range(1, 11)]
                rows.append({"student_code": code, "answers": answers, "score": sus.sus_score(answers)})
            except (KeyError, ValueError):
                problems.append(f"{code}: jawaban tidak lengkap atau di luar 1-5, tidak dihitung")
    codes = [r["student_code"] for r in rows]
    dupes = sorted({c for c in codes if codes.count(c) > 1})
    if dupes:
        problems.append(f"kode ganda (semua baris dihitung, periksa data): {', '.join(dupes)}")
    return rows, problems


def run(path, exclude=(), out_dir=OUT_DIR, now=None):
    rows, problems = read(path, set(exclude))
    for r in rows:
        r["acceptability"], r["adjective"] = sus.acceptability(r["score"]), sus.adjective(r["score"])
    summary = sus.summarize([r["score"] for r in rows])
    item_means = ({f"q{i + 1}": round(sum(r["answers"][i] for r in rows) / len(rows), 2) for i in range(10)}
                  if rows else {})
    now = now or datetime.now()
    res = {"dibuat": now.isoformat(timespec="seconds"), "sumber_csv": os.path.basename(path),
           "versi": sus.SUS_VERSION, "dikecualikan": sorted(exclude), "ringkasan": summary,
           "target_rerata": sus.TARGET_MEAN, "rerata_per_butir": item_means, "siswa": rows, "masalah": problems}
    os.makedirs(out_dir, exist_ok=True)
    base = os.path.join(out_dir, f"sus_{now:%Y%m%d_%H%M}")
    with open(base + ".json", "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    s = summary
    num = lambda x: "–" if x is None else f"{x:.2f}".replace(".", ",")  # noqa: E731
    md = [f"# Skor SUS LogiTrace", "",
          f"Dibuat {res['dibuat']}. Responden: {s['n']}. Rumus Brooke (1996); interpretasi Bangor et al. (2008, 2009).", "",
          f"- Rerata {num(s['mean'])} (SD {num(s['sd'])}), median {num(s['median'])}, rentang {num(s['min'])}–{num(s['max'])}",
          f"- Rentang keberterimaan rerata: {s['acceptability']}; kata sifat terdekat: {s['adjective']}",
          f"- Target rerata ≥ {num(sus.TARGET_MEAN)}: {'tercapai' if s['meets_target'] else 'belum tercapai'}" if s["n"] else "- Belum ada data",
          "", "| Keberterimaan | Siswa |", "|---|---|",
          *[f"| {k} | {v} |" for k, v in s["by_acceptability"].items()],
          "", "| Kata sifat (Bangor et al., 2009) | Siswa |", "|---|---|",
          *[f"| {k} | {v} |" for k, v in s["by_adjective"].items()],
          "", "| Butir | Rerata (1–5) |", "|---|---|", *[f"| {k} | {num(v)} |" for k, v in item_means.items()]]
    if problems:
        md += ["", "## Masalah data", "", *[f"- {p}" for p in problems]]
    with open(base + ".md", "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    return res, base


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv")
    ap.add_argument("--exclude", nargs="*", default=[])
    ap.add_argument("--out-dir", default=OUT_DIR)
    args = ap.parse_args(argv)
    res, base = run(args.csv, args.exclude, args.out_dir)
    s = res["ringkasan"]
    print(f"n = {s['n']}, rerata = {s['mean']}, SD = {s['sd']}, {s['acceptability']}, {s['adjective']}")
    for p in res["masalah"]:
        print("MASALAH", p)
    print("Hasil:", base + ".json dan .md")
    return res


if __name__ == "__main__":
    main()
