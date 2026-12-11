# Panduan Jaringan Kelas dan Gladi LogiTrace

**Berlaku untuk:** intervensi XI TKJ 1 SMKN 4 Bandung, mulai ±12 Januari 2027. **Dasar keputusan:** KM-05 (AP khusus tanpa internet) dan KM-04 (mode petunjuk `pregenerated`, kelas tidak membutuhkan internet). **Status:** siap dipakai untuk gladi; hasil gladi dicatat di `master/todo_logitrace_lanjutan.md`.

Panduan ini menggantikan bagian jaringan di `06_PANDUAN_OPERASIONAL_DAN_DEPLOYMENT.md` (yang masih memakai `--reload`, alamat contoh lama, dan rancangan nirkabel).

---

## 1. Gambaran

```
  Ponsel siswa (Wi-Fi)  ))) AP/router khusus ((( Ponsel guru (opsional)
                              │  port WAN: KOSONG (tanpa internet)
                              │  port LAN 1
                              └── kabel ── Laptop server LogiTrace (IP tetap 192.168.50.10)

  Switch lab VoIP + 20 PC + VM Asterisk  ← terpisah; laptop TIDAK dicolokkan ke sini
```

- Semua ponsel dan laptop server berada di satu jaringan **192.168.50.0/24** milik AP khusus.
- Jaringan praktik VoIP (banyak server DHCP di VM) tidak bersentuhan dengan jaringan asesmen, sehingga tidak ada konflik alamat dan lalu lintas tes tidak terganggu praktik.
- Alamat siswa: **http://192.168.50.10:8000/student/** (tercetak di kartu login, beserta QR).
- Dasbor guru di laptop: **http://localhost:8000/teacher/**.

Alamat 192.168.50.x hanya usulan. Bila AP memakai rentang lain, ganti semua contoh di panduan ini dan nilai `LOGITRACE_STUDENT_URL`.

## 2. Kebutuhan

| Barang | Catatan |
|---|---|
| Router/AP Wi-Fi | **Sanggup melayani ≥ 45 perangkat sekaligus.** Pre-test dan post-test dikerjakan 39 siswa bersamaan; banyak router rumahan membatasi ±32 klien nirkabel. Periksa spesifikasi atau uji saat gladi. Dua pita (2,4 dan 5 GHz) lebih baik. |
| Kabel LAN | Laptop ke port LAN AP. Kabel lebih stabil daripada Wi-Fi laptop. |
| Laptop server | Windows, Python 3.11+, paket `requirements.txt` terpasang, baterai penuh + charger. |
| Daya | Terminal listrik untuk AP dan laptop; powerbank/UPS kecil untuk AP bila listrik lab sering padam. |
| Kartu login | 39 kartu tercetak (lihat §6). |

## 3. Pengaturan AP (sekali, sebelum gladi)

1. Reset AP ke pengaturan pabrik, lalu masuk ke halaman admin lewat kabel.
2. **Port WAN tidak dicolok.** Bila ada pilihan mode, gunakan mode *router* (bukan *bridge*/*repeater*).
3. **LAN:** IP AP `192.168.50.1`, mask `255.255.255.0`.
4. **DHCP:** aktif, rentang `192.168.50.100`–`192.168.50.199` (100 alamat), masa sewa 2–4 jam. Alamat `.10` (laptop) berada di luar rentang.
5. **Wi-Fi:** SSID mis. `LogiTrace-TKJ1`, keamanan WPA2-PSK (AES), sandi 8+ karakter. Sandi ditulis di papan saat kelas; **jangan** dicatat di repo.
6. **Kanal:** pilih kanal tetap (2,4 GHz: 1, 6, atau 11) yang paling sepi dari Wi-Fi sekolah; lebar kanal 20 MHz di 2,4 GHz.
7. Matikan WPS. Biarkan *AP isolation/client isolation* **mati**. Isolasi biasanya hanya menghalangi antar-perangkat nirkabel dan laptop yang memakai kabel tetap terjangkau, tetapi tetap periksa saat gladi (§7, langkah 3).
8. Simpan, catat merek/model AP dan batas klien di to-do.

## 4. Pengaturan laptop server (sekali, PowerShell **sebagai Administrator**)

Ganti `"Ethernet"` dengan nama adaptor kabel (lihat `Get-NetAdapter`).

```powershell
New-NetIPAddress -InterfaceAlias "Ethernet" -IPAddress 192.168.50.10 -PrefixLength 24
```

```powershell
Set-NetConnectionProfile -InterfaceAlias "Ethernet" -NetworkCategory Private
```

```powershell
New-NetFirewallRule -DisplayName "LogiTrace 8000" -Direction Inbound -Protocol TCP -LocalPort 8000 -Action Allow -Profile Private
```

```powershell
powercfg /change standby-timeout-ac 0
```

- Gateway sengaja dikosongkan: laptop tidak memerlukan internet di kelas.
- Jaringan tanpa gateway sering dianggap *Public* oleh Windows; perintah kedua memaksanya *Private* agar aturan firewall berlaku. `tools/cek_kesiapan.py` memeriksa hal ini.
- Perintah terakhir mencegah laptop tidur saat dicolok listrik.
- Selama kelas, Wi-Fi laptop boleh dimatikan agar lalu lintas tidak salah jalur.

Di `apps/logitrace/.env` (tidak ikut ke repo):

```
LOGITRACE_BANK=voip
LOGITRACE_HINT_MODE=pregenerated
LOGITRACE_STUDENT_URL=http://192.168.50.10:8000/student/
LOGITRACE_RESEARCHER_CONTACT=<kontak yang boleh dilihat siswa>
```

## 5. Basis data penelitian

Basis data pengembangan (`logitrace.db`) berisi akun dan jawaban uji coba. **Sebelum mencetak kartu**, mulai basis data penelitian yang bersih:

1. Hentikan server. Ubah nama `apps/logitrace/logitrace.db` menjadi `logitrace_pengembangan.db` (jangan dihapus).
2. Jalankan server sekali (§8). Server membuat `logitrace.db` baru berisi 39 akun `std_01`–`std_39`, bank VoIP 108 butir, dan satu sesi latihan.
3. Di dasbor guru, pastikan sesi aktif berjudul materi VoIP; ganti judul atau buat sesi baru bila perlu.
4. Sejak titik ini, gladi **tidak** dilakukan pada basis data ini (lihat §7).

## 6. Kartu login

1. Cetak kartu dari dasbor guru: **Kelola → Kartu → Cetak semua**. PIN dibuat saat halaman kartu dibuka; mencetak ulang membuat PIN baru dan kartu lama tidak berlaku.
2. Pustaka QR sudah dibundel lokal (`/assets/qrcode.js`), sehingga pencetakan kartu dan QR tetap bekerja luring tanpa internet; pastikan `LOGITRACE_STUDENT_URL` sudah disetel di `.env` agar alamat di kartu sesuai dengan IP tetap laptop server.
3. Simpan kartu di amplop per siswa. Kartu memuat kode anonim dan PIN, tanpa nama; daftar pasangan nama–kode disimpan guru di luar aplikasi.

## 7. Gladi (sebelum libur Desember)

Gladi memakai **salinan** basis data penelitian, supaya persetujuan, jawaban kuis, dan tes uji tidak bercampur dengan data penelitian:

```powershell
cd C:\kuliah\semester_7\skripsi\apps\logitrace; python tools\cadangkan_db.py --out-dir gladi
```

Lalu jalankan server pada salinan itu (ganti nama berkas sesuai keluaran perintah di atas):

```powershell
cd C:\kuliah\semester_7\skripsi\apps\logitrace; $env:LOGITRACE_DB_URL = "sqlite+aiosqlite:///C:/kuliah/semester_7/skripsi/apps/logitrace/gladi/logitrace_YYYYMMDD_HHMMSS.db"; python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --workers 1
```

PIN pada kartu tetap berlaku karena salinan berisi PIN yang sama. Setelah gladi, folder `gladi/` boleh dihapus.

| No | Langkah | Kriteria lulus | Hasil |
|:-:|---|---|---|
| 1 | Laptop menyala dengan kabel ke AP; `python tools\cek_kesiapan.py` | Tidak ada baris GAGAL | |
| 2 | Satu ponsel terhubung SSID, buka alamat siswa | Halaman login tampil | |
| 3 | Dua ponsel membuka halaman bersamaan (cek isolasi klien) | Keduanya tampil | |
| 4 | Ponsel sebanyak mungkin (target 39) tersambung bersamaan; catat jumlah yang berhasil | Semua dapat alamat 192.168.50.x dan halaman tampil | |
| 5 | Login dengan kartu (kode + PIN + kode kelas di proyektor) | Masuk ke halaman persetujuan | |
| 6 | Setujui persetujuan, kerjakan 1 putaran kuis (≥ 7 butir) dan buka petunjuk level 1–3 | Petunjuk tampil < 1 detik, tanpa internet | |
| 7 | Guru membuka tes awal uji; 5+ siswa mengerjakan beberapa butir; guru menutup tes | Hitung mundur berjalan, CSV dapat diunduh | |
| 8 | Dasbor guru selama langkah 6–7 | Siswa tampil, panel "Bantu sekarang" terisi | |
| 9 | Matikan layar satu ponsel 10 detik, nyalakan lagi | Kembali ke soal yang sama; tercatat "keluar aplikasi" | |
| 10 | Cabut listrik AP 1 menit lalu pasang lagi | Ponsel tersambung ulang, siswa lanjut tanpa kehilangan jawaban | |
| 11 | `python tools\cadangkan_db.py` | Berkas cadangan dibuat, integritas "ok" | |

Catat merek AP, jumlah ponsel yang berhasil bersamaan, dan masalah yang muncul di to-do.

## 8. Hari pelaksanaan

1. Pasang AP dan laptop (kabel), nyalakan, matikan Wi-Fi laptop.
2. Klik dua kali `apps\logitrace\jalankan_kelas.bat`. Jendela menampilkan hasil cek kesiapan lalu menjalankan server. **Jangan menutup jendela ini selama kelas.**
3. Buka dasbor guru di laptop, tampilkan kode kelas di proyektor.
4. Tulis SSID dan sandi Wi-Fi di papan. Minta siswa:
   - menyambung ke SSID kelas,
   - **mematikan data seluler** (ponsel tidak berpindah jalur saat Wi-Fi tanpa internet; juga mencegah membuka sumber lain saat tes),
   - memilih "Tetap sambungkan" bila muncul pesan "Wi-Fi tidak memiliki akses internet",
   - membuka alamat di kartu (atau memindai QR).
5. Server harus berjalan sebagai **satu proses tanpa `--reload`** (perintah di `.bat` sudah demikian).

## 9. Setelah setiap pertemuan

```powershell
cd C:\kuliah\semester_7\skripsi\apps\logitrace; python tools\cadangkan_db.py
```

- Salin berkas di `apps/logitrace/backups/` ke flashdisk. Folder ini tidak ikut ke repo.
- Setelah tes awal/akhir: unduh CSV dari panel "Tes awal & tes akhir" dan simpan bersama cadangan.

## 10. Masalah umum

| Gejala | Penyebab yang mungkin | Tindakan |
|---|---|---|
| Halaman tidak terbuka di ponsel | Belum di SSID kelas; data seluler aktif; alamat diketik `https://` | Periksa SSID, matikan data seluler, ketik persis `http://192.168.50.10:8000/student/` |
| Tidak ada ponsel yang bisa membuka | Firewall atau profil jaringan *Public*; server belum jalan | Jalankan `cek_kesiapan.py`; ulangi §4 |
| Sebagian ponsel tidak mendapat Wi-Fi | Batas klien AP tercapai | Matikan Wi-Fi perangkat lain yang tidak perlu; gunakan AP kedua dengan SSID sama dan rentang DHCP berbeda |
| "Kode kelas salah" | Kode di proyektor sudah diganti | Baca ulang kode di dasbor |
| "Akunmu dibuka di perangkat lain" | Kartu dipakai di dua ponsel | Pastikan siswa memakai kartunya sendiri; guru dapat mengeluarkan perangkat di tab Kartu |
| Laptop tidur, semua terputus | Pengaturan daya | `powercfg /change standby-timeout-ac 0`, colok charger |

## 11. Bukti kapasitas server (uji beban)

`tools/uji_beban.py` menjalankan aplikasi dan SQLite pada basis data sementara, tanpa jaringan: 39 siswa mengerjakan tes awal bersamaan dan 20 siswa Zona B mengerjakan kuis, sementara dasbor guru memuat ulang setiap detik. Hasil 6 Desember 2026 (laptop peneliti; berkas `evals/results/uji_beban_20261206_1709/1710/1712.json`):

| Kondisi | Permintaan gagal | p95 tes: kirim jawaban | p95 kuis: kirim jawaban | Keterangan |
|---|:-:|:-:|:-:|---|
| Sebelum perbaikan, tempo ekstrem (jeda ≤ 0,3 s) | 9 dari 1.515 ("database is locked") | 1,96 s | 2,51 s | Ditemukan oleh uji ini |
| Setelah WAL + `busy_timeout`, tempo ekstrem | 0 | 0,81 s | 1,36 s | Beban jauh di atas kelas nyata |
| Setelah perbaikan, tempo dekat kelas (jeda ≤ 3 s) | 0 | 0,07 s | 0,53 s | Siswa nyata menjawab ±1 butir per 60–90 s |

Perbaikan yang diterapkan: SQLite memakai mode WAL dan menunggu kunci tulis hingga 30 detik (`backend/app/db/database.py`). Konsekuensinya, salinan basis data harus dibuat dengan `tools/cadangkan_db.py`, bukan dengan menyalin berkas `.db` saja. Uji beban tidak mengukur Wi-Fi; kapasitas jaringan dibuktikan pada gladi (§7, langkah 4).
