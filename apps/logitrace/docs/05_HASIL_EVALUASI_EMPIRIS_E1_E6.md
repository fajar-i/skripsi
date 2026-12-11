# MODUL 05: STATUS EVALUASI & PENGUJIAN TEKNIS

> **Baseline Terkini (Desember 2026):** Selaras dengan `master/catatan_keputusan_metodologis.md` (KM-01–KM-07), `master/todo_logitrace_lanjutan.md`, dan `master/panduan_ap_lab.md`.

> **Catatan Integritas:** Data manusia (validasi pakar Aiken's V, telaah guru petunjuk RAG, validasi ahli media/materi, pre-test Bentuk A, kuis Zona B, post-test Bentuk B, SUS, observasi, dan wawancara guru) **belum dikumpulkan** karena intervensi baru dimulai **±12 Januari 2027**. Skrip lama di `old/evals_simulated/` memakai data sintetis untuk uji kode analisis saja dan **tidak pernah dikutip sebagai hasil penelitian**.

---

## 1. Pengujian Teknis & Kualitas Kode yang Sudah Berjalan

| Evaluasi / Pengujian | Perintah / Skrip | Hasil Terverifikasi |
|---|---|---|
| **Uji unit & integrasi aplikasi** | `cd apps/logitrace && python -m pytest -q` | **117 test lulus** (regresi nirkabel, bank VoIP, pre/post A/B, persetujuan KM-06, Aiken's V, analisis butir KM-07, SUS, angket 3 butir, instrumen non-tes, RTE, *focus events*). |
| **Validator bank VoIP & tes A/B** | `python data/voip/validate_voip_bank.py` & `validate_voip_prepost.py` | **PASS (0 error, 0 warning)** — 108 butir (9 KC, 27 indikator, kunci 27/27/27/27, bebas bocor guard) & Bentuk A/B (20 target + 4 NEDV per bentuk, kemiripan dengan bank < 0,60). |
| **Uji beban akses serentak 39 siswa** | `python tools/uji_beban.py` (6 Des 2026) | Setelah SQLite mode **WAL + `busy_timeout=30000`**: **0 galat** pada simulasi 39 siswa tes awal bersamaan + 20 kuis; **p95 kirim jawaban tes 0,07 detik** pada tempo dekat kelas (`evals/results/uji_beban_20261206_*.json`). |
| **Latensi mesin L3 & *fallback* statis** | `python evals/benchmark_l3_engine.py` | Mesin deterministik L3 < 10 ms dan saji petunjuk lokal < 50 ms (`evals/results/l3_engine_*.json`). |
| **Uji awal pipeline RAG di muka (DeepSeek)** | `tools/rag_pregenerate.py` (24 Nov 2026) | 108 butir → 108 label & 324 petunjuk; guard menolak 3/324 kebocoran harfiah; latensi pembangkitan di muka p50 = 1,5 dtk, p95 = 2,2 dtk; kesepakatan awal vs label draf: KC $\kappa = 0{,}95$, indikator $\kappa = 0{,}92$. |

---

## 2. Agenda Evaluasi Empiris Enam Jalur (E1–E6, Menunggu Pengambilan Data)

- **E1 (Validitas Isi & Pemetaan Label):** Pengisian lembar pakar (`docs/validasi/lembar_validasi_pakar_voip_P1..P3.xlsx`) oleh 2–3 penelaah → `tools/aiken_v.py` (target $V \ge 0{,}70$ + kesetaraan A–B) & Cohen's $\kappa \ge 0{,}60$ antara label RAG (`labels_rag_voip.json`) vs konsensus pakar.
- **E2 (Mutu Petunjuk Sokratik):** Telaah guru atas 324 petunjuk (`docs/telaah_petunjuk_rag_voip.xlsx` → `tools/rag_review.py import`) + penilaian subsampel oleh 2–3 penilai (target $\text{ICC}(2,1) \ge 0{,}70$).
- **E3 (Akurasi Prediksi Pasca-Kalibrasi):** Butir 7–20 (maks. 546 prediksi, tanpa tebakan cepat RTE) dibandingkan terhadap 3 baseline tanpa-latih (McNemar $p < 0{,}05$, Brier Score, AUC sekunder).
- **E4 (Reproduktifitas Pipeline RAG DeepSeek & Guard):** Pengulangan 3× pada subsampel dengan `temperature = 0`, variasi 2 redaksi *prompt*, serta efektivitas `AnswerLeakageGuard` & `PIIScrubber`.
- **E5 (Kelayakan Teknis & Usability):** Gladi AP 39 ponsel di lab (`panduan_ap_lab.md`), validasi ahli media LORI 2.0 & ahli materi (`tools/rekap_validasi_ahli.py`), **SUS** 39 siswa (`tools/sus_skor.py`, target $\ge 68$), observasi keterlaksanaan, & wawancara guru.
- **E6 (Dampak Belajar & Keseimbangan Fase):** Analisis butir pre-test beku (`tools/analisis_butir_prepost.py`, KM-07), $N\text{-Gain}$, Cohen's $d_z$, RM-ANOVA / Friedman 5 fase Jonassen, analisis dosis-respons, & uji kontrol NEDV ($p > 0{,}05$).
