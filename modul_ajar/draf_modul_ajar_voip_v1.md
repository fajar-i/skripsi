# MODUL AJAR — LAYANAN VOICE OVER INTERNET PROTOCOL (VoIP)

**Status: DRAF v1 (19 November 2026)** — disusun peneliti untuk dibahas bersama guru mitra dan dosen pembimbing. Tanda **⟦…⟧** = isian yang menunggu data atau keputusan guru.

Perubahan dari v0:
- Rumusan CP dan TP 2.3 diambil dari dokumen guru.
- Rotasi dibuat sekali per pertemuan, urutan kelompok bergantian, dan tiap peserta didik punya VM sendiri.
- Ditambahkan **tangga bantuan**, **slip bantuan**, **titik cek praktik**, dan **kartu gejala → cek**.
- Butir asesmen adaptif dibuat kontekstual (melekat pada praktik).
- Bahasa deskripsi peserta didik dibuat netral (deskriptif, bukan evaluatif).

Format mengikuti struktur umum modul ajar Kurikulum Merdeka; **sesuaikan dengan templat SMKN 4 Bandung bila ada.**

---

## A. INFORMASI UMUM

### 1. Identitas modul

| | |
|---|---|
| Penyusun | Fajari Arkan Fadhlurrahman (peneliti) bersama Bapak Yofi Fikri Islami Anshary, S.Pd. (guru mitra) |
| Satuan pendidikan | SMKN 4 Bandung |
| Konsentrasi keahlian | Teknik Komputer dan Jaringan (TKJ) |
| Fase / kelas | F / XI (XI TKJ 1, 39 peserta didik) |
| Elemen | 1. Teknologi Jaringan Kabel dan Nirkabel |
| Tujuan pembelajaran | **2.3 Menerapkan instalasi dan konfigurasi layanan Voice over IP (VoIP)** |
| Tahun pelajaran | 2026/2027, semester genap — **Januari 2027** (disepakati dengan guru) |
| Alokasi waktu | 4–5 pertemuan × 3 JP × ⟦45⟧ menit (± 135 menit per pertemuan); rancangan di bawah memakai 4 pertemuan, pertemuan ke-5 opsional |
| Model pembelajaran | *Blended learning* model *Station Rotation* (rotasi dua zona) |
| Moda | Tatap muka di laboratorium TKJ |

Jadwal: ATP "Instalasi Jaringan Kabel dan Nirkabel" (TP 2.1–2.2) diselesaikan di semester ganjil. TP 2.3 (VoIP) dilaksanakan pada **Januari 2027**, 4–5 pertemuan, sesuai kesepakatan dengan guru mitra. ⟦Tanggal pertemuan pertama⟧

**Capaian pembelajaran (kutipan elemen 1 yang relevan):** pada akhir fase F, peserta didik mampu … *menjelaskan konsep layanan Voice over IP (VoIP), mengkonfigurasi layanan Voice over IP (VoIP)* …

**Posisi TP 2.3 dalam elemen 1:**

| TP | Rumusan |
|---|---|
| 2.1 | Menerapkan instalasi jaringan kabel dan nirkabel |
| 2.2 | Menerapkan perawatan dan perbaikan jaringan kabel dan nirkabel |
| **2.3** | **Menerapkan instalasi dan konfigurasi layanan Voice over IP (VoIP)** ← modul ini |
| 2.4 | Menerapkan instalasi jaringan fiber optik |
| 2.5 | Memahami perbaikan jaringan fiber optik |

TP 2.1 dan 2.2 menjadi kompetensi prasyarat. Kebiasaan diagnosis di TP 2.2 (perawatan dan perbaikan) dilanjutkan di TP 2.3.6.

### 2. Kompetensi awal

Peserta didik sudah mampu:
- mengonfigurasi alamat IPv4 statis dan memahami gateway serta DHCP (TP 2.1);
- menguji konektivitas dengan `ping` dan membaca pesan *Destination Host Unreachable* dan *Request Timed Out* (TP 2.2);
- mengoperasikan Cisco Packet Tracer dan mesin virtual (VMware) pada tingkat dasar ⟦konfirmasi⟧;
- menggunakan perintah dasar Linux (`nano`, `cp`, `cat`, `apt-get`) ⟦konfirmasi⟧.

### 3. Dimensi profil pelajar

⟦Sesuaikan dengan istilah yang dipakai sekolah.⟧
- **Bernalar kritis:** mendiagnosis gangguan layanan VoIP secara runtut (gejala → dugaan → pengujian → perbaikan → verifikasi).
- **Mandiri:** memakai tangga bantuan (kartu gejala, petunjuk, teman) sebelum memanggil guru.
- **Gotong royong:** menjadi langkah ke-3 tangga bantuan bagi teman, dan tutor sebaya di penutup.
- **Kreatif:** merancang penomoran extension dan dial plan sederhana.

### 4. Sarana dan prasarana

| Kategori | Rincian |
|---|---|
| Perangkat keras | 20 PC lab; 14 IP phone Yealink ⟦konfirmasi model⟧; 1 ATA Grandstream + 1 telepon analog; switch; kabel UTP; ponsel peserta didik |
| Perangkat lunak | Cisco Packet Tracer 8.x; VMware Workstation; **dua VM Debian 9 per PC** (satu per peserta didik dari tiap kelompok, diberi nama nomor absen) yang sudah terinstal dengan IP statis; paket `isc-dhcp-server` dan `asterisk`; Zoiper5; WinMTR |
| Media pembelajaran | LogiTrace (asesmen formatif adaptif, diakses lewat ponsel di Wi-Fi lab); dasbor guru di laptop; LKPD 1–4 dengan titik cek; kartu gejala → cek (1 lembar, ditempel di tiap meja); slip bantuan |
| Jaringan | Wi-Fi lab untuk ponsel; jaringan kabel terpisah untuk praktik VoIP |

### 5. Target peserta didik

Peserta didik reguler kelas XI TKJ 1. Catatan observasi 18 November 2026 (deskriptif):
- Saat praktik terhenti, sebagian besar peserta didik langsung memanggil guru, termasuk untuk hal yang dijelaskan di LKPD.
- Peserta didik jarang mencari sendiri lewat LKPD, internet, atau AI.
- Guru banyak berkeliling untuk memastikan peserta didik bekerja.
- Peserta didik terlihat lebih terlibat ketika memegang alat baru.

Penyebabnya belum dipastikan (mis. LKPD sulit dipindai, khawatir merusak konfigurasi, atau kebiasaan kelas). Karena itu, modul ini memakai dukungan yang berguna apa pun penyebabnya:
- strategi mencari bantuan yang **diajarkan dan dicontohkan**, bukan sekadar diwajibkan;
- tugas praktik yang dipecah menjadi titik cek pendek;
- VM pribadi yang dapat dipulihkan (*snapshot*);
- asesmen adaptif yang menyesuaikan tingkat kesulitan.

### 6. Model *Station Rotation*

Kelas dibagi dua kelompok tetap berdasarkan nomor absen (K1: absen 1–20, K2: absen 21–39). **Rotasi satu kali per pertemuan**, berganti di jeda alami. **Urutan bergantian:** K1 mulai di Zona A pada P1 dan P3, sedangkan K2 mulai di Zona A pada P2 dan P4.

| Zona | Tempat & media | Kegiatan | Pendamping |
|---|---|---|---|
| **Zona A — Praktik** | 20 PC, IP phone, ATA | LKPD praktik dengan titik cek, 1 PC dan 1 VM per peserta didik; berpasangan untuk uji panggilan | Guru mitra |
| **Zona B — Asesmen adaptif & persiapan** | Ponsel + LogiTrace, LKPD | (1) 8–12 butir adaptif kontekstual ± 20 menit; (2) membaca kartu gejala dan menandai langkah LKPD yang akan dikerjakan; (3) menganotasi potongan konfigurasi yang salah | Peneliti sebagai *roving teacher*: memantau dasbor dan mendatangi peserta didik yang ditandai macet |

Bila peserta didik belum selesai satu titik cek saat rotasi berakhir, pekerjaan tetap tersimpan di VM masing-masing. Pada pertemuan berikutnya, guru dapat memulihkan VM dari *snapshot* awal pertemuan agar tidak ada yang tertinggal jauh.

### 7. Tangga bantuan

Diajarkan dan **dicontohkan guru** di pendahuluan P1, lalu dicetak di LKPD dan di meja.

| Langkah | Yang dilakukan |
|:-:|---|
| 1 | Baca pesan galat/gejala, lalu cocokkan dengan **kartu gejala → cek** (Lampiran 3) |
| 2 | Buka petunjuk di LogiTrace, atau cari pesan galat persisnya di internet/AI |
| 3 | Tanya teman satu meja atau satu kelompok |
| 4 | Panggil guru **dengan slip bantuan** terisi (Lampiran 4) |

Guru yang dipanggil tanpa slip menjawab "Sudah sampai langkah berapa?" dan membantu peserta didik menjalankan langkah yang terlewat, bukan langsung memperbaiki.

---

## B. KOMPONEN INTI

### 1. Tujuan pembelajaran (turunan TP 2.3)

⟦Turunan usulan peneliti; disepakati dengan guru.⟧

| Kode | Tujuan pembelajaran | Pertemuan |
|:-:|---|:-:|
| 2.3.1 | Menjelaskan konsep, komponen, dan protokol pensinyalan VoIP (SIP dan SCCP) | 1 |
| 2.3.2 | Mengonfigurasi layanan telepon IP pada simulasi jaringan (router sebagai server telephony, DHCP, voice VLAN) | 1 |
| 2.3.3 | Menyiapkan server softswitch berbasis SIP: alamat IP statis dan layanan DHCP untuk IP phone | 2 |
| 2.3.4 | Mengonfigurasi extension dan dial plan pada server Asterisk | 3 |
| 2.3.5 | Mengonfigurasi klien VoIP (softphone, IP phone, ATA + telepon analog) dan menguji panggilan dua arah | 3 |
| 2.3.6 | Mendiagnosis dan memperbaiki gangguan layanan VoIP secara runtut, lalu memverifikasi hasilnya | 4 |

### 2. Pemahaman bermakna

- Panggilan VoIP baru bisa terjadi bila tiga lapisan berfungsi berurutan: **jaringan** (perangkat mendapat IP dan dapat menjangkau server) → **registrasi** (akun dikenali server) → **panggilan** (dial plan mengarahkan nomor ke tujuan). Gangguan didiagnosis dengan memeriksa lapisan ini berurutan, dan kartu gejala disusun dengan urutan yang sama.
- Nomor telepon di VoIP adalah konfigurasi di server, bukan sifat perangkat.

### 3. Pertanyaan pemantik

1. Mengapa dua IP phone yang sudah menyala dan tersambung kabel belum tentu bisa saling menelepon?
2. Apa yang membedakan "tidak dapat IP", "gagal registrasi", dan "panggilan tidak tersambung"? Bagaimana membuktikan mana yang terjadi?
3. Telepon kantor di sekolah masih analog. Bagaimana telepon analog bisa ikut tersambung ke jaringan VoIP?

### 4. Persiapan pembelajaran

- [ ] Dua VM Debian 9 per PC (IP statis 11.12.13.1/24, nama = nomor absen), *snapshot* "awal-P2" dibuat; `.iso` DVD 2 tersedia.
- [ ] Packet Tracer, Zoiper5, dan WinMTR terpasang di 20 PC.
- [ ] IP phone di-*reset* ke setelan pabrik; ATA dan telepon analog siap.
- [ ] Server LogiTrace berjalan di laptop peneliti; ponsel dapat mengakses lewat Wi-Fi lab; token sesi disiapkan.
- [ ] Butir dan petunjuk LogiTrace untuk pertemuan terkait sudah ditelaah guru.
- [ ] LKPD, kartu gejala (1 per meja), dan slip bantuan tercetak; daftar kelompok K1/K2.
- [ ] Lembar tally observer (Lampiran 7) siap.
- [ ] Untuk P4: gangguan disiapkan di VM/IP phone sesuai Lampiran 5; *snapshot* "gangguan-Pn" dibuat agar mudah dipasang ulang untuk kelompok kedua.

### 5. Kegiatan pembelajaran

Pola umum setiap pertemuan (± 135 menit):

| Tahap | Waktu | Kegiatan |
|---|---|---|
| Pendahuluan | 10' | Salam, presensi, apersepsi, tujuan dan titik cek hari ini |
| Rotasi 1 | 50' | Kelompok pertama di Zona A, kelompok kedua di Zona B |
| Pergantian | 5' | Pindah zona; Zona A menyimpan pekerjaan |
| Rotasi 2 | 50' | Bertukar |
| Penutup | 20' | Ringkasan dari dasbor, refleksi, tutor sebaya |

Pada P1 dan P4, rotasi dipersingkat menjadi 35 menit karena pre-test dan post-test masing-masing 40 menit ⟦durasi final disepakati dengan guru⟧.

**Zona B setiap pertemuan:**
- 0–20': butir adaptif kontekstual di LogiTrace.
- 20–40': anotasi potongan konfigurasi yang salah, dan membaca kartu gejala untuk lapisan yang akan dipraktikkan.
- 40–50': menuliskan rencana titik cek yang akan dicapai di Zona A.

Zona B berfungsi sebagai **persiapan** Zona A. Bagi kelompok yang dari Zona A, Zona B menjadi kesempatan memperbaiki pemahaman dari kendala yang baru dialami.

#### Pertemuan 1 — Konsep VoIP dan simulasi telepon IP (TP 2.3.1, 2.3.2) · K1 mulai di Zona A

| Tahap | Waktu | Kegiatan guru/peneliti | Kegiatan peserta didik |
|---|---|---|---|
| Pendahuluan | 10' | Apersepsi `ping` (TP 2.2); pertanyaan pemantik 1. **Mencontohkan tangga bantuan** dengan satu kasus nyata (mis. IP phone tidak dapat nomor → kartu gejala → petunjuk → teman → slip) | Menyimak, mencoba mengisi slip contoh |
| **Pre-test** | 40' | Membuka tes dari dasbor dan membagikan kode tes; mengawasi | Pre-test **Bentuk A** (semua siswa) di LogiTrace mode tes, ditambah 3 butir angket singkat (Lampiran 6) |
| Rotasi 1 | 35' | **Zona A:** demonstrasi topologi singkat; menanggapi slip | **Zona A:** LKPD 1, titik cek 1.1–1.4 |
| | | **Zona B:** memantau dasbor | **Zona B:** komponen VoIP, SIP vs SCCP, arti `option 150` |
| Pergantian | 5' | | |
| Rotasi 2 | 35' | Bertukar | Bertukar |
| Penutup | 10' | Meluruskan miskonsepsi terbanyak di dasbor | Refleksi: "Langkah tangga bantuan mana yang kamu pakai hari ini?" |

#### Pertemuan 2 — Menyiapkan server softswitch (TP 2.3.3) · K2 mulai di Zona A

| Tahap | Waktu | Kegiatan guru/peneliti | Kegiatan peserta didik |
|---|---|---|---|
| Pendahuluan | 10' | Apersepsi: router Cisco (P1) vs server Linux sebagai penyedia DHCP; pertanyaan pemantik 2 | |
| Rotasi 1 | 50' | **Zona A:** memastikan VM menyala dengan adapter *Bridge*; menanggapi slip | **Zona A:** LKPD 2, titik cek 2.1–2.4 |
| | | **Zona B:** memantau dasbor | **Zona B:** DHCP, VM *Bridge* vs NAT, membaca `dhcpd.conf` |
| Pergantian | 5' | | |
| Rotasi 2 | 50' | Bertukar | Bertukar |
| Penutup | 20' | Ringkasan dari dasbor; tutor sebaya untuk yang belum mencapai 2.4 | Mencatat IP yang diperoleh IP phone |

#### Pertemuan 3 — Extension, dial plan, dan registrasi klien (TP 2.3.4, 2.3.5) · K1 mulai di Zona A

| Tahap | Waktu | Kegiatan guru/peneliti | Kegiatan peserta didik |
|---|---|---|---|
| Pendahuluan | 10' | Apersepsi tiga lapisan; pertanyaan pemantik 3 | |
| Rotasi 1 | 50' | **Zona A:** mengingatkan restart Asterisk setelah perubahan; menanggapi slip | **Zona A:** LKPD 3, titik cek 3.1–3.4 (3.5 ATA bergiliran) |
| | | **Zona B:** memantau dasbor | **Zona B:** extension, dial plan, registrasi, membaca `sip.conf` yang salah |
| Pergantian | 5' | | |
| Rotasi 2 | 50' | Bertukar | Bertukar |
| Penutup | 20' | Diskusi: mengapa kata sandi SIP tidak boleh sama dengan nomor extension | Refleksi |

#### Pertemuan 4 — Troubleshooting layanan VoIP (TP 2.3.6) · K2 mulai di Zona A

| Tahap | Waktu | Kegiatan guru/peneliti | Kegiatan peserta didik |
|---|---|---|---|
| Pendahuluan | 10' | Lima langkah troubleshooting: kenali gejala → batasi ruang masalah → rumuskan dugaan → uji dugaan → perbaiki dan verifikasi. Hubungkan dengan kartu gejala | |
| Rotasi 1 | 35' | **Zona A:** memasang satu gangguan per VM/IP phone (Lampiran 5); slip dibatasi 2 per pasangan per skenario | **Zona A:** LKPD 4, berpasangan (satu memegang server, satu klien) |
| | | **Zona B:** memantau dasbor | **Zona B:** kasus troubleshooting registrasi dan panggilan |
| Pergantian | 5' | Memulihkan *snapshot* gangguan untuk kelompok kedua (skenario berbeda) | |
| Rotasi 2 | 35' | Bertukar | Bertukar |
| **Post-test** | 40' | Membuka tes dari dasbor dan membagikan kode tes; mengawasi | Post-test **Bentuk B** (semua siswa) di LogiTrace mode tes |
| Penutup | 10' | Ringkasan kelas dan pasangan tutor sebaya | Mengisi kuesioner SUS (±5 menit), refleksi akhir |

**Bila 5 pertemuan (disepakati 4–5):** post-test dipindah ke P5 bersama pengayaan/remedial dan tutor sebaya, sehingga rotasi P4 kembali 50 menit. P5 juga menjadi cadangan bila satu pertemuan terpotong (libur, ujian, kendala lab). ⟦Kepastian 4 atau 5 menyusul⟧

### 6. Asesmen

| Jenis | Waktu | Bentuk & instrumen | Tujuan |
|---|---|---|---|
| Diagnostik | P1 awal | Pre-test troubleshooting VoIP Bentuk A (fase Jonassen & Hung, 2006) | Memetakan kemampuan awal |
| Formatif | Setiap pertemuan | (a) Butir adaptif LogiTrace di Zona B; (b) ketercapaian titik cek LKPD; (c) rubrik praktik (Lampiran 2) | Umpan balik langsung dan dasar tindak lanjut |
| Sumatif | P4 akhir / P5 | Post-test Bentuk B (paralel dengan A) + produk praktik: layanan VoIP berfungsi dan LKPD 4 | Ketercapaian TP |

Prinsip asesmen formatif di Zona B:
- **Butir kontekstual:** butir menyajikan situasi praktik (pesan galat, potongan konfigurasi, status klien), bukan definisi lepas. Contoh: *"Zoiper menampilkan 'Registration failed'. IP phone teman di jaringan yang sama berhasil. Apa yang kamu periksa pertama?"*
- **Bukan nilai rapor** ⟦kesepakatan dengan guru⟧. Yang dihargai adalah keterlibatan dan titik cek tercapai.
- **Jawaban yang terlalu cepat** untuk dibaca ditandai sebagai tebakan. Butir itu tidak mengubah estimasi penguasaan, dan peserta didiknya muncul di dasbor guru pada daftar "Menjawab terlalu cepat" (≥ 2 dari 5 jawaban terakhir). Ambang dihitung per butir dari panjang teks (30% waktu baca, 3–10 detik), dan waktu diukur oleh server.
- **Opsi diacak** dan satu butir per layar. Nilai IP/extension dapat berbeda per peserta didik.

### 7. Kriteria ketercapaian tujuan pembelajaran (KKTP)

Batas tuntas sekolah: **78** ⟦konfirmasi bentuk KKTP: rubrik, interval nilai, atau deskripsi kriteria⟧.

| TP | Peserta didik dinyatakan mencapai TP bila… | Bukti |
|---|---|---|
| 2.3.1 | Menjelaskan fungsi softswitch, IP phone, softphone, ATA, serta membedakan SIP dan SCCP | Butir LogiTrace KC terkait |
| 2.3.2 | IP phone simulasi mendapat IP dan nomor, panggilan *Connected* | Titik cek 1.4 |
| 2.3.3 | Server melayani DHCP pada interface yang benar, IP phone mendapat alamat di rentang | Titik cek 2.4 |
| 2.3.4 | Dua akun terdaftar di `sip.conf` dengan konteks yang sesuai di `extensions.conf`, dan layanan direstart | Titik cek 3.2 |
| 2.3.5 | Softphone dan IP phone *Registered*, panggilan dua arah berhasil | Titik cek 3.4 |
| 2.3.6 | Lima langkah diagnosis yang runtut untuk satu gangguan, diperbaiki dan dibuktikan dengan uji panggilan | LKPD 4 + post-test |

### 8. Diferensiasi, pengayaan, dan remedial

- **Diferensiasi proses:** LogiTrace memilih butir sesuai penguasaan tiap peserta didik dan memberi petunjuk tiga tingkat (mengarahkan perhatian → langkah antara → kerangka berpikir) tanpa menyebut jawaban.
- **Diferensiasi bantuan:** tangga bantuan dan kartu gejala untuk semua; *roving teacher* mendatangi yang ditandai macet atau menebak cepat di dasbor.
- **Tutor sebaya:** peserta didik dengan penguasaan tinggi yang terukur dipasangkan dengan paling banyak dua teman yang belum tuntas.
- **Pengayaan:** `pjsip.conf` (Asterisk modern); `Hangup()` dan pesan suara pada dial plan; perhitungan kebutuhan bandwidth.
- **Remedial:** memulihkan VM dari *snapshot*, mengulang titik cek yang belum tercapai dengan pendampingan, lalu asesmen ulang KC terkait.

### 9. Refleksi

**Peserta didik:**
1. Titik cek mana yang paling sulit, dan bagaimana kamu melewatinya?
2. Langkah tangga bantuan mana yang paling sering kamu pakai?
3. Apa yang kamu periksa pertama bila IP phone gagal registrasi?

**Guru/peneliti:**
1. Apakah 50 menit cukup untuk titik cek hari itu?
2. Berapa slip yang masuk, dan di titik cek mana?
3. KC mana yang paling banyak ditandai di dasbor?
4. Apakah pembagian peran guru dan *roving teacher* berjalan?

---

## C. LAMPIRAN

### Lampiran 1. LKPD dengan titik cek

Perintah lengkap ada di `rujukan/transkripsi_perintah_jobsheet.md`. LKPD diadaptasi dari jobsheet SMK Wikrama Bogor (Dede Mulyana, 2022/2023) dengan koreksi penjelasan. Setiap titik cek punya **bukti** yang bisa dilihat guru dalam 10 detik.

**LKPD 1 — Simulasi telepon IP (Packet Tracer).** Router 2811 (10.11.12.1/24), switch 2960, 5 IP phone 7960.

| Titik cek | Bukti |
|:-:|---|
| 1.1 | `show ip interface brief`: fa0/0 10.11.12.1 *up/up* |
| 1.2 | IP phone mendapat IP 10.11.12.x (DHCP pool `voice`, `option 150`, `excluded-address`) |
| 1.3 | IP phone menampilkan nomor (`telephony-service`, `ephone-dn`, `switchport voice vlan 1`) |
| 1.4 | Panggilan antar-IP phone berstatus *Connected* |

Koreksi penjelasan:
- `option 150` = alamat server TFTP untuk IP phone Cisco.
- `max-dn` = jumlah maksimum nomor.
- `voice vlan` = VLAN untuk lalu lintas suara.
- Port 2000 = **SCCP** (Cisco).

**LKPD 2 — Server softswitch: jaringan dan DHCP (Debian 9).**

| Titik cek | Bukti |
|:-:|---|
| 2.1 | VM *Bridge*; `ip a` menunjukkan 11.12.13.1/24 di `ens33` |
| 2.2 | `isc-dhcp-server` terpasang (`apt-cdrom add`, `apt-get install`); backup `/etc/dhcp/dhcpd.conf.asli` ada (jalur lengkap) |
| 2.3 | `dhcpd.conf` subnet 11.12.13.0/24 rentang .10–.100; `INTERFACESv4="ens33"`; `systemctl status isc-dhcp-server` *active (running)* |
| 2.4 | IP phone (Menu → Status) mendapat IP dalam rentang |

**LKPD 3 — Asterisk, registrasi, dan uji panggilan.**

| Titik cek | Bukti |
|:-:|---|
| 3.1 | `asterisk` terpasang; backup `sip.conf` dan `extensions.conf` di `/etc/asterisk/` |
| 3.2 | Dua akun di `sip.conf` (`context = voice`, kata sandi **bukan** nomor extension), konteks `[voice]` di `extensions.conf`, Asterisk direstart; `asterisk -rx "sip show peers"` menampilkan dua akun |
| 3.3 | Zoiper5 (SIP UDP) dan Yealink (Account: User Name, Password, SIP Server1) berstatus *Registered* |
| 3.4 | Panggilan dua arah IP phone ↔ Zoiper berhasil |
| 3.5 | (Bergiliran) ATA + telepon analog dapat menelepon ⟦langkah ATA menunggu panduan guru⟧ |

Catatan versi: Debian 9 sudah tidak didukung dan `sip.conf` (chan_sip) sudah usang; Asterisk modern memakai `pjsip.conf`.

**LKPD 4 — Troubleshooting (berpasangan).** Satu gangguan dari Lampiran 5. Isian:
1. Gejala yang terlihat.
2. Lapisan yang dicurigai (jaringan/registrasi/panggilan) dan yang sudah dipastikan normal.
3. Dugaan penyebab.
4. Cara menguji dugaan dan hasilnya.
5. Perbaikan dan bukti verifikasi (uji panggilan dua arah).

Setelah itu, ukur jalur dengan WinMTR dan catat *loss* dan latensi.

### Lampiran 2. Rubrik observasi praktik (Zona A)

Bobot mengikuti lembar penilaian jobsheet rujukan ⟦sesuaikan dengan format penilaian guru⟧.

| Aspek | Bobot | 4 — Sangat baik | 3 — Baik | 2 — Cukup | 1 — Perlu bimbingan |
|---|:-:|---|---|---|---|
| Persiapan kerja | 10% | Perangkat & berkas siap, backup dengan jalur benar | Siap, backup ada | Sebagian siap | Belum siap |
| Proses | 40% | Runtut, memeriksa bukti tiap titik cek, memakai tangga bantuan sebelum memanggil guru | Runtut dengan sedikit koreksi | Sering mencoba-coba | Memanggil guru sebelum mencoba langkah 1–3 |
| Hasil kerja | 30% | Semua titik cek tercapai dan terverifikasi | Tercapai, verifikasi kurang lengkap | Sebagian tercapai | Belum tercapai |
| Sikap kerja | 10% | Mandiri, membantu teman, menjaga perangkat | Mandiri, menjaga perangkat | Perlu diingatkan | Mengganggu |
| Waktu | 10% | Selesai sebelum waktu | Tepat waktu | Lewat sedikit | Tidak selesai |

Nilai = Σ (skor ÷ 4 × bobot) × 100.

### Lampiran 3. Kartu gejala → cek (1 lembar per meja)

Periksa dari atas ke bawah. Berhenti di baris pertama yang cocok.

| Lapisan | Gejala | Cek pertama | Perintah/lokasi |
|---|---|---|---|
| Jaringan | IP phone/Zoiper tidak dapat IP (169.254.x.x atau kosong) | Adapter VM *Bridge*? Layanan DHCP jalan? | VMware → Network Adapter; `systemctl status isc-dhcp-server` |
| Jaringan | DHCP gagal start | `INTERFACESv4` terisi? Salah ketik di `dhcpd.conf`? | `/etc/default/isc-dhcp-server`; `tail /var/log/syslog` |
| Jaringan | Klien tidak bisa `ping` server | Kabel, IP satu jaringan, VM menyala | `ping 11.12.13.1`; `ip a` |
| Instalasi | `apt-get` meminta memasukkan disk | DVD 2 belum ditambahkan | `apt-cdrom add` |
| Registrasi | Status *Registration failed* / 401 / 403 | User name dan password klien = `[akun]` dan `secret` di `sip.conf`? | `/etc/asterisk/sip.conf` |
| Registrasi | *Request timeout* saat registrasi | Alamat SIP Server di klien benar? Asterisk jalan? | Pengaturan akun klien; `systemctl status asterisk` |
| Registrasi | Akun baru tidak dikenali | Asterisk belum direstart setelah perubahan | `/etc/init.d/asterisk restart`; `asterisk -rx "sip show peers"` |
| Panggilan | *Registered*, tetapi panggilan gagal | `context` akun = nama konteks di `extensions.conf`? Nomor tujuan ada di dial plan? | `/etc/asterisk/extensions.conf`; `asterisk -rvvv` lalu telepon dan baca log |
| Panggilan | Suara putus-putus | *Loss*/latensi jalur | WinMTR |
| Simulasi | IP phone Cisco tanpa nomor | `telephony-service`, `ephone-dn`, `voice vlan`, adaptor daya | `show running-config` |

### Lampiran 4. Slip bantuan

| | |
|---|---|
| Nama / no. absen | |
| Titik cek yang sedang dikerjakan | |
| Gejala atau pesan galat (tulis persis) | |
| Sudah kucoba: ☐ kartu gejala ☐ petunjuk LogiTrace/internet/AI ☐ tanya teman | |
| Dugaanku penyebabnya | |

Slip dikumpulkan ke guru dan direkap sebagai data penelitian (jumlah dan titik cek yang paling sering memunculkan slip).

### Lampiran 5. Skenario gangguan untuk Pertemuan 4

| No | Gangguan yang disiapkan | Lapisan | Gejala | Perbaikan |
|:-:|---|---|---|---|
| 1 | Adapter VM diubah ke NAT | Jaringan | IP phone tidak mendapat IP | Kembalikan ke *Bridge* |
| 2 | `INTERFACESv4` dikosongkan | Jaringan | DHCP gagal/tidak melayani | Isi `ens33`, restart |
| 3 | Kata sandi di IP phone ≠ `secret` | Registrasi | Dapat IP, tidak *Registered* | Samakan kredensial |
| 4 | Alamat SIP Server di klien salah | Registrasi | Tidak *Registered* | Perbaiki alamat |
| 5 | `context` akun ≠ konteks di `extensions.conf` | Panggilan | Terdaftar, panggilan gagal | Samakan, restart |
| 6 | Extension tujuan tidak ada di dial plan | Panggilan | Panggilan ke nomor itu gagal | Tambah baris `exten`, restart |
| 7 | `sip.conf` diubah tanpa restart | Registrasi | Akun baru tidak bisa registrasi | Restart/reload |
| 8 | (Simulasi) `ephone-dn` atau voice VLAN dihapus | Simulasi | IP phone 7960 tanpa nomor | Tambahkan kembali |

### Lampiran 6. Angket singkat (disisipkan setelah pre-test P1)

1. Saat praktik macet, apa yang **biasanya** kamu lakukan pertama kali?
   - (a) Bertanya ke guru
   - (b) Bertanya ke teman
   - (c) Membaca LKPD/jobsheet
   - (d) Mencari di internet/AI
   - (e) Menunggu
2. Bila kamu langsung bertanya ke guru, alasan utamanya:
   - (a) Lebih cepat
   - (b) Tidak tahu harus mencari di mana
   - (c) Takut salah/merusak konfigurasi
   - (d) LKPD sulit dipahami
   - (e) Sudah mencoba tetapi gagal
   - (f) Lainnya: …
3. Seberapa yakin kamu bisa memperbaiki sendiri kesalahan konfigurasi jaringan? (1 = tidak yakin … 5 = sangat yakin)

Butir 3 diulang setelah post-test P4.

### Lampiran 7. Lembar tally observer (per pertemuan)

| Rotasi | Zona | Panggilan ke guru (tally) | …dengan slip | …jawaban ada di LKPD/kartu | Peserta didik tidak bekerja > 5 menit (tally) | Catatan |
|---|---|---|---|---|---|---|
| 1 | A | | | | | |
| 1 | B | | | | | |
| 2 | A | | | | | |
| 2 | B | | | | | |

Catatan refleksivitas observer (ditulis terpisah dari data): ekspektasi dan reaksi pribadi yang muncul selama pengamatan.

### Lampiran 8. Glosarium

| Istilah | Arti |
|---|---|
| VoIP | Layanan suara yang dikirim lewat jaringan IP |
| Server softswitch / IP-PBX | Server yang mendaftarkan akun dan mengarahkan panggilan (mis. Asterisk) |
| SIP | Protokol pensinyalan untuk registrasi dan pengaturan panggilan, umumnya port 5060 |
| SCCP (Skinny) | Protokol pensinyalan milik Cisco, dipakai IP phone Cisco pada simulasi (port 2000) |
| Extension | Nomor internal yang dimiliki satu akun |
| Dial plan | Aturan yang menentukan ke mana sebuah nomor diarahkan (`extensions.conf`) |
| Context | Kelompok aturan dial plan yang boleh dipakai sebuah akun |
| Registrasi | Proses klien memperkenalkan diri ke server dengan nama pengguna dan kata sandi |
| ATA | Perangkat yang menyambungkan telepon analog ke jaringan VoIP |
| Codec | Cara suara dikodekan sebelum dikirim |

### Lampiran 9. Daftar rujukan

- Jonassen, D. H., & Hung, W. (2006). Learning to troubleshoot: A new theory-based design architecture. *Educational Psychology Review*, *18*(1), 77–114.
- Mulyana, D. (2022). *Jobsheet Simulasi VoIP menggunakan Cisco Packet Tracer 8.0.1* dan *Jobsheet Membangun Server VoIP Menggunakan Asterisk di Debian 9*. SMK Wikrama Bogor. (Dokumen ajar tidak diterbitkan.)
- Wise, S. L., & Kong, X. (2005). Response time effort: A new measure of examinee motivation in computer-based tests. *Applied Measurement in Education*, *18*(2), 163–183.
- Yusuf, S. M. (2020). *Latihan Praktik 3: Membangun server VoIP dengan aplikasi*. https://www.simonmurd.com/2020/08/latihan-praktik-3-membangun-server-voip.html
- ⟦CP/ATP dan modul ajar guru SMKN 4 Bandung, bila diizinkan dirujuk⟧

---

## Catatan pelaksanaan penelitian (tidak untuk peserta didik)

- **Fokus penelitian:** akurasi asesmen adaptif (estimasi penguasaan per KC, ketepatan seleksi butir). Tangga bantuan, titik cek, dan kartu gejala adalah bagian desain pembelajaran yang berlaku untuk semua peserta didik, bukan variabel penelitian.
- **Kualitas data adaptif:** laporkan proporsi respons yang menunjukkan usaha (*response-time effort*, Wise & Kong, 2005). Respons tebakan cepat tidak dipakai untuk memperbarui estimasi penguasaan.
- **Efek kebaruan:** antusiasme saat memegang alat baru (terlihat pada observasi) dapat menurun antarpertemuan. Bandingkan keterlibatan dan RTE P1 vs P4, lalu bahas sebagai ancaman validitas.
- **Aturan keputusan setelah P1 (sekali saja):** bila proporsi respons berusaha sangat rendah ⟦ambang disepakati dengan dosen, mis. < 0,80⟧, LKPD dan durasi Zona B disesuaikan; desain penelitian tidak diubah di tengah jalan.
- **Data dari modul:** pre/post-test, log LogiTrace (respons, waktu, petunjuk), ketercapaian titik cek, slip bantuan, tally observer, angket Lampiran 6.
