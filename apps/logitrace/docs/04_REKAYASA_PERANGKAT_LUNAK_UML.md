# MODUL 04: REKAYASA PERANGKAT LUNAK (DIAGRAM UML & USE CASE)

> **Baseline Terkini (Desember 2026):** Selaras dengan implementasi `apps/logitrace/` (WP1–WP10 selesai) dan keputusan KM-01–KM-07. Target kelas adalah **39 siswa XI TKJ 1**, **9 KC VoIP (TP 2.3)**, **108 butir formatif**, **tes pre/post A/B (24 butir two-tier)**, **halaman persetujuan (KM-06)**, **SUS & angket 3 butir**, **SQLite WAL lokal**, dan **AP khusus luring** (tanpa pgvector/9router di kelas).

## Pemodelan Swimlane Activity Diagram, Use Case Diagram, & Spesifikasi Skenario

---

### 1. Ikhtisar Diagram Rekayasa Perangkat Lunak

Berkas diagram sumber tersedia di folder `docs/diagrams/`:

| Diagram | Berkas Sumber (`.drawio`) | Versi Editable (`.drawio.png`) | Versi Vektor (`.svg`) | Pratinjau (`.png`) |
|:---|:---|:---|:---|:---|
| **Activity Diagram (Station Rotation)** | [`activity_diagram_station_rotation.drawio`](file:///c:/kuliah/semester_7/skripsi/apps/logitrace/docs/diagrams/activity_diagram_station_rotation.drawio) | [`activity_diagram_station_rotation.drawio.png`](file:///c:/kuliah/semester_7/skripsi/apps/logitrace/docs/diagrams/activity_diagram_station_rotation.drawio.png) | [`activity_diagram_station_rotation.svg`](file:///c:/kuliah/semester_7/skripsi/apps/logitrace/docs/diagrams/activity_diagram_station_rotation.svg) | [`activity_diagram_station_rotation.png`](file:///c:/kuliah/semester_7/skripsi/apps/logitrace/docs/diagrams/activity_diagram_station_rotation.png) |
| **Use Case Diagram (System Boundary)** | [`use_case_diagram_station_rotation.drawio`](file:///c:/kuliah/semester_7/skripsi/apps/logitrace/docs/diagrams/use_case_diagram_station_rotation.drawio) | [`use_case_diagram_station_rotation.drawio.png`](file:///c:/kuliah/semester_7/skripsi/apps/logitrace/docs/diagrams/use_case_diagram_station_rotation.drawio.png) | [`use_case_diagram_station_rotation.svg`](file:///c:/kuliah/semester_7/skripsi/apps/logitrace/docs/diagrams/use_case_diagram_station_rotation.svg) | [`use_case_diagram_station_rotation.png`](file:///c:/kuliah/semester_7/skripsi/apps/logitrace/docs/diagrams/use_case_diagram_station_rotation.png) |

*(Catatan: diagram gambar `.drawio`/`.png`/`.svg` menggambarkan alur konseptual umum Station Rotation; rincian operasional VoIP dan KM-01–KM-07 merujuk narasi di bawah dan `TABEL_USE_CASE_SCENARIO.md`.)*

---

### 2. Activity Diagram (Alur Station Rotation Terpadu, 39 Siswa)

1. **Jalur Siswa (Kelompok A: 20 siswa; Kelompok B: 19 siswa):**
   - Login dengan kode anonim (`std_01`–`std_39`), PIN 4 angka dari kartu cetak, dan kode kelas di proyektor; mencentang persetujuan elektronik (KM-06) saat login pertama.
   - Pada P1 (Pre-test Bentuk A) & P4/P5 (Post-test Bentuk B): memasukkan kode tes 6 karakter, mengerjakan 24 butir two-tier (40') tanpa petunjuk, dilanjutkan angket singkat 3 butir dan (setelah post-test) kuesioner SUS 10 butir.
   - Pada sesi rotasi:
     - **[Zona A]:** Praktikum 1 PC : 1 VM pribadi mengerjakan LKPD 1–4 layanan VoIP (Packet Tracer, Debian 9 DHCP/Asterisk, Yealink/Zoiper5/ATA, WinMTR).
     - **[Zona B]:** Mengerjakan 6 butir kalibrasi awal lalu butir adaptif ZPD (7–20) di ponsel melalui AP khusus luring; dapat membuka petunjuk Sokratik `pregenerated` Lv 1–3, lalu menganotasi konfigurasi dan menyusun rencana titik cek.
2. **Jalur Guru & Peneliti (*Roving Teacher*):**
   - Menampilkan kode kelas, membuka/menutup tes pre/post, dan memantau dasbor ambient real-time via WebSocket: kartu **Top-3 Stuck Students**, daftar tebakan cepat (RTE), daftar keluar aplikasi (`focus_events`), serta peta panas **39 × 9 KC**.
   - Memberikan *scaffolding* lisan berbasis prinsip *guiding, not solving* dan *Tangga Bantuan*.
   - Di akhir sesi, membuka ringkasan kelas T3 (*deterministic fallback* saat luring) beserta rekomendasi *peer-tutoring*.
3. **Jalur Sistem LogiTrace (`backend/app/`):**
   - Menginisialisasi $m_{s,k} = 0{,}25$ pada 9 KC VoIP; menyajikan 6 butir kalibrasi awal (`is_calibration = true`), lalu memilih butir ZPD $\hat{p} \in [0{,}60;\ 0{,}85]$ dengan prasyarat DAG $m \ge 0{,}60$.
   - Memeriksa RTE (`engine/rte.py`): respons di bawah ambang baca dicatat `is_rapid_guess = true` tanpa mengubah $m$.
   - Menyajikan petunjuk dari berkas `pregenerated` (< 50 ms, tanpa internet) dengan penalti $h = 0{,}5$.
   - Menyimpan log `interactions`, `test_responses`, `sus_responses`, dan `angket_responses` secara *append-only* ke SQLite mode WAL (`busy_timeout=30000`).

---

### 3. Ringkasan Skenario Use Case Terinci

Dokumentasi lengkap skenario terstruktur tersedia di [**`TABEL_USE_CASE_SCENARIO.md`**](file:///c:/kuliah/semester_7/skripsi/apps/logitrace/docs/TABEL_USE_CASE_SCENARIO.md) dan [**`USE_CASE_SCENARIO_STATION_ROTATION.md`**](file:///c:/kuliah/semester_7/skripsi/apps/logitrace/docs/USE_CASE_SCENARIO_STATION_ROTATION.md):

1. **UC-01: Autentikasi, Kartu PIN, & Persetujuan Elektronik** (`std_01`–`std_39`, PIN + kode kelas, gerbang KM-06 `consent_at`, inisialisasi $m = 0{,}25$ pada 9 KC).
2. **UC-02: Pengerjaan Butir Kalibrasi Cold-Start (Butir 1–6)** (6 butir kesulitan 1, 1, 2, 2, 3, 3 pada 4 KC pertemuan pertama termasuk akar DAG, `is_calibration = TRUE`).
3. **UC-03: Pengerjaan Butir Adaptif ZPD (Butir 7–20) & Penanda RTE** (interval $\hat{p} \in [0{,}60;\ 0{,}85]$, prasyarat DAG $m \ge 0{,}60$, pengecekan tebakan cepat `rte.py` & `focus_events`, log append-only).
4. **UC-04: Permintaan Bantuan Sokratik (`pregenerated`)** (3 tingkat petunjuk hasil BM25 + DeepSeek di muka yang ditelaah guru, < 50 ms luring tanpa internet, penalti $h = 0{,}5$, fallback petunjuk terkurasi).
5. **UC-05: Pemantauan Dasbor Ambient Real-Time** (peta panas 39 × 9 KC via WebSocket, kartu *Top-3 Stuck Students*, panel tebakan cepat & keluar aplikasi).
6. **UC-06: Intervensi Roving Tatap Muka** (guru/peneliti mendatangi siswa prioritas dan memberi *scaffolding* lisan sesuai fase Jonassen).
7. **UC-07: Rotasi Stasiun & Transisi Ruangan (Zona A ↔ Zona B)** (pertukaran kelompok A 20 siswa & B 19 siswa di ruangan yang sama).
8. **UC-08: Ringkasan Sesi & Rekomendasi *Peer-Tutoring*** (agregasi 9 KC, matching Tutor $m \ge 0{,}70$ & Mentee $m \le 0{,}45$, *deterministic fallback* saat luring).
9. **UC-09: Pelabelan & Kurasi Bank Soal** (pipeline riset di muka via BM25 + DeepSeek + Aiken's V, serta antrean telaah guru berbasis kata kunci deterministik di dasbor).
10. **UC-10: Manajemen Sesi, Kartu Login, & Tes Pre/Post A/B + SUS/Angket** (membuat/mengaktifkan sesi, cetak 39 kartu PIN+QR lokal, membuka/menutup pre-test Bentuk A dan post-test Bentuk B, SUS, serta angket 3 butir).
11. **UC-11: Audit Trail Append-Only, Backup WAL, & Ekspor Riset** (ekspor JSON audit log, CSV hasil tes A/B untuk `analisis_butir_prepost.py`, CSV SUS/angket, dan cadangan via `tools/cadangkan_db.py`).
