"""
LogiTrace: item analysis of the two-tier troubleshooting test (KM-02, operational details KM-07, WP4).

The rules below are fixed BEFORE any test data exist. This file is committed before the pre-test;
its SHA-256 is written into every result so the report can show the rules were not changed later.

Pre-test (Form A, all students) -> decides which pairs are dropped:
  * statistics on the 20 TARGET items (NEDV control items are reported separately, never dropped);
  * scores 0/1/2 per item; an item not answered (time ran out / test closed) counts as 0;
  * every student with a pre-test attempt is included, except codes passed with --exclude
    (e.g. consent withdrawn);
  * p = mean score / 2; corrected item-total r = Pearson(item, total of the other target items);
    Cronbach's alpha of the target items and alpha if the item is deleted;
  * an item is a DROP CANDIDATE when r < 0, or r < 0.10 and alpha-if-deleted > alpha;
    low p alone is never a reason; an item without variance (everyone the same score) has no r
    and is not a candidate (flagged only);
  * one pass on the full set (no iterative re-computation);
  * if there are more than 4 candidates, or dropping them would leave any Jonassen phase with fewer
    than 3 target items, NOTHING is dropped and this is reported as a limitation;
  * a dropped A-k item takes its pair B-k with it (both removed from pre and post scores).
Post-test (Form B) -> same statistics, REPORTED ONLY; the pre-test decision file is applied as is.

Also reported (never used to drop): discrimination D (upper vs lower 27 %), choice proportions of every
tier-1 option and tier-2 reason, distractors chosen by < 5 % of students.

Usage (from apps/logitrace; CSV = teacher dashboard "CSV" link of the test sitting):
    python tools/analisis_butir_prepost.py pre  tes_pre_A.csv  [--exclude std_07 std_21]
    python tools/analisis_butir_prepost.py post tes_post_B.csv --keputusan evals/results/analisis_butir_pretest_<tgl>.json
Output: evals/results/analisis_butir_<pretest|posttest>_<YYYYMMDD_HHMM>.json and .md
"""

import argparse
import csv
import hashlib
import json
import math
import os
from datetime import datetime
from statistics import mean

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TEST_JSON = os.path.join(ROOT, "data", "voip", "pre_post_test_voip.json")
OUT_DIR = os.path.join(ROOT, "evals", "results")

RULES = {
    "dokumen": "master/catatan_keputusan_metodologis.md KM-02, KM-07",
    "r_negatif_gugur": True,
    "ambang_r": 0.10,
    "r_rendah_gugur_bila_alpha_naik": True,
    "kesukaran_bukan_alasan": True,
    "butir_tanpa_variasi": "tidak gugur, ditandai",
    "satu_putaran": True,
    "maks_gugur": 4,
    "min_butir_per_fase": 3,
    "pasangan_ikut_gugur": True,
    "kosong_dinilai_0": True,
    "posttest_hanya_dilaporkan": True,
    "kelompok_atas_bawah": 0.27,
    "pengecoh_tidak_berfungsi_di_bawah": 0.05,
}
NEDV = "NEDV_CONTROL"
FORM_OF = {"pre": "A", "post": "B"}


def script_sha256() -> str:
    with open(os.path.abspath(__file__), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


# ------------------------------------------------------------------------ statistics ----
def variance(xs):
    n = len(xs)
    if n < 2:
        return 0.0
    m = sum(xs) / n
    return sum((x - m) ** 2 for x in xs) / (n - 1)


def pearson(xs, ys):
    n = len(xs)
    if n < 3:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    if sxx == 0 or syy == 0:
        return None
    return sxy / math.sqrt(sxx * syy)


def cronbach_alpha(matrix):
    """matrix: list of students, each a list of item scores (same order)."""
    if not matrix or len(matrix[0]) < 2:
        return None
    k = len(matrix[0])
    item_vars = [variance([row[j] for row in matrix]) for j in range(k)]
    total_var = variance([sum(row) for row in matrix])
    if total_var == 0:
        return None
    return k / (k - 1) * (1 - sum(item_vars) / total_var)


def drop_column(matrix, j):
    return [row[:j] + row[j + 1:] for row in matrix]


# ----------------------------------------------------------------------------- data -----
def load_form(kind):
    test = json.load(open(TEST_JSON, encoding="utf-8"))
    form = FORM_OF[kind]
    return form, test["form_a" if form == "A" else "form_b"]


def load_responses(csv_path, kind, form, items, exclude):
    ids = {it["id"] for it in items}
    by_student, warnings = {}, []
    with open(csv_path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row.get("kind") and row["kind"] != kind:
                warnings.append(f"baris jenis '{row['kind']}' diabaikan (bukan {kind})")
                continue
            if row.get("form") and row["form"] != form:
                warnings.append(f"baris bentuk '{row['form']}' diabaikan (bukan {form})")
                continue
            if row["item_id"] not in ids:
                warnings.append(f"butir tak dikenal {row['item_id']} diabaikan")
                continue
            code = row["student_code"]
            if code in exclude:
                continue
            by_student.setdefault(code, {})[row["item_id"]] = {
                "score": int(row["score"]), "choice": row.get("choice") or None, "reason": row.get("reason") or None,
            }
    return by_student, sorted(set(warnings))


# ------------------------------------------------------------------------- analysis -----
def item_statistics(students, items, responses):
    """Stats for target items (with alpha) and NEDV items (descriptive)."""
    target = [it for it in items if it["phase"] != NEDV]
    nedv = [it for it in items if it["phase"] == NEDV]

    def score(code, it):
        r = responses[code].get(it["id"])
        return r["score"] if r else 0

    matrix = [[score(c, it) for it in target] for c in students]
    totals = [sum(row) for row in matrix]
    alpha = cronbach_alpha(matrix)

    n = len(students)
    g = max(1, round(n * RULES["kelompok_atas_bawah"]))
    order = sorted(range(n), key=lambda i: totals[i])
    lower, upper = set(order[:g]), set(order[-g:])

    def describe(it, j=None):
        col = [score(c, it) for c in students]
        out = {"item_id": it["id"], "pair_id": it.get("pair_id"), "phase": it["phase"],
               "p": round(mean(col) / 2, 4) if col else None,
               "sebaran_skor": {s: col.count(s) for s in (0, 1, 2)},
               "tanpa_variasi": len(set(col)) <= 1}
        if j is not None:
            rest = [t - x for t, x in zip(totals, col)]
            r = pearson(col, rest)
            a_del = cronbach_alpha(drop_column(matrix, j))
            out.update({
                "r_terkoreksi": None if r is None else round(r, 4),
                "alpha_bila_dihapus": None if a_del is None else round(a_del, 4),
                "D": round((mean(col[i] for i in upper) - mean(col[i] for i in lower)) / 2, 4) if n >= 2 else None,
            })
        resp = [responses[c].get(it["id"]) for c in students]
        out["tier1"] = _proportions([x["choice"] if x else None for x in resp], list(it["options"]))
        out["tier2"] = _proportions([x["reason"] if x else None for x in resp], list(it["reasoning_options"]))
        cut = RULES["pengecoh_tidak_berfungsi_di_bawah"]
        out["pengecoh_tidak_berfungsi"] = (
            [f"tier1 {k}" for k, v in out["tier1"].items() if k not in (it["correct_option"], "kosong") and v < cut] +
            [f"tier2 {k}" for k, v in out["tier2"].items() if k not in (str(it["correct_reasoning"]), "kosong") and v < cut])
        out["kunci"] = f'{it["correct_option"]}/{it["correct_reasoning"]}'
        return out

    target_stats = [describe(it, j) for j, it in enumerate(target)]
    nedv_stats = [describe(it) for it in nedv]
    return target_stats, nedv_stats, alpha, matrix


def _proportions(values, keys):
    n = len(values) or 1
    out = {str(k): round(sum(1 for v in values if str(v) == str(k)) / n, 4) for k in keys}
    out["kosong"] = round(sum(1 for v in values if v in (None, "")) / n, 4)
    return out


def decide(target_stats, alpha):
    """KM-02 drop rule, one pass. Returns (candidates with reasons, dropped pairs, note)."""
    candidates = []
    for s in target_stats:
        r, a_del = s["r_terkoreksi"], s["alpha_bila_dihapus"]
        if r is None:
            continue
        if r < 0:
            candidates.append({"item_id": s["item_id"], "pair_id": s["pair_id"], "alasan": f"r = {r:.3f} negatif"})
        elif r < RULES["ambang_r"] and alpha is not None and a_del is not None and a_del > alpha:
            candidates.append({"item_id": s["item_id"], "pair_id": s["pair_id"],
                               "alasan": f"r = {r:.3f} < {RULES['ambang_r']:.2f} dan α naik ke {a_del:.3f} bila dihapus"})
    if not candidates:
        return candidates, [], "Tidak ada butir yang memenuhi kriteria gugur."
    if len(candidates) > RULES["maks_gugur"]:
        return candidates, [], (f"{len(candidates)} butir memenuhi kriteria (> {RULES['maks_gugur']}); sesuai KM-02 "
                                "semua butir dipertahankan dan hal ini dilaporkan sebagai keterbatasan.")
    remaining = {}
    for s in target_stats:
        remaining[s["phase"]] = remaining.get(s["phase"], 0) + 1
    for c in candidates:
        phase = next(s["phase"] for s in target_stats if s["item_id"] == c["item_id"])
        remaining[phase] -= 1
    thin = [p for p, k in remaining.items() if k < RULES["min_butir_per_fase"]]
    if thin:
        return candidates, [], (f"Menggugurkan kandidat menyisakan < {RULES['min_butir_per_fase']} butir pada fase "
                                f"{', '.join(thin)}; sesuai KM-07 semua butir dipertahankan dan dilaporkan sebagai keterbatasan.")
    pairs = sorted({c["pair_id"] for c in candidates})
    return candidates, pairs, f"Pasangan digugurkan dari skor pre-test dan post-test: {', '.join(pairs)}."


def student_scores(students, items, responses, dropped_pairs):
    out = []
    for c in students:
        def s(it):
            r = responses[c].get(it["id"])
            return r["score"] if r else 0
        kept = [it for it in items if it["phase"] != NEDV and it.get("pair_id") not in dropped_pairs]
        out.append({"student_code": c,
                    "dijawab": len(responses[c]),
                    "skor_target_semua": sum(s(it) for it in items if it["phase"] != NEDV),
                    "skor_target_dipakai": sum(s(it) for it in kept),
                    "maks_target_dipakai": 2 * len(kept),
                    "skor_nedv": sum(s(it) for it in items if it["phase"] == NEDV)})
    return out


# --------------------------------------------------------------------------- output -----
def fmt(x, nd=3):
    return "–" if x is None else f"{x:.{nd}f}".replace(".", ",")


def markdown(res):
    lines = [f"# Analisis butir {res['jenis']} (Bentuk {res['bentuk']})", "",
             f"Dibuat {res['dibuat']}. Siswa: {res['n_siswa']} (dikecualikan: {len(res['dikecualikan'])}). "
             f"Skrip SHA-256 `{res['skrip_sha256'][:16]}…`. Aturan: KM-02 dan KM-07.", "",
             f"**Cronbach's α (butir target, k = {res['k_target']}):** {fmt(res['alpha'])}"
             + (f"; α setelah pasangan gugur dihapus: {fmt(res['alpha_setelah_gugur'])}" if res.get("alpha_setelah_gugur") is not None else ""),
             "", f"**Keputusan:** {res['keputusan']['catatan']}", ""]
    if res["jenis"] == "posttest":
        lines += ["Statistik post-test hanya dilaporkan; pasangan gugur diambil dari keputusan pre-test "
                  f"(`{os.path.basename(res['keputusan']['sumber'])}`).", ""]
    lines += ["| Butir | Pasangan | Fase | p | r terkoreksi | α bila dihapus | D | Skor 0/1/2 | Pengecoh < 5 % | Kandidat |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    cand = {c["item_id"]: c["alasan"] for c in res["keputusan"]["kandidat"]}
    for s in res["butir_target"]:
        dist = "/".join(str(s["sebaran_skor"][k]) for k in (0, 1, 2))
        lines.append(f"| {s['item_id']} | {s['pair_id']} | {s['phase']} | {fmt(s['p'], 2)} | {fmt(s['r_terkoreksi'])} | "
                     f"{fmt(s['alpha_bila_dihapus'])} | {fmt(s['D'], 2)} | {dist} | {', '.join(s['pengecoh_tidak_berfungsi']) or '–'} | "
                     f"{cand.get(s['item_id'], 'tanpa variasi' if s['tanpa_variasi'] else '')} |")
    lines += ["", "## Butir kontrol NEDV (deskriptif)", "", "| Butir | p | Skor 0/1/2 |", "|---|---|---|"]
    for s in res["butir_nedv"]:
        lines.append(f"| {s['item_id']} | {fmt(s['p'], 2)} | {'/'.join(str(s['sebaran_skor'][k]) for k in (0, 1, 2))} |")
    sc = res["skor_siswa"]
    if sc:
        vals = [x["skor_target_dipakai"] for x in sc]
        lines += ["", f"Skor target dipakai: rerata {fmt(mean(vals), 2)} dari {sc[0]['maks_target_dipakai']}, "
                      f"min {min(vals)}, maks {max(vals)}. Siswa yang tidak menjawab semua butir: "
                      f"{sum(1 for x in sc if x['dijawab'] < res['k_total'])}."]
    if res["peringatan"]:
        lines += ["", "## Peringatan", ""] + [f"- {w}" for w in res["peringatan"]]
    return "\n".join(lines) + "\n"


def run(kind, csv_path, exclude=(), keputusan=None, out_dir=OUT_DIR, now=None):
    form, items = load_form(kind)
    responses, warnings = load_responses(csv_path, kind, form, items, set(exclude))
    students = sorted(responses)
    if len(students) < 3:
        raise SystemExit(f"Data terlalu sedikit: {len(students)} siswa.")
    target_stats, nedv_stats, alpha, matrix = item_statistics(students, items, responses)

    if kind == "pre":
        candidates, dropped, note = decide(target_stats, alpha)
        decision = {"kandidat": candidates, "pasangan_gugur": dropped, "catatan": note}
    else:
        if not keputusan:
            raise SystemExit("Post-test memerlukan --keputusan <hasil pre-test .json>.")
        pre = json.load(open(keputusan, encoding="utf-8"))
        if pre.get("jenis") != "pretest":
            raise SystemExit("Berkas --keputusan bukan hasil pre-test.")
        if pre.get("skrip_sha256") != script_sha256():
            warnings.append("SHA-256 skrip berbeda dari saat pre-test dianalisis; periksa riwayat commit.")
        dropped = pre["keputusan"]["pasangan_gugur"]
        decision = {"kandidat": [], "pasangan_gugur": dropped, "sumber": keputusan,
                    "catatan": ("Pasangan gugur dari pre-test: " + ", ".join(dropped)) if dropped
                    else "Tidak ada pasangan gugur dari pre-test."}

    keep_cols = [j for j, s in enumerate(target_stats) if s["pair_id"] not in decision["pasangan_gugur"]]
    alpha_after = (cronbach_alpha([[row[j] for j in keep_cols] for row in matrix])
                   if decision["pasangan_gugur"] else None)
    now = now or datetime.now()
    res = {
        "jenis": "pretest" if kind == "pre" else "posttest", "bentuk": form,
        "dibuat": now.isoformat(timespec="seconds"), "sumber_csv": os.path.basename(csv_path),
        "skrip_sha256": script_sha256(), "aturan": RULES,
        "n_siswa": len(students), "dikecualikan": sorted(exclude),
        "k_target": len(target_stats), "k_total": len(items),
        "alpha": None if alpha is None else round(alpha, 4),
        "alpha_setelah_gugur": None if alpha_after is None else round(alpha_after, 4),
        "keputusan": decision, "butir_target": target_stats, "butir_nedv": nedv_stats,
        "skor_siswa": student_scores(students, items, responses, decision["pasangan_gugur"]),
        "peringatan": warnings,
    }
    os.makedirs(out_dir, exist_ok=True)
    base = os.path.join(out_dir, f"analisis_butir_{res['jenis']}_{now:%Y%m%d_%H%M}")
    with open(base + ".json", "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    with open(base + ".md", "w", encoding="utf-8") as f:
        f.write(markdown(res))
    return res, base


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kind", choices=["pre", "post"])
    ap.add_argument("csv")
    ap.add_argument("--exclude", nargs="*", default=[], help="student codes to leave out (consent withdrawn)")
    ap.add_argument("--keputusan", help="pre-test result .json (required for post)")
    ap.add_argument("--out-dir", default=OUT_DIR)
    args = ap.parse_args(argv)
    res, base = run(args.kind, args.csv, args.exclude, args.keputusan, args.out_dir)
    print(f"{res['jenis']} Bentuk {res['bentuk']}: n = {res['n_siswa']}, α = {fmt(res['alpha'])}")
    print("Keputusan:", res["keputusan"]["catatan"])
    for w in res["peringatan"]:
        print("PERINGATAN", w)
    print("Hasil:", base + ".json", "dan .md")
    return res


if __name__ == "__main__":
    main()
