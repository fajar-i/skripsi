# MODUL 02: ARSITEKTUR TIGA LAPIS SISTEM LOGITRACE (L1, L2, L3)

> **Baseline Terkini (Desember 2026):** Selaras dengan `apps/AGENTS.md`, `master/catatan_keputusan_metodologis.md` (KM-01–KM-07), dan `data/voip/README.md`. Bank aktif runtime adalah **VoIP (TP 2.3): 9 KC, 27 indikator, 108 butir** (`LOGITRACE_BANK=voip`). Bank nirkabel (12 KC, 180 butir) dipertahankan sebagai set regresi di `tests/conftest.py`.

## Fondasi Basis Pengetahuan, Pipeline RAG di Muka, dan Mesin Kognitif Deterministik

---

### 1. Ikhtisar Arsitektur Tiga Lapis

```text
+-----------------------------------------------------------------------------------+
|               ARSITEKTUR TIGA LAPIS LOGITRACE (RAG-KT, VERSI VoIP)                |
+-----------------------------------------------------------------------------------+
|  L1: BASIS PENGETAHUAN KURIKULUM (Knowledge Base & Prerequisite DAG)                |
|      - 9 Knowledge Components (V01–V09) materi Layanan VoIP (TP 2.3)              |
|      - 27 Indikator Kompetensi (Bloom C1–C5 x 5 Fase Jonassen & Hung, 2006)       |
|      - Graf Dependensi Prasyarat (DAG, 13 sisi, akar V01)                         |
|      - 96 Potongan Basis Pengetahuan (KB) berindeks BM25 (tanpa pgvector)         |
+-----------------------------------------------------------------------------------+
|  L2: BANK BUTIR & PIPELINE RAG DI MUKA (Pre-Generated & Reviewed)                 |
|      - 108 Butir Kontekstual Kuis Adaptif (4/indikator; 12/KC: d1/d2/d3 = 4/4/4)  |
|      - Tes Pre/Post Paralel Two-Tier Bentuk A & B (20 Target + 4 NEDV Fiber Optik) |
|      - Pipeline RAG di Muka (BM25 + DeepSeek deepseek-chat, T=0):                 |
|        108 Label + 324 Petunjuk Sokratik -> Leakage Guard -> Telaah Guru/Pakar   |
+-----------------------------------------------------------------------------------+
|  L3: RUNTIME DETERMINISTIK LURING (FastAPI + SQLite WAL, < 10 ms)                 |
|      - Pembaruan Penguasaan: m <- m + alpha_d*(1-m)*h (r=1) | m - gamma_d*m (r=0) |
|      - Estimasi Peluang: p_hat(q) = sigma(logit(m_{s,k_q}) + theta_{d_q})         |
|      - Penjaga Kualitas: RTE (is_rapid_guess) & Focus Tracking (focus_events)     |
|      - Seleksi ZPD: p_hat in [0.60, 0.85], prasyarat DAG m >= 0.60                |
|      - Petunjuk Mode pregenerated (< 50 ms, tanpa internet) + Audit Append-Only   |
+-----------------------------------------------------------------------------------+
```

---

### 2. Lapisan L1: Basis Pengetahuan VoIP & 5 Fase Jonassen (`data/voip/`)

#### A. Sembilan Knowledge Components (`kcs_voip.json` & `dag_voip.json`):

| Kode | ID KC | Topik Layanan VoIP | Sub-TP | Prasyarat DAG |
|:-:|:---|:---|:-:|:---|
| `V01` | `VOIP_CONCEPT` | Konsep dan Komponen VoIP (IP-PBX, IP phone, softphone, ATA, analog) | 2.3.1 | *(Akar)* |
| `V02` | `VOIP_SIGNALING` | Protokol Pensinyalan SIP (`:5060`) dan SCCP (`:2000`) | 2.3.1 | `V01` |
| `V03` | `VOIP_NETWORK` | Jaringan untuk VoIP (IP statis, DHCP, *Bridged* vs *NAT*, `ping`) | 2.3.3 | `V01` |
| `V04` | `VOIP_SIM_CISCO` | Simulasi Telepon IP Cisco Packet Tracer (`option 150`, `telephony-service`, voice VLAN) | 2.3.2 | `V02`, `V03` |
| `V05` | `VOIP_SERVER_SETUP` | Penyiapan Server Softswitch Debian 9 (`interfaces`, `isc-dhcp-server`, `INTERFACESv4`) | 2.3.3 | `V03` |
| `V06` | `VOIP_DIALPLAN` | Extension dan Dial Plan Asterisk (`sip.conf`, `extensions.conf`, `reload`) | 2.3.4 | `V02`, `V05` |
| `V07` | `VOIP_CLIENT_REG` | Registrasi Klien VoIP (Yealink, Zoiper5, ATA, `sip show peers`) | 2.3.5 | `V03`, `V06` |
| `V08` | `VOIP_QOS` | Kualitas Layanan Suara (*latency* ≤ 150 ms, *jitter*, *packet loss*, codec, WinMTR) | 2.3.6 | `V07` |
| `V09` | `VOIP_TROUBLESHOOT` | *Troubleshooting* Registrasi dan Panggilan Berlapis | 2.3.6 | `V04`, `V07`, `V08` |

#### B. Taksonomi Penalaran: 5 Fase *Troubleshooting* Jonassen & Hung (2006) + Bloom (C1–C5)
1. **Symptom Recognition:** Membedakan gejala tanpa IP, gagal registrasi (`401/403/timeout`), dan terdaftar namun gagal memanggil (`404/486`).
2. **Problem Space Construction:** Mengisolasi lapisan jaringan, registrasi, dan panggilan secara runtut.
3. **Fault Hypothesis Generation:** Menghubungkan gejala dengan akar penyebab konfigurasi server/klien.
4. **Hypothesis Testing & Evaluation:** Memilih pengamatan atau perintah pembeda (`sip show peers`, `dialplan show`, `syslog`, WinMTR).
5. **Corrective Action & Verification:** Memperbaiki konfigurasi, memuat ulang layanan, dan memverifikasi panggilan dua arah.

#### C. Korpus Basis Pengetahuan BM25 (`kb/kb_voip.json`)
Terdiri atas **96 potongan** terstruktur (definisi 9 KC, 27 indikator, 27 miskonsepsi umum, kartu gejala → cek, 8 skenario gangguan, dan 15 langkah jobsheet) yang diindeks dengan **BM25** (`kb_retriever.py`) secara deterministik dan luring tanpa *vector database*.

---

### 3. Lapisan L2: Bank Butir, Tes A/B, dan Pipeline RAG di Muka

- **Bank Formatif (`items_voip.json`):** **108 butir kontekstual** (9 KC × 3 indikator × 4 butir; per KC terdiri atas 4 mudah, 4 sedang, 4 sulit; sebaran kunci A/B/C/D merata 27/27/27/27). Termasuk **6 butir kalibrasi** (`is_calibration = true`, kesulitan 1, 1, 2, 2, 3, 3) pada 4 KC pertemuan pertama termasuk akar `V01`.
- **Tes Pre/Post (`pre_post_test_voip.json`):** Bentuk A (*pre-test*) dan Bentuk B (*post-test*) tidak bersilang (KM-01); masing-masing **20 butir target two-tier** (5 fase Jonassen × 4 butir) + **4 butir kontrol NEDV** (fiber optik TP 2.4–2.5), penskoran polikotomis 0/1/2.
- **Pipeline RAG di Muka (`tools/rag_pregenerate.py`):** Mengambil konteks BM25 + stem soal (tanpa opsi/kunci/data siswa) ke **DeepSeek (`deepseek-chat`, `temperature = 0`)** untuk membangkitkan `labels_rag_voip.json` (108 label) dan `hints_rag_voip.json` (324 petunjuk), lolos `AnswerLeakageGuard`, lalu ditelaah guru (`ditinjau_guru`) dan divalidasi pakar (`divalidasi_pakar`, Aiken's V ≥ 0,70).

---

### 4. Lapisan L3: Mesin Runtime Deterministik (`backend/app/engine/`)

1. **Estimasi Peluang Keberhasilan (`cognitive.py`):**
   $$\hat{p}(q) = \sigma\big(\mathrm{logit}(m_{s,k_q}) + \theta_{d_q}\big), \qquad \theta_1 = +0{,}9,\ \theta_2 = 0{,}0,\ \theta_3 = -0{,}9$$
2. **Pembaruan Status Penguasaan Deterministik ($m \in [0{,}02;\ 0{,}98]$):**
   $$m \leftarrow \begin{cases} m + \alpha_d (1 - m) h, & r = 1 \\ m - \gamma_d m, & r = 0 \end{cases}, \qquad \alpha_d = 0{,}30(1 + 0{,}40(d - 1)), \quad \gamma_d = 0{,}25(1 + 0{,}40(3 - d))$$
   Dengan $h = 1{,}0$ (tanpa petunjuk) atau $h = 0{,}5$ (membuka petunjuk), serta peluruhan on-read Ebbinghaus $\tau_k = 60$ hari.
3. **Seleksi Adaptif ZPD (`zpd_selector.py`):** Memfilter butir belum dijawab dengan prasyarat DAG $m \ge 0{,}60$ pada pita $\hat{p}(q) \in [0{,}60;\ 0{,}85]$, meminimalkan jarak ke target tengah $0{,}72$ dengan bonus KC baru ($-0{,}05$) dan penalti pengulangan KC berurutan ($+0{,}10$).
4. **Penjaga Kualitas Respons (`rte.py` & `focus_events`):** Jawaban yang lebih cepat dari ambang waktu baca server (30% waktu baca 200 kpm, dijepit 3–10 dtk) ditandai `is_rapid_guess = true` dan **tidak mengubah $m$**. Perpindahan aplikasi $\ge 3$ dtk tercatat deskriptif di `focus_events`.
5. **Audit Trail Append-Only (`db/models.py`):** Tabel `interactions`, `test_responses`, `sus_responses`, dan `angket_responses` bersifat *append-only* di SQLite mode WAL (`busy_timeout=30000`).
