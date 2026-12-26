"""
Unit tests for frozen thesis analysis scripts (KM-08 / KM-09):
- tools/tesis/kalibrasi.py (RM1 + RM5 profiles + undefined gamma + KM-07 dropped items)
- tools/tesis/bandingkan_gain.py (RM2 dz comparison + paired bootstrap CI + CRI quadrants)
- tools/tesis/kt_vs_diri_vs_tes.py (RM3 3-source convergence + ICC + formative sensitivity)
- tools/tesis/indikator_log.py (RM4 behavioral indicators + Spearman correlations)
- tools/tesis/build_validasi_metakognisi.py (Excel build + 2-rater Aiken's V recap)
"""

import csv
import json
import os
import sys

import numpy as np
from openpyxl import load_workbook

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app import content_bank, metakognisi  # noqa: E402
from tools.tesis import (  # noqa: E402
    bandingkan_gain,
    build_validasi_metakognisi,
    indikator_log,
    kalibrasi,
    kt_vs_diri_vs_tes,
)

VOIP = content_bank._cached("prepost", "voip")


def _write_csv(path, headers, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)


def _make_synthetic_dataset(tmp_path, n_students=18):
    rng = np.random.default_rng(42)
    pre_rows, post_rows = [], []
    self_rows, kt_rows, log_rows = [], [], []
    form_a, form_b = VOIP["form_a"], VOIP["form_b"]
    kc_ids = [it["kc_id"] for it in metakognisi.SELF_ITEMS]
    kc_kodes = [it["kode"] for it in metakognisi.SELF_ITEMS]

    test_hdr = [
        "student_code", "kind", "form", "item_id", "pair_id", "phase", "is_nedv",
        "choice", "correct_option", "reason", "correct_reasoning",
        "tier1_correct", "tier2_correct", "score", "response_time_ms",
        "server_elapsed_ms", "left_app_count", "away_ms_total", "answered_at", "confidence",
    ]

    for s_idx in range(n_students):
        code = f"std_{s_idx + 1:02d}"
        ability = 0.25 + 0.55 * (s_idx / max(1, n_students - 1))
        # Assign deliberate calibration tendencies so all 3 profiles appear at post-test
        bias_shift = -0.25 if s_idx < 5 else (0.0 if s_idx < 12 else 0.30)

        for it in form_a:
            is_nedv = int(it["phase"] == "NEDV_CONTROL")
            p_corr = 0.20 if is_nedv else min(0.85, max(0.10, ability - 0.15))
            u = rng.random()
            sc = 2 if u < p_corr else (1 if u < p_corr + 0.20 else 0)
            # Student 0 has constant confidence=2 at pre-test to trigger undefined gamma
            if s_idx == 0:
                conf = 2
            elif s_idx == 1 and it["id"] == form_a[0]["id"]:
                conf = ""  # missing confidence test
            else:
                # Poorly calibrated at pre-test
                conf = int(np.clip(round(1 + 3 * (0.55 + rng.normal(0, 0.25))), 1, 4))
            pre_rows.append([
                code, "pre", "A", it["id"], it.get("pair_id", ""), it["phase"], is_nedv,
                "A", "A", "1", "1", int(sc >= 1), int(sc == 2), sc, 20000, 21000, 0, 0,
                "2027-01-12T08:00:00+00:00", conf,
            ])

        for it in form_b:
            is_nedv = int(it["phase"] == "NEDV_CONTROL")
            p_corr = 0.20 if is_nedv else min(0.95, max(0.25, ability + 0.25))
            u = rng.random()
            sc = 2 if u < p_corr else (1 if u < p_corr + 0.15 else 0)
            y = 1.0 if sc == 2 else 0.0
            c_norm = np.clip(y + bias_shift + rng.normal(0, 0.10), 0.0, 1.0)
            conf = int(np.clip(round(1 + 3 * c_norm), 1, 4))
            post_rows.append([
                code, "post", "B", it["id"], it.get("pair_id", ""), it["phase"], is_nedv,
                "A", "A", "1", "1", int(sc >= 1), int(sc == 2), sc, 20000, 21000, 0, 0,
                "2027-02-09T08:00:00+00:00", conf,
            ])

        # Self-assessments pre and post
        self_pre = [int(np.clip(round(1 + 3 * (ability * 0.6 + rng.normal(0, 0.15))), 1, 4)) for _ in range(9)]
        self_post = [int(np.clip(round(1 + 3 * (ability + 0.15 + bias_shift * 0.4 + rng.normal(0, 0.10))), 1, 4)) for _ in range(9)]
        self_rows.append([code, "pre", "km08-v1", *self_pre, 35000, "2027-01-12T08:45:00+00:00"])
        self_rows.append([code, "post", "km08-v1", *self_post, 32000, "2027-02-09T08:45:00+00:00"])

        # KT mastery per KC
        for k_idx, (kid, kode) in enumerate(zip(kc_ids, kc_kodes)):
            m = float(np.clip(ability + 0.15 + (k_idx - 4) * 0.02 + rng.normal(0, 0.06), 0.1, 0.98))
            f_acc = float(np.clip(m + rng.normal(0, 0.05), 0.0, 1.0))
            kt_rows.append([code, kode, kid, kode, round(m, 4), "high", 12, 11, round(f_acc, 4), "2027-02-09T08:00:00+00:00"])

        # Formative logs (15 interactions per student)
        for seq in range(1, 16):
            rg = 1 if (s_idx % 4 == 0 and seq == 15) else 0
            mb = float(np.clip(0.25 + seq * 0.04, 0.25, 0.90))
            corr = 1 if rng.random() < (ability + 0.1) else 0
            h_lvl = int(rng.choice([0, 0, 1, 2])) if mb < 0.60 else (1 if rng.random() < 0.15 else 0)
            log_rows.append([
                code, 1 + (seq // 6), seq, f"ITEM_{seq}", kc_ids[seq % 9], kc_kodes[seq % 9],
                corr, 0.5, round(mb, 3), round(min(0.95, mb + 0.05), 3),
                18000, 18500, int(seq <= 6), rg, h_lvl, int(h_lvl > 0), h_lvl,
                int(seq == 7 and s_idx % 3 == 0), 0, "2027-01-19T09:00:00+00:00",
            ])

    pre_csv = tmp_path / "pre.csv"
    post_csv = tmp_path / "post.csv"
    self_csv = tmp_path / "self.csv"
    kt_csv = tmp_path / "kt.csv"
    logs_csv = tmp_path / "logs.csv"
    kep_json = tmp_path / "keputusan.json"

    _write_csv(pre_csv, test_hdr, pre_rows)
    _write_csv(post_csv, test_hdr, post_rows)
    _write_csv(self_csv, ["student_code", "kind", "version", *metakognisi.SELF_IDS, "duration_ms", "submitted_at"], self_rows)
    _write_csv(kt_csv, ["student_code", "kc_kode", "kc_id", "kc_name", "current_mastery", "kt_confidence",
                        "formative_n", "formative_non_rg_n", "formative_accuracy", "last_updated_at"], kt_rows)
    _write_csv(logs_csv, [
        "student_code", "session_number", "sequence_number", "item_id", "kc_id", "kc_kode",
        "response_result", "predicted_p", "mastery_before", "mastery_after",
        "response_time_ms", "server_elapsed_ms", "is_calibration", "is_rapid_guess",
        "hint_level_used", "hint_events_count", "max_hint_level_logged",
        "left_app_count", "away_ms_total", "created_at",
    ], log_rows)
    # Drop pair P01 via KM-07 decision JSON to verify propagation
    kep_json.write_text(json.dumps({"keputusan": {"pasangan_gugur": ["P01"], "digugurkan": []}}), encoding="utf-8")
    return pre_csv, post_csv, self_csv, kt_csv, logs_csv, kep_json


def test_kalibrasi_rm1_profiles_gamma_and_dropped_items(tmp_path):
    pre_csv, post_csv, _, _, _, kep_json = _make_synthetic_dataset(tmp_path)
    res = kalibrasi.analyze_calibration(str(pre_csv), str(post_csv), str(kep_json))
    assert res["n_paired_students"] == 18
    assert len(res["script_sha256"]) == 64
    assert "P01" in res["inputs"]["dropped_pairs"]

    # Student 0 had constant pre confidence -> gamma undefined at pre -> excluded_undefined_n >= 1
    gm = res["primary_binary_target"]["gamma"]
    assert gm["excluded_undefined_n"] >= 1
    assert gm["n"] + gm["excluded_undefined_n"] == 18

    # Student 1 had 1 missing confidence on item 0 (which is P01, dropped!) -> rated 19 target items
    st0 = next(s for s in res["per_student"] if s["student_code"] == "std_01")
    assert st0["pre_binary"]["n_rated"] == 19  # 20 target - 1 dropped pair P01
    assert st0["pre_binary"]["gamma"] is None

    # All three calibration profiles should be populated
    counts = res["post_profiles"]["counts"]
    assert counts["terlalu_yakin"] > 0 and counts["kurang_yakin"] > 0 and counts["akurat"] > 0
    assert sum(counts.values()) == 18


def test_bandingkan_gain_rm2(tmp_path):
    pre_csv, post_csv, _, _, _, kep_json = _make_synthetic_dataset(tmp_path)
    res = bandingkan_gain.analyze_gain_comparison(str(pre_csv), str(post_csv), str(kep_json))
    assert res["n_paired"] == 18
    comp = res["comparison_primary_binary"]
    assert comp["dz_troubleshooting"] is not None and comp["dz_metakognisi"] is not None
    assert comp["delta_dz_ci95"][0] is not None and comp["delta_dz_ci95"][1] is not None
    assert comp["delta_dz_ci95"][0] <= comp["delta_dz_ts_minus_mk"] <= comp["delta_dz_ci95"][1]
    assert sum(res["cri_breakdown_totals"]["post"].values()) == 18 * 19


def test_kt_vs_diri_vs_tes_rm3(tmp_path):
    _, post_csv, self_csv, kt_csv, _, kep_json = _make_synthetic_dataset(tmp_path)
    res = kt_vs_diri_vs_tes.analyze_convergence(str(post_csv), str(self_csv), str(kt_csv), str(kep_json))
    assert res["n_common_students"] == 18
    assert res["overall_student_level"]["icc_3source"]["icc_2_1"] is not None
    assert len(res["per_kc"]) == 9
    assert res["within_student_profile_summary"]["mean_self_minus_kt"]["n"] == 18


def test_indikator_log_rm4(tmp_path):
    pre_csv, post_csv, _, _, logs_csv, kep_json = _make_synthetic_dataset(tmp_path)
    res = indikator_log.analyze_log_correlations(str(logs_csv), str(pre_csv), str(post_csv), str(kep_json))
    assert res["n_joined_students"] == 18
    for ind in indikator_log.INDICATORS:
        assert ind in res["correlations"]
        assert "vs_delta_cal_accuracy" in res["correlations"][ind]


def test_validation_sheet_build_and_aiken_recap(tmp_path):
    p1 = tmp_path / "P1.xlsx"
    p2 = tmp_path / "P2.xlsx"
    build_validasi_metakognisi.build_workbook(str(p1), rater_code="P1")
    build_validasi_metakognisi.build_workbook(str(p2), rater_code="P2")

    # Simulate raters filling scores:
    # K01..K04 = (4,4) -> V=1.0 lolos; V01 = (3,3) -> V=0.6667 revisi (< 0.70 per KM-03);
    # V02 = (3,4) -> V=0.8333 lolos; V09 = (3,2) -> V=0.5 revisi.
    for path, is_p2 in ((p1, False), (p2, True)):
        wb = load_workbook(path)
        for row in range(2, 6):
            wb["Butir Keyakinan"].cell(row=row, column=4, value=4)
        for row in range(2, 11):
            if is_p2 and row == 10:
                val = 2
            elif is_p2 and row == 3:
                val = 4
            else:
                val = 3
            wb["Penilaian Diri KC"].cell(row=row, column=4, value=val)
        wb.save(path)

    wb_check = load_workbook(p1)
    sheet_text = "\n".join(
        str(c) for row in wb_check["Penilaian Diri KC"].iter_rows(values_only=True) for c in row if c is not None
    )
    assert "Belum mampu" in sheet_text and "IND-V01.1" in sheet_text
    assert "0,70" in str(wb_check["Petunjuk"]["A18"].value)

    recap = build_validasi_metakognisi.compute_aiken_recap([str(p1), str(p2)])
    assert recap["raters"] == ["P1", "P2"]
    assert recap["min_v"] == 0.70
    assert len(recap["items"]) == 13  # 4 confidence aspects + 9 KC statements
    by_code = {it["code"]: it for it in recap["items"]}
    assert by_code["K01"]["aiken_v"] == 1.0 and by_code["K01"]["status"] == "lolos"
    assert by_code["V01"]["aiken_v"] == 0.6667 and by_code["V01"]["status"] == "revisi"
    assert by_code["V02"]["aiken_v"] == 0.8333 and by_code["V02"]["status"] == "lolos"
    assert by_code["V09"]["aiken_v"] == 0.5 and by_code["V09"]["status"] == "revisi"
