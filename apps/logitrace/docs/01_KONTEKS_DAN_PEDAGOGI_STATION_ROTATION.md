# MODUL 01: KONTEKS RISET & PEDAGOGI MODEL STATION ROTATION

> **Baseline Terkini (Desember 2026):** Selaras dengan `master/catatan_keputusan_metodologis.md` (KM-01–KM-07) dan `master/draf_modul_ajar_voip_v2.md`. Bank aktif runtime adalah **Layanan VoIP (TP 2.3): 9 KC (`V01`–`V09`), 27 indikator, 108 butir** (`LOGITRACE_BANK=voip`); subjek sensus **39 siswa** XI TKJ 1 SMKN 4 Bandung; lab **20 PC**; mode petunjuk kelas **`pregenerated`** luring melalui AP khusus tanpa internet.

## Evaluasi Formatif Adaptif Berbasis Knowledge Tracing & RAG (LogiTrace)

---

### 1. Profil Sasaran & Masalah Pendidikan
- **Satuan Pendidikan:** Sekolah Menengah Kejuruan (SMK) Negeri 4 Bandung
- **Program Keahlian:** Teknik Jaringan Komputer dan Telekomunikasi
- **Konsentrasi Keahlian:** Teknik Komputer dan Jaringan (TKJ) — Fase F (Kelas XI)
- **Rombongan Belajar:** Kelas XI TKJ 1 (Jumlah: **39 Peserta Didik**, sensus kelas; L 35 / P 4)
- **Mata Pelajaran / Elemen:** Teknologi Jaringan Kabel dan Nirkabel (Kepmendikbudristek / BSKAP No. 033/H/KR/2022)
  - **Kompetensi Prasyarat (sudah diajarkan):** **TP 2.1 & TP 2.2** (instalasi & perawatan jaringan kabel dan nirkabel: IPv4, DHCP, `ping`).
  - **Materi Target Intervensi (4–5 pertemuan mulai ±12 Januari 2027):** **TP 2.3 — Menerapkan instalasi dan konfigurasi layanan Voice over IP (VoIP)** (`2.3.1`–`2.3.6`).
  - **Materi Kontrol NEDV:** **TP 2.4–2.5** (jaringan fiber optik, belum diajarkan hingga *post-test* selesai).

#### Permasalahan Pembelajaran Riil di Lab (Observasi 18 November 2026):
1. **Rasio PC 1:2 dan *Dominant-Passive Pair*:** Laboratorium memiliki **20 PC praktik** untuk **39 siswa** (rasio ~1:2); saat seluruh kelas praktik serentak, satu siswa mengoperasikan keyboard/mouse sementara pasangannya pasif.
2. **Pencarian Bantuan Eksekutif & Kebutuhan Penalaran Berlapis:** Saat praktik atau konfigurasi berhenti (mis. IP phone tanpa IP, gagal registrasi Asterisk, atau panggilan `404`), sebagian besar siswa cenderung langsung memanggil guru sebelum menelusuri gejala pada lapisan jaringan, registrasi, dan dial plan secara runtut.
3. **Keterbatasan Asesmen Formatif Seragam:** Asesmen formatif konvensional memberi soal yang sama kepada seluruh siswa sehingga lambat memetakan miskonsepsi per konsep secara individual.

---

### 2. Desain Model Pembelajaran Station Rotation (1 Ruang Lab)

Model *Station Rotation* diterapkan dalam **satu ruang laboratorium komputer** dengan membagi kelas menjadi dua kelompok tetap (**Kelompok A:** 20 siswa; **Kelompok B:** 19 siswa) di dua zona aktivitas simultan (*Device-Purpose Split*):

```text
+-----------------------------------------------------------------------------------+
|               LABORATORIUM KOMPUTER TKJ (SMK NEGERI 4 BANDUNG)                    |
+-----------------------------------------+-----------------------------------------+
|                ZONA A                   |                 ZONA B                  |
|    (Stasiun Praktik VoIP / Rasio 1:1)   |   (Stasiun Evaluasi Adaptif Ponsel)     |
|                                         |                                         |
|  - 20 Unit PC Lab (1 PC : 1 VM pribadi) |  - 39 Ponsel Siswa (bergiliran K1/K2)   |
|  - VMware + 2 VM Debian 9 per PC        |  - Akses LogiTrace via AP Khusus Luring |
|  - Cisco Packet Tracer 8.x, Asterisk,   |    (192.168.50.10:8000, tanpa WAN)      |
|    Zoiper5, WinMTR, 14 IP Phone Yealink |  - Anotasi Konfigurasi & Kartu Gejala   |
|  - 1 ATA Grandstream + Telepon Analog   |  - Peneliti sebagai Roving Teacher      |
|  - Switch Praktik VoIP (terpisah)       |  - Dasbor Ambient Guru (Laptop Server)  |
|                                         |                                         |
| [Kelompok A: Rotasi 1 | Kel. B: Rotasi 2]| [Kelompok B: Rotasi 1 | Kel. A: Rotasi 2]|
+-----------------------------------------+-----------------------------------------+
|                   Papan Tulis, Proyektor Kode Kelas, & Meja Guru                  |
+-----------------------------------------------------------------------------------+
```

#### Karakteristik Kedua Zona:
1. **Zona A (*Hands-on Lab Practice* — 1 PC : 1 VM):**
   - Setiap siswa memegang 1 PC dan 1 VM Debian 9 pribadi (20 unit PC untuk 20/19 siswa per rotasi).
   - Siswa mengerjakan LKPD 1–4 (simulasi Packet Tracer IP phone, `isc-dhcp-server`, Asterisk `sip.conf` & `extensions.conf`, registrasi Yealink/Zoiper5/ATA, serta *troubleshooting* berlapis & pengukuran WinMTR).
2. **Zona B (*Adaptive Formative Evaluation & Clinical Roving*):**
   - Siswa mengakses web **LogiTrace** dari ponsel pribadi lewat jaringan Wi-Fi **AP khusus tanpa internet** (data seluler dimatikan; terpisah total dari switch lab VoIP).
   - Siswa mengerjakan kuis adaptif ZPD (pilihan ganda kontekstual + 3 tingkat petunjuk Sokratik terkurasi), diikuti anotasi potongan konfigurasi salah dan penyusunan rencana titik cek untuk Zona A.
   - Peneliti bertindak sebagai *roving teacher* menggunakan dasbor ambient guru untuk mendeteksi siswa yang mengalami kebuntuan (*Top-3 Stuck Students*), tebakan cepat (RTE), dan keluar aplikasi.

---

### 3. Sintaks Alur Pembelajaran (±135 Menit / 3 JP, Modul Ajar v2)

| Tahap | Durasi Umum | Aktivitas Inti | Catatan Khusus P1 & Pertemuan Akhir |
|:---|:-:|:---|:---|
| **Pendahuluan** | 10' | Salam, doa, presensi, cek K3 lab, apersepsi & pemantik (`Media_Ajar_P*.pptx`). | Pada P1: demonstrasi *Tangga Bantuan*, persetujuan elektronik (KM-06), dan **Pre-test Bentuk A** (30–40'). |
| **Rotasi 1** | 50' *(35' di P1/P4)* | Kelompok 1 di Zona A (praktikum LKPD), Kelompok 2 di Zona B (LogiTrace + anotasi + rencana cek). | Urutan kelompok bertukar antarpertemuan. |
| **Transisi** | 5' | Perpindahan tertib antar-zona di ruangan yang sama dan pengecekan kesiapan VM/ponsel. | Merapikan perangkat dan mematikan data seluler di Zona B. |
| **Rotasi 2** | 50' *(35' di P1/P4)* | Pertukaran zona: Kelompok 2 di Zona A, Kelompok 1 di Zona B. | Peneliti memantau dasbor *Top-3 Stuck*, RTE, dan memberi *scaffolding* lisan. |
| **Penutup & Refleksi** | 20' *(10' di P1/P4)* | Pleno ringkasan miskonsepsi dari dasbor guru + rekomendasi belajar sebaya (*peer-tutoring*). | Pertemuan akhir (P4/P5): **Post-test Bentuk B**, angket singkat, & kuesioner **SUS** di aplikasi. |

---

### 4. Peran Pedagogis *Roving Teacher* (*Clinical Scaffolding*)
- **Prinsip *Guiding, Not Solving*:** Guru/peneliti mendatangi siswa pada kartu **Top-3 Stuck Students** secara privat dan memberi pertanyaan pemantik lisan sesuai 5 fase penalaran Jonassen & Hung (2006) (*Symptom Recognition* → *Problem Space Construction* → *Fault Hypothesis Generation* → *Hypothesis Testing* → *Corrective Action & Verification*).
- **Tangga Bantuan:** Siswa dibiasakan mengikuti urutan: periksa Kartu Gejala → Cek, buka petunjuk LogiTrace Lv 1–3, diskusikan dengan teman sebaya, baru memanggil guru menggunakan Slip Bantuan.
