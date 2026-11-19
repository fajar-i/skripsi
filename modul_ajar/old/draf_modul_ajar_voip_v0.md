# MODUL AJAR — LAYANAN VOICE OVER INTERNET PROTOCOL (VoIP)

**Status: DRAF v0 (19 November 2026)** — disusun peneliti untuk dibahas bersama guru mitra dan dosen pembimbing. Tanda **⟦…⟧** = isian yang menunggu data atau keputusan guru. Draf ini dikembangkan dari observasi kelas 18 Nov 2026, keterangan guru, dan dua jobsheet rujukan (SMK Wikrama Bogor, 2022/2023) yang perintahnya sudah ditranskripsi dan penjelasannya dikoreksi. Format mengikuti struktur umum modul ajar Kurikulum Merdeka; **sesuaikan dengan templat modul ajar SMKN 4 Bandung bila ada.**

---

## A. INFORMASI UMUM

### 1. Identitas modul

| | |
|---|---|
| Penyusun | Fajari Arkan Fadhlurrahman (peneliti) bersama Bapak Yofi Fikri Islami Anshary, S.Pd. (guru mitra) |
| Satuan pendidikan | SMKN 4 Bandung |
| Konsentrasi keahlian | Teknik Komputer dan Jaringan (TKJ) |
| Fase / kelas | F / XI (XI TKJ 1, 39 peserta didik) |
| Elemen | Teknologi Jaringan Kabel dan Nirkabel |
| Tujuan pembelajaran ATP | TP 2.3 — Menerapkan instalasi dan konfigurasi layanan *Voice over IP* ⟦sesuaikan redaksi dengan ATP guru⟧ |
| Tahun pelajaran | 2026/2027, semester genap ⟦konfirmasi⟧ |
| Alokasi waktu | 4 pertemuan × 3 JP × ⟦45⟧ menit (± 135 menit per pertemuan) |
| Model pembelajaran | *Blended learning* model *Station Rotation* (rotasi dua zona) |
| Moda | Tatap muka di laboratorium TKJ |

### 2. Kompetensi awal

Peserta didik sudah mampu:
- mengonfigurasi alamat IPv4 statis dan memahami gateway serta DHCP;
- menguji konektivitas dengan `ping` dan membaca pesan *Destination Host Unreachable* dan *Request Timed Out* (materi jaringan nirkabel semester sebelumnya);
- mengoperasikan Cisco Packet Tracer dan mesin virtual (VMware) pada tingkat dasar ⟦konfirmasi ke guru⟧;
- menggunakan perintah dasar Linux (`nano`, `cp`, `cat`, `apt-get`) ⟦konfirmasi⟧.

### 3. Dimensi profil pelajar

⟦Sesuaikan dengan istilah yang dipakai sekolah: Profil Pelajar Pancasila atau dimensi profil lulusan.⟧
- **Bernalar kritis:** mendiagnosis gangguan layanan VoIP secara runtut (gejala → dugaan → pengujian → perbaikan → verifikasi), bukan menebak.
- **Mandiri:** mencoba memecahkan masalah sendiri dengan bantuan petunjuk bertahap sebelum meminta bantuan guru.
- **Gotong royong:** bekerja dalam pasangan praktik dan menjadi tutor sebaya pada penutup pertemuan.
- **Kreatif:** merancang penomoran extension dan dial plan sederhana.

### 4. Sarana dan prasarana

| Kategori | Rincian |
|---|---|
| Perangkat keras | 20 PC lab; 14 IP phone Yealink (T19 E2 atau sejenis ⟦konfirmasi model⟧); 1 converter/ATA Grandstream + 1 telepon analog; switch; kabel UTP *straight-through*; ponsel peserta didik |
| Perangkat lunak | Cisco Packet Tracer 8.x; VMware Workstation; image VM **Debian 9 yang sudah terinstal** dengan IP statis (disiapkan guru/peneliti sebelum P2 agar waktu tidak habis untuk instalasi OS) ⟦atau server SIP lain yang dipakai lab⟧; paket `isc-dhcp-server` dan `asterisk`; softphone Zoiper5; WinMTR |
| Media pembelajaran | LogiTrace (asesmen formatif adaptif berbasis web, diakses lewat ponsel di jaringan lokal lab); LKPD 1–4 (Lampiran 1); dasbor guru di laptop |
| Jaringan | Wi-Fi lab untuk ponsel (LogiTrace); jaringan kabel terpisah untuk praktik VoIP |

### 5. Target peserta didik

Peserta didik reguler kelas XI TKJ 1 (kelas dengan proporsi remedial tertinggi pada tes formatif sementara). Hasil observasi: sebagian peserta didik mudah menyerah saat praktik macet, lalu bertanya ke guru atau mencontek setelan teman. Modul ini menyediakan petunjuk bertahap dan diagnosis per peserta didik untuk menjawab kebutuhan itu.

### 6. Model *Station Rotation* yang dipakai

Kelas dibagi dua kelompok (± 20 dan ± 19 peserta didik). Dalam satu pertemuan, setiap kelompok mengunjungi kedua zona secara bergiliran.

| Zona | Tempat & media | Kegiatan | Pendamping |
|---|---|---|---|
| **Zona A — Praktik** | 20 PC, IP phone, ATA | Mengerjakan LKPD praktik (1 PC per peserta didik); berpasangan hanya untuk uji panggilan antar-perangkat | Guru mitra |
| **Zona B — Asesmen adaptif** | Ponsel + LogiTrace | Soal formatif yang menyesuaikan penguasaan tiap peserta didik, petunjuk bertahap tanpa membocorkan jawaban, pembahasan langsung | Peneliti sebagai *roving teacher*, memantau dasbor dan mendatangi peserta didik yang ditandai macet |

⟦Pembagian peran guru dan peneliti perlu disepakati. Hasil observasi mencatat peneliti sebagai *roving teacher*.⟧

---

## B. KOMPONEN INTI

### 1. Tujuan pembelajaran (draf turunan TP 2.3)

⟦Rumusan akhir mengikuti ATP guru; daftar di bawah adalah usulan turunan.⟧

| Kode | Tujuan pembelajaran | Pertemuan |
|:-:|---|:-:|
| TP 2.3.1 | Menjelaskan konsep, komponen, dan protokol pensinyalan VoIP (SIP dan SCCP) | 1 |
| TP 2.3.2 | Mengonfigurasi layanan telepon IP pada simulasi jaringan (router sebagai server telephony, DHCP, voice VLAN) | 1 |
| TP 2.3.3 | Menyiapkan server softswitch berbasis SIP: alamat IP statis dan layanan DHCP untuk IP phone | 2 |
| TP 2.3.4 | Mengonfigurasi extension dan dial plan pada server Asterisk | 3 |
| TP 2.3.5 | Mengonfigurasi klien VoIP (softphone, IP phone, ATA + telepon analog) dan menguji panggilan dua arah | 3 |
| TP 2.3.6 | Mendiagnosis dan memperbaiki gangguan layanan VoIP secara runtut, lalu memverifikasi hasilnya | 4 |

### 2. Pemahaman bermakna

- Panggilan VoIP baru bisa terjadi bila tiga lapisan berfungsi berurutan: **jaringan** (perangkat mendapat IP dan dapat menjangkau server) → **registrasi** (akun dikenali server) → **panggilan** (dial plan mengarahkan nomor ke tujuan). Gangguan didiagnosis dengan memeriksa lapisan-lapisan ini secara berurutan.
- Nomor telepon di VoIP adalah konfigurasi di server, bukan sifat perangkat; mengubah dial plan mengubah cara panggilan diarahkan.

### 3. Pertanyaan pemantik

1. Mengapa dua IP phone yang sudah menyala dan tersambung kabel belum tentu bisa saling menelepon?
2. Apa yang membedakan "tidak dapat IP", "gagal registrasi", dan "panggilan tidak tersambung"? Bagaimana cara membuktikan mana yang terjadi?
3. Telepon kantor di sekolah masih analog. Bagaimana telepon analog bisa ikut tersambung ke jaringan VoIP?

### 4. Persiapan pembelajaran

- [ ] Image VM Debian 9 (IP statis 11.12.13.1/24) dan berkas `.iso` DVD 2 tersedia di setiap PC Zona A.
- [ ] Packet Tracer terpasang di 20 PC; Zoiper5 dan WinMTR terpasang.
- [ ] IP phone di-*reset* ke setelan pabrik; ATA dan telepon analog siap.
- [ ] Server LogiTrace berjalan di laptop peneliti; ponsel dapat mengakses lewat Wi-Fi lab; token sesi disiapkan.
- [ ] Bank soal dan petunjuk LogiTrace untuk pertemuan terkait sudah divalidasi guru.
- [ ] LKPD tercetak/terunggah; daftar pembagian kelompok rotasi.
- [ ] Untuk P4: skenario gangguan disiapkan pada VM/IP phone sesuai Lampiran 2.

### 5. Kegiatan pembelajaran

Pola umum setiap pertemuan (± 135 menit):

| Tahap | Waktu | Kegiatan |
|---|---|---|
| Pendahuluan | 10 menit | Salam, presensi, apersepsi, tujuan, pembagian kelompok rotasi |
| Rotasi 1 | 50 menit | Kelompok 1 di Zona A, Kelompok 2 di Zona B |
| Pergantian | 5 menit | Pindah zona |
| Rotasi 2 | 50 menit | Kelompok 1 di Zona B, Kelompok 2 di Zona A |
| Penutup | 15–20 menit | Ringkasan kelas, refleksi, tindak lanjut |

Pada pertemuan dengan pre-test atau post-test, waktu rotasi dipersingkat (lihat rincian).

#### Pertemuan 1 — Konsep VoIP dan simulasi telepon IP (TP 2.3.1, 2.3.2)

| Tahap | Waktu | Kegiatan guru/peneliti | Kegiatan peserta didik |
|---|---|---|---|
| Pendahuluan | 10' | Apersepsi: "Bagaimana `ping` dipakai untuk memastikan dua perangkat saling terjangkau?" Pertanyaan pemantik 1. Menjelaskan alur rotasi dan aturan LogiTrace | Menjawab apersepsi, menerima pembagian kelompok |
| **Pre-test** | 30' | Membagikan token; mengawasi | Mengerjakan pre-test troubleshooting VoIP secara individu di LogiTrace (mode ketat: token, waktu per soal, satu soal per layar) |
| Rotasi 1 | 40' | **Zona A:** mendemonstrasikan topologi; memantau | **Zona A:** LKPD 1 — topologi Packet Tracer, IP router, DHCP pool, `telephony-service`, voice VLAN, uji panggilan antar-IP phone |
| | | **Zona B:** memantau dasbor | **Zona B:** asesmen adaptif: komponen VoIP, SIP vs SCCP, jaringan untuk VoIP |
| Pergantian | 5' | | |
| Rotasi 2 | 40' | Sama, kelompok bertukar | Sama, kelompok bertukar |
| Penutup | 10' | Meluruskan miskonsepsi yang paling banyak muncul di dasbor (mis. arti `option 150`) | Refleksi: "Bagian mana yang membuat IP phone akhirnya mendapat nomor?" |

#### Pertemuan 2 — Menyiapkan server softswitch (TP 2.3.3)

| Tahap | Waktu | Kegiatan guru/peneliti | Kegiatan peserta didik |
|---|---|---|---|
| Pendahuluan | 10' | Apersepsi: perbandingan router Cisco (P1) dan server Linux sebagai penyedia DHCP dan layanan VoIP. Pertanyaan pemantik 2 | |
| Rotasi 1 | 50' | **Zona A:** memastikan VM menyala, adapter *Bridge* | **Zona A:** LKPD 2 — memeriksa IP statis server (`/etc/network/interfaces`), `apt-cdrom add`, instalasi `isc-dhcp-server`, backup konfigurasi dengan **jalur lengkap**, `dhcpd.conf`, `INTERFACESv4`, restart, uji IP phone mendapat alamat |
| | | **Zona B:** memantau dasbor | **Zona B:** asesmen adaptif: jaringan untuk VoIP, DHCP, VM *Bridge* vs NAT |
| Pergantian | 5' | | |
| Rotasi 2 | 50' | Sama, kelompok bertukar | Sama, kelompok bertukar |
| Penutup | 20' | Ringkasan kelas dari dasbor | Mencatat alamat IP yang diperoleh IP phone di LKPD |

#### Pertemuan 3 — Extension, dial plan, dan registrasi klien (TP 2.3.4, 2.3.5)

| Tahap | Waktu | Kegiatan guru/peneliti | Kegiatan peserta didik |
|---|---|---|---|
| Pendahuluan | 10' | Apersepsi: tiga lapisan jaringan → registrasi → panggilan. Pertanyaan pemantik 3 | |
| Rotasi 1 | 50' | **Zona A:** memantau; memastikan Asterisk direstart setelah perubahan | **Zona A:** LKPD 3 — instalasi `asterisk`, `sip.conf` (dua akun dengan kata sandi yang **bukan** nomor extension), `extensions.conf` konteks `[voice]`, restart; registrasi Zoiper dan Yealink sampai *Registered*; panggilan dua arah IP phone ↔ Zoiper; ATA + telepon analog (bergiliran) |
| | | **Zona B:** memantau dasbor | **Zona B:** asesmen adaptif: extension, dial plan, registrasi klien |
| Pergantian | 5' | | |
| Rotasi 2 | 50' | Sama, kelompok bertukar | Sama, kelompok bertukar |
| Penutup | 20' | Diskusi singkat: mengapa kata sandi SIP tidak boleh sama dengan nomor extension | Refleksi |

#### Pertemuan 4 — Troubleshooting layanan VoIP (TP 2.3.6)

| Tahap | Waktu | Kegiatan guru/peneliti | Kegiatan peserta didik |
|---|---|---|---|
| Pendahuluan | 10' | Memperkenalkan lima langkah troubleshooting: kenali gejala → batasi ruang masalah → rumuskan dugaan → uji dugaan → perbaiki dan verifikasi | |
| Rotasi 1 | 40' | **Zona A:** menyiapkan satu gangguan per PC/IP phone (Lampiran 2) | **Zona A:** LKPD 4 — mendiagnosis gangguan, mencatat lima langkah, memperbaiki, membuktikan panggilan berhasil; mengukur kualitas jalur dengan WinMTR |
| | | **Zona B:** memantau dasbor | **Zona B:** asesmen adaptif: kasus troubleshooting registrasi dan panggilan |
| Pergantian | 5' | | |
| Rotasi 2 | 40' | Sama, kelompok bertukar (gangguan diganti) | Sama, kelompok bertukar |
| **Post-test** | 30' | Membagikan token; mengawasi | Mengerjakan post-test (bentuk paralel dengan pre-test), mode ketat |
| Penutup | 10' | Menampilkan ringkasan kelas dan pasangan tutor sebaya dari dasbor | Refleksi akhir |

⟦Bila tersedia 5 pertemuan, post-test dan pengayaan/remedial dipindah ke pertemuan 5, dan rotasi P4 kembali 50 menit.⟧

### 6. Asesmen

| Jenis | Waktu | Bentuk & instrumen | Tujuan |
|---|---|---|---|
| Diagnostik | P1 awal | Pre-test troubleshooting VoIP (lima fase Jonassen & Hung, 2006) | Memetakan kemampuan awal |
| Formatif | Setiap pertemuan | (a) Asesmen adaptif LogiTrace di Zona B; (b) observasi praktik dengan rubrik (Lampiran 3); (c) catatan LKPD | Umpan balik langsung; dasar tindak lanjut guru |
| Sumatif | P4 akhir / P5 | Post-test (bentuk paralel) + produk praktik: layanan VoIP berfungsi dan laporan LKPD | Ketercapaian TP |

Catatan: skor asesmen adaptif di Zona B dipakai untuk umpan balik dan diagnosis, **bukan** sebagai nilai rapor ⟦kesepakatan dengan guru⟧.

### 7. Kriteria ketercapaian tujuan pembelajaran (KKTP)

Batas tuntas sekolah: **78** ⟦konfirmasi bentuk KKTP yang dipakai: rubrik, interval nilai, atau deskripsi kriteria⟧.

| TP | Peserta didik dinyatakan mencapai TP bila… |
|---|---|
| 2.3.1 | Menjelaskan fungsi server softswitch, IP phone, softphone, dan ATA, serta membedakan SIP dan SCCP dengan benar |
| 2.3.2 | IP phone pada simulasi mendapat IP dan nomor, dan panggilan antar-IP phone berstatus *Connected* |
| 2.3.3 | Server melayani DHCP pada interface yang benar dan IP phone mendapat alamat di rentang yang ditentukan |
| 2.3.4 | Dua extension terdaftar di `sip.conf` dengan konteks yang sesuai di `extensions.conf`, dan layanan direstart |
| 2.3.5 | Softphone dan IP phone berstatus *Registered* serta panggilan dua arah berhasil |
| 2.3.6 | Menuliskan lima langkah diagnosis yang runtut untuk satu gangguan, memperbaikinya, dan membuktikan hasilnya dengan uji panggilan |

### 8. Diferensiasi, pengayaan, dan remedial

- **Diferensiasi proses:** LogiTrace memilih soal sesuai penguasaan tiap peserta didik dan memberi petunjuk tiga tingkat (mengarahkan perhatian → langkah antara → kerangka berpikir). Petunjuk tidak menyebut jawaban.
- **Bantuan terarah:** dasbor menandai peserta didik yang macet; *roving teacher* mendatangi meja mereka.
- **Tutor sebaya:** pada penutup, peserta didik dengan penguasaan tinggi pada KC tertentu dipasangkan dengan paling banyak dua teman yang belum tuntas (hanya berdasarkan penguasaan yang benar-benar terukur).
- **Pengayaan:** mengganti konfigurasi ke `pjsip.conf` (Asterisk modern); menambahkan `Hangup()` dan pesan suara sederhana pada dial plan; mengukur kebutuhan bandwidth panggilan.
- **Remedial:** mengulang LKPD pada bagian yang belum tuntas dengan pendampingan, lalu asesmen ulang di LogiTrace pada KC terkait.

### 9. Refleksi

**Peserta didik:** (1) Bagian mana yang paling sulit dan bagaimana kamu mengatasinya? (2) Petunjuk tingkat berapa yang paling membantu? (3) Langkah apa yang akan kamu lakukan pertama kali bila IP phone gagal registrasi?

**Guru/peneliti:** (1) Apakah durasi rotasi cukup untuk LKPD? (2) KC mana yang paling banyak ditandai macet di dasbor? (3) Apakah pembagian peran guru dan *roving teacher* berjalan?

---

## C. LAMPIRAN

### Lampiran 1. Ringkasan LKPD

Perintah lengkap ada di `rujukan/transkripsi_perintah_jobsheet.md`. LKPD diadaptasi dari jobsheet SMK Wikrama Bogor (Dede Mulyana, 2022/2023) dengan koreksi berikut.

**LKPD 1 — Simulasi telepon IP (Packet Tracer).** Router 2811 (10.11.12.1/24), switch 2960, 5 IP phone 7960. Langkah: IP router → DHCP pool `voice` (`network`, `default-router`, `option 150 ip 10.11.12.1`) + `excluded-address` → `telephony-service` (`ip source-address 10.11.12.1 port 2000`, `max-dn`, `max-ephones`, `auto assign 1 to 5`, `ephone-dn` dengan nomor) → switch `switchport voice vlan 1` → pasang adaptor daya → uji panggilan.
Koreksi penjelasan: `option 150` = alamat server TFTP untuk IP phone Cisco (bukan jumlah IP); `max-dn` = jumlah maksimum nomor (bukan panjang digit); `voice vlan` = VLAN untuk lalu lintas suara; port 2000 = protokol **SCCP** milik Cisco.

**LKPD 2 — Server softswitch: jaringan dan DHCP (Debian 9).** VM *Bridge* ke NIC host; IP server 11.12.13.1/24; `apt-cdrom add`; `apt-get install isc-dhcp-server -y`; backup `cp -a /etc/dhcp/dhcpd.conf /etc/dhcp/dhcpd.conf.asli` (jalur lengkap); `dhcpd.conf` subnet 11.12.13.0/24, rentang .10–.100; `INTERFACESv4="ens33"`; restart; cek IP di IP phone (Menu → Status).

**LKPD 3 — Asterisk, registrasi, dan uji panggilan.** `apt-get install asterisk -y`; backup `sip.conf` dan `extensions.conf` dengan jalur lengkap; dua akun di `sip.conf` (`context = voice`, `type = friend`, `host = dynamic`, kata sandi yang kuat); konteks `[voice]` di `extensions.conf` dengan `Dial(SIP/…)`; restart Asterisk; Zoiper5 (SIP UDP) dan Yealink (Menu → Setting → Advanced → Account: User Name, Password, SIP Server1) sampai *Registered*; panggilan dua arah; ATA + telepon analog ⟦langkah ATA menunggu panduan guru⟧.
Catatan versi: Debian 9 sudah tidak didukung dan `sip.conf` (chan_sip) sudah usang di Asterisk baru; konfigurasi modern memakai `pjsip.conf`.

**LKPD 4 — Troubleshooting.** Satu gangguan per perangkat dari Lampiran 2. Isian peserta didik: (1) gejala yang terlihat; (2) bagian sistem yang dicurigai dan yang sudah dipastikan normal; (3) dugaan penyebab; (4) cara menguji dugaan dan hasilnya; (5) perbaikan dan bukti verifikasi (uji panggilan dua arah). Lalu ukur jalur dengan WinMTR dan catat *loss* serta latensi.

### Lampiran 2. Skenario gangguan untuk Pertemuan 4

| No | Gangguan yang disiapkan | Gejala yang terlihat | Perbaikan yang diharapkan |
|:-:|---|---|---|
| 1 | Adapter VM diubah ke NAT | IP phone tidak mendapat IP | Kembalikan ke *Bridge* ke NIC yang benar |
| 2 | `INTERFACESv4` dikosongkan | Layanan DHCP gagal/tidak melayani | Isi `ens33`, restart layanan |
| 3 | Kata sandi akun di IP phone berbeda dari `secret` | IP phone dapat IP, tidak *Registered* | Samakan kredensial |
| 4 | Alamat SIP Server di klien salah | Tidak *Registered* | Perbaiki alamat server |
| 5 | `context` akun tidak sama dengan konteks di `extensions.conf` | Terdaftar, panggilan gagal | Samakan nama konteks, restart |
| 6 | Extension tujuan tidak ada di dial plan | Panggilan ke nomor itu gagal | Tambahkan baris `exten`, restart |
| 7 | `sip.conf` diubah tanpa restart Asterisk | Akun baru tidak bisa registrasi | Restart/reload Asterisk |
| 8 | (Simulasi) `ephone-dn` atau voice VLAN dihapus | IP phone 7960 tanpa nomor | Tambahkan kembali konfigurasi |

### Lampiran 3. Rubrik observasi praktik (Zona A)

Bobot mengikuti lembar penilaian jobsheet rujukan ⟦sesuaikan dengan format penilaian guru⟧.

| Aspek | Bobot | 4 — Sangat baik | 3 — Baik | 2 — Cukup | 1 — Perlu bimbingan |
|---|:-:|---|---|---|---|
| Persiapan kerja | 10% | Perangkat & berkas siap, backup dibuat dengan jalur benar | Siap, backup ada | Sebagian siap | Belum siap |
| Proses | 40% | Langkah runtut, memeriksa hasil tiap langkah, memakai petunjuk dengan tepat | Runtut dengan sedikit koreksi | Sering mencoba-coba | Bergantung penuh pada bantuan |
| Hasil kerja | 30% | Layanan berfungsi penuh dan terverifikasi | Berfungsi, verifikasi kurang lengkap | Berfungsi sebagian | Belum berfungsi |
| Sikap kerja | 10% | Mandiri, membantu teman, menjaga perangkat | Mandiri, menjaga perangkat | Perlu diingatkan | Mengganggu |
| Waktu | 10% | Selesai sebelum waktu | Tepat waktu | Lewat sedikit | Tidak selesai |

Nilai = Σ (skor ÷ 4 × bobot) × 100.

### Lampiran 4. Glosarium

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

### Lampiran 5. Daftar rujukan

- Jonassen, D. H., & Hung, W. (2006). Learning to troubleshoot: A new theory-based design architecture. *Educational Psychology Review*, *18*(1), 77–114.
- Mulyana, D. (2022). *Jobsheet Simulasi VoIP menggunakan Cisco Packet Tracer 8.0.1* dan *Jobsheet Membangun Server VoIP Menggunakan Asterisk di Debian 9*. SMK Wikrama Bogor. (Dokumen ajar tidak diterbitkan.)
- Yusuf, S. M. (2020). *Latihan Praktik 3: Membangun server VoIP dengan aplikasi*. https://www.simonmurd.com/2020/08/latihan-praktik-3-membangun-server-voip.html
- ⟦ATP dan modul ajar guru SMKN 4 Bandung, bila diizinkan dirujuk⟧
