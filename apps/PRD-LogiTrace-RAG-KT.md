# Product Requirements Document (PRD)
# LogiTrace: Platform Web Evaluasi Formatif Adaptif Berbasis Knowledge Tracing Tanpa-Latih dan RAG dalam Pembelajaran Station Rotation untuk SMK TKJ

**Status Dokumen:** Baseline Final Terkini (Selaras KM-01–KM-07, Modul Ajar v2, & Perbaikan Lintas-Sesi)  
**Versi:** 2.2.1 (Diperbarui 13 Desember 2026; materi intervensi VoIP TP 2.3)  
**Target Pengguna:** 1 Rombongan Belajar SMK TKJ (39 Siswa Kelas XI TKJ 1) & Guru Konsentrasi Keahlian TKJ  
**Sekolah Mitra:** SMK Negeri 4 Bandung  
**Konteks Pengembangan:** Penelitian & Pengembangan (R&D) Model ADDIE  
**Dokumen Sumber Rujukan:** `master/catatan_keputusan_metodologis.md` (KM-01–KM-07), `master/panduan_ap_lab.md`, `master/draf_modul_ajar_voip_v2.md`, `apps/AGENTS.md`, dan `proposal/proposal_skripsi_bab_1_2_3_revisi_voip.docx`

> **Ringkasan Baseline Terkini (Desember 2026):**
> - **Materi intervensi:** Layanan VoIP (TP 2.3), Januari 2027 (±12 Jan), 4–5 pertemuan @ 3 JP (±135 menit). TP 2.1–2.2 (jaringan kabel & nirkabel) menjadi prasyarat; bank nirkabel lama tetap tersimpan sebagai regresi (`LOGITRACE_BANK=nirkabel`).
> - **L1/L2:** 9 KC (`V01`–`V09`, 13 sisi DAG), 27 indikator kompetensi, 108 butir kontekstual (4 per indikator); TOLT diganti level kognitif Bloom revisi (C1–C5) + 5 fase penalaran *troubleshooting* Jonassen & Hung (2006).
> - **Subjek & Lab:** 39 siswa XI TKJ 1 SMKN 4 Bandung (sensus kelas; Kelompok A 20, B 19); lab 20 PC (1 PC : 1 VM per siswa di Zona A).
> - **Pipeline RAG & LLM (KM-04):** Basis pengetahuan kurikulum 96 potongan diindeks dengan **BM25** (tanpa embedding/pgvector) dan diproses **di muka** menggunakan **DeepSeek (`deepseek-chat`)** untuk menghasilkan 108 label dan 324 petunjuk Sokratik, diikuti *leakage guard* dan telaah guru. Kelas berjalan pada mode bawaan **`LOGITRACE_HINT_MODE=pregenerated`** (< 50 ms, luring tanpa internet); mode `live` dan `9router` hanya opsi teknis yang tidak dipakai di kelas.
> - **Penjaminan Kualitas Respons:** Penanda tebakan cepat (`engine/rte.py`, `LOGITRACE_RTE=on`) dan pencatatan keluar aplikasi (`focus_events`, US-08, US-09).
> - **Tes Pre/Post & Non-Tes (KM-01, KM-02, KM-06, KM-07):** Bentuk A (pre-test) & Bentuk B (post-test) **tidak bersilang** untuk seluruh 39 siswa; 20 butir target two-tier + 4 butir kontrol NEDV (fiber optik TP 2.4–2.5) per bentuk (dipertahankan paralel meski pembimbing mengizinkan sama, guna menekan *testing effect*). Tanpa uji coba butir terpisah — validitas isi via Aiken's V oleh **2 penelaah (1 dosen ahli [P1] & 1 guru TKJ mitra [P2])** dan analisis butir empiris dari data pre-test dengan skrip beku `tools/analisis_butir_prepost.py`. Halaman persetujuan elektronik (`consent.py`) + izin resmi kampus dan sekolah ditetapkan pembimbing memadai tanpa formulir tertulis wali; SUS (10 butir) dan angket singkat (3 butir) tertanam di aplikasi.
> - **Basis Data & Jaringan Kelas (KM-05):** SQLite lokal mode WAL + `busy_timeout=30000` (tanpa PostgreSQL/Redis) di laptop peneliti; AP/router Wi-Fi khusus (≥ 45 klien, port WAN kosong / tanpa internet, subnet `192.168.50.0/24`) terpisah dari switch praktik VoIP.

---

## 1. Executive Summary

### 1.1 Problem Statement
1. **Keterbatasan Korpus Model Konvensional:** Model *Deep Knowledge Tracing* (DKT) konvensional mensyaratkan korpus data interaksi masif ($\ge 100.000$ baris) yang mustahil tersedia pada konteks sekolah kejuruan (SMK) dengan jumlah data kecil (*small data regime*) dan kendala *cold-start*.
2. **Keterbatasan Fasilitas Laboratorium Fisik:** Rasio unit PC laboratorium komputer di sekolah kejuruan mitra berada pada rasio 1 PC untuk 2 orang siswa (1:2), yang memicu dominasi siswa dominan dan menghambat unjuk kerja praktik mandiri.
3. **Kelemahan Asesmen Formatif Konvensional:** Evaluasi formatif berjalan statis, tidak adaptif terhadap zona perkembangan proksimal (*ZPD*) masing-masing siswa, serta lambat dalam mendiagnosis miskonsepsi penalaran teknis (*Logical Thinking*).

### 1.2 Proposed Solution: Ekosistem Sosio-Teknis Terpadu
LogiTrace diimplementasikan bukan sebagai perangkat lunak terisolasi di ruang hampa, melainkan sebagai **Satu Kesatuan Ekosistem Pembelajaran Sosio-Teknis (*Integrated Socio-Technical Instructional Ecosystem*)**:
* **Desain Pembelajaran:** Model *Station Rotation* satu ruangan laboratorium terpadu (*single-room lab zoning*) dengan strategi *Device-Purpose Split*. Kapasitas lab dibagi ke dalam:
  * **Zona A (Praktik Lab Mandiri):** 20 unit PC laboratorium (rasio ideal 1 PC : 1 Siswa) untuk praktik layanan VoIP (simulasi Packet Tracer, server Asterisk, IP phone, ATA);
  * **Zona B (Evaluasi Adaptif Mandiri & Bimbingan Terarah):** Siswa mengerjakan kuis adaptif melalui telepon pintar (*smartphone*) pribadi via intranet tertutup, didampingi guru bergerak (*roving teacher*) berbasis dasbor seketika (*ambient dashboard*).
* **Arsitektur Perangkat Lunak Tiga Lapis (RAG-KT):**
  * **L1 (Basis Pengetahuan):** 9 KC layanan VoIP (TP 2.3, elemen *Teknologi Jaringan Kabel dan Nirkabel* Fase F TKJ), 27 indikator kompetensi dengan level kognitif dan fase Jonassen, graf prasyarat terarah (DAG), serta petunjuk terkurasi per KC dan per indikator.
  * **L2 (Indeks Butir & Pipeline RAG di Muka):** Bank 108 butir soal adaptif kontekstual (4 per indikator, dengan petunjuk L2 per butir) yang dibangkitkan berbantuan AI lalu dikurasi *human-in-the-loop*, dipasangkan dengan basis pengetahuan 96 potongan berindeks BM25 dan pembangkitan di muka DeepSeek (`deepseek-chat`) via `SecureLLMClient`.
  * **L3 (Runtime Deterministik):** Mesin inferensi penguasaan deterministik transparan (< 10 ms), algoritma seleksi adaptif ZPD (pita $0{,}60 \le \hat{p} \le 0{,}85$), protokol kalibrasi 6 butir, 3 layanan pedagogis (T1 kata kunci deterministik, T2 petunjuk Sokratik `pregenerated`, T3 ringkasan kelas dengan *deterministic fallback*), dan penyajian luring (< 50 ms).

### 1.3 Success Criteria & Key Performance Indicators (KPI)

| ID KPI | Dimensi Evaluasi | Indikator Kinerja Utama (Measurable Target KPI) | Metode Verifikasi |
|:---|:---|:---|:---|
| **KPI-1** | **Validitas Isi & Pemetaan (E1)** | Validitas isi **Aiken's $V \ge 0{,}70$** oleh **2 penelaah (1 dosen ahli `P1` & 1 guru mitra TKJ `P2`)** pada 108 butir bank + 48 butir tes (+ lembar kesetaraan A–B; pada $n = 2$, nilai diskret $V$ dilaporkan deskriptif bersama kesepakatan skor $\ge 3$), serta kesepakatan **Cohen's $\kappa \ge 0{,}60$** antara label pipeline RAG di muka (`labels_rag_voip.json`) dan konsensus pakar. | `tools/aiken_v.py`, matriks konfusi, & Cohen's Kappa. |
| **KPI-2** | **Mutu Petunjuk Sokratik (E2)** | Seluruh 324 petunjuk Sokratik (108 × 3) ditelaah guru mitra (`Setuju/Revisi/Tolak` + skor mutu holistik 1–4 berbasis 4 kriteria pedagogis) dengan **100% bebas kebocoran kunci jawaban (*zero answer leakage*)**, ditambah **subsampel berstrata 54 petunjuk** (`18` butir × `3` tingkat lintas `9` KC; `telaah_petunjuk_rag_voip_subsampel_D1.xlsx`) dinilai independen oleh **dosen ahli (`D1`)** & guru dengan target **ICC(2,1) $\ge 0{,}70$** (dilengkapi *weighted $\kappa$*). | *Leakage guard*, `tools/rag_review.py`, & `evals/e2_hint_quality.py`. |
| **KPI-3** | **Akurasi Prediksi Pasca-Kalibrasi (E3)** | Pada **seluruh interaksi adaptif non-RTE lintas sesi** (serta irisan butir ke-7 hingga 20 / maks. $546$ prediksi), akurasi prediksi performa siswa mencapai **minimal 5 poin persentase di atas *baseline* tanpa pelatihan terbaik** (*base rate* sekuensial, *running accuracy* sekuensial, *difficulty-only* $\sigma(\theta_d)$, dan **BKT prior standar**), dengan CI 95% berbasis **cluster bootstrap level siswa**, uji signifikansi utama pada **unit siswa** (*Paired t* / Wilcoxon, $n \le 39$), serta McNemar *pooled* pelengkap. | `evals/e3_predictive_accuracy.py` (interaksi `is_calibration = false` non-RTE). |
| **KPI-4** | **Reproduktifitas Pipeline RAG & Guard (E4)** | Konsistensi pipeline RAG DeepSeek (`deepseek-chat`, `temperature = 0`) pada subsampel butir mencapai **$\ge 95\%$ identik** dalam 3 kali pengulangan, tahan terhadap 2 variasi *prompt*, serta efektivitas `AnswerLeakageGuard` dan `PIIScrubber` terukur. | Skrip audit reproduktifitas pipeline RAG & guard. |
| **KPI-5** | **Kelayakan Teknis & UX (E5)** | Latensi aturan L3 $< 10$ ms ($p95$); penyajian petunjuk mode `pregenerated` $< 50$ ms tanpa internet; kestabilan server lokal SQLite WAL pada beban serentak 39 siswa (`tools/uji_beban.py`: 0 galat); serta skor **System Usability Scale (SUS) $\ge 68{,}0$** (*Acceptable*) dari 39 siswa. | `evals/`, `tools/uji_beban.py`, & kuesioner SUS 10 butir di aplikasi. |
| **KPI-6** | **Dampak Belajar & Keseimbangan Fase Troubleshooting (E6)** | (a) Peningkatan signifikan pada skor tes troubleshooting VoIP (*Aggregate & Safe Individual* **$N\text{-Gain} \ge 0{,}30$** kategori sedang, ukuran efek berpasangan **Cohen's $d_z$ signifikan $p < 0{,}05$**, mendukung butir gugur `KM-07`);<br/>(b) Keseimbangan profil peningkatan terpetakan melalui **One-Way Repeated Measures ANOVA** atas **proporsi gain terstandar per fase ($\Delta\% = (S_{\text{post}} - S_{\text{pre}})/S_{\text{maks,fase}}$)** dengan uji Mauchly + koreksi GG/HF (atau Friedman) serta diagram radar $d_z$ per fase Jonassen;<br/>(c) Kontribusi spesifik software adaptif terbukti via **Analisis Dosis-Respons Non-Sirkular** (korelasi paparan perilaku sah `valid_items_count`, `zpd_items_count`, `hint_events_count`, `rte_share` terhadap skor *post-test* dengan **mengontrol *pre-test* lewat korelasi parsial**, tanpa mencampur $m$ akhir; daya 80% $r \ge 0{,}436$, ambang indikatif $r = 0{,}35$); serta<br/>(d) Validitas internal terkonfirmasi melalui **4 butir kontrol NEDV** (TP 2.4/2.5 Fiber Optik) yang **tidak mengalami peningkatan signifikan ($p > 0{,}05$)**. | `evals/e6_learning_impact.py`, *Paired t-test*, RM-ANOVA / Friedman, korelasi parsial, dan uji beda NEDV. |

---

## 2. User Experience & Functionality

### 2.1 User Personas

| Persona | Profil & Karakteristik | Kebutuhan Utama | Peran dalam Ekosistem Pembelajaran |
|:---|:---|:---|:---|
| **Siswa SMK TKJ** *(XI TKJ 1)* | 39 siswa kelas XI TKJ 1; memiliki ponsel cerdas; menempuh mata pelajaran Teknologi Jaringan Kabel dan Nirkabel (Fase F). | Kuis formatif adaptif yang menantang sesuai ZPD tanpa membuatnya frustrasi; bantuan petunjuk Sokratik saat mengalami kebuntuan; hak mandiri memakai PC/VM lab 1:1. | Mengerjakan kuis adaptif, pre/post-test, persetujuan, dan angket di Zona B melalui ponsel via AP intranet khusus; unjuk kerja praktikum VoIP mandiri di Zona A (PC/VM 1:1). |
| **Guru Produktif TKJ & Peneliti** | Guru kejuruan pengampu XI TKJ 1 & peneliti (bertindak sebagai *roving teacher* selama intervensi). | Dasbor orkestrasi seketika (*ambient dashboard*) yang tidak membebani konsentrasi (*no teacher overload*); informasi cepat siswa yang macet, tebakan cepat, dan keluar aplikasi; kontrol tes pre/post dan ringkasan sesi. | Memantau dasbor, membuka/menutup tes pre/post, mendatangi meja siswa secara privat berbasis kartu **Top-3 Stuck Students**, dan menelaah butir soal serta petunjuk RAG sebelum kelas. |
| **Dosen / Peneliti / Penguji** | Dosen pendidikan ilmu komputer dan penguji skripsi; berorientasi pada integritas ilmiah dan kausalitas data. | Bukti pemisahan efek software dari efek lab 1:1; transparansi audit log *append-only*; parameter matematis yang dapat diverifikasi tanpa *black-box*. | Menilai keabsahan validitas isi E1, mutu petunjuk E2, keunggulan prediksi E3, analisis dosis-respons, serta keterisolasian efek tes via NEDV. |

---

### 2.2 User Stories & Acceptance Criteria

#### US-01: Protokol Kalibrasi Cold-Start Lintas Sesi (Sekali per Siswa)
- **Sebagai** siswa yang baru mengikuti LogiTrace,
- **Saya ingin** mengerjakan 6 butir soal awal yang terstandar hanya pada fase awal keikutsertaan,
- **Agar** sistem dapat memetakan status penguasaan awal saya tanpa memerlukan korpus data perilaku masa lalu dan tanpa mengulang kalibrasi di pertemuan berikutnya.
- **Acceptance Criteria**:
  - Sistem menginisialisasi nilai prioritas rendah $m_k = 0{,}25$ untuk seluruh 9 KC kurikulum.
  - Tepat 6 butir kalibrasi terstandar disajikan **sekali per siswa secara kumulatif lintas sesi** (2 mudah, 2 sedang, 2 sulit dari minimal 4 KC materi pertemuan pertama termasuk akar DAG `VOIP_CONCEPT`, berurutan kesulitan 1, 1, 2, 2, 3, 3; bila Sesi 1 terputus sebelum 6 butir, sisanya dituntaskan di awal Sesi 2).
  - Sistem menandai `is_calibration = bool(item.is_calibration)` pada log interaksi sehingga penanda akurat di seluruh sesi.
  - Seluruh interaksi `is_calibration = TRUE` secara otomatis **dikecualikan** dari perhitungan metrik akurasi prediksi pasca-kalibrasi Jalur E3.
  - KC yang belum terukur diestimasi dari rata-rata klaster prasyarat dan ditampilkan dengan motif arsir khusus (`confidence: low`) pada dasbor guru.

#### US-02: Pengerjaan Kuis Formatif Adaptif Real-Time (Zona B)
- **Sebagai** siswa yang belajar di Zona B,
- **Saya ingin** menerima butir soal yang sesuai dengan kapasitas penalaran dan zona perkembangan proksimal saya tanpa mengulang soal yang pernah dikerjakan pada pertemuan sebelumnya,
- **Agar** saya tertantang secara optimal tanpa merasa jenuh atau putus asa.
- **Acceptance Criteria**:
  - Mesin runtime L3 menyeleksi butir pada **pita peluang sasaran optimal $0{,}60 \le \hat{p} \le 0{,}85$** (meminimalkan jarak ke target tengah $0{,}72$), dilengkapi **histeresis prasyarat mingguan** (induk yang sudah mencapai $\ge 0{,}60$ tetap terbuka selama peluruhan $\ge 0{,}50$) serta **relaksasi penghalang progresif** (`unmet_parents`, kedalaman DAG minimal) apabila kandidat ketat habis. Karena pada $m_0 = 0{,}25$ peluang maksimum ($d = 1$) adalah $\hat{p} = 0{,}4505$ (pita $\ge 0{,}60$ baru tercapai saat $m \ge 0{,}3788$), saat pita ketat kosong `ZPDSelector` beralih ke **mode relaksasi terkendali** (`allow_relaxation = True`) tanpa melompat prematur ke puncak `V09`, dan rasionya dicatat untuk *treatment fidelity*.
  - Butir soal hanya dapat disajikan jika **seluruh simpul prasyarat langsungnya** pada DAG telah mencapai status penguasaan $m \ge 0{,}60$ (kecuali dilepas pada fallback darurat saat kandidat ketat kosong).
  - Setiap jawaban siswa langsung memperbarui nilai status penguasaan $m$ secara deterministik (< 1 ms).
  - Soal yang sudah dijawab siswa **lintas semua sesi (`prior_answered_ids`) dan sesi berjalan** tidak akan diulang antar-pertemuan; bonus `KC belum tersentuh` memakai `session_answered_item_ids` per sesi.

#### US-03: Bantuan Petunjuk Sokratik Bertingkat (Agen RAG T2)
- **Sebagai** siswa yang mengalami kebuntuan kognitif,
- **Saya ingin** meminta petunjuk bantuan bertahap,
- **Agar** saya dipandu berpikir langkah demi langkah tanpa membocorkan kunci jawaban akhir (*Guiding, Not Solving*).
- **Acceptance Criteria**:
  - Tombol "Minta Petunjuk" aktif di antarmuka ponsel cerdas, atau terpicu otomatis jika siswa menjawab salah 2 kali berturut-turut pada KC yang sama.
  - Bantuan tersaji dalam 3 tingkatan terstruktur: Level 1 (mengarahkan perhatian), Level 2 (memberikan langkah antara), dan Level 3 (memberikan kerangka penalaran).
  - Panjang teks petunjuk dibatasi maksimal 60 kata dan **100% wajib lolos *leakage guard*** (tidak memuat string kunci jawaban atau frasa pembocor).
  - Jika siswa menjawab benar setelah membuka petunjuk, pembaruan penguasaan dikalikan faktor bobot $h = 0{,}5$.
  - **Sumber & Mode Luring (KM-04):** Pada mode bawaan `LOGITRACE_HINT_MODE=pregenerated`, sistem menyajikan petunjuk hasil pipeline RAG di muka (BM25 + DeepSeek, berstatus `ditinjau_guru`/`divalidasi_pakar`) langsung dari berkas lokal (< 50 ms, tanpa internet). Bila belum ditelaah atau dalam mode `live` yang melewati batas 3,0 detik, sistem menyajikan petunjuk terkurasi (< 50 ms): L1/L3 per indikator, L2 per butir, lalu per KC.

#### US-04: Dasbor Orkestrasi Ambient Guru & Kartu Prioritas Top-3 Stuck Students
- **Sebagai** guru pengampu yang berkeliling (*roving teacher*) di Zona B,
- **Saya ingin** melihat visualisasi minimalis mengenai siswa yang paling membutuhkan bantuan seketika,
- **Agar** perhatian saya tidak terpecah oleh beban kognitif berlebih (*teacher overload*) dan saya dapat mendatangi meja siswa yang tepat secara privat.
- **Acceptance Criteria**:
  - Mengadopsi prinsip *Ambient Awareness*: menyajikan kartu prioritas **3 Siswa Teratas yang Paling Mendesak Membutuhkan Bimbingan (*Top-3 Stuck Students*)** beserta konsep KC titik kebuntuan.
  - Menampilkan matriks peta panas (*heatmap*) 39 siswa $\times$ 9 KC (daftar KC dari `/api/teacher/kcs`) dengan kode warna status penguasaan kontinu $m \in [0{,}02;\ 0{,}98]$.
  - Data diperbarui secara seketika (*real-time*) melalui protokol WebSocket.
  - **Larangan Etis:** Dasbor dilarang keras menampilkan pelabelan psikologis yang menghakimi siswa (dilarang memuat label seperti "siswa bodoh" atau "siswa lamban").

#### US-05: Pelabelan Butir Bank Soal (Pipeline RAG di Muka & Klasifikasi Cepat T1)
- **Sebagai** pengembang kurikulum / guru,
- **Saya ingin** sistem membantu pemetaan KC, level kognitif, dan tingkat kesulitan butir soal secara konsisten dengan basis pengetahuan,
- **Agar** proses penyiapan dan peninjauan bank soal berjalan cepat dan dapat diaudit.
- **Acceptance Criteria**:
  - Untuk bank soal penelitian (`tools/rag_pregenerate.py --task labels`), retrieval **BM25** atas 96 potongan basis pengetahuan + DeepSeek (`deepseek-chat`) menghasilkan usulan label terstruktur (KC, indikator, fase Jonassen, Bloom, kesulitan) yang dibandingkan dengan konsensus pakar (E1).
  - Pada antarmuka cepat dasbor guru (`labeling_service.py`), klasifikasi kata kunci deterministik (tanpa LLM/pgvector) mengeluarkan `primary_kc_id`, `secondary_kcs[]`, `bloom_level`, `nominal_difficulty` (1–3), dan `confidence` (0.0–1.0).
  - Butir dengan nilai `confidence < 0{,}60` masuk ke **Antrean Tinjauan Guru (*Teacher Review Queue*)**, dan persetujuan guru memperbarui status label butir (`label_status`) langsung pada tabel `items` serta tercatat di `agent_logs`.

#### US-06: Ringkasan Sesi Pembelajaran & Analisis Kelas (Agen RAG T3)
- **Sebagai** guru kelas di akhir pertemuan,
- **Saya ingin** menerima ringkasan naratif otomatis mengenai dinamika pemahaman kelas,
- **Agar** saya dapat memberikan ulasan penutup yang tepat sasaran dan merencanakan tindak lanjut sesi berikutnya.
- **Acceptance Criteria**:
  - Agen T3 menyusun ringkasan naratif berbasis data agregat penguasaan 9 KC kelas (memakai LLM saat mode daring tersedia, atau otomatis beralih ke *deterministic fallback* lokal saat kelas berjalan luring tanpa internet).
  - Menyajikan rekomendasi pembentukan kelompok belajar sebaya (*peer-tutoring*) untuk sesi berikutnya.

#### US-07: Integritas Audit Trail & Ekspor Data Analisis Dosis-Respons
- **Sebagai** peneliti skripsi,
- **Saya ingin** mengekspor seluruh log transaksi interaksi siswa yang bersifat *append-only*,
- **Agar** seluruh pengujian statistik (E1–E6), analisis korelasi dosis-respons, dan uji kontrol NEDV dapat diaudit secara transparan di hadapan penguji sidang.
- **Acceptance Criteria**:
  - Tabel `interactions` bersifat murni *append-only* (perintah SQL `UPDATE` dan `DELETE` dinonaktifkan).
  - Berkas ekspor menggunakan kode anonim siswa unik (`std_01` s.d. `std_39`) tanpa mencantumkan identitas nama asli.

---

#### US-08: Penanda Tebakan Cepat (Response-Time Effort)
- **Sebagai** guru yang memantau Zona B,
- **Saya ingin** mengetahui siswa yang menjawab lebih cepat daripada waktu membaca soal,
- **Agar** jawaban asal tidak mengubah estimasi penguasaan dan saya dapat mendatangi siswa tersebut.
- **Acceptance Criteria**:
  - Ambang per butir = 30% perkiraan waktu baca stem + opsi (200 kata/menit), dibatasi 3–10 detik (`engine/rte.py`).
  - Waktu diukur server sejak butir pertama kali disajikan; memuat ulang halaman tidak mengulang hitungan.
  - Jawaban di bawah ambang dicatat (`interactions.is_rapid_guess`) tetapi tidak mengubah $m$ maupun status keterukuran KC.
  - Dasbor menampilkan siswa dengan ≥ 2 tebakan cepat dari 5 jawaban terakhir dan proporsi jawaban serius kelas (RTE).
  - Siswa melihat pesan bahwa jawabannya terlalu cepat dan tidak dihitung.

#### US-09: Pencatatan Keluar Aplikasi
- **Sebagai** guru,
- **Saya ingin** mengetahui siswa yang berpindah tab atau aplikasi saat soal tampil,
- **Agar** saya dapat memastikan keadaan siswa secara langsung.
- **Acceptance Criteria**:
  - Halaman siswa mengirim status tersembunyi (`sendBeacon`) dan terlihat kembali ke `POST /api/quiz/focus`; server mengukur lamanya.
  - Kepergian < 3 detik diabaikan; jumlah dan total lama keluar dilampirkan pada setiap jawaban.
  - Dasbor menandai siswa yang **sedang** di luar dan yang pernah keluar beserta total detiknya; tidak ada data aktivitas di luar aplikasi yang dikumpulkan.
  - Siswa diberi tahu saat kembali bahwa kepergiannya tercatat; estimasi penguasaan tidak berubah.

### 2.3 Non-Goals (Batasan Ruang Lingkup Sistem)
1. **Tidak Melatih Model Neural dari Nol (*Training-Free*):** Sistem tidak melakukan pelatihan jaringan saraf tiruan berulang (seperti RNN/LSTM pada DKT konvensional) atau *gradient descent updates*. LLM lokal dijalankan secara beku (*frozen*).
2. **Tidak Melacak Praktik Fisik Lab PC Secara Digital:** Aktivitas motorik siswa di Zona A (mencolokkan kabel LAN, crimping RJ-45, atau menekan tombol saklar) tidak direkam ke dalam basis data LogiTrace. Rekaman kognitif berasal murni dari Zona B.
3. **Tidak Memodelkan Variabel Afektif / Psikologis:** Sistem tidak menyimpulkan suasana hati, ekspresi wajah, atau kondisi emosional siswa.
4. **Tidak Mengklaim Keunggulan DKT pada Big Data:** LogiTrace dirancang khusus untuk memecahkan masalah evaluasi adaptif pada skala kelas kejuruan (*small data regime*), bukan bersaing pada dataset publik masif 100.000 data.
5. **Kedaulatan & Perlindungan Data Pribadi (Zero-PII Isolation):** Seluruh identitas pribadi siswa (nama, NISN, NIK, dsb.) disensor 100% oleh modul `PIIScrubber` sebelum kueri konsep dikirim ke cloud AI, dan basis data analitik disimpan eksklusif pada server/laptop lokal peneliti.

---

## 3. AI & Knowledge Tracing System Requirements

### 3.1 Spesifikasi Pipeline RAG di Muka & Klien Aman (SecureLLMClient)
- **Modul Klien:** `SecureLLMClient` (`apps/logitrace/backend/app/rag/secure_client.py`) dengan retrieval leksikal BM25 (`kb_retriever.py`) dan pemeriksa kebocoran (`guardrails.py`).
- **Penyedia & Mode Runtime (KM-04):**
  - *Penyedia utama (bawaan)*: **DeepSeek (`deepseek-chat`)** via `https://api.deepseek.com/chat/completions`, dijalankan **di muka sebelum kelas** (`tools/rag_pregenerate.py`) untuk membangkitkan 108 label dan 324 petunjuk Sokratik yang kemudian ditelaah guru (`tools/rag_review.py`).
  - *Mode runtime kelas (bawaan)*: **`LOGITRACE_HINT_MODE=pregenerated`** (< 50 ms, luring tanpa internet dari `data/voip/rag/hints_rag_voip.json` dan petunjuk terkurasi). Mode `live` dan penyedia alternatif `9router` hanya dipertahankan sebagai opsi teknis cadangan.
- **Parameter Inferensi Deterministik:**
  - `temperature = 0.0` (deterministik mutlak)
  - `seed = 42`
  - `stream = False` (mencegah fragmentasi payload SSE)
  - `max_tokens = 120–150` (petunjuk Sokratik) / `280–400` (pelabelan & ringkasan)
  - `model_id`, sumber retrieval, waktu, dan hash prompt dicatat untuk keterlacakan.

---

### 3.2 Arsitektur Alur Keamanan Bertingkat (Defense-in-Depth)

```mermaid
flowchart TD
    subgraph OfflinePrep ["Tahap Persiapan di Muka (Sebelum Kelas, Daring)"]
        KB["Basis Pengetahuan VoIP (96 Potongan)<br/>+ Stem Butir (Tanpa Opsi/Kunci/Data Siswa)"] --> BM25["BM25 Retriever"]
        BM25 --> PIIScrub["Layer 1: PIIScrubber"]
        PIIScrub --> Client["Layer 2: SecureLLMClient<br/>(DeepSeek deepseek-chat, T=0)"]
        Client --> Guard["Layer 4: AnswerLeakageGuard & Anti-XSS"]
        Guard --> Review["Telaah Guru (ditinjau_guru)<br/>324 Petunjuk & 108 Label"]
    end

    subgraph ClassroomOffline ["Saat Kelas Berlangsung (Lokal Laptop + AP Khusus, Tanpa Internet)"]
        Siswa["Siswa di Zona B<br/>(Klik 'Minta Petunjuk')"] --> HintSvc["HintService (MODE=pregenerated, < 50 ms)"]
        Review --> HintSvc
        Static["Cadangan Terkurasi (< 50 ms)<br/>(Indikator / Butir / KC)"] --> HintSvc
        HintSvc --> UI["Tampil di Layar Ponsel Siswa"]
        DBLocal[("SQLite WAL Lokal Laptop Peneliti<br/>(Kode Anonim & Respons Terisolasi)")]
    end
```

#### Spesifikasi Lima Lapisan Pertahanan:
1. **Lapisan 1 (Pre-Flight Zero-PII & Zero-Answer Isolation):** Opsi jawaban, kunci jawaban, dan data siswa **tidak pernah dikirim** ke DeepSeek; `PIIScrubber` menyensor NISN, NIK, nomor telepon, email, ID siswa, dan nama sekolah menjadi token `[REDACTED_*]` sebelum pengiriman ke API.
2. **Lapisan 2 (Credential & Transport Hardening):** Kunci API (`DEEPSEEK_API_KEY`) diisolasi pada `.env` lokal peneliti (tidak ikut ke repo publik dan tidak pernah dikirim ke browser siswa) dengan HTTPS (TLS 1.2+).
3. **Lapisan 3 (Strict SLA Timeout):** Jika mode `live` diaktifkan, batas waktu tunggu dipatok maksimal 3,0 detik; pada mode kelas `pregenerated`, tidak ada panggilan jaringan sama sekali.
4. **Lapisan 4 (Post-Flight Leakage Guard & Anti-XSS):** Memverifikasi panjang $\le 60$ kata, memindai string kunci jawaban/opsi/frasa terlarang (`AnswerLeakageGuard`), sanitasi `html.escape()`, serta telaah manusia oleh guru mitra (`ditinjau_guru`) untuk kebocoran makna.
5. **Lapisan 5 (Penyajian Pregenerated & Cadangan Luring < 50 ms):** Petunjuk RAG hasil telaah disajikan langsung dari berkas lokal (< 50 ms) tanpa internet, dengan cadangan petunjuk terkurasi (per indikator/butir/KC).

#### Spesifikasi Tiga Layanan Pedagogis:
1. **Layanan T1 (Pelabelan Butir):**
   * *Di muka:* BM25 (96 potongan) + DeepSeek menghasilkan label KC, indikator, fase Jonassen, Bloom, kesulitan, dan alasan dengan jejak sumber dan hash prompt (`rag/labels_rag_voip.json`).
   * *Runtime dasbor:* Klasifikasi kata kunci deterministik (`labeling_service.py`) tanpa LLM/pgvector; butir dengan `confidence < 0{,}60` masuk antrean tinjauan guru.
2. **Layanan T2 (Bantuan Sokratik Scaffolding):**
   * Konteks di muka: Dokumen KC terkait + indikator + miskonsepsi umum + skenario/jobsheet hasil retrieval BM25.
   * Format: 3 tingkat petunjuk ($\le 60$ kata) yang telah lolos `AnswerLeakageGuard` dan telaah guru (`ditinjau_guru`).
3. **Layanan T3 (Dasbor Guru & Ringkasan Sesi):**
   * Konteks: Matriks penguasaan 9 KC kelas, log waktu respons, daftar tebakan cepat, dan daftar keluar aplikasi.
   * **Ambient Awareness:** Menghasilkan kartu prioritas **Top-3 Stuck Students** dan ringkasan sesi + rekomendasi *peer-tutoring* (memakai template deterministik lokal saat luring).

---

## 4. Technical Specifications

### 4.1 Formulasi Matematis Mesin Deterministik (L3 Runtime Engine)

Semua pembaruan status kognitif siswa dieksekusi secara instan (< 1 ms) menggunakan formula matematika deterministik berbasis bukti:

1. **Model Peluang Benar Butir ($\hat{p}$):**
   $$\hat{p}(q) = \sigma\big(\mathrm{logit}(m_{s, k_q}) + \theta_{d_q}\big)$$
   di mana $\mathrm{logit}(m) = \ln\left(\frac{m}{1-m}\right)$, $\sigma(z) = \frac{1}{1 + e^{-z}}$, dengan bobot kesulitan apriori:
   $$\theta_1 = +0{,}9\text{ (mudah)}, \quad \theta_2 = 0{,}0\text{ (sedang)}, \quad \theta_3 = -0{,}9\text{ (sulit)}$$

2. **Aturan Pembaruan Penguasaan Deterministik ($m$):**
   $$m \leftarrow \begin{cases} 
   m + \alpha_d (1 - m) h, & \text{jika respons benar } (r = 1) \\ 
   m - \gamma_d m, & \text{jika respons salah } (r = 0) 
   \end{cases}$$
   dengan laju adaptif berbobot tingkat kesulitan:
   $$\alpha_d = \alpha_0 \big(1 + \beta(d - 1)\big), \qquad \gamma_d = \gamma_0 \big(1 + \beta(3 - d)\big)$$
   *Nilai Dasar Heuristik Apriori:* $\alpha_0 = 0{,}30, \ \gamma_0 = 0{,}25, \ \beta = 0{,}40$.  
   *Faktor Bantuan:* $h = 1{,}0$ (tanpa petunjuk); $h = 0{,}5$ (benar setelah membuka petunjuk Sokratik).  
   *Analisis Sensitivitas (KM-02):* Karena tidak ada uji coba butir terpisah sebelum intervensi, ketahanan aturan penguasaan terhadap variasi nilai dasar ($\alpha_0, \gamma_0, \tau_k$) diuji lewat analisis sensitivitas pasca-intervensi.  
   *Rentang Tertutup:* Nilai $m$ dipotong (*clipped*) ke rentang $[0{,}02;\ 0{,}98]$.

3. **Fungsi Peluruhan Memori Temporal Ebbinghaus (On-Read):**
   $$m_k(t) = m_k(t_{\text{akhir}}) \cdot \exp\left(-\frac{t - t_{\text{akhir}}}{\tau_k}\right), \qquad \tau_k = 60\text{ hari}$$

4. **Algoritma Seleksi Butir Adaptif (ZPD):**
   Memilih butir $q$ yang meminimalkan fungsi penalti:
   $$\text{Skor}(q) = |\hat{p}(q) - 0{,}72| - 0{,}05 \cdot \mathbb{I}(\text{KC belum tersentuh sesi ini}) + 0{,}10 \cdot \mathbb{I}(\text{KC sama dengan butir sebelumnya})$$
   dengan syarat: belum dijawab siswa **lintas seluruh sesi maupun sesi berjalan**, seluruh prasyarat DAG $m \ge 0{,}60$ (atau $\ge 0{,}50$ berhisteresis setelah penguasaan tersimpan $\ge 0{,}60$), dan $\hat{p}(q) \in [0{,}60;\ 0{,}85]$ (atau relaksasi pita/penghalang progresif terurut lapisan DAG bila kandidat ketat habis, tanpa melompat langsung ke `V09`).

---

### 4.2 Struktur Basis Pengetahuan Kurikulum (L1 Knowledge Base)

Berakar langsung pada Kurikulum Merdeka Fase F TKJ elemen *Teknologi Jaringan Kabel dan Nirkabel*, TP 2.3 *Menerapkan instalasi dan konfigurasi layanan Voice over IP (VoIP)* (data: `apps/logitrace/data/voip/`). Bank nirkabel TP 2.1–2.2 (12 KC, 180 butir) tetap tersimpan di `data/l1_knowledge_base` dan `data/l2_item_bank`.

#### Taksonomi 9 Knowledge Components (KC):
1. `VOIP_CONCEPT` (V01): Komponen VoIP — softswitch/IP-PBX, IP phone, softphone, ATA, telepon analog.
2. `VOIP_SIGNALING` (V02): SIP (port 5060, REGISTER/INVITE/BYE, kode balasan) dan SCCP Cisco (port 2000).
3. `VOIP_NETWORK` (V03): IP statis server, DHCP dan gateway klien, adapter VM Bridge vs NAT.
4. `VOIP_SIM_CISCO` (V04): Packet Tracer — DHCP pool + option 150, telephony-service, ephone-dn, voice VLAN.
5. `VOIP_SERVER_SETUP` (V05): Debian — /etc/network/interfaces, apt-cdrom, isc-dhcp-server, INTERFACESv4, cadangan dan verifikasi layanan.
6. `VOIP_DIALPLAN` (V06): sip.conf (username, secret, host, context), extensions.conf, restart/reload.
7. `VOIP_CLIENT_REG` (V07): Registrasi Zoiper, Yealink, ATA; status Registered dan sip show peers.
8. `VOIP_QOS` (V08): Latency, jitter, packet loss, codec dan bandwidth, WinMTR.
9. `VOIP_TROUBLESHOOT` (V09): Diagnosis berlapis jaringan → registrasi → panggilan, uji dugaan, verifikasi.

#### Graf Dependensi Prasyarat (Prerequisite DAG, 13 sisi, akar V01):
| KC anak | Prasyarat (induk langsung) |
|:---|:---|
| V02 `VOIP_SIGNALING` | V01 |
| V03 `VOIP_NETWORK` | V01 |
| V04 `VOIP_SIM_CISCO` | V02, V03 |
| V05 `VOIP_SERVER_SETUP` | V03 |
| V06 `VOIP_DIALPLAN` | V02, V05 |
| V07 `VOIP_CLIENT_REG` | V03, V06 |
| V08 `VOIP_QOS` | V07 |
| V09 `VOIP_TROUBLESHOOT` | V04, V07, V08 |

---

### 4.3 Skema Basis Data Relasional & Aturan Integritas (SQLite WAL, Append-Only)

Basis data memakai **SQLite lokal** (`logitrace.db`) dengan mode **WAL + `busy_timeout=30000`** serta migrasi kolom aditif (`backend/app/db/database.py` & `models.py`), mencakup:
- **Identitas & sesi belajar:** `classrooms`, `students` (termasuk `pin_hash`, `device_token_hash`, `consent_at`, `consent_version`), `quiz_sessions` (`join_code`), `student_attempts`, `kc` (`is_active`), `items` (`indikator_id`, `bloom_level`, `jonassen_phase`, `label_status`, `hint_item`, `is_calibration`), dan `mastery_snapshot`.
- **Log interaksi & perilaku (*append-only*):** `interactions` (termasuk `is_rapid_guess`, `rte_threshold_ms`, `server_elapsed_ms`, `left_app_count`, `away_ms_total`), `hint_events`, `focus_events`, `auth_events`, dan `agent_logs`.
- **Instrumen tes & angket penelitian (*append-only*):** `test_sessions`, `test_attempts`, `test_responses`, `sus_responses`, dan `angket_responses`.

* **Aturan Mutlak Integritas Audit:** Tabel `interactions`, `test_responses`, `sus_responses`, dan `angket_responses` bersifat *append-only* (tanpa `UPDATE` atau `DELETE` pada log respons).
* **Pemisahan Kalibrasi:** Kolom `is_calibration = bool(item.is_calibration)` menandai 6 butir kalibrasi awal (sekali per siswa lintas sesi) agar secara akurat tereksklusi dari perhitungan metrik akurasi prediktif E3.

---

### 4.4 Keamanan Teknis, Daya, dan Infrastruktur Jaringan (KM-05 & `panduan_ap_lab.md`)
1. **Access Point (AP) Khusus Tanpa Internet:** Di laboratorium disiapkan 1 unit router/AP Wi-Fi khusus (sanggup ≥ 45 klien serentak, **port WAN kosong**, subnet `192.168.50.0/24`) untuk 39 ponsel siswa. Laptop server tersambung **kabel LAN** ke AP dengan IP tetap `192.168.50.10` dan **tidak dicolokkan ke switch lab VoIP** (yang berisi 20 PC + VM Asterisk DHCP) sehingga bebas konflik alamat dan bebas akses internet luar.
2. **Kesiapan Daya & Pencadangan Data:** Laptop berjalan dalam kondisi baterai penuh + charger (`standby-timeout-ac 0`), disediakan terminal daya/powerbank cadangan untuk AP bila perlu, dan basis data WAL dicadangkan setiap selesai pertemuan memakai `tools/cadangkan_db.py` (online backup API SQLite) lalu disalin ke flashdisk.

---

## 5. Peta Jalan Persiapan & Pelaksanaan (ADDIE)

```mermaid
flowchart LR
    W1["Tahap 1:<br/>L1 Basis Pengetahuan<br/>(9 KC, DAG, 27 indikator, 96 KB)"]
    W2["Tahap 2:<br/>Bank 108 Butir, Tes A/B,<br/>& Pipeline RAG DeepSeek"]
    W3["Tahap 3:<br/>Aplikasi FastAPI + SQLite WAL,<br/>Consent/SUS/Test, Instrumen Non-Tes"]
    W4["Tahap 4 (Des 2026):<br/>Validasi Pakar Aiken's V,<br/>Telaah Guru, & Gladi AP Lab"]
    W5["Tahap 5 (Jan 2027):<br/>Intervensi 4–5 Pertemuan<br/>(39 Siswa, Pre A -> Station Rotation -> Post B)"]
    W6["Tahap 6:<br/>Analisis E1–E6, Item Analysis Beku,<br/>& Penulisan Bab 4–5"]

    W1 --> W2 --> W3 --> W4 --> W5 --> W6
```

### Rincian Target Fase:
* **Fase 1: Fondasi Pengetahuan, Bank Soal, & Pipeline RAG di Muka**
  * Penyusunan L1: 9 KC (`V01`–`V09`), graf prasyarat DAG (13 sisi), 27 indikator (Bloom C1–C5 + 5 fase Jonassen), serta korpus basis pengetahuan 96 potongan + petunjuk terkurasi.
  * Penyusunan bank 108 butir kontekstual (AI-assisted + kurasi *human-in-the-loop*), tes troubleshooting VoIP paralel Bentuk A & B (masing-masing 20 target + 4 NEDV fiber optik), dan pembangkitan di muka 108 label + 324 petunjuk via BM25 + DeepSeek (`tools/rag_pregenerate.py`).
* **Fase 2: Rekayasa Aplikasi, Instrumen Non-Tes, & Pembekuan Aturan**
  * Pengkodean aplikasi FastAPI + SQLite WAL (`pregenerated` < 50 ms), mode tes pre/post A/B tidak bersilang, halaman persetujuan elektronik (KM-06), kuesioner SUS & angket 3 butir, 39 akun + kartu login, serta penanda RTE & `focus_events`.
  * Penyusunan instrumen validasi pakar (`build_lembar_validasi.py`, `aiken_v.py`), instrumen non-tes (`build_instrumen_nontes.py`: LORI 2.0, ahli materi VoIP, observasi, wawancara guru), serta pembekuan skrip analisis butir pre-test (`tools/analisis_butir_prepost.py`, KM-07).
* **Fase 3: Validasi Ahli, Telaah Guru, & Gladi Teknis Lab (Desember 2026)**
  * Validasi isi bank & tes oleh **2 penelaah (1 dosen ahli `P1` & 1 guru TKJ mitra `P2`; `KM-03`)** (`Aiken's V ≥ 0,70` deskriptif + kesetaraan A–B; Jalur E1), validasi ahli media (LORI 2.0) & ahli materi (`V1`–`V2`), telaah guru atas 324 petunjuk RAG + **subsampel 54 petunjuk oleh dosen ahli (`D1`)** untuk **ICC(2,1)** (Jalur E2) tanpa uji coba butir terpisah (KM-02).
  * Gladi teknis 11 langkah di lab (`panduan_ap_lab.md`) pada salinan basis data: uji AP ≥ 45 klien tanpa WAN, IP tetap `192.168.50.10`, 39 ponsel serentak, pencetakan 39 kartu login, dan pembekuan commit/tag `aturan-analisis-butir-beku`.
* **Fase 4: Implementasi Lapangan Station Rotation (Mulai ±12 Januari 2027)**
  * Pertemuan 1: Orientasi, persetujuan elektronik, *pre-test* **Bentuk A** untuk seluruh 39 siswa (KM-01) + angket singkat, diikuti awal *Station Rotation* Zona A (20 PC/VM 1:1) & Zona B (LogiTrace ponsel).
  * Pertemuan 2–4/5: *Station Rotation* layanan VoIP (TP 2.3) sesuai Modul Ajar v2 + lembar observasi keterlaksanaan per pertemuan.
  * Pertemuan terakhir: *post-test* **Bentuk B** untuk seluruh 39 siswa + angket singkat + kuesioner **SUS** di aplikasi + wawancara semi-terstruktur guru mitra.
* **Fase 5: Evaluasi Statistik & Pelaporan (E1–E6)**
  * Analisis butir pre-test Bentuk A (n = 39) memakai skrip beku KM-07; pengolahan E1–E6 (Aiken's V, κ, ICC, prediksi E3 **seluruh interaksi adaptif non-RTE lintas sesi** + irisan 546 prediksi vs **4 baseline** incl. *BKT prior standar* lewat `evals/e3_predictive_accuracy.py` dengan *cluster bootstrap* level siswa + uji unit siswa + McNemar pelengkap, reproduktifitas DeepSeek E4, teknis/SUS E5, *Aggregate & Safe Individual* $N\text{-Gain}$, $d_z$, RM-ANOVA atas **proporsi gain** 5 fase Jonassen, korelasi dosis-respons parsial non-sirkular terkontrol *pre-test* lewat `evals/e6_learning_impact.py`, serta uji kontrol NEDV $p > 0{,}05$).
  * Finalisasi penulisan Bab IV dan Bab V naskah skripsi.

---

## 6. Matrix Keterlacakan Dokumen ke Naskah Skripsi

| Bagian PRD Ini | Bagian Naskah Skripsi (`proposal_skripsi_bab_1_2_3_revisi_voip.docx`) | Catatan Keselarasan Metodologis |
|:---|:---|:---|
| **Bab 1 (Executive Summary & KPIs)** | Bab 1 (§1.1, §1.2, §1.3) & Bab 3 (§3.5) | Menegaskan posisi novelty *training-free KT*, integrasi ekosistem *station rotation*, mitigasi bias lewat dosis-respons, dan 6 KPI terukur (E1–E6). |
| **Bab 2 (User Experience & Stories)** | Bab 2 (§2.5) & Bab 3 (§3.3, §3.6) | Detail sintaks *Station Rotation* satu ruangan lab, strategi *Device-Purpose Split*, peran *roving teacher*, serta persetujuan elektronik & penanda kualitas data (RTE, keluar aplikasi). |
| **Bab 3 (AI & RAG Requirements)** | Bab 2 (§2.4) & Bab 3 (§3.2.2 Tahap B & C, §3.6) | Spesifikasi pipeline RAG di muka (BM25 + DeepSeek), *leakage guard*, telaah guru, mode kelas `pregenerated` luring (< 50 ms), dan kedaulatan data lokal. |
| **Bab 4 (Technical Specifications)** | Bab 2 (§2.4.3, §2.7, §2.8) & Bab 3 (§3.4, §3.5) | Formulasi deterministik L3, taksonomi 9 KC VoIP (TP 2.3), DAG 13 sisi, skema SQLite WAL *append-only*, serta AP khusus tanpa internet (KM-05). |
| **Bab 5 (Phased Roadmap & Risks)** | Bab 3 (§3.4.3, §3.7, §3.8) | Pelaksanaan Januari 2027, tanpa uji coba butir terpisah (KM-02) dengan analisis butir pre-test beku (KM-07), A/B tidak bersilang (KM-01), dan 12 keterbatasan transparan. |
