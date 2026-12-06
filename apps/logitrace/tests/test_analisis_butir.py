"""
WP4: pre-test item analysis follows KM-02/KM-07 exactly. Synthetic classes of 39 students with
deterministic abilities; CSVs use the column layout of the app's export (/api/tests/{id}/export.csv).
"""

import csv
import json
import os
import sys

import pytest

TOOLS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "tools"))
sys.path.insert(0, TOOLS)

import analisis_butir_prepost as ab  # noqa: E402

TEST = json.load(open(ab.TEST_JSON, encoding="utf-8"))
FORM_A, FORM_B = TEST["form_a"], TEST["form_b"]
TARGET_A = [it for it in FORM_A if it["phase"] != ab.NEDV]
COLS = ["student_code", "kind", "form", "item_id", "pair_id", "phase", "is_nedv", "choice", "correct_option",
        "reason", "correct_reasoning", "tier1_correct", "tier2_correct", "score", "response_time_ms",
        "server_elapsed_ms", "left_app_count", "away_ms_total", "answered_at"]
N = 39


def _score(kind, ability, j):
    if kind == "negative":
        return 2 if ability < 0.3 else (1 if ability < 0.5 else 0)
    if kind == "flat":
        return 0
    if kind == "hard":
        return 2 if ability > 0.9 else 0
    t = 0.15 + 0.03 * (j % 10)
    # a little noise so the matrix is not a perfect Guttman pattern
    if (int(ability * 100) + j) % 7 == 0:
        return 1
    return 2 if ability > t + 0.25 else (1 if ability > t else 0)


def write_csv(path, items, kind_label, special=None, skip=None, n=N):
    """special: {item_index: 'negative'|'flat'|'hard'}; skip: {(student, item_index)} not answered."""
    special, skip = special or {}, skip or set()
    form = "A" if kind_label == "pre" else "B"
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(COLS)
        for s in range(n):
            ability = s / (n - 1)
            for j, it in enumerate(items):
                if (s, j) in skip:
                    continue
                sc = _score(special.get(j, "normal"), ability, j)
                right_c, right_r = it["correct_option"], str(it["correct_reasoning"])
                wrong_c = next(k for k in it["options"] if k != right_c)
                wrong_r = next(k for k in it["reasoning_options"] if k != right_r)
                choice = right_c if sc >= 1 else wrong_c
                reason = right_r if sc == 2 else wrong_r
                w.writerow([f"std_{s + 1:02d}", kind_label, form, it["id"], it.get("pair_id"), it["phase"],
                            int(it["phase"] == ab.NEDV), choice, right_c, reason, right_r,
                            int(choice == right_c), int(reason == right_r), sc, 20000, 20010, 0, 0, "2027-01-12T08:00:00"])


def idx(item_id, items=FORM_A):
    return next(j for j, it in enumerate(items) if it["id"] == item_id)


def test_statistics_helpers():
    assert ab.cronbach_alpha([[1, 1], [2, 2], [0, 0]]) == pytest.approx(1.0)
    assert ab.cronbach_alpha([[0, 1], [1, 0], [1, 1], [0, 0]]) == pytest.approx(0.0)
    assert ab.pearson([1, 2, 3], [2, 4, 6]) == pytest.approx(1.0)
    assert ab.pearson([1, 1, 1], [1, 2, 3]) is None


def test_negative_item_drops_its_pair_and_post_applies_it(tmp_path):
    neg = TARGET_A[5]
    flat = TARGET_A[9]
    hard = TARGET_A[14]
    pre_csv = tmp_path / "pre.csv"
    write_csv(pre_csv, FORM_A, "pre", special={idx(neg["id"]): "negative", idx(flat["id"]): "flat",
                                                idx(hard["id"]): "hard"})
    res, base = ab.run("pre", str(pre_csv), out_dir=str(tmp_path))
    assert res["n_siswa"] == 39 and res["k_target"] == 20 and res["alpha"] > 0.7

    stats = {s["item_id"]: s for s in res["butir_target"]}
    assert stats[neg["id"]]["r_terkoreksi"] < 0
    assert stats[flat["id"]]["tanpa_variasi"] and stats[flat["id"]]["r_terkoreksi"] is None
    assert stats[hard["id"]]["p"] < 0.15 and stats[hard["id"]]["r_terkoreksi"] > 0.1  # very hard, still kept
    assert [c["item_id"] for c in res["keputusan"]["kandidat"]] == [neg["id"]]
    assert res["keputusan"]["pasangan_gugur"] == [neg["pair_id"]]
    assert res["alpha_setelah_gugur"] > res["alpha"]
    assert res["skor_siswa"][0]["maks_target_dipakai"] == 38
    assert len(res["butir_nedv"]) == 4
    assert os.path.exists(base + ".json") and "Keputusan" in open(base + ".md", encoding="utf-8").read()
    assert res["skrip_sha256"] == ab.script_sha256()

    post_csv = tmp_path / "post.csv"
    write_csv(post_csv, FORM_B, "post")
    with pytest.raises(SystemExit):
        ab.run("post", str(post_csv), out_dir=str(tmp_path))
    post, _ = ab.run("post", str(post_csv), keputusan=base + ".json", out_dir=str(tmp_path))
    assert post["bentuk"] == "B" and post["keputusan"]["pasangan_gugur"] == [neg["pair_id"]]
    assert post["keputusan"]["kandidat"] == []  # post-test never adds drops
    assert post["skor_siswa"][0]["maks_target_dipakai"] == 38
    assert not post["peringatan"]


def test_more_than_four_candidates_drops_nothing(tmp_path):
    phases = {}
    for it in TARGET_A:
        phases.setdefault(it["phase"], []).append(it)
    bad = [items[0] for items in phases.values()]  # 5 candidates, one per phase
    p = tmp_path / "pre.csv"
    write_csv(p, FORM_A, "pre", special={idx(it["id"]): "negative" for it in bad})
    res, _ = ab.run("pre", str(p), out_dir=str(tmp_path))
    assert len(res["keputusan"]["kandidat"]) == 5
    assert res["keputusan"]["pasangan_gugur"] == [] and "keterbatasan" in res["keputusan"]["catatan"]


def test_two_candidates_in_one_phase_drops_nothing(tmp_path):
    phase = TARGET_A[0]["phase"]
    same = [it for it in TARGET_A if it["phase"] == phase][:2]
    p = tmp_path / "pre.csv"
    write_csv(p, FORM_A, "pre", special={idx(it["id"]): "negative" for it in same})
    res, _ = ab.run("pre", str(p), out_dir=str(tmp_path))
    assert len(res["keputusan"]["kandidat"]) == 2 and res["keputusan"]["pasangan_gugur"] == []
    assert "KM-07" in res["keputusan"]["catatan"]


def test_missing_answers_count_zero_and_exclusion(tmp_path):
    p = tmp_path / "pre.csv"
    skip = {(38, j) for j in range(10, len(FORM_A))}  # strongest student ran out of time after item 10
    write_csv(p, FORM_A, "pre", skip=skip)
    res, _ = ab.run("pre", str(p), out_dir=str(tmp_path))
    last = next(s for s in res["skor_siswa"] if s["student_code"] == "std_39")
    assert last["dijawab"] == 10 and res["n_siswa"] == 39
    assert last["skor_target_semua"] <= 20
    res2, _ = ab.run("pre", str(p), exclude=["std_39", "std_01"], out_dir=str(tmp_path))
    assert res2["n_siswa"] == 37 and res2["dikecualikan"] == ["std_01", "std_39"]


def test_distractor_proportions(tmp_path):
    p = tmp_path / "pre.csv"
    write_csv(p, FORM_A, "pre")
    res, _ = ab.run("pre", str(p), out_dir=str(tmp_path))
    s = res["butir_target"][0]
    assert sum(v for k, v in s["tier1"].items()) == pytest.approx(1.0, abs=1e-3)
    # the synthetic data only ever uses the first wrong option, so the other distractors are "not working"
    assert any(x.startswith("tier1") for x in s["pengecoh_tidak_berfungsi"])
