# MODUL AJAR v2 — LAYANAN VOICE OVER INTERNET PROTOCOL (VoIP)

**Status: DRAF v2 (9 Desember 2026)** — pengembangan dari v1 (`draf_modul_ajar_voip_v1.md`) dengan menyelaraskan struktur administratif SMKN 4 Bandung, menambahkan rubrik penilaian sikap/K3 dan rubrik LKPD, mengaitkan secara eksplisit **9 Knowledge Components (`V01`–`V09`)**, **27 indikator (`IND-V01.1`–`IND-V09.3`)**, **level kognitif Bloom (C1–C5)**, serta **5 fase penalaran *troubleshooting* Jonassen & Hung (2006)** sesuai Bab II & Bab III Proposal Skripsi, dan merujuk perangkat ajar terpisah (`perangkat_siswa/` & `media_ajar/`).  
Tanda **⟦…⟧** = isian yang masih menunggu konfirmasi guru mitra (Bapak Yofi Fikri Islami Anshary, S.Pd.) serta dosen pembimbing sebelum finalisasi WP11 (total 12 isian pada naskah ini: 11 konfirmasi sekolah/guru + 1 ambang keputusan pasca-P1).

---

## A. INFORMASI UMUM

### 1. Identitas Modul

| Komponen | Keterangan |
|---|---|
| Penyusun | Fajari Arkan Fadhlurrahman (peneliti) bersama Bapak Yofi Fikri Islami Anshary, S.Pd. (guru mitra) |
| Satuan Pendidikan | SMK Negeri 4 Bandung |
| Konsentrasi Keahlian | Teknik Komputer dan Jaringan (TKJ) |
| Mata Pelajaran / Elemen | Elemen 1: Teknologi Jaringan Kabel dan Nirkabel |
| Fase / Kelas / Rombel | Fase F / Kelas XI / XI TKJ 1 (39 peserta didik) |
| Tujuan Pembelajaran Utama | **TP 2.3 — Menerapkan instalasi dan konfigurasi layanan Voice over IP (VoIP)** |
| Tahun Pelajaran / Jadwal | 2026/2027, Semester Genap — mulai **±12 Januari 2027** ⟦Tanggal pasti pertemuan pertama⟧ |
| Alokasi Waktu | 4–5 pertemuan × 3 JP × ⟦45⟧ menit (±135 menit/pertemuan; P5 opsional untuk post-test, pengayaan, & remedial) |
| Model Pembelajaran | *Blended Learning* model *Station Rotation* (rotasi dua zona dalam satu ruang lab dengan *Device-Purpose Split*) |
| Pendekatan & Metode | Pendekatan Penalaran *Troubleshooting* Berlapis (Jonassen & Hung, 2006); Praktikum Mandiri, Asesmen Adaptif, Demonstrasi, & Diskusi Tutor Sebaya |

### 2. Kompetensi Awal (Prasyarat TP 2.1 & TP 2.2)

Sebelum memulai TP 2.3, peserta didik kelas XI TKJ 1 telah menyelesaikan TP 2.1 dan TP 2.2 pada semester ganjil dan diharapkan mampu:
- mengonfigurasi alamat IPv4 statis, subnet mask, gateway, dan memahami prinsip kerja DHCP (TP 2.1);
- menguji ketercapaian koneksi dengan `ping` serta menafsirkan pesan *Destination Host Unreachable* dan *Request Timed Out* (TP 2.2);
- mengoperasikan Cisco Packet Tracer 8.x dan VMware Workstation pada tingkat dasar ⟦konfirmasi guru⟧;
- menjalankan perintah dasar Linux (`nano`, `cp`, `cat`, `ls`, `apt-get`, `systemctl`) ⟦konfirmasi guru⟧.

### 3. Dimensi Profil Pelajar (Lulusan / Pancasila)

⟦Sesuaikan penamaan dimensi dengan format terbaru yang dipakai sekolah.⟧

| Dimensi | Manifestasi Terukur dalam Pembelajaran VoIP |
|---|---|
| **Beriman & Bertakwa** | Berdoa sebelum dan sesudah praktik serta menjaga etika berkomunikasi selama simulasi panggilan. |
| **Disiplin & K3** | Mematuhi tata tertib lab, menjaga keamanan kelistrikan perangkat IP Phone/ATA, tidak membuka aplikasi di luar pembelajaran saat tes/kuis, serta menepati batas waktu rotasi. |
| **Bernalar Kritis (*Troubleshooting*)** | Mendiagnosis gangguan layanan VoIP secara runtut melalui 5 fase Jonassen & Hung (gejala → ruang masalah → hipotesis → pengujian pembeda → perbaikan & verifikasi), bukan mengubah konfigurasi secara acak. |
| **Mandiri** | Menggunakan *Tangga Bantuan* 4 langkah (Kartu Gejala → Petunjuk LogiTrace → Tanya Teman → Slip Bantuan) sebelum memanggil guru, dan menyelesaikan 1 PC : 1 VM secara pribadi. |
| **Gotong Royong** | Menjadi rujukan teman pada langkah ke-3 tangga bantuan, bekerja sama dalam pasangan Server–Klien pada LKPD 4, serta berperan aktif dalam tutor sebaya. |
| **Kreatif** | Merancang penomoran extension, struktur `context`, dan aturan dial plan Asterisk secara tertata serta aman (kata sandi SIP tidak sama dengan nomor extension). |

### 4. Sarana, Prasarana, dan Media Pembelajaran

| Kategori | Rincian |
|---|---|
| **Perangkat Keras Lab** | 20 PC lab (rasio Zona A = 1 PC : 1 siswa); 14 IP phone Yealink ⟦konfirmasi model: T19 E2⟧; 1 ATA Grandstream + 1 telepon analog; switch praktik VoIP; kabel UTP; 39 ponsel siswa (Zona B); 1 router/AP Wi-Fi khusus tanpa internet untuk server LogiTrace (`192.168.50.0/24`, terpisah dari switch praktik VoIP); unit cadangan daya (*power-bank*/terminal meja). |
| **Perangkat Lunak** | Cisco Packet Tracer 8.x; VMware Workstation dengan **2 VM Debian 9 per PC** (diberi nama nomor absen, IP statis awal ⟦subnet per meja⟧) + ISO DVD 2; `isc-dhcp-server`; `asterisk`; Zoiper5; WinMTR. |
| **Media Digital (Utama)** | Aplikasi web **LogiTrace** di laptop server peneliti (bank 108 butir VoIP adaptif, 324 petunjuk Sokratik terkurasi, mode Pre/Post-test A/B, persetujuan elektronik, SUS, angket 3 butir, serta dasbor *real-time* guru). |
| **Media Presentasi & Cetak** | Slide **Media Ajar P1–P4** (`modul_ajar/media_ajar/*.pptx`); **Bahan Ajar Ringkas VoIP** (`perangkat_siswa/00_Bahan_Ajar_Ringkas_VoIP.docx`); **LKPD 1–4** (`perangkat_siswa/01..04_*.docx`); **Kartu Gejala → Cek** (`05_Kartu_Gejala_Cek_VoIP.docx`); **Slip Bantuan** (`06_Slip_Bantuan_Siswa.docx`). |

### 5. Target Peserta Didik & Temuan Studi Pendahuluan

Peserta didik reguler kelas XI TKJ 1 SMKN 4 Bandung (39 siswa: L 35 / P 4). Berdasarkan observasi kelas 18 November 2026 (`hasil_observasi_smkn4_2026-11-18.md`) dan wawancara guru mitra:
- Rasio laboratorium 20 PC untuk 39 siswa (1:2) sebelumnya memicu fenomena *dominant-passive pair* saat seluruh kelas langsung praktik bersamaan.
- Ketika praktik terhenti, sebagian besar siswa langsung memanggil guru (pencarian bantuan eksekutif) bahkan untuk masalah yang sudah dijelaskan di lembar kerja, jarang menelusuri sendiri lewat LKPD atau alat bantu.
- Siswa menunjukkan keterlibatan lebih tinggi saat berinteraksi langsung dengan perangkat baru.

**Strategi Desain dalam Modul Ini:**
1. **Device-Purpose Split (Station Rotation 2 Zona):** Kelas dibagi dua kelompok tetap (**K1:** absen 1–20; **K2:** absen 21–39) agar di Zona A setiap siswa memegang **1 PC dan 1 VM pribadi** (1:1), sedangkan Zona B mengaktifkan penguasaan konsep di ponsel masing-masing lewat LogiTrace.
2. **Penanaman *Tangga Bantuan*:** Strategi mencari bantuan tidak sekadar ditempel di aturan, melainkan **didemonstrasikan guru di P1** dengan kasus nyata.
3. **Titik Cek 10 Detik & *Snapshot* VM:** Tugas dipecah menjadi titik cek ringkas berbukti nyata, dan setiap VM punya *snapshot* agar siswa berani mencoba tanpa takut merusak sistem.

---

## B. KOMPONEN INTI

### 1. Capaian Pembelajaran (CP) & Kedudukan TP 2.3

Mengacu Keputusan Kepala BSKAP Kemendikbudristek Nomor 033/H/KR/2022 pada **Elemen 1: Teknologi Jaringan Kabel dan Nirkabel (Fase F)**:
> *"Pada akhir fase F, peserta didik mampu menginstalasi jaringan kabel dan nirkabel, melakukan perawatan dan perbaikan jaringan kabel dan nirkabel, ... menjelaskan konsep layanan Voice over IP (VoIP), mengkonfigurasi layanan Voice over IP (VoIP), memahami jaringan fiber optic, ... melakukan sambungan fiber optic, dan melakukan perbaikan jaringan fiber optic."*

| TP | Rumusan Resmi ATP | Fungsi dalam Pembelajaran & Penelitian |
|:-:|---|---|
| **2.1 – 2.2** | Instalasi serta perawatan dan perbaikan jaringan kabel & nirkabel | **Kompetensi prasyarat** (sudah diajarkan semester ganjil: IPv4, DHCP, `ping`). |
| **2.3** | **Menerapkan instalasi dan konfigurasi layanan Voice over IP (VoIP)** | **Materi target utama** (fokus modul ajar ini, P1–P4/P5). |
| **2.4 – 2.5** | Menerapkan instalasi & memahami perbaikan jaringan fiber optik | **Belum diajarkan hingga post-test selesai** (menjadi 4 butir kontrol NEDV pada tes). |

### 2. Operasionalisasi Kompetensi Troubleshooting Skripsi (Jonassen & Hung, 2006)

Sesuai Bab II §2.6.3 Proposal Skripsi (Tabel 2.5), kemampuan berpikir logis (*logical thinking*) pada domain VoIP dioperasionalkan menjadi **5 fase kognitif penalaran *troubleshooting*** yang dilatih di Zona A (LKPD 1–4 & Kartu Gejala) maupun diukur di Zona B & Tes A/B:

| Fase Penalaran Jonassen & Hung (2006) | Definisi Kognitif Baku | Manifestasi Keterampilan pada Layanan VoIP | Indikator Perilaku Siswa yang Terukur |
|---|---|---|---|
| **1. *Symptom Recognition*** | Mengamati dan membedakan anomali perilaku sistem dari kondisi normal. | Membedakan IP phone tanpa IP, klien gagal daftar (`Registration failed`, `401/403`, `timeout`), dan klien *Registered* yang panggilannya gagal (`404`, `486`). | Mengidentifikasi gejala secara presisi dan menentukan lapisan (jaringan, registrasi, panggilan) yang sudah terbukti berfungsi. |
| **2. *Problem Space Construction*** | Mengisolasi batas subsistem masalah dan mengendalikan variabel uji. | Memastikan keterjangkauan server (`ping`, adapter VM *Bridged*) sebelum memeriksa kredensial akun, lalu dial plan. | Memetakan ruang masalah secara berurutan dari lapisan bawah ke atas tanpa mengubah konfigurasi secara acak. |
| **3. *Fault Hypothesis Generation*** | Merumuskan dugaan kausal penyebab gangguan berbasis model mental sistem. | Menghubungkan gejala dengan akar penyebab: `INTERFACESv4` kosong, adapter VM NAT, `secret` tidak cocok, `context` beda, atau Asterisk belum di-restart. | Merumuskan hipotesis logis mengenai akar penyebab berdasarkan keterkaitan berkas server (`dhcpd.conf`, `sip.conf`, `extensions.conf`) dan klien. |
| **4. *Hypothesis Testing & Evaluation*** | Menguji hipotesis diagnostik dengan pengamatan yang membedakan dugaan. | Memilih perintah/pengamatan pembeda: `sip show peers`, `dialplan show`, `tail /var/log/syslog`, `asterisk -rvvv`, dan pengukuran `WinMTR`. | Memilih uji yang hasilnya berbeda bila dugaan benar vs salah, serta menilai mutu jalur (*latency* ≤ 150 ms, *jitter*, *packet loss*). |
| **5. *Corrective Action & Verification*** | Memilih tindakan perbaikan optimal dan memverifikasi pemulihan layanan. | Memperbaiki berkas konfigurasi, me-restart/reload layanan, lalu membuktikan panggilan dua arah terdengar di kedua sisi. | Memilih perbaikan yang menghilangkan penyebab (bukan sekadar memulihkan *snapshot*) dan memverifikasi layanan dari sisi pengguna. |

### 3. Pemetaan Tujuan Pembelajaran (ABCD), IPK, KC (`V01`–`V09`), Indikator (`IND`), & Fase Jonassen

Pemetaan ini mengintegrasikan **6 sub-TP**, **9 Knowledge Components (KC)**, **27 indikator kompetensi**, **level kognitif Bloom (C1–C5)**, serta **5 fase Jonassen** dari basis data LogiTrace (`kcs_voip.json`, `indikator_voip.json`, `items_voip.json`) ke dalam alur **4–5 pertemuan**:

| Pert. | Sub-TP (Format ABCD) | KC & Prasyarat DAG | Kode Indikator (`indikator_voip.json`) | IPK (Kognitif, Psikomotor, Afektif) | Bloom & Fase Jonassen Dominan |
|:-:|---|---|---|---|---|
| **P1** | **2.3.1** Melalui diskusi media ajar dan asesmen adaptif, peserta didik mampu menjelaskan konsep, komponen, dan protokol pensinyalan VoIP (SIP vs SCCP) dengan tepat.<br>**2.3.2** Melalui simulasi Packet Tracer, peserta didik mampu mengonfigurasi layanan telepon IP (DHCP + `option 150`, `telephony-service`, `voice vlan`) hingga panggilan berstatus *Connected*. | **V01** Konsep & Komponen *(Akar DAG)*<br>**V02** Protokol SIP & SCCP (`← V01`)<br>**V03** Jaringan untuk VoIP — *pengantar IP/DHCP* (`← V01`)<br>**V04** Simulasi Cisco (`← V02, V03`) | `IND-V01.1` – `IND-V01.3`<br>`IND-V02.1` – `IND-V02.3`<br>`IND-V03.1` – `IND-V03.2` *(pengantar `.3`)*<br>`IND-V04.1` – `IND-V04.3` | **Kognitif:** membedakan telepon analog vs VoIP, membedakan SIP `:5060` vs SCCP `:2000`, menafsirkan kode respons SIP, serta menentukan pengalamatan IP/DHCP dasar (`V03`) sebagai prasyarat simulasi.<br>**Psikomotor:** menyusun topologi, pasang adaptor daya, konfigurasi CLI Router 2811 & Switch 2960 (Titik Cek 1.1–1.4).<br>**Afektif:** memakai *Tangga Bantuan* setelah didemonstrasikan guru. | C1–C4<br>Fase 1 (*Symptom Recognition*) & Fase 2 (*Problem Space*) |
| **P2** | **2.3.3** Melalui praktikum VM Debian 9 dan asesmen adaptif, peserta didik mampu menyiapkan IP statis dan layanan `isc-dhcp-server` pada interface yang benar sehingga IP phone fisik memperoleh IP otomatis sesuai rentang pool. | **V03** Jaringan untuk VoIP — *pendalaman VM Bridged vs NAT* (`← V01`)<br>**V05** Penyiapan Server Softswitch (`← V03`)<br>*(Cakupan LogiTrace kumulatif: `V01–V05`, KM-10)* | `IND-V03.3` *(+ penguatan `.1–.2`)*<br>`IND-V05.1` – `IND-V05.3` | **Kognitif:** membedakan adapter *Bridged* vs *NAT*, menjelaskan fungsi `IP statis`, `dhcpd.conf`, dan `INTERFACESv4`.<br>**Psikomotor:** mengatur VM *Bridged*, instalasi `isc-dhcp-server`, *backup* jalur lengkap (`/etc/dhcp/dhcpd.conf.asli`), dan verifikasi IP pada Yealink (Titik Cek 2.1–2.4).<br>**Afektif:** teliti saat menulis path backup & patuh K3 perangkat. | C2–C4<br>Fase 2 (*Problem Space*) & Fase 3 (*Fault Hypothesis*) |
| **P3** | **2.3.4** Melalui praktikum server Debian 9, peserta didik mampu menyusun akun extension (`sip.conf`) dan aturan dial plan (`extensions.conf`) dengan konteks serasi dan kredensial aman.<br>**2.3.5** Melalui uji klien fisik dan lunak, peserta didik mampu meregistrasi Yealink, Zoiper5, serta ATA + telepon analog hingga panggilan dua arah berhasil jelas. | **V06** Extension & Dial Plan (`← V05, V02`)<br>**V07** Registrasi Klien VoIP (`← V06, V03`)<br>*(Cakupan LogiTrace kumulatif: `V01–V07`, KM-10)* | `IND-V06.1` – `IND-V06.3`<br>`IND-V07.1` – `IND-V07.3` | **Kognitif:** menghubungkan parameter `context` di `sip.conf` dengan `[konteks]` di `extensions.conf`, menilai risiko `secret = extension`.<br>**Psikomotor:** instalasi Asterisk + backup, edit `sip.conf` & `extensions.conf`, `restart`, registrasi klien, dan uji panggilan dua arah + ATA (Titik Cek 3.1–3.5).<br>**Afektif:** disiplin melakukan *restart* & jujur mencatat hasil `sip show peers`. | C2–C5<br>Fase 3 (*Fault Hypothesis*) & Fase 5 (*Corrective & Verification*) |
| **P4** *(+P5)* | **2.3.6** Diberikan satu skenario gangguan pada server/klien VoIP, peserta didik secara berpasangan mampu mendiagnosis akar penyebab secara runtut melalui 5 fase Jonassen, memperbaiki konfigurasi, memverifikasi panggilan dua arah, dan menafsirkan mutu jalur via WinMTR sesuai ITU-T G.114. | **V08** Kualitas Layanan Suara (`← V07`)<br>**V09** *Troubleshooting* Berlapis (`← V04, V07, V08`)<br>*(Cakupan LogiTrace kumulatif: `V01–V09`, KM-10)* | `IND-V08.1` – `IND-V08.3`<br>`IND-V09.1` – `IND-V09.3` | **Kognitif:** menafsirkan *latency* (≤ 150 ms), *jitter*, *packet loss*, serta memilih perintah uji pembeda (`sip show peers`, `dialplan show`, `syslog`, `asterisk -rvvv`).<br>**Psikomotor:** mengisi LKPD 4 (5 fase diagnosis + pengukuran WinMTR) dan memulihkan layanan tanpa mereset *snapshot* (Titik Cek 4.1–4.2).<br>**Afektif:** kerja sama pasangan Server–Klien & tidak menebak acak. | C3–C5<br>Seluruh Fase 1–5 Jonassen & Hung (2006) |

### 4. Pemahaman Bermakna & Pertanyaan Pemantik

- **Pemahaman Bermakna:** Panggilan VoIP hanya berhasil jika tiga lapisan bekerja berurutan: **Jaringan** (IP & keterjangkauan server) → **Registrasi** (akun dikenali server) → **Panggilan** (dial plan mengarahkan nomor ke tujuan). Status *Registered* belum menjamin panggilan berhasil, dan gangguan harus didiagnosis mengikuti urutan lapisan tersebut.
- **Pertanyaan Pemantik:**
  1. *(P1)* Mengapa dua IP phone yang sudah menyala dan tersambung kabel belum tentu bisa saling menelepon?
  2. *(P2)* Apa yang membedakan "tidak dapat IP", "gagal registrasi", dan "panggilan tidak tersambung", dan bagaimana membuktikannya?
  3. *(P3)* Telepon kantor di sekolah masih memakai pesawat analog biasa. Bagaimana telepon analog itu bisa ikut tersambung ke jaringan VoIP?
  4. *(P4)* Mengapa menguji satu perintah pembeda (seperti `sip show peers`) lebih cepat menyelesaikan masalah dibanding mengubah semua berkas konfigurasi sekaligus?

### 5. Sistematika Materi & Alokasi JP

1. **Pertemuan 1 (3 JP / 135'):** Konsep, komponen, protokol SIP vs SCCP, pengantar IP/DHCP VoIP, demonstrasi *Tangga Bantuan*, Pre-test Bentuk A (40'/45'), dan simulasi telepon IP Packet Tracer (`V01`, `V02`, `V03` pengantar, `V04`; cakupan LogiTrace `V01–V04`, `12` butir).
2. **Pertemuan 2 (3 JP / 135'):** Pendalaman jaringan VoIP (VM *Bridged* vs *NAT*), IP statis Debian 9, dan instalasi serta verifikasi `isc-dhcp-server` (fokus `V03`, `V05`; cakupan LogiTrace kumulatif `V01–V05`, `12` butir).
3. **Pertemuan 3 (3 JP / 135'):** Instalasi Asterisk, penyusunan `sip.conf` & `extensions.conf`, keamanan kredensial, registrasi Yealink/Zoiper5/ATA, dan uji panggilan dua arah (fokus `V06`, `V07`; cakupan LogiTrace kumulatif `V01–V07`, `12` butir).
4. **Pertemuan 4 (3 JP / 135'):** *Troubleshooting* berlapis 5 fase Jonassen & Hung, evaluasi kualitas suara WinMTR vs ITU-T G.114 (fokus `V08`, `V09`; cakupan LogiTrace kumulatif `V01–V09`, `12` butir), serta Post-test Bentuk B (40'/45') + pengisian SUS (±5').
5. **Pertemuan 5 — Opsional (bila disepakati 5 pertemuan):** Post-test Bentuk B + SUS dipindah ke P5 sehingga rotasi P4 penuh 2 × 50', dilengkapi pengayaan (`pjsip.conf`, `Hangup()`, pesan suara, bandwidth) dan remedial terbimbing dengan tutor sebaya.

### 6. Persiapan Pembelajaran (Ceklis Lab & Teknis)

- [ ] **Jaringan LogiTrace terpisah (KM-05):** AP/router khusus tanpa internet (`192.168.50.0/24`), laptop server terhubung kabel LAN IP tetap `.10`, profil Windows *Private*, firewall port aplikasi terbuka, dan **tidak** dicolokkan ke switch praktik VoIP.
- [ ] **Basis data & aplikasi siap:** DB penelitian baru bersih, 39 akun (`std_01`–`std_39`) + kartu login tercetak, 324 petunjuk RAG sudah ditelaah guru (`ditinjau_guru`), `LOGITRACE_HINT_MODE=pregenerated`.
- [ ] **Perangkat praktik Zona A:** 20 PC terpasang Packet Tracer 8.x, VMware Workstation, **2 VM Debian 9 per PC** (IP statis awal + *snapshot* `"awal-P2"`), ISO DVD 2, Zoiper5, WinMTR; 14 IP phone Yealink di-*reset*; 1 ATA Grandstream + telepon analog siap.
- [ ] **Untuk P4:** Skenario gangguan disiapkan pada VM/IP phone sesuai Lampiran 5 dan dibuat *snapshot* `"gangguan-Pn"` agar mudah dipulihkan saat pertukaran rotasi.
- [ ] **Perangkat cetak siap:** `perangkat_siswa/00..06` (Bahan Ajar, LKPD 1–4, Kartu Gejala per meja, Slip Bantuan) + `lembar_observasi_keterlaksanaan.docx` (1 berkas per pertemuan) + `media_ajar/Media_Ajar_P1..P4.pptx`.

### 7. Kegiatan Pembelajaran (*Station Rotation* 2 Zona)

**Pola Waktu Umum (±135 Menit):**
- **Pendahuluan (10'):** Salam, doa, presensi, pengecekan kebersihan/K3 lab, apersepsi, pemantik, tujuan & titik cek hari ini (ditayangkan melalui `media_ajar/Media_Ajar_P*.pptx`).
- **Rotasi 1 (50' / 35' di P1 & P4):** Kelompok pertama di **Zona A** (1 PC : 1 VM pribadi, mengerjakan LKPD 1–4), kelompok kedua di **Zona B** (ponsel + LogiTrace).
  - *Rincian Zona B:* (0–20') 8–12 butir adaptif kontekstual + petunjuk Sokratik; (20–40') anotasi potongan konfigurasi salah & membaca Kartu Gejala → Cek; (40–50') menulis rencana titik cek untuk Zona A.
- **Transisi (5'):** Kelompok Zona A menyimpan pekerjaan / mencatat titik cek; berpindah zona dengan tertib.
- **Rotasi 2 (50' / 35' di P1 & P4):** Bertukar zona.
- **Penutup (20' / 10' di P1 & P4):** Ringkasan miskonsepsi terbanyak dari dasbor LogiTrace, refleksi siswa/guru, penetapan pasangan tutor sebaya, pengecekan K3 akhir (matikan/rapikan perangkat), dan doa penutup.

#### Pertemuan 1 — Konsep VoIP & Simulasi Telepon IP (TP 2.3.1, 2.3.2) · *K1 mulai Zona A*

| Tahap | Waktu | Kegiatan Guru & Peneliti (*Roving Teacher*) | Kegiatan Peserta Didik |
|---|:-:|---|---|
| **Pendahuluan** | 10' | Salam, doa, presensi, cek K3 lab. Tayangkan `Media_Ajar_P1.pptx`: apersepsi `ping` (TP 2.2), pemantik 1, dan **demonstrasi *Tangga Bantuan* 4 langkah** memakai contoh kasus nyata. | Menyimak, mencoba mengisi contoh Slip Bantuan. |
| **Pre-test & Angket** | 40' | Membuka sesi **Pre-test Bentuk A** (kode 6 karakter) dari dasbor LogiTrace, memastikan data seluler mati, mengawasi pelaksanaan mandiri. | Login dengan kartu, menyetujui halaman persetujuan elektronik, mengerjakan **Pre-test Bentuk A** (24 butir) + 3 butir angket (Lampiran 6). |
| **Rotasi 1** | 35' | **Zona A (K1):** demonstrasi singkat Packet Tracer, menanggapi Slip Bantuan, paraf Titik Cek 1.1–1.4.<br>**Zona B (K2):** memantau dasbor LogiTrace & mendatangi siswa macet/menebak cepat. | **Zona A:** mengerjakan **LKPD 1** (Titik Cek 1.1–1.4 + Hasil Aktual).<br>**Zona B:** 6 butir kalibrasi + 6 adaptif (`V01`–`V04`, KM-10) + baca `Bahan_Ajar_Ringkas_VoIP`. |
| **Transisi** | 5' | Mengarahkan simpan berkas `.pkt` dan pertukaran zona. | Berpindah zona dengan tertib. |
| **Rotasi 2** | 35' | Peran sama, kelompok bertukar (K2 di Zona A, K1 di Zona B). | Bertukar aktivitas Zona A dan Zona B. |
| **Penutup** | 10' | Mengulas 1 miskonsepsi terbanyak dari dasbor (`option 150` / SCCP vs SIP), cek kerapian PC, doa. | Mengisi pertanyaan analisis/refleksi LKPD 1: *"Langkah tangga bantuan mana yang paling menolong hari ini?"* |

#### Pertemuan 2 — Server Softswitch: IP Statis & DHCP Debian 9 (TP 2.3.3) · *K2 mulai Zona A*

| Tahap | Waktu | Kegiatan Guru & Peneliti (*Roving Teacher*) | Kegiatan Peserta Didik |
|---|:-:|---|---|
| **Pendahuluan** | 10' | Salam, doa, cek K3. Tayangkan `Media_Ajar_P2.pptx`: apersepsi DHCP router (P1) → server Linux (P2), pemantik 2, dan peringatan 3 jebakan fatal (NAT, path backup, `INTERFACESv4`). | Menyimak alur lapisan Jaringan (Fase 1–2 Jonassen). |
| **Rotasi 1** | 50' | **Zona A (K2):** memastikan tiap siswa menyalakan VM pribadi mode *Bridged*; cek backup jalur penuh; paraf Titik Cek 2.1–2.4.<br>**Zona B (K1):** memantau dasbor & mendampingi siswa macet. | **Zona A:** mengerjakan **LKPD 2** (IP statis `ens33`, `isc-dhcp-server`, uji IP Yealink) dan mengisi kolom Hasil Aktual.<br>**Zona B:** butir adaptif `V03`, `V05` + anotasi `dhcpd.conf` salah. |
| **Transisi** | 5' | Mengarahkan siswa Zona A menyimpan konfigurasi VM. | Berpindah zona. |
| **Rotasi 2** | 50' | Bertukar (K1 di Zona A, K2 di Zona B). | Bertukar aktivitas Zona A dan Zona B. |
| **Penutup** | 20' | Rangkuman miskonsepsi dari dasbor, pembentukan tutor sebaya untuk yang belum mencapai Titik Cek 2.4, cek K3 & doa. | Mencatat alamat IP yang diperoleh Yealink, menjawab pertanyaan analisis LKPD 2. |

#### Pertemuan 3 — Extension, Dial Plan Asterisk & Registrasi Klien (TP 2.3.4, 2.3.5) · *K1 mulai Zona A*

| Tahap | Waktu | Kegiatan Guru & Peneliti (*Roving Teacher*) | Kegiatan Peserta Didik |
|---|:-:|---|---|
| **Pendahuluan** | 10' | Salam, doa, cek K3. Tayangkan `Media_Ajar_P3.pptx`: apersepsi keterkaitan `sip.conf` ↔ `extensions.conf`, pemantik 3 (ATA analog), penegasan sandi non-extension & wajib restart. | Menyimak keterkaitan Lapisan Registrasi dan Lapisan Panggilan. |
| **Rotasi 1** | 50' | **Zona A (K1):** mengingatkan backup `/etc/asterisk/*.asli`, cek sandi ≠ extension, membimbing giliran uji ATA Grandstream, paraf Titik Cek 3.1–3.5.<br>**Zona B (K2):** memantau dasbor & pendampingan individu. | **Zona A:** mengerjakan **LKPD 3** (Asterisk, `sip.conf`, `extensions.conf`, Yealink/Zoiper5/ATA, uji panggilan dua arah).<br>**Zona B:** butir adaptif `V06`, `V07` + menganotasi `sip.conf` yang salah `context`. |
| **Transisi** | 5' | Mengarahkan penyimpanan berkas konfigurasi VM & reset posisi klien. | Berpindah zona. |
| **Rotasi 2** | 50' | Bertukar (K2 di Zona A, K1 di Zona B). | Bertukar aktivitas Zona A dan Zona B. |
| **Penutup** | 20' | Diskusi kelas: *"Mengapa status Registered belum tentu bisa menelepon & mengapa kata sandi SIP tidak boleh sama dengan extension?"*, cek K3 & doa. | Menyelesaikan pertanyaan analisis LKPD 3 dan refleksi. |

#### Pertemuan 4 — Troubleshooting Berlapis & Kualitas Suara (TP 2.3.6) · *K2 mulai Zona A*

| Tahap | Waktu | Kegiatan Guru & Peneliti (*Roving Teacher*) | Kegiatan Peserta Didik |
|---|:-:|---|---|
| **Pendahuluan** | 10' | Salam, doa, cek K3. Tayangkan `Media_Ajar_P4.pptx`: penegasan 5 fase diagnosis Jonassen & Hung (2006), aturan pasangan Server–Klien, batas maks. 2 slip/skenario, dan cara ukur WinMTR. | Memahami alur pengisian lembar kerja 5 fase pada **LKPD 4**. |
| **Rotasi 1** | 35' | **Zona A (K2 berpasangan):** memasang 1 gangguan dari Lampiran 5 pada VM/IP phone; memeriksa alur 5 fase sebelum memperbolehkan ubah file; paraf Titik Cek 4.1–4.2.<br>**Zona B (K1):** memantau dasbor & *roving teacher*. | **Zona A:** mengisi **LKPD 4** fase 1–5 secara runtut menggunakan Kartu Gejala → Cek, memperbaiki gangguan, uji panggilan dua arah, & mengukur WinMTR.<br>**Zona B:** butir adaptif `V08`, `V09` (kasus *troubleshooting* SIP/QoS). |
| **Transisi** | 5' | Memulihkan *snapshot* gangguan skenario berbeda untuk kelompok kedua. | Berpindah zona. |
| **Rotasi 2** | 35' | Bertukar (K1 di Zona A, K2 di Zona B). | Bertukar aktivitas Zona A dan Zona B. |
| **Post-test & SUS** | 40' | Membuka sesi **Post-test Bentuk B** di dasbor LogiTrace, memastikan pengerjaan mandiri tanpa bantuan. | Mengerjakan **Post-test Bentuk B** (24 butir two-tier) + butir 3 angket + kuesioner **SUS** (10 butir, ±5') di LogiTrace. |
| **Penutup** | 10' | Rangkuman capaian kelas, penegasan umpan balik akhir, cek kerapian perangkat & doa. | Refleksi akhir rangkaian materi VoIP. |

*(Catatan: Bila guru menyepakati **5 pertemuan**, langkah **Post-test Bentuk B & SUS** dipindah ke awal Pertemuan 5, rotasi P4 kembali penuh 2 × 50', dan sisa waktu P5 diisi **Pengayaan & Remedial**.)*

### 8. Asesmen & Kriteria Ketercapaian Tujuan Pembelajaran (KKTP)

| Jenis | Waktu | Instrumen & Bentuk | Konstruk / Fungsi Penilaian |
|---|---|---|---|
| **Diagnostik** | P1 awal | **Pre-test Bentuk A** (20 butir target 5 fase Jonassen + 4 butir kontrol NEDV fiber optik, *two-tier*, skor 0/1/2) + Angket 3 butir | Memetakan kemampuan penalaran *troubleshooting* awal (maks 40 target, maks 8 NEDV) serta analisis butir pre-test beku (KM-02, KM-07). |
| **Formatif Kognitif** | P1–P4 (Zona B) | **108 butir kontekstual adaptif LogiTrace** (324 petunjuk RAG) + kolom Hasil Aktual & Pertanyaan Analisis LKPD 1–4 | Melacak penguasaan `V01`–`V09` secara *real-time* (bukan nilai rapor ⟦konfirmasi guru⟧; fokus pada usaha sah/RTE). |
| **Formatif Praktik & Sikap** | P1–P4 (Zona A) | **LKPD 1–4** (Titik Cek 1.1–4.2 + Lembar 5 Fase Jonassen LKPD 4) + Rubrik Praktik (Lampiran 2b) + Rubrik Sikap/K3 (Lampiran 2a) | Mengukur keterampilan instalasi, konfigurasi, kelengkapan bukti aktual, kepatuhan *Tangga Bantuan*, dan K3. |
| **Sumatif** | P4 akhir / P5 | **Post-test Bentuk B** (paralel Bentuk A, tidak bersilang, KM-01) + **Produk LKPD 4** + **Angket SUS** | Mengukur peningkatan penalaran *troubleshooting* (E6), pencapaian TP 2.3.6, dan kepraktisan aplikasi (E5, target SUS ≥ 68). |

**KKTP (Batas tuntas sekolah: 78 — ⟦konfirmasi bentuk KKTP: rubrik / interval nilai / deskripsi kriteria⟧):**

| Sub-TP | Kriteria Ketercapaian Peserta Didik | Bukti Utama |
|:-:|---|---|
| **2.3.1** | Menjelaskan fungsi softswitch, IP phone, softphone, ATA serta membedakan SIP vs SCCP dan kode respons SIP. | Ketuntasan KC `V01`–`V02` di LogiTrace & analisis LKPD 1. |
| **2.3.2** | IP phone simulasi mendapat IP (DHCP + `option 150`) dan nomor `ephone-dn`, panggilan *Connected*. | Titik Cek 1.1–1.4 & kolom Hasil Aktual LKPD 1. |
| **2.3.3** | VM server mode *Bridged* melayani `isc-dhcp-server` pada `INTERFACESv4` yang benar; Yealink mendapat IP. | Titik Cek 2.1–2.4 & catatan IP pada LKPD 2. |
| **2.3.4** | Akun terdaftar di `sip.conf` (`secret` ≠ extension, `context` cocok dengan `extensions.conf`) & Asterisk direstart. | Titik Cek 3.1–3.2 & output `sip show peers`. |
| **2.3.5** | Zoiper5 dan Yealink berstatus *Registered*, panggilan dua arah 101 ↔ 102 berhasil, dan uji ATA berjalan. | Titik Cek 3.3–3.5 & uji dengar dua arah. |
| **2.3.6** | Mendiagnosis 1 gangguan secara runtut melalui 5 fase Jonassen, memperbaiki penyebabnya, membuktikan panggilan dua arah, serta mencatat mutu jalur WinMTR. | LKPD 4 (Skor ≥ 78 pada Rubrik LKPD) + Post-test Bentuk B. |

### 9. Diferensiasi, Pengayaan, dan Remedial

- **Diferensiasi Konten & Proses (Zona B):** LogiTrace memilih butir pada pita peluang benar `0,60–0,85` sesuai penguasaan `m` siswa serta menyajikan petunjuk 3 tingkat tanpa menyebut jawaban akhir; *roving teacher* memprioritaskan siswa di panel *"Bantu sekarang"* dan penebak cepat.
- **Diferensiasi Dukungan (Zona A):** *Tangga Bantuan* dan *Kartu Gejala → Cek* tersedia di setiap meja; *snapshot* VM mencegah ketertinggalan antarpertemuan.
- **Pengayaan (untuk siswa cepat tuntas / P5):** Mengenal sintaks modern `pjsip.conf` sebagai pengganti `chan_sip`; menambahkan IVR/pesan suara sederhana atau `Hangup()` & *timeout* pada `extensions.conf`; menghitung kebutuhan bandwidth panggilan untuk codec G.711 vs G.729; skenario gangguan ganda.
- **Remedial (untuk nilai praktik/LKPD < 78 atau tertinggal titik cek):** Memulihkan VM dari *snapshot*, pengulangan terpandu titik cek yang belum tuntas bersama **tutor sebaya** (*peer tutoring* 1 tutor penguasaan tinggi : maks. 2 teman dari saran dasbor LogiTrace), lalu verifikasi ulang pada butir KC terkait.

### 10. Refleksi Pembelajaran

#### A. Lembar Refleksi Guru & Peneliti

| Aspek | Pertanyaan Refleksi (Diisi Setiap Selesai Pertemuan) |
|---|---|
| **Keselarasan Perangkat & Waktu** | Apakah alokasi 50' (atau 35') Zona A cukup untuk mencapai seluruh titik cek LKPD hari ini? |
| **Kemandirian & *Tangga Bantuan*** | Berapa jumlah *Slip Bantuan* yang masuk, di titik cek mana paling banyak muncul, dan apakah siswa sudah mencoba Langkah 1–3? |
| **Pemanfaatan Dasbor LogiTrace** | KC/indikator mana yang paling sering muncul di *"Perlu dibahas ulang"*, dan apakah pembagian peran guru + *roving teacher* berjalan efektif? |
| **Asesmen & Keterlibatan** | Apakah siswa antusias atau mulai jenuh (bandingkan RTE & keluar aplikasi P1 vs P4)? |

#### B. Lembar Refleksi Peserta Didik

| Aspek | Pertanyaan Refleksi (Tertulis di Akhir LKPD / Penutup) |
|---|---|
| **Pemahaman Teknis** | Titik cek mana yang paling sulit hari ini, dan perintah apa yang paling menentukan keberhasilanmu? |
| **Strategi Bantuan** | Langkah *Tangga Bantuan* mana yang paling sering kamu pakai sebelum bertanya ke guru? |
| **Kesiapan Lanjut** | Jika IP Phone gagal registrasi atau panggilan mendapat kode `404`, lapisan dan berkas apa yang kamu periksa pertama kali? |

---

## C. LAMPIRAN

### Lampiran 1. Daftar Perangkat Cetak Siswa & Media Presentasi

Seluruh dokumen LKPD dan alat bantu meja telah dipisahkan menjadi berkas siap cetak beridentitas SMKN 4 Bandung & UPI:
- **Bahan Ajar & LKPD Siap Cetak (`modul_ajar/perangkat_siswa/`):**
  - `00_Bahan_Ajar_Ringkas_VoIP.docx` — Rangkuman konsep, komponen, SIP vs SCCP, kode balasan SIP, 3 lapisan diagnosis, dan ITU-T G.114 (2 halaman).
  - `01_LKPD_1_Simulasi_Telepon_IP_Packet_Tracer.docx` — Topologi simulasi, koreksi miskonsepsi jobsheet, CLI, Hasil Aktual & Titik Cek `1.1–1.4`, pertanyaan analisis, rubrik (3 halaman).
  - `02_LKPD_2_Server_Softswitch_DHCP_Debian9.docx` — Topologi *Bridged*, tabel IP, jebakan fatal, CLI `isc-dhcp-server`, Hasil Aktual & Titik Cek `2.1–2.4`, analisis, rubrik (3 halaman).
  - `03_LKPD_3_Asterisk_DialPlan_dan_Registrasi_Klien.docx` — Topologi SIP/ATA, tabel akun aman (`secret ≠ ext`), CLI `sip.conf`/`extensions.conf`, Hasil Aktual & Titik Cek `3.1–3.5`, analisis, rubrik (3 halaman).
  - `04_LKPD_4_Troubleshooting_Layanan_VoIP.docx` — Lembar kerja **5 Fase Penalaran Jonassen & Hung (2006)**, tabel pengukuran **WinMTR**, analisis, Titik Cek `4.1–4.2`, rubrik (2 halaman).
  - `05_Kartu_Gejala_Cek_VoIP.docx` — Kartu meja 10 gejala berurutan 3 lapisan (1 halaman lanskap, siap laminating).
  - `06_Slip_Bantuan_Siswa.docx` — 2 slip bantuan siap gunting per halaman A4.
- **Media Presentasi Pendahuluan (`modul_ajar/media_ajar/`):** `Media_Ajar_P1_*.pptx` s.d. `Media_Ajar_P4_*.pptx`.

### Lampiran 2. Instrumen Rubrik Penilaian (Sikap/K3, Praktik Zona A, & LKPD Troubleshooting)

#### 2a. Rubrik Penilaian Sikap & K3 (Profil Pelajar)

| No | Aspek Sikap | Skor 4 (Selalu Tampak) | Skor 3 (Sering Tampak) | Skor 2 (Kadang Tampak) | Skor 1 (Belum Tampak) |
|:-:|---|---|---|---|---|
| 1 | **Beriman & Etika** | Selalu berdoa & menjaga etika komunikasi saat uji panggilan. | Sering berdoa & bertutur sopan. | Perlu diingatkan saat doa/uji panggilan. | Tidak ikut berdoa / mengganggu ketertiban. |
| 2 | **Disiplin & K3** | Hadir tepat waktu, menjaga keamanan listrik/kabel IP phone & ATA, patuh timer rotasi. | Tepat waktu & menjaga perangkat dengan sedikit arahan. | Sesekali lupa merapikan kabel atau telat rotasi. | Mengabaikan K3 perangkat atau aturan waktu. |
| 3 | **Mandiri (*Tangga Bantuan*)** | Selalu menempuh Kartu Gejala, LogiTrace, & teman sebelum menulis Slip Bantuan. | Sebagian besar mandiri memakai tangga bantuan. | Sering langsung memanggil guru tanpa mencoba langkah 1–2. | Bergantung penuh pada guru/teman. |
| 4 | **Bernalar Kritis** | Mendiagnosis berurutan dari Jaringan → Registrasi → Panggilan berbasis bukti perintah. | Menganalisis gejala dengan sedikit arahan. | Cenderung mengubah konfigurasi secara coba-coba. | Tidak melakukan analisis gejala. |
| 5 | **Gotong Royong** | Aktif berdiskusi sebagai teman langkah 3 / pasangan Server–Klien tanpa mendominasi. | Membantu teman saat diminta. | Terlibat terbatas dalam pasangan/kelompok. | Tidak mau bekerja sama. |

#### 2b. Rubrik Observasi Praktik (Zona A)

Bobot mengikuti lembar penilaian jobsheet rujukan ⟦sesuaikan dengan format penilaian guru⟧:

| Aspek | Bobot | 4 — Sangat Baik | 3 — Baik | 2 — Cukup | 1 — Perlu Bimbingan |
|---|:-:|---|---|---|---|
| Persiapan Kerja | 10% | Perangkat/VM siap & *backup* dibuat dengan jalur lengkap (`/etc/.../*.asli`). | Siap, *backup* ada. | Sebagian siap / *backup* salah lokasi. | Belum siap. |
| Proses & *Tangga Bantuan* | 40% | Runtut, memeriksa bukti tiap titik cek, konsisten memakai *Tangga Bantuan* sebelum guru. | Runtut dengan sedikit koreksi. | Sering mencoba-coba tanpa memeriksa gejala. | Memanggil guru sebelum mencoba langkah 1–3. |
| Hasil Kerja (Titik Cek) | 30% | Semua titik cek tercapai, berfungsi, dan diverifikasi dua arah. | Tercapai, verifikasi kurang lengkap. | Sebagian titik cek tercapai. | Belum tercapai. |
| Sikap Kerja & K3 | 10% | Mandiri, menjaga perangkat IP phone/ATA, membantu teman. | Mandiri, menjaga perangkat. | Perlu diingatkan. | Mengganggu / ceroboh terhadap perangkat. |
| Ketepatan Waktu | 10% | Selesai sebelum batas rotasi. | Tepat waktu rotasi. | Lewat sedikit dari jadwal. | Tidak selesai. |

$$\text{Nilai Praktik} = \sum \left(\frac{\text{Skor Aspek}}{4} \times \text{Bobot}\right) \times 100$$

#### 2c. Rubrik Penilaian LKPD & Penalaran Troubleshooting (LKPD 1–4)

| Komponen LKPD | Bobot | Skor 4 (Sangat Baik) | Skor 3 (Baik) | Skor 2 (Cukup) | Skor 1 (Kurang) |
|---|:-:|---|---|---|---|
| **Pengisian Hasil Aktual Titik Cek** *(LKPD 1–3)* / **Identifikasi Gejala & Ruang Masalah** *(LKPD 4 Fase 1–2)* | 30% | Seluruh kolom hasil aktual terisi bukti nyata akurat; di LKPD 4 gejala tepat & lapisan bermasalah terisolasi presisi. | Terisi lengkap, ada 1 kekeliruan kecil pencatatan. | Sebagian terisi atau pembatasan lapisan masih meleset. | Tidak terisi atau salah total. |
| **Ketepatan Hipotesis & Pengujian Pembeda** *(LKPD 4 Fase 3–4 / Langkah CLI LKPD 1–3)* | 30% | Dugaan penyebab logis berdasar kaitan berkas; memilih perintah uji pembeda (`sip show peers`, `dialplan show`, `syslog`) dan mencatat outputnya. | Dugaan logis, perintah uji kurang spesifik. | Dugaan masih menebak; langkah uji tidak membedakan dugaan. | Tidak ada hipotesis / ubah acak. |
| **Perbaikan, Verifikasi & WinMTR** *(LKPD 4 Fase 5 & Bagian C)* | 20% | Perbaikan menuntaskan akar masalah, panggilan dua arah terbukti, dan parameter WinMTR ditafsirkan tepat vs ITU-T G.114. | Masalah pulih, catatan WinMTR kurang lengkap. | Layanan belum pulih penuh atau tabel WinMTR kosong. | Gagal memperbaiki & tidak menguji. |
| **Pertanyaan Analisis HOTS & Refleksi** | 20% | Menjawab seluruh pertanyaan analisis (*option 150*, *Bridged*, `context`, keamanan *secret*, dsb.) secara argumentatif dan tepat konsep. | Jawaban benar namun singkat. | Hanya menjawab sebagian atau masih mengandung miskonsepsi. | Tidak menjawab. |

$$\text{Nilai LKPD} = \sum \left(\frac{\text{Skor Komponen}}{4} \times \text{Bobot}\right) \times 100 \quad (\text{KKTP} \ge 78)$$

### Lampiran 3. Kartu Gejala → Cek (1 Lembar Lanskap per Meja)

Periksa dari atas ke bawah. Berhenti di baris pertama yang cocok. *(Versi cetak rapi: `perangkat_siswa/05_Kartu_Gejala_Cek_VoIP.docx`.)*

| Lapisan | Gejala | Cek Pertama | Perintah / Lokasi |
|---|---|---|---|
| Jaringan | IP phone / Zoiper tidak dapat IP (`169.254.x.x` atau kosong) | Adapter VM *Bridge*? Layanan DHCP berjalan? | VMware → Network Adapter; `systemctl status isc-dhcp-server` |
| Jaringan | DHCP gagal start | `INTERFACESv4` terisi? Salah ketik di `dhcpd.conf`? | `/etc/default/isc-dhcp-server`; `tail /var/log/syslog` |
| Jaringan | Klien tidak bisa `ping` server | Kabel, IP satu subnet, VM menyala? | `ping 11.12.13.1`; `ip a` |
| Instalasi | `apt-get` meminta memasukkan disk | DVD 2 belum ditambahkan? | `apt-cdrom add` |
| Registrasi | Status *Registration failed* / `401` / `403` | User Name & Password klien = `[akun]` & `secret` di `sip.conf`? | `/etc/asterisk/sip.conf` |
| Registrasi | *Request timeout* saat registrasi | Alamat SIP Server di klien benar? Asterisk jalan? | Pengaturan akun klien; `systemctl status asterisk` |
| Registrasi | Akun baru tidak dikenali | Asterisk belum direstart setelah perubahan? | `/etc/init.d/asterisk restart`; `asterisk -rx "sip show peers"` |
| Panggilan | *Registered*, tetapi panggilan gagal (`404`) | `context` akun = konteks di `extensions.conf`? Nomor ada di dial plan? | `/etc/asterisk/extensions.conf`; `asterisk -rvvv` lalu telepon |
| Panggilan | Suara putus-putus | *Loss* / *latency* jalur (≤ 150 ms)? | `WinMTR` menuju IP server |
| Simulasi | IP phone Cisco tanpa nomor | `telephony-service`, `ephone-dn`, `option 150`, `voice vlan`, adaptor daya? | `show running-config` |

### Lampiran 4. Slip Bantuan *(Versi cetak 2 slip/halaman: `perangkat_siswa/06_Slip_Bantuan_Siswa.docx`)*

| Isian | Keterangan Siswa |
|---|---|
| Nama / No. Absen & Kelompok | `_________________________` · ☐ K1  ☐ K2 |
| LKPD & Titik Cek | LKPD `____` · Titik Cek `____` |
| Gejala / Pesan Galat Persis | `_________________________________________________` |
| Sudah Dicoba (Wajib) | ☐ Kartu Gejala → Cek   ☐ Petunjuk LogiTrace / AI   ☐ Tanya Teman |
| Dugaanku Penyebabnya | `_________________________________________________` |

### Lampiran 5. Skenario Gangguan untuk Pertemuan 4

| No | Gangguan yang Disiapkan | Lapisan | Gejala yang Muncul | Perbaikan Tepat |
|:-:|---|---|---|---|
| 1 | Adapter VM diubah ke *NAT* | Jaringan | IP phone tidak mendapat IP | Kembalikan ke *Bridged* |
| 2 | `INTERFACESv4` dikosongkan | Jaringan | DHCP gagal / tidak melayani | Isi `"ens33"`, restart DHCP |
| 3 | Kata sandi di IP phone ≠ `secret` | Registrasi | Dapat IP, status tidak *Registered* (`401/403`) | Samakan kredensial |
| 4 | Alamat SIP Server di klien salah | Registrasi | Tidak *Registered* (`Request timeout`) | Perbaiki alamat server |
| 5 | `context` akun ≠ konteks di `extensions.conf` | Panggilan | *Registered*, panggilan gagal (`404`) | Samakan konteks, restart |
| 6 | Extension tujuan tidak ada di dial plan | Panggilan | Panggilan ke nomor itu gagal | Tambah baris `exten`, restart |
| 7 | `sip.conf` diubah tanpa restart | Registrasi | Akun baru tidak bisa registrasi | Restart / reload Asterisk |
| 8 | *(Simulasi)* `ephone-dn` / `voice vlan` dihapus | Simulasi | IP phone 7960 tanpa nomor | Tambahkan kembali |

### Lampiran 6. Angket Singkat (di Aplikasi LogiTrace setelah Pre-test P1; butir 3 diulang setelah Post-test)

1. Saat praktik macet, apa yang **biasanya** kamu lakukan pertama kali? *(a) Bertanya ke guru · (b) Bertanya ke teman · (c) Membaca LKPD/jobsheet · (d) Mencari di internet/AI · (e) Menunggu*
2. Bila kamu langsung bertanya ke guru, alasan utamanya: *(a) Lebih cepat · (b) Tidak tahu harus mencari di mana · (c) Takut salah/merusak konfigurasi · (d) LKPD sulit dipahami · (e) Sudah mencoba tetapi gagal · (f) Lainnya: …*
3. Seberapa yakin kamu bisa memperbaiki sendiri kesalahan konfigurasi jaringan? *(1 = tidak yakin … 5 = sangat yakin)*

### Lampiran 7. Lembar Tally Observer *(Versi cetak: `apps/logitrace/docs/instrumen_nontes/lembar_observasi_keterlaksanaan.docx`)*

Dicatat per rotasi dan per zona: panggilan ke guru (tally), panggilan disertai Slip Bantuan, panggilan yang jawabannya sudah ada di LKPD/Kartu Gejala, siswa tidak bekerja > 5 menit, serta catatan refleksivitas observer terpisah.

### Lampiran 8. Glosarium Singkat

- **VoIP:** layanan pengiriman suara digital melalui jaringan berbasis protokol IP.
- **Server Softswitch / IP-PBX:** perangkat lunak server (mis. Asterisk) yang mengelola registrasi akun dan penyambungan panggilan.
- **SIP (port 5060) & SCCP (port 2000):** protokol pensinyalan; SIP bersifat standar terbuka (Asterisk/Yealink/Zoiper), sedangkan SCCP milik Cisco pada simulasi Packet Tracer.
- **Extension, Dial Plan, & Context:** nomor akun internal, aturan pengarah panggilan (`extensions.conf`), dan kelompok aturan yang boleh diakses suatu akun.
- **ATA (*Analog Telephone Adapter*):** konverter untuk menyambungkan pesawat telepon analog ke jaringan VoIP.
- **Latency, Jitter, & Packet Loss:** waktu tunda pengiriman paket (anjuran ≤ 150 ms satu arah), variasi jeda antar-paket, dan persentase paket suara yang hilang.

### Lampiran 9. Daftar Rujukan

- Jonassen, D. H., & Hung, W. (2006). Learning to troubleshoot: A new theory-based design architecture. *Educational Psychology Review*, *18*(1), 77–114.
- Keputusan Kepala BSKAP Kemendikbudristek Nomor 033/H/KR/2022 tentang Capaian Pembelajaran pada Kurikulum Merdeka (Elemen Teknologi Jaringan Kabel dan Nirkabel Fase F).
- Mulyana, D. (2022). *Jobsheet Simulasi VoIP menggunakan Cisco Packet Tracer 8.0.1* dan *Jobsheet Membangun Server VoIP Menggunakan Asterisk di Debian 9*. SMK Wikrama Bogor. (Dokumen ajar tidak diterbitkan.)
- Wise, S. L., & Kong, X. (2005). Response time effort: A new measure of examinee motivation in computer-based tests. *Applied Measurement in Education*, *18*(2), 163–183.
- Yusuf, S. M. (2020). *Latihan Praktik 3: Membangun server VoIP dengan aplikasi*. https://www.simonmurd.com/2020/08/latihan-praktik-3-membangun-server-voip.html
- ⟦CP/ATP dan modul ajar guru SMKN 4 Bandung, bila diizinkan dirujuk⟧

---

## Catatan Pelaksanaan Penelitian (Tidak untuk Peserta Didik)

- **Fokus penelitian:** evaluasi formatif adaptif LogiTrace (estimasi penguasaan `V01`–`V09`, seleksi butir, akurasi prediksi E3, mutu petunjuk E2, dan dampak penalaran *troubleshooting* E6). *Tangga Bantuan*, titik cek, dan Kartu Gejala merupakan bagian desain pembelajaran seragam untuk seluruh kelas.
- **Kualitas data & efek kebaruan:** laporkan proporsi *response-time effort* (Wise & Kong, 2005) dan frekuensi keluar aplikasi; bandingkan keterlibatan P1 vs P4 secara jujur.
- **Aturan keputusan pasca-P1 (sekali saja):** bila proporsi respons berusaha sangat rendah ⟦ambang disepakati dengan dosen pembimbing, mis. < 0,80⟧, tata cara LKPD/durasi Zona B disesuaikan tanpa mengubah desain instrumen tes.
