# Rancangan Cakupan Materi & Kerangka Modul Ajar — VoIP (Draf v1)

**Status:** draf untuk didiskusikan dengan guru (Bapak Yofi Fikri Islami Anshary, S.Pd.) dan dosen pembimbing. Belum divalidasi.
**Diperbarui:** 19 Nov 2026 — menambahkan dua jobsheet rujukan (bagian 7).
**Dasar:**
- Observasi 18 Nov 2026 (`studi_pendahuluan_tkj/hasil_observasi_smkn4_2026-11-18.md`) dan keterangan guru.
- Jobsheet *Simulasi VoIP menggunakan Cisco Packet Tracer 8.0.1* dan *Membangun Server VoIP Menggunakan Asterisk di Debian 9* (Dede Mulyana, SMK Wikrama Bogor, TKJ kelas XI, 2022/2023; salinan dan hasil konversi PDF/markdown di `rujukan/`). **Konfirmasi:** apakah guru SMKN 4 memakai jobsheet ini apa adanya, atau hanya sebagai rujukan?
  - Keduanya ditulis untuk **Kurikulum 2013**, mapel AIJ (Administrasi Infrastruktur Jaringan): simulasi mengacu KD 4.3; Asterisk mengacu KD 4.7, 4.10, 4.11, 4.12 (konsep protokol softswitch, ekstensi & dial plan, instalasi server SIP, menyajikan hasil konfigurasi). Untuk Kurikulum Merdeka, KD ini perlu dipetakan ulang ke TP di ATP guru.
  - Pengalamatan di jobsheet Asterisk: server Debian 11.12.13.1/24 (sekaligus gateway dan DNS, domain `voip.com`, interface `ens33`), PC host + Zoiper 11.12.13.2/24, IP phone mendapat alamat dari DHCP server Debian. Simulasi: router 2811 10.11.12.1/24 sebagai gateway, DHCP, dan server telephony.
- [Latihan Praktik 3: Membangun server VoIP dengan aplikasi](https://www.simonmurd.com/2020/08/latihan-praktik-3-membangun-server-voip.html) (S. M. Yusuf, 2020) — rujukan topik PBX, SIP, dial plan, kode respons.

> **Prinsip:** media menyesuaikan pembelajaran. Urutan kerja: ATP & modul ajar VoIP guru → cakupan KC → modul ajar penelitian → bank soal & petunjuk LogiTrace.

---

## 1. Keputusan & alasan

- **Materi intervensi: VoIP** (Elemen Teknologi Jaringan Kabel dan Nirkabel, **TP 2.3** *Menerapkan instalasi dan konfigurasi layanan Voice over IP*).
- Alasan: materi nirkabel sudah selesai diajarkan; semester depan kelas XI TKJ 1 masuk VoIP selama **4–5 pertemuan**.
- Bank soal nirkabel tidak dibuang: dipakai untuk artikel kelayakan teknis dan sebagai contoh struktur.

## 2. Kondisi lapangan yang menjadi batasan desain

| Aspek | Data | Sumber |
|---|---|---|
| Siswa | 39 terdaftar (L 35 / P 4) | Logbook, dikonfirmasi 18 Nov |
| PC praktik | 20 tersedia → ±20 siswa di Zona A = 1 PC : 1 siswa | Peneliti, 19 Nov |
| Perangkat VoIP | 14 IP phone Yealink · 1 converter/ATA Grandstream + 1 telepon analog · softphone · server SIP di VM | Guru, 18 Nov |
| Waktu | 3 JP per pertemuan (±135 menit), 1 pertemuan per minggu — **konfirmasi** | Observasi 13.00–15.15 |
| Ponsel | Semua siswa membawa; boleh dipakai bila diminta guru | Observasi |
| Jaringan | Wi-Fi lab lancar, internet stabil; server lokal di laptop peneliti diizinkan | Observasi |
| KKM | 78; KKTP mengikuti TP di ATP | Guru |
| Peran | Peneliti menjadi *roving teacher* | Observasi |
| Permintaan guru | Fitur anti-curang: token, waktu per soal, kunci layar | Guru |

## 3. Draf Knowledge Components VoIP (untuk ditandai guru)

Disusun dari keterangan guru dan isi kedua jobsheet. **Guru diminta menandai Wajib / Opsional / Tidak diajarkan.**

| Kode | KC (draf) | Isi pokok | Sumber utama | W | O | T |
|:-:|---|---|---|:-:|:-:|:-:|
| V01 | Konsep & komponen VoIP | PBX/IP-PBX, server softswitch, IP phone, softphone, ATA/converter, telepon analog | Guru, rujukan web | ☐ | ☐ | ☐ |
| V02 | Protokol pensinyalan | SIP: registrar, metode REGISTER/INVITE/ACK/BYE, kode respons 1xx–6xx; **beda SIP (Asterisk) dan SCCP (Cisco, port 2000)** | Jobsheet Asterisk & simulasi | ☐ | ☐ | ☐ |
| V03 | Jaringan untuk VoIP | Alamat IP statis server, DHCP untuk IP phone, gateway, *bridge* VM ke NIC, uji `ping` (jembatan dari materi ICMP) | Kedua jobsheet | ☐ | ☐ | ☐ |
| V04 | Simulasi VoIP Cisco | Packet Tracer: router 2811 `telephony-service`, `ephone-dn`, DHCP pool + `option 150`, `switchport voice vlan` di switch 2960, IP phone 7960 | Jobsheet simulasi | ☐ | ☐ | ☐ |
| V05 | Instalasi server softswitch | VM (VMware, adapter Bridge), instalasi Debian 9 mode teks, IP statis, `isc-dhcp-server`, paket `asterisk` | Jobsheet Asterisk | ☐ | ☐ | ☐ |
| V06 | Ekstensi & dial plan | `sip.conf` (extension, `username`, `secret`, `context`), `extensions.conf` (`exten => …,1,Dial(SIP/…)`), restart/reload layanan | Jobsheet Asterisk | ☐ | ☐ | ☐ |
| V07 | Registrasi klien | Zoiper5 di PC; IP phone Yealink T19 E2 (menu Account: User Name, Password, SIP Server, status *Registered*); ATA Grandstream + telepon analog | Jobsheet Asterisk, guru | ☐ | ☐ | ☐ |
| V08 | Kualitas layanan suara | Codec, bandwidth, latency, jitter, packet loss (guru memakai WinMTR) | Guru | ☐ | ☐ | ☐ |
| V09 | Troubleshooting registrasi & panggilan | Gagal dapat IP, gagal registrasi, panggilan tidak tersambung, suara satu arah (bagian 3a) | Kedua jobsheet, guru | ☐ | ☐ | ☐ |

**Draf graf prasyarat (induk → anak):** V01 → V02 · V01 → V03 · V03 → V04 · V02 → V04 · V03 → V05 · V05 → V06 · V02 → V06 · V06 → V07 · V03 → V07 · V07 → V08 · V04 → V09 · V07 → V09 · V08 → V09

### 3a. Bahan kasus troubleshooting dari langkah jobsheet

Setiap langkah jobsheet punya titik gagal yang realistis. Ini bahan utama soal fase Jonassen dan skenario gangguan di Zona A.

| Gejala | Kemungkinan penyebab (dari langkah jobsheet) | Fase yang dilatih |
|---|---|---|
| IP phone tidak mendapat alamat IP | `isc-dhcp-server` tidak berjalan / interface belum dideklarasikan; VM masih NAT, bukan Bridge; vmnet0 ter-*bridge* ke NIC yang salah; salah port (bukan INTERNET) | Pengenalan gejala, konstruksi ruang masalah |
| IP phone dapat IP, status tidak *Registered* | Alamat SIP Server salah; User Name/Password tidak sama dengan `username`/`secret` di `sip.conf`; Asterisk belum direstart setelah `sip.conf` diubah | Perumusan & pengujian hipotesis |
| Terdaftar, tetapi panggilan gagal | Extension tujuan tidak ada di `extensions.conf`; `context` di `sip.conf` tidak cocok dengan konteks di `extensions.conf` | Pengujian hipotesis |
| Zoiper tidak menemukan akun | Server tidak terjangkau dari PC host (beda subnet, *bridge* salah) | Konstruksi ruang masalah |
| Simulasi: IP phone 7960 tidak muncul nomor | `telephony-service`/`ephone-dn` belum dibuat; `option 150` tidak menunjuk ke router; voice VLAN belum diset; power adapter belum dipasang | Pengenalan gejala, tindakan korektif |
| Suara satu arah / terputus | Jalur media (RTP) terblokir, kualitas jaringan buruk | Perumusan hipotesis, verifikasi |
| DHCP gagal berjalan setelah restart | `INTERFACESv4="ens33"` belum diisi di `/etc/default/isc-dhcp-server`; nama interface tidak sesuai | Pengujian hipotesis |
| Konfigurasi rusak dan "backup" tidak ditemukan | Backup tersimpan di `/` karena tujuan `cp` tidak ditulis lengkap | Tindakan korektif |

Perintah dan isi berkas konfigurasi lengkap dari kedua jobsheet ditranskripsi di `rujukan/transkripsi_perintah_jobsheet.md`.

## 4. Kerangka modul ajar (draf, 4 pertemuan + pre/post-test)

Model *Station Rotation*: separuh kelas (±20 siswa) di tiap zona, bertukar di tengah pertemuan.

| Pertemuan | Fokus (KC) | Zona A — praktik (20 PC, 14 IP phone, 1 ATA) | Zona B — asesmen adaptif LogiTrace (ponsel) |
|:-:|---|---|---|
| 0 (awal P1) | — | Pre-test troubleshooting VoIP (individu) | — |
| 1 | V01–V04 | Jobsheet simulasi: topologi Packet Tracer, router 2811, DHCP, `telephony-service`, uji panggilan | Konsep VoIP, SIP vs SCCP, jaringan untuk VoIP |
| 2 | V05 | Jobsheet Asterisk bagian VM + Debian + DHCP. **Usul:** sediakan VM Debian yang sudah terinstal agar waktu tidak habis untuk instalasi OS | Instalasi server softswitch, DHCP |
| 3 | V06–V07 | `sip.conf`, `extensions.conf`, Zoiper5, Yealink T19 E2, uji panggilan IP phone ↔ Zoiper; ATA + telepon analog | Ekstensi, dial plan, registrasi |
| 4 | V08–V09 | Skenario gangguan yang disiapkan (bagian 3a), ukur kualitas dengan WinMTR | Troubleshooting + ringkasan kelas & rekomendasi tutor sebaya |
| akhir P4 / P5 | — | Post-test troubleshooting VoIP (form paralel) | — |

Kedua jobsheet mencantumkan estimasi 1 jam. Instalasi Debian 9 biasanya jauh lebih lama dari itu, sehingga pembagian P2–P3 perlu dicek bersama guru.

## 5. Dampak ke komponen penelitian lain

| Komponen | Perubahan |
|---|---|
| Bank soal LogiTrace | Bank baru untuk KC VoIP; target ramping ±3 butir per indikator; two-tier hanya untuk butir C3–C5. Miskonsepsi pada bagian 6 menjadi bahan pengecoh |
| Petunjuk | Dibangkitkan di muka per indikator (L1, L3) dan per butir (L2), lalu ditinjau guru |
| Pre/post-test | Instrumen troubleshooting nirkabel diganti instrumen troubleshooting VoIP (5 fase Jonassen, form A/B), memakai kasus bagian 3a |
| **Variabel kontrol NEDV** | VoIP sebelumnya materi kontrol; sekarang materi utama. **Pilih pengganti**, mis. fiber optik (TP 2.4/2.5), bila memang tidak diajarkan selama periode penelitian |
| Fitur aplikasi | Token sesi, batas waktu per soal, satu soal per layar, log keluar layar penuh/pindah tab. **Kunci layar sungguhan tidak bisa dijamin di aplikasi web**; mode ketat untuk pre/post-test, mode latihan untuk asesmen adaptif |
| Jumlah siswa | 39 (sistem, proposal, dan naskah masih 34) |
| Penilaian praktik | Kedua jobsheet memakai bobot: persiapan 10%, proses 40%, hasil 30%, sikap 10%, waktu 10% — bisa dipakai untuk Zona A bila guru setuju |

## 6. Koreksi teknis pada jobsheet (perlu diluruskan di modul ajar)

Beberapa keterangan di jobsheet simulasi keliru. Kalau dipakai apa adanya, siswa akan mempelajari miskonsepsi. Mohon diperiksa bersama guru:

| Keterangan di jobsheet | Yang tepat |
|---|---|
| `option 150 ip 10.11.12.1` = "jumlah maksimal IP yang bisa dibagikan adalah 150" | Opsi DHCP 150 memberi tahu IP phone Cisco **alamat server TFTP** tempat mengambil konfigurasinya. Tidak terkait jumlah alamat |
| `max-dn 5` = "maksimal jumlah number dalam setiap account adalah 5 karakter" | Jumlah maksimum **directory number** (nomor/saluran) yang boleh dibuat, bukan panjang digit |
| `sw voice vlan 1` = "seting mode akses port menjadi vlan 1" | Menetapkan **VLAN suara** pada port akses untuk lalu lintas IP phone |
| `ip source-address … port 2000` (dijelaskan sebagai port layanan telephony) | Benar sebagai port, tetapi perlu ditegaskan bahwa port 2000 adalah **SCCP (Skinny)**, protokol Cisco — berbeda dari **SIP** yang dipakai Asterisk di jobsheet kedua |

Catatan versi: Debian 9 sudah berakhir masa dukungannya, dan modul `chan_sip` (`sip.conf`) sudah usang di versi Asterisk baru (diganti `pjsip.conf`). Untuk lab luring dengan DVD Debian 9 ini masih bisa berjalan, tetapi sebutkan di modul ajar bahwa konfigurasi modern memakai PJSIP.

## 7. Pertanyaan untuk guru (kunjungan berikutnya)

1. Apakah kedua jobsheet SMK Wikrama ini dipakai di SMKN 4, dan apakah ada jobsheet/LKPD VoIP buatan guru sendiri?
2. ATP dan modul ajar untuk TP 2.3 VoIP — boleh disalin?
3. Server SIP di VM lab: Asterisk di Debian 9 seperti jobsheet, atau yang lain? Apakah VM sudah tersedia terinstal?
4. Apakah Packet Tracer (simulasi) dan ATA Grandstream + telepon analog termasuk materi?
5. Urutan dan jumlah pasti pertemuan (4 atau 5), tanggal mulai, serta libur/UAS/PKL yang memotong jadwal.
6. Penandaan KC V01–V09 (Wajib/Opsional/Tidak) dan materi VoIP lain yang belum ada di daftar.
7. Materi apa yang **tidak** diajarkan selama periode penelitian (untuk variabel kontrol)?
8. Kesediaan menjadi validator soal dan petunjuk; guru TKJ lain sebagai validator kedua?
9. Durasi JP (40 atau 45 menit) dan hari pelajaran XI TKJ 1.
