# TABEL SPESIFIKASI SKENARIO USE CASE SISTEM LOGITRACE (RAG-KT)
## Model Pembelajaran Station Rotation — Layanan VoIP (TP 2.3), XI TKJ 1 SMKN 4 Bandung

---

**Informasi Dokumen:**
- **Sistem:** LogiTrace (Web Evaluasi Formatif Adaptif Berbasis Knowledge Tracing & RAG)
- **Model Pembelajaran:** *Station Rotation* 2 Zona (±135 Menit / 3 JP)
- **Target Sasaran:** Peserta Didik Kelas XI TKJ 1 (**39 Siswa**, sensus), SMK Negeri 4 Bandung
- **Mata Pelajaran / Materi:** Teknologi Jaringan Kabel dan Nirkabel (Fase F) — **TP 2.3 Layanan VoIP**
- **Baseline:** Selaras KM-01–KM-07 (`master/catatan_keputusan_metodologis.md`) & `apps/AGENTS.md`

---

## 1. TABEL RINGKASAN DAFTAR USE CASE

| ID Use Case | Nama Use Case | Aktor Utama | Aktor Pendukung | Konteks Pelaksanaan |
|:---|:---|:---|:---|:---|
| **UC-01** | Autentikasi, Kartu PIN, & Persetujuan Elektronik | Siswa | Guru, SQLite WAL | Awal masuk di Zona B / sebelum pre-test (KM-06) |
| **UC-02** | Pengerjaan Butir Kalibrasi Cold-Start (1–6) | Siswa | Engine L3, SQLite WAL | Awal latihan kuis Zona B (butir 1–6) |
| **UC-03** | Pengerjaan Butir Adaptif ZPD (7–20) & RTE | Siswa | Engine L3, SQLite WAL | Inti latihan Zona B (butir 7–20) |
| **UC-04** | Permintaan Bantuan Sokratik (`pregenerated`) | Siswa | HintService, Engine L3 | Saat ragu/salah 2× berturut di Zona B (luring < 50 ms) |
| **UC-05** | Pemantauan Dasbor Ambient Real-Time | Guru / Peneliti | Engine L3, WebSocket | *Roving teacher* memantau kelas 39 × 9 KC |
| **UC-06** | Pelaksanaan Intervensi Roving Tatap Muka | Guru / Peneliti | Siswa | Pendampingan lisan *Top-3 Stuck* & *Tangga Bantuan* |
| **UC-07** | Rotasi Stasiun & Transisi Ruangan | Guru, Siswa | — | Pertukaran Kelompok A (20) ↔ Kelompok B (19) |
| **UC-08** | Ringkasan Sesi & Rekomendasi *Peer-Tutoring* | Guru / Peneliti | SummaryService, Siswa | Penutup pertemuan (*deterministic fallback* saat luring) |
| **UC-09** | Pelabelan & Kurasi Bank Soal | Guru / Peneliti | BM25 + DeepSeek (di muka) / T1 | Persiapan sebelum kelas (E1) & antrean tinjauan dasbor |
| **UC-10** | Manajemen Sesi, Kartu Login, & Tes Pre/Post A/B + SUS | Guru / Peneliti | Siswa, SQLite WAL | Cetak 39 kartu, buka/tutup tes A/B (KM-01), SUS & angket |
| **UC-11** | Audit Trail Append-Only, Backup WAL, & Ekspor Riset | Peneliti / Guru | SQLite WAL | Ekspor JSON/CSV & `tools/cadangkan_db.py` (E1–E6) |

---

## 2. TABEL SKENARIO USE CASE TERINCI

### TABEL UC-01: Autentikasi, Kartu PIN, & Persetujuan Elektronik

| Atribut Skenario | Keterangan Spesifikasi |
|:---|:---|
| **ID / Nama** | **UC-01 — Autentikasi, Kartu PIN, & Persetujuan Elektronik (KM-06)** |
| **Aktor** | Siswa XI TKJ 1 (`std_01`–`std_39`), Guru/Peneliti, SQLite WAL |
| **Pra-kondisi** | 1. Ponsel siswa tersambung ke SSID AP khusus tanpa internet (data seluler mati).<br>2. Siswa membuka `http://192.168.50.10:8000/student/` (atau memindai QR kartu).<br>3. Server berjalan 1 worker (`jalankan_kelas.bat`). |
| **Alur Utama** | 1. Siswa memilih kode anonim (`std_01`–`std_39`), mengisi PIN 4 angka dari kartu, dan kode kelas di proyektor.<br>2. Sistem memverifikasi PIN dan `device_token_hash` (1 perangkat aktif per akun) lalu mencatat `auth_events`.<br>3. Jika belum menyetujui (`consent_at IS NULL`), sistem menampilkan halaman Syarat & Ketentuan (KM-06).<br>4. Siswa mencentang persetujuan dan klik **"Setuju dan lanjutkan"** → server mencatat `consent_at` dan `consent_version`.<br>5. Sistem menginisialisasi/memuat status penguasaan awal $m_{s,k} = 0{,}25$ pada 9 KC VoIP dan menampilkan layar kelas. |
| **Alur Alternatif** | **A1 (Siswa menolak ikut penelitian):** Siswa memilih **"Saya tidak ingin ikut"**, diarahkan belajar dengan LKPD kertas tanpa pencatatan data penelitian (tidak memengaruhi nilai).<br>**A2 (Masuk di perangkat lain):** Akun di perangkat lama otomatis keluar; guru dapat mengeluarkan perangkat dari tab Kartu. |

---

### TABEL UC-02: Pengerjaan Butir Kalibrasi Cold-Start (Butir 1–6)

| Atribut Skenario | Keterangan Spesifikasi |
|:---|:---|
| **ID / Nama** | **UC-02 — Pengerjaan Butir Kalibrasi Cold-Start (Butir 1–6)** |
| **Aktor** | Siswa XI TKJ 1, Deterministic Math Engine L3, SQLite WAL |
| **Alur Utama** | 1. Sistem menyajikan 6 butir kalibrasi terstandar berurutan tingkat kesulitan 1, 1, 2, 2, 3, 3 dari 4 KC pertemuan pertama (termasuk akar DAG `VOIP_CONCEPT`).<br>2. Siswa memilih opsi (A–D) dan menekan **"Cek Jawaban"**.<br>3. Server mengukur waktu jawab sejak soal disajikan dan memeriksa RTE (`engine/rte.py`).<br>4. Jika sah (bukan tebakan cepat), Engine L3 memperbarui $m$ secara deterministik dan menyimpan ke `interactions` dengan `is_calibration = TRUE`.<br>5. Setelah butir ke-6, sistem beralih ke Siklus Adaptif ZPD (UC-03). |
| **Aturan Audit** | Seluruh interaksi berpenanda `is_calibration = TRUE` dikeluarkan otomatis dari perhitungan akurasi prediksi Jalur E3. |

---

### TABEL UC-03: Pengerjaan Butir Adaptif ZPD (Butir 7–20) & Penanda Kualitas Respons

| Atribut Skenario | Keterangan Spesifikasi |
|:---|:---|
| **ID / Nama** | **UC-03 — Pengerjaan Butir Adaptif ZPD (Butir 7–20) & Penanda RTE / Focus** |
| **Aktor** | Siswa XI TKJ 1, Deterministic Math Engine L3, SQLite WAL |
| **Alur Utama** | 1. Selector ZPD memfilter butir belum dijawab dengan seluruh prasyarat DAG $m \ge 0{,}60$ dan peluang benar $\hat{p}(q) = \sigma(\mathrm{logit}(m_{s,k_q}) + \theta_{d_q}) \in [0{,}60;\ 0{,}85]$.<br>2. Selama butir tampil, halaman mengirim event `hidden`/`visible` ke `POST /api/quiz/focus` (`focus_events`) bila siswa keluar aplikasi $\ge 3$ detik.<br>3. Siswa menjawab (atau membuka petunjuk lewat UC-04).<br>4. Server memeriksa ambang baca RTE (3–10 detik). Jika terlalu cepat (`is_rapid_guess = TRUE`), skor $m$ tidak diubah dan muncul pesan agar siswa membaca soal dulu; jika sah, $m \in [0{,}02;\ 0{,}98]$ diperbarui (< 10 ms) dengan $h = 1{,}0$ atau $0{,}5$.<br>5. Baris disimpan *append-only* ke `interactions` dan disiarkan ke dasbor guru via WebSocket. |

---

### TABEL UC-04: Permintaan Bantuan Sokratik (`pregenerated`)

| Atribut Skenario | Keterangan Spesifikasi |
|:---|:---|
| **ID / Nama** | **UC-04 — Permintaan Bantuan Sokratik Bertingkat (`LOGITRACE_HINT_MODE=pregenerated`)** |
| **Aktor** | Siswa XI TKJ 1, `HintService`, SQLite WAL |
| **Pra-kondisi** | Sebelum kelas: 324 petunjuk (108 butir × 3 tingkat) sudah dibangkitkan via BM25 + DeepSeek, lolos `AnswerLeakageGuard`, dan ditelaah guru (`ditinjau_guru`). |
| **Alur Utama** | 1. Siswa menekan **"Buntu? Minta Petunjuk"** (atau panel terbuka otomatis setelah 2 kali salah beruntun pada KC yang sama) dan memilih Level 1, 2, atau 3.<br>2. Dalam mode kelas `pregenerated` (luring tanpa internet), `HintService` mengambil petunjuk RAG berstatus `ditinjau_guru`/`divalidasi_pakar` dari berkas lokal (< 50 ms).<br>3. Jika belum berstatus ditinjau, sistem menyajikan petunjuk terkurasi (indikator L1/L3 → butir L2 → KC) lalu petunjuk generik.<br>4. Kejadian dicatat di `hint_events` dan pengali perolehan penguasaan pada butir tersebut menjadi $h = 0{,}5$. |

---

### TABEL UC-05 s.d. UC-08: Dasbor Roving, Rotasi Stasiun, & Ringkasan Kelas

- **UC-05 (Dasbor Ambient):** Menampilkan kartu **Top-3 Stuck Students**, daftar siswa menjawab terlalu cepat (RTE) & keluar dari LogiTrace (`focus_events`), topik perlu dibahas ulang, serta peta panas **39 × 9 KC** via WebSocket.
- **UC-06 (*Roving Scaffolding*):** Peneliti/guru mendatangi siswa prioritas dan memberi pertanyaan pemantik lisan sesuai 5 fase Jonassen & *Tangga Bantuan*.
- **UC-07 (Rotasi Stasiun):** Kelompok A (20 siswa) & Kelompok B (19 siswa) bertukar antara **Zona A (20 PC : 20 VM praktik VoIP)** dan **Zona B (ponsel LogiTrace + anotasi)** dalam lab yang sama (±50' per rotasi + 5' transisi).
- **UC-08 (Ringkasan Sesi T3):** Menghitung agregasi 9 KC dan pasangan *peer-tutoring* (Tutor $m \ge 0{,}70$, Mentee $m \le 0{,}45$, maks 2 mentee/tutor). Saat luring tanpa internet, `summary_service.py` otomatis menggunakan *deterministic fallback* lokal.

---

### TABEL UC-09 s.d. UC-11: Kurasi Bank, Tes Pre/Post A/B + SUS, & Audit Trail

- **UC-09 (Pelabelan & Validasi):** Bank penelitian dilabeli di muka via BM25 + DeepSeek (`rag_pregenerate.py`) dan divalidasi 2–3 penelaah memakai Aiken's V ≥ 0,70 (`aiken_v.py`). Antarmuka dasbor "Cek soal" memakai pengklasifikasi kata kunci deterministik (`labeling_service.py`).
- **UC-10 (Tes Pre/Post A/B, Kartu, SUS & Angket):**
  - Guru mencetak 39 kartu PIN + QR lokal (`/teacher/cards.html` + `/assets/qrcode.js`).
  - Guru membuka **Pre-test Bentuk A** (P1) dan **Post-test Bentuk B** (pertemuan akhir) untuk seluruh 39 siswa (tidak bersilang, KM-01), masing-masing 24 butir two-tier (20 target + 4 NEDV fiber optik), batas waktu bawaan 40 menit.
  - Setelah tes awal: angket singkat 3 butir; setelah tes akhir: butir ke-3 angket dilanjutkan kuesioner **SUS 10 butir** di layar siswa.
- **UC-11 (Audit Trail, Ekspor, & Backup WAL):**
  - Ekspor `/api/export/audit-logs`, CSV hasil tes A/B (masukan skrip beku `tools/analisis_butir_prepost.py`), CSV SUS (`tools/sus_skor.py`), dan CSV angket.
  - Pencadangan harian memakai `python tools\cadangkan_db.py` (SQLite online backup API).
