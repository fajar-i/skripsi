# Desain Sistem RAG-KT "LogiTrace" (Versi VoIP, per Desember 2026)

> **Status Dokumen:** Diselaraskan per 13 Desember 2026 dengan `master/catatan_keputusan_metodologis.md` (KM-01–KM-07), `master/draf_modul_ajar_voip_v2.md`, `master/panduan_ap_lab.md`, `apps/AGENTS.md`, perbaikan multi-sesi (`student_quiz.py` & `zpd_selector.py`), skrip `evals/e3_predictive_accuracy.py` & `evals/e6_learning_impact.py`, serta `proposal/proposal_skripsi_bab_1_2_3_revisi_voip.docx`.

## Evaluasi Formatif Adaptif Berbasis Penalaran untuk SMK TKJ — Desain Sistem dan Ekosistem Pembelajaran Terpadu

**Konteks:** Skripsi R&D (ADDIE) · 1 SMK (SMKN 4 Bandung) · 1 kelas sensus (39 siswa XI TKJ 1) · 4–5 pertemuan intervensi tatap muka (@ 3 JP / ±135 menit, mulai ±12 Januari 2027) · Laboratorium komputer 20 PC (rasio fisik 1:2 untuk 39 siswa → 1:1 per siswa di Zona A)  
**Elemen Kurikulum:** *Teknologi Jaringan Kabel dan Nirkabel* (Kurikulum Merdeka Fase F TKJ)  
* **Target Intervensi (4–5 Pertemuan):** **TP 2.3 — Menerapkan instalasi dan konfigurasi layanan Voice over IP (VoIP)** (`2.3.1`–`2.3.6`)  
* **Kompetensi Prasyarat:** TP 2.1–2.2 (jaringan kabel & nirkabel, sudah diajarkan pada semester ganjil; bank butir nirkabel tetap tersimpan untuk uji regresi)  
* **Kontrol NEDV (*Non-Equivalent Dependent Variable*, 4 Butir):** TP 2.4–2.5 (Instalasi dan Perbaikan Jaringan Fiber Optik; belum diajarkan hingga *post-test* selesai)  
**Status Desain:** Final Siap Validasi & Gladi · **Prinsip Utama:** *Training-free* (tidak ada pelatihan jaringan saraf dari nol). Pipeline RAG dijalankan **di muka** berbasis basis pengetahuan kurikulum (96 potongan + BM25 + DeepSeek `deepseek-chat`) lalu ditelaah guru; saat kelas berlangsung, mesin penguasaan deterministik (< 10 ms) dan penyajian petunjuk `pregenerated` (< 50 ms) beroperasi **luring tanpa internet** pada SQLite lokal.

---

## 0. Ringkasan Satu Halaman

| Pertanyaan Kunci | Keputusan Desain Terpilih |
|:---|:---|
| **Apa yang diprediksi?** | Estimasi peluang keberhasilan menjawab benar pada butir berikutnya ($\hat{p}$), status penguasaan kontinu per KC ($m$), dan rekomendasi bimbingan diagnostik guru (*Top-3 Stuck Students* + *peer-tutoring*). |
| **Dari mana "kecerdasan"-nya?** | Bukan dari pelatihan jaringan saraf (DKT), melainkan dari: (a) basis pengetahuan kurikulum VoIP buatan peneliti bersama rujukan guru (L1: 9 KC, 27 indikator, 96 potongan), (b) pipeline RAG di muka BM25 + DeepSeek dengan *leakage guard* & telaah guru (L2), dan (c) aturan pembaruan penguasaan deterministik + penanda kualitas data RTE/`focus_events` (L3). |
| **Bagaimana mengatasi *cold-start*?** | 6 butir soal kalibrasi awal terstandar (`is_calibration = true`, 2 mudah, 2 sedang, 2 sulit dari 4 KC pertemuan pertama termasuk akar DAG), dijalankan **sekali per siswa lintas sesi** + struktur graf prasyarat (DAG 13 sisi). |
| **Berapa kebutuhan data & bank soal?** | Bank formatif **108 butir kontekstual** (9 KC × 3 indikator × 4 butir) + **24 butir per bentuk tes** (20 target 5 fase Jonassen + 4 kontrol NEDV fiber optik); E3 menguji **seluruh interaksi adaptif pasca-kalibrasi non-RTE** lintas sesi (dan melaporkan irisan butir 7–20 / maks. 546 prediksi). |
| **Bagaimana hosting & infrastrukturnya?** | **Lokal luring di laptop peneliti** (FastAPI + SQLite WAL + `busy_timeout=30000`) via **AP/router Wi-Fi khusus tanpa internet** (port WAN kosong, subnet `192.168.50.0/24`, kapasitas ≥ 45 klien), terpisah dari switch praktik lab VoIP (KM-05). |
| **Bagaimana sistem diuji secara empiris?** | Enam jalur (E1–E6): E1 Aiken's V (≥ 0,70) & κ label RAG (≥ 0,60); E2 telaah guru 324 petunjuk + subsampel ICC (≥ 0,70); E3 akurasi prediksi vs **4 baseline** tanpa pelatihan (termasuk *BKT prior standar*, *cluster bootstrap* & uji level siswa); E4 reproduktifitas RAG (`T = 0`) & guard; E5 teknis luring + SUS (≥ 68) + wawancara + observasi; E6 dampak belajar ($N\text{-Gain}$ aman, $d_z$, RM-ANOVA proporsi gain 5 fase, dosis-respons parsial non-sirkular, kontrol NEDV $p > 0{,}05$). |
| **Status Klaim Ilmiah & Pengendalian Bias** | Intervensi diposisikan sebagai **Ekosistem Pembelajaran Sosio-Teknis Terpadu** (*Station Rotation* 2 zona + *Device-Purpose Split* + *roving teacher* + LogiTrace). Kontribusi spesifik perangkat lunak diuji via **Analisis Dosis-Respons** dan validitas internal dikendalikan oleh **4 butir NEDV**, bentuk paralel A/B, serta penanda RTE/keluar aplikasi. |

---

## 1. Posisi Desain: Pergeseran Paradigma Data (*Content vs Behavioral Corpus*)

| Dimensi Komparasi | Model Jaringan Saraf Konvensional (DKT / RNN) | **Sistem LogiTrace (RAG-KT)** |
|:---|:---|:---|
| **Hakikat Pemodelan Kognitif** | Estimasi variabel laten via *backpropagation* | Pembaruan status penguasaan berbasis aturan heuristik deterministik dipadukan dengan basis pengetahuan kurikulum |
| **Kebutuhan Pelatihan** | Membutuhkan 100.000+ interaksi siswa untuk melatih bobot | **Tanpa pelatihan perilaku (*training-free*)**; aturan penguasaan deterministik (< 10 ms) |
| **Representasi Pengetahuan** | Tersirat (*implicit*) di matriks bobot jaringan saraf | Tertulis eksplisit dalam 9 dokumen KC, 27 indikator, dan 96 potongan basis pengetahuan |
| **Adaptasi ke Materi Baru** | Mengumpulkan ulang korpus perilaku dan melatih ulang | Menyunting berkas KC/indikator/KB dan menjalankan ulang pipeline RAG di muka |
| **Pengambilan Konteks RAG** | Tidak ada / berbasis embedding berat | Retrieval leksikal **BM25** (*deterministik, luring, tanpa pgvector*) |
| **Kebutuhan Data Minimum** | Korpus perilaku siswa masif | Korpus konten kurikulum terstruktur + telaah pakar |
| **Transparansi / Jejak Audit** | Kotak hitam (*black box*) | 100% dapat direkonstruksi dari log SQLite *append-only* |

**Kalimat Kunci:** *"Kebutuhan data bergeser dari korpus perilaku siswa (yang tidak tersedia pada domain kejuruan lokal) menuju korpus konten kurikulum (yang dapat ditulis secara terstruktur oleh pendidik)."*

**Kontribusi Orisinal Penelitian:**
1. Operasionalisasi penalaran *troubleshooting* VoIP lima fase **Jonassen & Hung (2006)** ke dalam 9 KC, 27 indikator (Bloom C1–C5), bank 108 butir, dan tes dua tingkat paralel A/B;
2. Perancangan mesin penguasaan deterministik yang dapat diaudit penuh, dilengkapi penjagaan kualitas respons (**RTE** & **pencatatan keluar aplikasi**);
3. Pipeline RAG di muka berbasis BM25 + DeepSeek (`pregenerated`) yang memungkinkan kelas berjalan luring tanpa kebocoran jawaban maupun data siswa; serta
4. Evaluasi enam jalur (E1–E6) untuk mengukur batas keandalan pendekatan *training-free* pada kelas nyata.

---

## 2. Arsitektur Tiga Lapis (*Three-Tier Architecture*)

```mermaid
flowchart TB
    subgraph L1["L1 — Basis Pengetahuan Kurikulum VoIP (Statis Terkurasi)"]
        KB1["9 KC Layanan VoIP (V01–V09) & 27 Indikator (C1–C5, 5 Fase Jonassen)"]
        KB2["Graf Dependensi Prasyarat (DAG, 13 Sisi, Akar V01)"]
        KB3["96 Potongan Basis Pengetahuan (KB BM25) & Petunjuk Terkurasi"]
    end

    subgraph L2["L2 — Bank Butir & Pipeline RAG di Muka (Sebelum Kelas, Daring)"]
        P0["108 Butir Kontekstual (4/Indikator) + Tes Pre/Post A/B (20 Target + 4 NEDV)"]
        P1["Retrieval BM25 + Pembangkitan DeepSeek (deepseek-chat, T=0, Tanpa Opsi/Kunci/PII)"]
        P2["AnswerLeakageGuard + Telaah Pakar (Aiken's V >= 0,70) & Telaah Guru (324 Petunjuk)"]
    end

    subgraph L3["L3 — Mesin Runtime Deterministik (Saat Kelas: Luring di Laptop + AP Khusus)"]
        R1["Aturan Penguasaan m in [0,02; 0,98] (< 10 ms) + Penanda RTE & Focus Events"]
        R2["Pemilih Butir Adaptif ZPD (p_hat in [0,60; 0,85], Prasyarat DAG m >= 0,60)"]
        R3["Penyajian Petunjuk Pregenerated (< 50 ms) & Layanan Guru T1/T3"]
    end

    L1 --> L2
    L2 --> L3
    L3 --> UI1["Web Siswa Mobile-First (Zona B: Kuis, Tes A/B, Persetujuan, SUS, Angket)"]
    L3 --> UI2["Dasbor Guru Real-Time (Top-3 Stuck, Heatmap, Kontrol Tes, Ringkasan)"]
    R1 --> LOG["SQLite WAL Append-Only (Lokal Laptop Peneliti)"]
```

| Tugas Sistem | Komponen Penanggung Jawab | Alasan Desain |
|:---|:---|:---|
| Membaca stem soal + konteks KB untuk menyusun draf label dan 324 petunjuk Sokratik | **Pipeline RAG di muka (BM25 + DeepSeek `deepseek-chat`)** | Dilakukan sebelum kelas sehingga aman dari gangguan internet, rendah biaya, dan semua petunjuk sempat ditelaah guru. |
| Menghitung status penguasaan ($m$), seleksi ZPD + DAG, deteksi RTE, penskoran tes, dan ringkasan fallback | **Mesin Deterministik L3 (FastAPI + Python)** | Instan (< 10 ms), bebas halusinasi, berjalan luring penuh, dan dapat diaudit 100%. |

---

## 3. L1 — Basis Pengetahuan Kurikulum VoIP (`apps/logitrace/data/voip/`)

Disusun berdasarkan Capaian Pembelajaran Kurikulum Merdeka Fase F TKJ elemen *Teknologi Jaringan Kabel dan Nirkabel*, **TP 2.3 (Layanan VoIP)** (`kcs_voip.json`, `dag_voip.json`, `indikator_voip.json`, `tools/build_kb_voip.py`):

### 3.1 Daftar 9 Knowledge Components (`V01`–`V09`) & Prasyarat DAG (13 Sisi)

| Kode | ID KC | Nama & Cakupan Inti | TP | Prasyarat Langsung |
|:-:|:---|:---|:-:|:---|
| **V01** | `VOIP_CONCEPT` | Konsep & komponen VoIP (IP-PBX/softswitch, IP phone, softphone, ATA, telepon analog) | 2.3.1 | *(Akar DAG)* |
| **V02** | `VOIP_SIGNALING` | Protokol pensinyalan SIP (`:5060`, `REGISTER`/`INVITE`/`BYE`, kode respons) & SCCP (`:2000`) | 2.3.1 | `V01` |
| **V03** | `VOIP_NETWORK` | IP statis server, DHCP & gateway klien, mode adapter VM *Bridged* vs *NAT*, uji `ping` | 2.3.3 | `V01` |
| **V04** | `VOIP_SIM_CISCO` | Simulasi Packet Tracer: DHCP pool + `option 150`, `telephony-service`, `ephone-dn`, *voice VLAN* | 2.3.2 | `V02`, `V03` |
| **V05** | `VOIP_SERVER_SETUP` | Debian 9: `/etc/network/interfaces`, `apt-cdrom`, `isc-dhcp-server`, `INTERFACESv4`, *backup* | 2.3.3 | `V03` |
| **V06** | `VOIP_DIALPLAN` | Asterisk: `sip.conf` (`username`, `secret`, `host`, `context`), `extensions.conf`, `restart`/`reload` | 2.3.4 | `V02`, `V05` |
| **V07** | `VOIP_CLIENT_REG` | Registrasi klien Yealink, Zoiper5, ATA + telepon analog; status *Registered* & `sip show peers` | 2.3.5 | `V03`, `V06` |
| **V08** | `VOIP_QOS` | Kualitas suara: *latency* (≤ 150 ms ITU-T G.114), *jitter*, *packet loss*, codec (G.711/G.729), WinMTR | 2.3.6 | `V07` |
| **V09** | `VOIP_TROUBLESHOOT` | Diagnosis berlapis jaringan → registrasi → panggilan, uji pembeda, & verifikasi pemulihan | 2.3.6 | `V04`, `V07`, `V08` |

*Aturan Eksekusi Graf:* Butir dari suatu KC hanya disajikan pada tahap adaptif ZPD apabila **seluruh KC prasyarat langsungnya telah mencapai $m \ge 0{,}60$**.

### 3.2 Operasionalisasi 5 Fase Troubleshooting Jonassen & Hung (2006) & Korpus KB (96 Potongan)
Menggantikan TOLT (Tobin & Capie, 1981) yang tidak sesuai dengan konteks konfigurasi jaringan SMK, seluruh 27 indikator (`IND-V01.1`–`IND-V09.3`) dan tes A/B dipetakan ke level kognitif Bloom revisi (**C1–C5**) dan **5 fase Jonassen & Hung (2006)**:
1. *Symptom Recognition* (membedakan tanpa IP, gagal registrasi `401/403/timeout`, terdaftar tetapi gagal panggil `404/486`);
2. *Problem Space Construction* (mengisolasi lapisan jaringan, registrasi, dan panggilan secara berurutan);
3. *Fault Hypothesis Generation* (menghubungkan gejala ke akar penyebab pada `INTERFACESv4`, adapter VM, `secret`, `context`, belum `reload`);
4. *Hypothesis Testing & Evaluation* (memilih uji pembeda: `sip show peers`, `dialplan show`, `syslog`, `asterisk -rvvv`, WinMTR);
5. *Corrective Action & Verification* (memperbaiki konfigurasi, memuat ulang layanan, memverifikasi panggilan dua arah).

Korpus basis pengetahuan (`kb/kb_voip.json`) berjumlah **96 potongan** (definisi 9 KC, 27 indikator, 27 miskonsepsi, kartu gejala → cek, 8 skenario gangguan, dan 15 langkah jobsheet) yang diindeks dengan **BM25** (`kb_retriever.py`).

---

## 4. L2 — Bank Butir & Pipeline RAG di Muka (KM-03 & KM-04)

1. **Bank Soal Formatif (`items_voip.json`):** **108 butir kontekstual** (4 per indikator, 12 per KC: 4 mudah, 4 sedang, 4 sulit), memuat 6 butir kalibrasi awal (`is_calibration = true`, 2 mudah / 2 sedang / 2 sulit dari 4 KC materi P1 termasuk akar `V01`).
2. **Pipeline RAG di Muka (`tools/rag_pregenerate.py`):** Retrieval BM25 mengambil potongan KB paling relevan untuk tiap stem butir (tanpa mengirim opsi jawaban, kunci jawaban, maupun data siswa; disaring `PIIScrubber`), lalu DeepSeek (`deepseek-chat`, `temperature = 0`) membangkitkan **108 label** (`labels_rag_voip.json`) dan **324 petunjuk Sokratik** (`hints_rag_voip.json`, 108 × 3 tingkat), mencatat daftar sumber, model, waktu, dan hash prompt.
3. **Pengawasan & Validasi (E1 & E2):**
   - `AnswerLeakageGuard` memeriksa seluruh petunjuk terhadap kunci, teks opsi ($\ge 4$ karakter), serta akronim alfabetis $\ge 3$ karakter (`SIP`, `RTP`, `NAT`, `BYE`), menolak `4/324` draf LLM (`3` kebocoran awal 24 Nov 2026 + `1` opsi `'SIP'`) dan meloloskan `648/648` cek statis.
   - Seluruh 108 butir bank + 48 butir tes dinilai **2 penelaah (1 dosen ahli `P1` & 1 guru mitra TKJ `P2`)** memakai **Aiken's V ≥ 0,70** (`tools/aiken_v.py`, KM-03; pada $n = 2$, $V$ diskret `{0,667; 0,833; 1,00}` dilaporkan deskriptif bersama kesepakatan skor $\ge 3$) + lembar **Kesetaraan A–B**; label konsensus pakar dibandingkan terhadap label RAG (target $\kappa \ge 0{,}60$; uji awal terhadap label draf: KC $\kappa = 0{,}95$, indikator $0{,}92$).
   - Seluruh 324 petunjuk ditelaah guru mitra (`tools/rag_review.py`, skor mutu holistik 1–4 + keputusan Setuju/Revisi/Tolak) sebelum berstatus `ditinjau_guru`, ditambah penilaian **subsampel berstrata 54 petunjuk** (18 butir × 3 tingkat dari 9 KC) oleh **dosen ahli (`D1`)** & guru untuk **ICC(2,1) $\ge 0{,}70$** via `evals/e2_hint_quality.py` (dilengkapi *weighted $\kappa$*).

---

## 5. L3 — Mesin Runtime Deterministik, Kualitas Respons, & Layanan Guru

### 5.1 Model Peluang & Aturan Pembaruan Penguasaan (`backend/app/engine/cognitive.py`)
Untuk setiap siswa $s$ dan komponen pengetahuan $k$, sistem menyimpan satu nilai penguasaan kontinu $m_{s,k} \in [0{,}02;\ 0{,}98]$ (nilai awal $0{,}25$):
$$\hat{p}(q) = \sigma\big(\mathrm{logit}(m_{s,k_q}) + \theta_{d_q}\big), \qquad \theta_1 = +0{,}9,\ \theta_2 = 0{,}0,\ \theta_3 = -0{,}9$$
$$m \leftarrow \begin{cases} m + \alpha_d (1 - m) h, & \text{jika respons benar } (r = 1) \\ m - \gamma_d m, & \text{jika respons salah } (r = 0) \end{cases}$$
$$\alpha_d = \alpha_0 \big(1 + \beta(d - 1)\big), \qquad \gamma_d = \gamma_0 \big(1 + \beta(3 - d)\big)$$
Dengan nilai dasar heuristik apriori $\alpha_0 = 0{,}30$, $\gamma_0 = 0{,}25$, $\beta = 0{,}40$, $h = 1{,}0$ (mandiri) atau $h = 0{,}5$ (membuka petunjuk), serta peluruhan temporal Ebbinghaus on-read $\tau_k = 60$ hari. Karena tidak dilakukan uji coba terpisah (KM-02), ketahanan terhadap variasi parameter diuji melalui **analisis sensitivitas pasca-intervensi**.

### 5.2 Seleksi Adaptif ZPD & Kalibrasi Cold-Start Lintas Sesi
- **Kalibrasi (6 butir, sekali per siswa lintas sesi):** 6 butir terstandar berurutan kesulitan 1, 1, 2, 2, 3, 3 (`is_calibration = true`), dieksklusi dari Jalur E3; label interaksi memakai `bool(item.is_calibration)` dan bila Sesi 1 terputus sebelum 6 butir, sisanya dituntaskan di awal Sesi 2. KC yang belum terukur diberi estimasi dari klaster prasyarat (`confidence: low`).
- **Adaptif ZPD, Histeresis Mingguan, & Deduplikasi Lintas Sesi (`ZPDSelector`):** Memilih butir belum dijawab **lintas semua sesi siswa** (`prior_answered_ids`, sementara bonus `KC belum tersentuh` memakai `session_answered_item_ids`) dengan prasyarat DAG $m \ge 0{,}60$ (**histeresis lantai $0{,}50$** bila penguasaan tersimpan sebelumnya sudah mencapai $\ge 0{,}60$ agar peluruhan 7 hari tidak mengunci ulang gerbang) dan $\hat{p}(q) \in [0{,}60;\ 0{,}85]$ yang meminimalkan penalti $|\hat{p}(q) - 0{,}72| - 0{,}05 \cdot \mathbb{I}(\text{KC baru sesi ini}) + 0{,}10 \cdot \mathbb{I}(\text{KC sama})$. Bila pita ketat kosong atau kandidat terbuka habis sebelum prasyarat $\ge 0{,}60$, pemilih mengaktifkan mode relaksasi terkendali (`allow_relaxation = True`) serta **relaksasi penghalang progresif** (memilih lapisan KC dengan jumlah induk belum terpenuhi & kedalaman topologis DAG terkecil, tanpa melompat prematur ke puncak `V09`).
- **Evaluasi E3 (`evals/e3_predictive_accuracy.py`):** Dihitung pada **seluruh interaksi adaptif pasca-kalibrasi non-RTE** lintas pertemuan (serta melaporkan irisan butir 7–20 / maks. $14 \times 39 = \mathbf{546\text{ prediksi}}$ untuk komparabilitas).

### 5.3 Penjaga Kualitas Data Respons (RTE & Focus Events)
- **Tebakan Cepat (`engine/rte.py`):** Ambang per butir = 30% perkiraan waktu baca stem + opsi (200 kata/menit), dibatasi 3–10 detik, diukur server sejak butir disajikan. Respons di bawah ambang (`is_rapid_guess = true`) dicatat di `interactions`, tampil di dasbor guru, dan **tidak mengubah $m$**.
- **Keluar Aplikasi (`focus_events`):** Perpindahan tab/aplikasi $\ge 3$ detik saat soal tampil dicatat jumlah dan durasinya secara deskriptif (tanpa merekam isi aktivitas di luar LogiTrace dan tanpa mengubah $m$).

### 5.4 Penyajian Petunjuk Luring & Layanan Guru
- **Petunjuk (`hint_service.py`):** Dalam mode kelas `pregenerated` (< 50 ms), mengambil petunjuk RAG berstatus `ditinjau_guru`/`divalidasi_pakar`; jika belum tersedia, beralih ke petunjuk terkurasi (per indikator L1/L3, per butir L2, per KC).
- **Dasbor Guru & Ringkasan (`teacher_ambient.py`, `summary_service.py`):** Memantau *Top-3 Stuck Students*, peta panas $39 \times 9$, daftar tebakan cepat & keluar aplikasi, pengelola sesi/kartu login/tes pre-post, dan ringkasan sesi + *peer-tutoring* (memakai *deterministic fallback* lokal saat kelas tanpa internet).

---

## 6. Skema Basis Data SQLite WAL & Integritas Audit (`backend/app/db/models.py`)

Sistem memakai **SQLite lokal** dengan mode **WAL + `busy_timeout=30000`** pada laptop peneliti (uji beban 39 siswa serentak: 0 galat, p95 kirim tes 0,07 detik). Pencadangan dilakukan via online backup API (`tools/cadangkan_db.py`).

| Kelompok Tabel | Nama Tabel | Fungsi & Aturan Audit |
|:---|:---|:---|
| **Identitas & Persetujuan** | `classrooms`, `students` | Kode anonim `std_01`–`std_39`, `pin_hash`, `device_token_hash`, serta `consent_at` & `consent_version` (KM-06). |
| **Kurikulum & Bank** | `kc`, `items` | 9 KC VoIP aktif + 108 butir (metadata `indikator_id`, `bloom_level`, `jonassen_phase`, `label_status`, `hint_item`, `is_calibration`). |
| **Sesi Latihan & Penguasaan** | `quiz_sessions`, `student_attempts`, `mastery_snapshot` | Sesi aktif (`join_code`), status pengerjaan per siswa, dan snapshot penguasaan per KC. |
| **Log Audit (Append-Only)** | `interactions`, `hint_events`, `focus_events`, `auth_events`, `agent_logs` | Log respons (beserta `is_rapid_guess`, `server_elapsed_ms`, `left_app_count`, `away_ms_total`), pemakaian petunjuk, keluar aplikasi, autentikasi, dan log agen. |
| **Tes & Angket (Append-Only)** | `test_sessions`, `test_attempts`, `test_responses`, `sus_responses`, `angket_responses` | Sesi pre/post A/B (kode 6 karakter, hitung mundur server, skor 0/1/2), kuesioner SUS 10 butir, dan angket singkat 3 butir. |

---

## 7. Desain Pembelajaran: Station Rotation & Infrastruktur AP Terisolasi

1. **Device-Purpose Split (2 Zona di 1 Ruangan Lab):**
   - **Zona A (20 PC lab, rasio 1 PC : 1 VM pribadi):** Kelompok A (20 siswa) / Kelompok B (19 siswa) mengerjakan praktik Packet Tracer, Debian 9 (`isc-dhcp-server`, Asterisk `sip.conf` & `extensions.conf`), IP phone Yealink, ATA + telepon analog, dan WinMTR sesuai LKPD 1–4.
   - **Zona B (39 ponsel siswa + *roving teacher*):** Mengerjakan kuis adaptif LogiTrace, anotasi konfigurasi, serta membaca Kartu Gejala → Cek & Slip Bantuan (*Tangga Bantuan*).
2. **Alokasi Pertemuan (Modul Ajar v2):** 4–5 pertemuan (@ 3 JP / ±135 menit) mulai ±12 Januari 2027. P1 memuat *pre-test* Bentuk A (40') + angket 3 butir; pertemuan terakhir memuat *post-test* Bentuk B (40') + angket + kuesioner SUS (±5').
3. **Jaringan AP Khusus Tanpa Internet (`panduan_ap_lab.md`, KM-05):**
   - AP khusus (sanggup ≥ 45 klien, port WAN kosong, subnet `192.168.50.0/24`) hanya untuk ponsel siswa; laptop server tersambung **kabel LAN** ke AP dengan IP tetap `192.168.50.10` (Windows *Private* + Firewall port `8000`) dan **tidak** terhubung ke switch praktik lab VoIP.
   - Server dijalankan sebagai **satu proses tanpa `--reload`** (`jalankan_kelas.bat`: `uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --workers 1`).
   - Siswa mematikan data seluler agar tetap pada intranet AP khusus dan terhindar dari distraksi/akses luar selama tes.

---

## 8. Instrumen Tes & Analisis Butir Tanpa Uji Coba (KM-01, KM-02, KM-07)

1. **Struktur Tes Paralel A/B (Tidak Bersilang, KM-01):**
   - **Bentuk A** dikerjakan seluruh **39 siswa** pada *pre-test*; **Bentuk B** dikerjakan seluruh **39 siswa** pada *post-test*.
   - Masing-masing berisi **20 butir target two-tier** (5 fase Jonassen × 4 butir, skor 0/1/2, maks 40) + **4 butir kontrol NEDV** fiber optik TP 2.4–2.5 (skor 0/1/2, maks 8, dianalisis terpisah).
   - Kesetaraan tiap pasangan butir A–B ditelaah penelaah pada lembar **Kesetaraan** (`tes_pre_post_voip_telaah.xlsx` / `lembar_validasi_pakar_voip.xlsx`).
2. **Aturan Analisis Butir Beku Sebelum Post-Test (KM-02 & KM-07):**
   - Karena waktu sebelum 12 Januari 2027 tidak memungkinkan uji coba butir di kelas lain, analisis butir empiris dijalankan **hanya pada data pre-test Bentuk A ($n = 39$)** dengan skrip **`tools/analisis_butir_prepost.py`** yang dibekukan (di-commit sebelum pre-test dengan hash SHA-256 tercatat).
   - Butir target digugurkan satu putaran bila korelasi butir-total terkoreksi negatif, atau $< 0{,}10$ dan penghapusannya menaikkan Cronbach's $\alpha$; jawaban kosong diberi skor 0; butir tanpa variasi tidak digugurkan; pasangan Bentuk B ikut gugur; batas maksimal 4 butir gugur (minimal 3 butir per fase tersisa). Statistik post-test hanya dilaporkan dan tidak dipakai menggugurkan butir.

---

## 9. Rencana Evaluasi Enam Jalur (E1–E6)

| Jalur | Fokus | Metrik, Sampel, & Target |
|:---|:---|:---|
| **E1** | Validitas isi & pemetaan label | Aiken's $V \ge 0{,}70$ (**2 penelaah: `P1` dosen & `P2` guru** pada 108 bank + 48 tes; $V$ diskret dilaporkan deskriptif + kesepakatan $\ge 3$); Cohen's $\kappa \ge 0{,}60$ antara label RAG di muka vs konsensus pakar. |
| **E2** | Mutu petunjuk Sokratik RAG | Telaah guru atas seluruh 324 petunjuk (skor mutu holistik 1–4 berbasis 4 kriteria, bebas bocor kunci/makna) + **subsampel 54 petunjuk (`D1` dosen vs guru)** dengan target $\text{ICC}(2,1) \ge 0{,}70$ & *weighted $\kappa$* (`evals/e2_hint_quality.py`). |
| **E3** | Akurasi prediksi pasca-kalibrasi | Seluruh interaksi adaptif non-RTE lintas sesi + irisan butir 7–20 (maks. 546 prediksi) vs **4 baseline** (*base rate* sekuensial, *running accuracy* sekuensial, *difficulty-only* $\sigma(\theta_d)$, & *BKT prior standar*); target $\ge +5$ poin %, 95% CI **cluster bootstrap level siswa** (1.000 iterasi), uji berpasangan **unit siswa** ($n \le 39$), McNemar *pooled* pelengkap, Brier Score, AUC (`evals/e3_predictive_accuracy.py`). |
| **E4** | Reproduktifitas pipeline RAG & guard | 3 kali ulang pipeline RAG DeepSeek pada subsampel dengan `temperature = 0` (target $\ge 95\%$ identik), variasi 2 redaksi *prompt*, serta efektivitas `AnswerLeakageGuard` & `PIIScrubber`. |
| **E5** | Kelayakan teknis & kepraktisan | Latensi L3 $< 10$ ms, `pregenerated` $< 50$ ms, uji beban 39 siswa serentak (0 galat, p95 0,07 dtk), biaya API DeepSeek dicatat, **SUS $\ge 68{,}0$** ($n = 39$), **wawancara 1 guru mitra**, & **lembar observasi keterlaksanaan + tally** per pertemuan. |
| **E6** | Dampak belajar & keseimbangan fase | Gain mentah, *Aggregate & Safe Individual* $N\text{-Gain}$ (anti $0/0$ & dukung butir gugur KM-07), Cohen's $d_z$ (daya 80%: $d_z \approx 0{,}46$), **One-Way RM-ANOVA atas proporsi gain 5 fase ($\Delta\% = (S_{\text{post}} - S_{\text{pre}})/S_{\text{maks,fase}}$) / Friedman**, **dosis-respons non-sirkular** via korelasi parsial terkontrol *pre-test* (tanpa mencampur $m$ akhir; daya 80% $r \ge 0{,}436$, ambang $r = 0{,}35$ daya ~59,2%), & **4 butir kontrol NEDV** ($p > 0{,}05$) (`evals/e6_learning_impact.py`). |

---

## 10. Etika Penelitian, Persetujuan Elektronik, & Privasi Data (KM-06 & Proposal §3.6)

- **Persetujuan Partisipasi Elektronik (`consent.py`):** Sebelum mengerjakan kuis atau tes apa pun, siswa membaca dan mencentang halaman syarat & ketentuan (tujuan, data anonim yang dicatat, pemrosesan stem soal oleh DeepSeek tanpa data siswa, hak menolak/mundur tanpa konsekuensi nilai dengan tetap belajar memakai LKPD, serta kontak peneliti dari `.env`). Waktu & versi persetujuan disimpan di `students.consent_at` dan `consent_version`.
- **Risiko UU PDP yang Dicatat Terbuka:** UU No. 27 Tahun 2022 memperlakukan usia $< 18$ tahun (siswa kelas XI ±17 tahun) sebagai anak; berdasarkan arahan pembimbing saat bimbingan (`cukup gunakan izin kampus dan izin sekolah`), tidak ditambahkan surat *opt-out* wali, sementara pertimbangan risikonya tetap dicatat transparan di Bab 3 (§3.6 & §3.7 no. 12).
- **Keamanan Repo Publik:** `fajar-i/skripsi` bersifat publik — `.env`, `backups/`, `gladi/`, `docs/validasi_terisi/`, dan berkas administrasi berdata pribadi (`Paket_Siap_Sekolah_SMKN4/`) dikecualikan dari Git.

---

## 11. Dua Belas Keterbatasan Penelitian (Selaras Bab 3 §3.7)

1. Konteks lokasi tunggal (1 sekolah, 1 rombel 39 siswa, 1 guru mitra).
2. Ketiadaan kelompok kontrol luar & sifat intervensi majemuk (*compound treatment* — dimitigasi analisis dosis-respons & kontrol NEDV).
3. Penyusunan basis pengetahuan oleh peneliti (dimitigasi Aiken's V & penelaah).
4. Pembekuan konfigurasi model & prompt saat pembangkitan di muka.
5. Kapasitas bank soal (108 butir TP 2.3 VoIP; 4 butir per indikator).
6. Transferabilitas bersyarat ke SMK dengan karakteristik lab serupa.
7. Jangka waktu pengukuran retensi (hanya hingga akhir intervensi / *post-test*).
8. Keterbatasan penanda kualitas data (ambang RTE berbasis perkiraan kecepatan baca; `focus_events` tidak membedakan kunci layar dari pindah aplikasi maupun mendeteksi perangkat kedua/layar terbagi).
9. Efek kebaruan (*novelty effect*) yang dapat berubah antarpertemuan.
10. Perbedaan kesukaran antarbentuk tes A/B (tidak bersilang, KM-01; dimitigasi pasangan paralel & telaah kesetaraan).
11. Analisis butir tanpa uji coba terpisah di kelas non-sampel (KM-02; dimitigasi Aiken's V + pembekuan skrip analisis pre-test KM-07).
12. Persetujuan partisipasi elektronik pada siswa usia ±17 tahun tanpa formulir tertulis orang tua/wali (KM-06 / UU PDP).

---

## 12. Status Progres & Ceklis Kesiapan Lapangan (per 15 Des 2026)

Status rinci ada di [todo_logitrace_lanjutan.md](file:///c:/kuliah/semester_7/skripsi/master/todo_logitrace_lanjutan.md):
- [x] L1 & L2 VoIP (9 KC, 27 indikator, 108 butir, 96 potongan KB BM25, 324 petunjuk + 108 label DeepSeek).
- [x] Aplikasi FastAPI + SQLite WAL (`pregenerated` luring, perbaikan kalibrasi & deduplikasi lintas sesi, histeresis DAG 7 hari & relaksasi penghalang progresif, *guard* akronim 3 huruf, mode tes A/B tidak bersilang, persetujuan elektronik, SUS, angket 3 butir, 39 akun, kartu login, RTE, keluar aplikasi, uji beban 0 galat, aset CSS/QR lokal tanpa CDN, `132` test `pytest` lulus termasuk `test_e2_and_two_raters.py` & simulasi *in-silico* BKT/Elo `evals/simulate_l3_vs_baselines.py`).
- [x] Skrip beku analisis butir pre-test (`analisis_butir_prepost.py`), skrip evaluasi E2/E3/E6 + simulasi *in-silico* (`evals/e2_hint_quality.py`, `evals/e3_predictive_accuracy.py`, `evals/e6_learning_impact.py`, `evals/simulate_l3_vs_baselines.py`), lembar validasi pakar (`P1`–`P2`) + subsampel E2 `54` petunjuk (`D1`) + `aiken_v.py`, instrumen non-tes (`build_instrumen_nontes.py` & `rekap_validasi_ahli.py`), Modul Ajar v2 + perangkat cetak + media ajar, serta Bab 1–3 proposal (*tracked changes* ronde-2 & judul Opsi A).
- [ ] **Menunggu pihak lain / peneliti sebelum ±12 Jan 2027:** pengisian `2` penelaah Aiken's V (`P1` dosen & `P2` guru, WP3), telaah subsampel `54` petunjuk (`D1`) oleh dosen + validasi ahli media/materi (`V1`–`V2`), telaah guru 324 petunjuk RAG (WP9), konfirmasi isian `⟦…⟧` Modul Ajar v2 bersama guru (WP11), pengisian `.env` lokal (`LOGITRACE_RESEARCHER_CONTACT`, `LOGITRACE_STUDENT_URL`), penyiapan AP ≥ 45 klien + DB penelitian bersih + cetak kartu + **gladi 11 langkah** (WP8), serta commit/tag `aturan-analisis-butir-beku` (WP4/WP13).
