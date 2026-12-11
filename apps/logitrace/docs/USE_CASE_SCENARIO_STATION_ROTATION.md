# SPESIFIKASI USE CASE SCENARIO & ACTIVITY DIAGRAM SISTEM LOGITRACE (RAG-KT)
## Model Pembelajaran Station Rotation — Layanan VoIP (TP 2.3), XI TKJ 1 SMKN 4 Bandung

---

**Identitas Dokumen:**
- **Sistem:** LogiTrace (Web Evaluasi Formatif Adaptif Berbasis Knowledge Tracing & RAG)
- **Konteks Pembelajaran:** *Station Rotation* 2 Zona dalam 1 Ruang Lab (±135 Menit / 3 JP)
- **Target Sasaran:** Peserta Didik Kelas XI TKJ 1 (**39 Siswa**, sensus), SMK Negeri 4 Bandung
- **Elemen & Materi:** Teknologi Jaringan Kabel dan Nirkabel (Fase F) — **TP 2.3 Layanan VoIP** (`2.3.1`–`2.3.6`)
- **Kontrol NEDV:** TP 2.4–2.5 Jaringan Fiber Optik (4 butir pada tes pre/post)
- **Baseline:** Selaras KM-01–KM-07 (`master/catatan_keputusan_metodologis.md`), `apps/AGENTS.md`, dan `panduan_ap_lab.md`

---

## 1. Konteks Pedagogis & Tata Ruang *Station Rotation*

Pembelajaran dilaksanakan dalam **1 ruang Laboratorium Komputer TKJ** yang dibagi menjadi **Zona A (20 PC : 20 VM praktik VoIP)** dan **Zona B (evaluasi adaptif ponsel lewat AP khusus luring + anotasi konfigurasi + *roving teacher*)**. Kelompok A (**20 siswa**) dan Kelompok B (**19 siswa**) bertukar zona satu kali setiap pertemuan (50' Rotasi 1 → 5' transisi → 50' Rotasi 2), diawali 10' pembukaan dan diakhiri 20' pleno refleksi (pada P1 ditambah *pre-test* Bentuk A 40' & angket; pada pertemuan akhir ditambah *post-test* Bentuk B 40' & SUS).

---

## 2. Identifikasi Aktor & Batas Sistem

| Simbol | Aktor / Komponen | Peran Utama |
|:---|:---|:---|
| `ACT-01` | **Siswa XI TKJ 1 (`std_01`–`std_39`)** | Login dengan kartu PIN + kode kelas, mencentang persetujuan KM-06, mengerjakan kuis adaptif/tes pre-post/angket/SUS di Zona B, serta praktikum 1:1 di Zona A. |
| `ACT-02` | **Guru Pengampu / Peneliti (*Roving Teacher*)** | Membuka sesi/tes, memantau *Top-3 Stuck Students*, RTE, & `focus_events`, melakukan *scaffolding* lisan, menelaah butir/petunjuk sebelum kelas, dan menutup sesi dengan ringkasan T3. |
| `ACT-03` | **Deterministic Engine L3** | Menghitung $\hat{p}(q)$, memperbarui $m \in [0{,}02;\ 0{,}98]$ (< 10 ms), menyeleksi butir ZPD $[0{,}60;\ 0{,}85]$ sesuai DAG 9 KC, serta mengecek RTE (`rte.py`). |
| `ACT-04` | **Pipeline RAG di Muka & Layanan Luring** | BM25 (96 potongan) + DeepSeek (`deepseek-chat`) di muka untuk label & 324 petunjuk; kelas luring memakai `LOGITRACE_HINT_MODE=pregenerated` (< 50 ms) dan *deterministic fallback* ringkasan T3. |
| `ACT-05` | **SQLite WAL Append-Only Datastore** | Menyimpan basis data di laptop peneliti (`logitrace.db`, WAL + `busy_timeout=30000`); tabel respons bersifat *append-only*. |

---

## 3. Diagram & Skenario Use Case Terinci (`UC-01` s.d. `UC-11`)

Berkas diagram sumber tersedia di `docs/diagrams/activity_diagram_station_rotation.*` dan `docs/diagrams/use_case_diagram_station_rotation.*`. Rincian skenario per tabel (pra-kondisi, alur utama, alur alternatif, dan aturan bisnis) terdokumentasi di [**`TABEL_USE_CASE_SCENARIO.md`**](file:///c:/kuliah/semester_7/skripsi/apps/logitrace/docs/TABEL_USE_CASE_SCENARIO.md).

Ringkasan alur *end-to-end* saat kelas berlangsung di lab:

```text
[P1 / PERTEMUAN AKHIR: TES A/B SERENTAK 39 PONSEL VIA AP KHUSUS TANPA INTERNET]
  Guru buka Pre-test (A) / Post-test (B) ──► Siswa login (std_01..std_39 + PIN + Kode Kelas)
    ──► Persetujuan Elektronik (KM-06, sekali di awal)
    ──► Tes Two-Tier 24 Butir (20 Target 5 Fase Jonassen + 4 NEDV Fiber Optik; 40 menit)
    ──► Angket 3 Butir (setelah pre & post) + Kuesioner SUS 10 Butir (setelah post-test)

[SESI STATION ROTATION DI ZONA A & ZONA B]
  Kelompok A (20 siswa) <-> Kelompok B (19 siswa)
    ├─ Zona A: Praktik LKPD 1–4 VoIP pada 20 PC / VM Debian 9 (1:1) + IP Phone Yealink + ATA
    └─ Zona B: Kuis LogiTrace (6 Kalibrasi -> 14 ZPD pada 9 KC VoIP, p_hat in [0.60, 0.85])
                ├─ RTE check (< ambang baca -> is_rapid_guess, m tidak berubah)
                ├─ Focus tracking (pindah tab/aplikasi >= 3 dtk -> focus_events)
                ├─ Petunjuk Lv 1–3 mode pregenerated (< 50 ms luring, penalti h = 0.5)
                └─ Dasbor Guru WebSocket: Top-3 Stuck, RTE, Keluar App, Heatmap 39x9 KC
  Pleno Penutup: Ringkasan T3 (deterministic fallback luring) + Rekomendasi Peer-Tutoring
  Pasca-Pertemuan: `python tools\cadangkan_db.py` + salin ke flashdisk
```
