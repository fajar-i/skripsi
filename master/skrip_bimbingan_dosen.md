# Skrip Bimbingan Dosen Pembimbing (Penjelasan Lengkap dari Awal)

> **Asumsi:** Dosen pembimbing lupa seluruh detail penelitian sebelumnya.  
> **Durasi baca/paparan:** ±7–10 menit (bisa dipotong per bagian bila dosen langsung bertanya).  
> **Berkas yang disiapkan untuk ditunjukkan:** `master/proposal_skripsi_bab_1_2_3_revisi_voip.docx`, `master/todo_logitrace_lanjutan.md`, dan contoh lembar validasi (`lembar_validasi_pakar_voip.xlsx`, `lembar_validasi_ahli_media_lori.xlsx`, `lembar_validasi_ahli_materi_voip.xlsx`).

---

## 1. Pembukaan & Latar Belakang Masalah (±1 menit)

> "Selamat pagi/siang Pak/Bu. Izin melaporkan perkembangan skripsi saya sekaligus menyegarkan kembali gambaran utuhnya dari awal, agar Bapak/Ibu bisa melihat posisi sekarang dan memberi arahan pada beberapa keputusan yang masih terbuka.
>
> Secara garis besar, penelitian saya berjudul sementara tentang pengembangan aplikasi web evaluasi formatif adaptif bernama **LogiTrace** dalam pembelajaran **Station Rotation** untuk melatih **penalaran troubleshooting (berpikir logis)** siswa SMK TKJ.
>
> Lokasi penelitiannya di **SMKN 4 Bandung, kelas XI TKJ 1** — total **39 siswa** (sensus satu kelas). Dari studi pendahuluan, wawancara guru mitra (Pak Yofi), dan observasi kelas pada 18 November kemarin, ada dua masalah nyata di lab:
> 1. **Rasio komputer 1:2** — hanya ada **20 PC untuk 39 siswa**, sehingga siswa bekerja berpasangan dan muncul *dominant-passive pair* (yang paham memegang keyboard, pasangannya hanya menonton).
> 2. **Pola pencarian bantuan** — saat praktik macet, siswa langsung memanggil guru untuk hal yang sebenarnya sudah ada di jobsheet, sehingga waktu guru habis berkeliling dan siswa jarang melatih diagnosis mandiri.
>
> Solusi yang saya rancang adalah **Station Rotation dua zona** dalam satu ruang lab: kelas dibagi dua (20 dan 19 siswa). **Zona A** praktik langsung di PC dengan rasio ideal **1 PC : 1 siswa**, sementara **Zona B** mengerjakan asesmen adaptif mandiri lewat **LogiTrace di ponsel** dengan bantuan petunjuk bertahap, dan guru berperan sebagai *roving teacher* yang dibantu dasbor real-time."

---

## 2. Materi Intervensi & Konstruk yang Diukur (±1 menit)

> "Untuk materi intervensi, sesuai kesepakatan dengan guru mitra dan jadwal semester genap, materi yang dipakai adalah **Layanan Voice over IP (VoIP) — TP 2.3**, yang akan mulai diajarkan sekitar **12 Januari 2027** selama **4–5 pertemuan** (@ 3 JP / ±135 menit). Materi VoIP ini pas sekali karena menuntut diagnosis berlapis: jaringan dulu, lalu registrasi, baru panggilan.
>
> Untuk konstruk berpikir logisnya, pada rancangan awal saya sempat merencanakan adaptasi TOLT. Namun karena TOLT berbasis eksperimen sains abstrak (bandul, kelereng) yang kurang autentik untuk konfigurasi layanan jaringan SMK, konstruknya saya ganti ke **lima fase penalaran troubleshooting Jonassen & Hung (2006)** — yang memandang troubleshooting sebagai **penalaran kausal berbasis model mental sistem**, sekaligus cocok 1-ke-1 dengan alur diagnosis VoIP yang berlapis:
> 1. **Identifikasi gejala (*Symptom Recognition*):** membedakan klien tanpa IP, gagal *register* (`401/403`), dan terdaftar tapi gagal telepon (`404`),
> 2. **Konstruksi ruang masalah (*Problem Space Construction*):** membatasi lapisan bermasalah (jaringan, registrasi, atau panggilan) agar tidak asal ubah konfigurasi,
> 3. **Perumusan hipotesis gangguan (*Fault Hypothesis Generation*):** menduga akar penyebab secara kausal (mis. `context` tidak cocok, VM masih NAT, belum *reload*),
> 4. **Pengujian & evaluasi hipotesis (*Hypothesis Testing & Evaluation*):** memilih pengamatan pembeda (`sip show peers`, `dialplan show`, `WinMTR`), dan
> 5. **Tindakan korektif & verifikasi (*Corrective Action & Verification*):** memperbaiki penyebab lalu memverifikasi panggilan dua arah.
>
> Dengan pembagian 5 fase ini (masing-masing 4 butir *two-tier* di tes A/B), saya juga bisa memetakan **di fase mana siswa paling lemah** (bukan sekadar skor total). Seluruh materi TP 2.3 saya dekomposisi menjadi **9 Knowledge Components (KC)**, **27 indikator kompetensi** (dipetakan ke level Bloom C1–C5 dan 5 fase Jonassen), dan **108 butir soal formatif kontekstual** (4 butir per indikator)."

---

## 3. Cara Kerja Sistem LogiTrace: Kenapa Bukan DKT & Bagaimana RAG-nya (±1,5 menit)

> "Bagian ini penting saya luruskan, Pak/Bu. Pada proposal awal, judul sempat menyebut *Deep Knowledge Tracing (DKT)*. Namun dari hasil SLR saya terhadap 21 artikel Scopus, DKT konvensional butuh ratusan ribu data interaksi. Dengan hanya **39 siswa** dan tidak ada dataset publik untuk VoIP SMK, melatih DKT pasti *overfitting*.
>
> Karena itu, LogiTrace menggunakan pendekatan **Training-Free Knowledge Tracing**: kebutuhan data digeser dari korpus perilaku siswa ke **korpus konten kurikulum**. Arsitekturnya terdiri atas dua bagian utama:
>
> **Pertama, mesin pelacakan penguasaan yang deterministik (< 10 ms):**
> - Setiap siswa mengerjakan **6 butir kalibrasi hanya sekali per siswa lintas sesi** (tanpa kalibrasi ulang dan tanpa pengulangan butir antar-pertemuan), lalu penguasaan tiap KC ($m$) diperbarui dengan aturan matematis yang transparan dan bisa diaudit dari log *append-only* di SQLite.
> - Sistem memilih butir berikutnya pada pita peluang benar **0,60–0,85** (ZPD) sambil mengikuti graf prasyarat (DAG), dengan **mode relaksasi terkendali** bila kandidat ketat kosong (rasionya dicatat dalam *treatment fidelity*).
> - Untuk menjaga kualitas data, saya menambahkan dua penanda: **tebakan cepat (Response-Time Effort)** berdasarkan waktu baca server — jawaban asal klik tidak mengubah estimasi penguasaan — dan **pencatatan keluar aplikasi**, keduanya tampil di dasbor guru.
>
> **Kedua, pipeline RAG di muka dengan DeepSeek (KM-04):**
> - Basis pengetahuan kurikulum (**96 potongan**: KC, indikator, miskonsepsi, kartu gejala, jobsheet) diindeks memakai **BM25** (ringan, tanpa pgvector/Redis).
> - Sebelum kelas dimulai, pipeline mengambil konteks lewat BM25 lalu memanggil **DeepSeek (`deepseek-chat`)** untuk membangkitkan **108 label butir** dan **324 petunjuk Sokratik** (3 tingkat per butir).
> - Seluruh petunjuk melewati **pemeriksa kebocoran jawaban (*leakage guard*)** dan **telaah guru** sebelum dipakai.
> - Saat kelas berlangsung, aplikasi berjalan **100% luring dalam mode `pregenerated` (< 50 ms)** melalui **Access Point khusus tanpa internet** yang terpisah dari switch praktik VoIP (**KM-05**). Jadi aman dari gangguan internet, tidak bentrok dengan 20 VM DHCP Asterisk, dan **opsi jawaban, kunci, maupun data siswa tidak pernah dikirim ke DeepSeek**."

---

## 4. Desain Penelitian & Keputusan Metodologis Penting (KM-01–KM-07) (±2 menit)

> "Desain penelitiannya adalah **pra-eksperimen satu kelompok pretest–posttest** (sensus 39 siswa, daya uji 80% untuk beda berpasangan $d_z \approx 0{,}46$ dan korelasi dosis-respons $r \ge 0{,}436$). Karena tidak ada kelas kontrol luar, saya memasang **enam kontrol internal**, termasuk **4 butir kontrol NEDV** (materi Fiber Optik TP 2.4–2.5 yang tidak diajarkan selama intervensi) dan **analisis dosis-respons non-sirkular** (paparan perilaku sah terkontrol *pre-test*, tanpa mencampur $m$ akhir) untuk menguji apakah keterlibatan di LogiTrace berkorelasi dengan capaian di luar efek 1 PC : 1 siswa.
>
> Mengikuti arahan Bapak/Ibu agar semua instrumen selesai dan valid sebelum 12 Januari, ada **empat keputusan metodologis utama** yang saya dokumentasikan secara tertulis di `catatan_keputusan_metodologis.md` dan sudah saya selaraskan ke Bab 3 proposal:
>
> 1. **Tes pre-test dan post-test tidak bersilang (KM-01):** Tes terdiri atas **20 butir target dua tingkat** (skor 0/1/2, maks 40) + **4 butir NEDV** (maks 8) = 24 butir per bentuk. Seluruh 39 siswa mengerjakan **Bentuk A di pre-test** dan **Bentuk B di post-test**. Alasannya, jika bersilang, tiap bentuk hanya dikerjakan ±19 siswa sehingga analisis butir tidak stabil. Kesetaraan pasangan A–B dikendalikan lewat kisi-kisi paralel dan **lembar telaah kesetaraan** oleh penelaah, dan risikonya saya tulis terbuka di keterbatasan.
> 2. **Tanpa uji coba butir terpisah; analisis butir dibekukan dari pre-test (KM-02 & KM-07):** Karena kalender sekolah tidak cukup untuk uji coba di kelas lain sebelum Januari, validitas sebelum intervensi dijamin lewat **validitas isi Aiken's V ≥ 0,70 oleh 2 penelaah — 1 dosen ahli (`P1`) dan 1 guru kejuruan TKJ mitra (`P2`, sesuai ketetapan bimbingan Poin 2; nilai diskret $n=2$ dilaporkan deskriptif beserta kesepakatan $\ge 3$, KM-03)**. Lalu analisis butir empiris dijalankan **hanya pada data pre-test Bentuk A ($n = 39$)** memakai skrip Python yang **sudah saya bekukan lewat commit & tag Git (`aturan-analisis-butir-beku`)** beserta hash SHA-256. Statistik post-test tetap dilaporkan, tapi **tidak pernah dipakai menggugurkan butir** agar bebas bias analisis.
> 3. **Evaluasi komprehensif 6 jalur (E1–E6):**
>    - **E1:** Validitas isi (Aiken's V ≥ 0,70) & kesepakatan label RAG vs pakar (Cohen's $\kappa \ge 0{,}60$).
>    - **E2:** Mutu 324 petunjuk RAG (telaah penuh guru mitra + subsampel berstrata **54 petunjuk** oleh dosen ahli `D1` via `evals/e2_hint_quality.py`, target `ICC(2,1) ≥ 0,70`).
>    - **E3:** Akurasi prediksi pasca-kalibrasi (seluruh interaksi adaptif non-RTE lintas sesi + irisan butir 7–20 / maks. 546 vs **4 baseline** incl. *BKT prior standar*; *cluster bootstrap* & uji level siswa + McNemar pelengkap).
>    - **E4:** Reproduktifitas pipeline RAG DeepSeek (`temperature = 0`) & efektivitas guard.
>    - **E5:** Kelayakan teknis (latensi, uji beban) & kepraktisan siswa (**SUS** tertanam di aplikasi setelah post-test, target ≥ 68) + wawancara guru.
>    - **E6:** Dampak belajar (*Aggregate & Safe N-Gain*, $d_z$, profil 5 fase Jonassen via RM-ANOVA proporsi gain, dosis-respons parsial non-sirkular, kontrol NEDV).
> 4. **Persetujuan partisipasi elektronik (KM-06 — ditetapkan cukup dengan izin kampus & sekolah):** Saat pertama login, siswa wajib membaca dan mencentang halaman syarat & ketentuan di aplikasi (tujuan, data yang dicatat, pemrosesan teks soal oleh DeepSeek tanpa data siswa, hak menolak/mundur tanpa akibat nilai). Waktu persetujuan tercatat di DB; siswa yang menolak tetap belajar dengan LKPD tanpa pencatatan data. Pada bimbingan (Poin 4), pembimbing menetapkan izin resmi kampus dan sekolah beserta *assent* aplikasi memadai tanpa surat *opt-out* wali, sembari saya catat secara jujur di keterbatasan Bab 3 bahwa UU PDP memperlakukan usia di bawah 18 tahun sebagai anak."

---

## 5. Status Progres Saat Ini — Apa yang Sudah Selesai (±1 menit)

> "Untuk progres saat ini, seluruh pengembangan aplikasi dan penyusunan instrumen dasar sudah selesai dan sudah saya *merge* ke repositori utama:
> - **Aplikasi LogiTrace siap lapangan:** mode kuis adaptif (lintas sesi tanpa kalibrasi ulang + histeresis mingguan & relaksasi penghalang progresif), mode tes pre/post, halaman persetujuan, 39 akun + kartu login, SUS & angket 3 butir di aplikasi, SQLite mode WAL, bundel aset luring, skrip analisis **E2 (`e2_hint_quality.py`), E3, E6, & simulasi BKT/Elo (`simulate_l3_vs_baselines.py`)**, serta alat demo terisolasi (`demo_validator.db`). Seluruh **132 automated test lulus**, dan **uji beban simulasi 39 siswa serentak** mencatat **0 galat** dengan p95 kirim jawaban **0,07 detik**.
> - **Seluruh lembar instrumen & validasi sudah siap:** kisi-kisi 108 butir, lembar telaah tes A/B, lembar telaah 324 petunjuk RAG (`guru`) + **subsampel 54 petunjuk `D1` (`dosen`)**, lembar validasi pakar Aiken's V (`P1`–`P2`) + skrip hitung, lembar validasi ahli media (LORI 2.0) & ahli materi VoIP (`V1`–`V2`) + skrip rekap, lembar observasi keterlaksanaan, pedoman wawancara guru, dan panduan teknis AP + gladi lab.
> - **Proposal Bab 1–3 & Lampiran 1–5** sudah saya audit teknis & metodologis, rampingkan (-21,5% kata), perbarui `Gambar 2.1–2.2` ke diagram VoIP/BM25, dan selaraskan hingga ketetapan bimbingan 15 Des + perbaikan histeresis DAG/guard akronim (**Poin 2**: panel `1` dosen `P1`/`V1`/`D1` + `1` guru `P2`/`V2`, subsampel E2 `54` petunjuk, & `1` guru wawancara; **Poin 4**: izin kampus + sekolah) menggunakan **Tracked Changes** ronde-2 di Word (`397` revisi di atas naskah 8 Des yang sudah diterima; `91` hal. tampilan revisi / `90` hal. bersih pasca-Accept; `16.573` kata bersih; arsip ronde-1 disimpan di `proposal/old/`) supaya Bapak/Ibu mudah memeriksa perubahannya."

---

## 6. Empat Hal yang Saya Mohonkan Arahan Bapak/Ibu Hari Ini (±1 menit)

> "Ada empat hal yang saya mohonkan arahan dan persetujuan Bapak/Ibu hari ini:
>
> 1. **Judul skripsi final:** Di naskah revisi terbaru sudah saya ajukan **Opsi A** menggantikan *Deep Knowledge Tracing* agar konsisten dengan aturan deterministik + RAG di muka dan fokus *troubleshooting* VoIP. Apakah Bapak/Ibu menyetujui pengesahan Opsi A (atau lebih memilih Opsi B)?
>    - *Opsi A:* Pengembangan Sistem Evaluasi Formatif Adaptif Berbasis Knowledge Tracing Tanpa-Latih dan RAG dalam Pembelajaran Station Rotation untuk Meningkatkan Penalaran Troubleshooting Layanan VoIP Siswa SMK.
>    - *Opsi B:* Pengembangan Web Evaluasi Formatif Adaptif Berbasis RAG dan Pelacakan Pengetahuan Deterministik dalam Pembelajaran Station Rotation pada Materi Layanan VoIP di SMK.
> 2. **Validator / Penelaah instrumen *(Ditetapkan 15 Des: 1 dosen & 1 guru)*:** Panel validasi ditetapkan **`2` penelaah — `1` dosen ahli (`P1`/`V1`) + `1` guru TKJ mitra (`P2`/`V2`)** (menggantikan rentang `2–3` penelaah, sehingga `P3` dihapus). Untuk jalur E2 agar tetap operasional, guru menelaah penuh 324 petunjuk sementara dosen ahli cukup menelaah subsampel berstrata **54 petunjuk** (`telaah_petunjuk_rag_voip_subsampel_D1.xlsx`) untuk dihitung `ICC(2,1)` di `evals/e2_hint_quality.py`; kelayakan wawancara disesuaikan ke guru mitra (`1` guru).
> 3. **Pretest & posttest *(Catatan bimbingan: boleh 20 soal & boleh sama — tetap dipertahankan Bentuk A & B paralel 20+4 NEDV)*:** Meski pembimbing membolehkan tes sama berjumlah 20 soal, sistem dan instrumen bentuk paralel Bentuk A/B (`20` target + `4` NEDV) sudah siap pakai dan lebih kuat menutup ancaman *testing effect*, sehingga rancangan paralel dipertahankan tanpa perubahan.
> 4. **Persetujuan partisipasi elektronik *(Ditetapkan 15 Des: cukup izin kampus & sekolah)*:** Pembimbing menyepakati izin resmi kampus (UPI) + izin sekolah (SMKN 4 Bandung) beserta *assent* elektronik di aplikasi (`consent.py`) tanpa surat pemberitahuan orang tua (*opt-out*) terpisah; aspek UU PDP tetap dicatat secara terbuka di §3.7 #12.
> 5. **Proposal revisi (Tracked Changes):** Izin menyerahkan berkas revisi Bab 1–3 untuk Bapak/Ibu tinjau sebelum saya bersihkan (*Accept All Changes*)."

---

## 7. Penutup & Rencana 2 Minggu ke Depan (±30 detik)

> "Rencana saya mulai hari ini sampai sebelum libur akhir Desember:
> - **Minggu ini (8–13 Des):** kirim seluruh lembar telaah & validasi ke guru mitra, penelaah Aiken's V, dan validator ahli media/materi, sekaligus sepakati isian modul ajar bersama guru.
> - **Minggu depan (14–20 Des):** lakukan **gladi teknis AP & 39 ponsel** di lab SMKN 4 Bandung, olah hasil Aiken's V & telaah RAG, revisi butir yang perlu diperbaiki, dan finalisasi modul ajar.
> - **±12 Januari 2027:** mulai intervensi dengan pre-test Bentuk A.
>
> Demikian laporan saya, Pak/Bu. Mohon arahan dan masukannya."

---

## Kartu Saku (Jika Dosen Langsung Bertanya di Tengah Jalan)

| Pertanyaan yang mungkin muncul | Jawaban singkat 1–2 kalimat |
|---|---|
| **Kenapa pakai troubleshooting Jonassen & Hung (2006)?** | Karena TOLT berbasis eksperimen sains abstrak (bandul, kelereng) yang kurang kontekstual untuk TKJ, sedangkan Jonassen & Hung (2006) mengukur penalaran kausal berbasis model mental sistem yang cocok 1-ke-1 dengan diagnosis berlapis VoIP (jaringan → registrasi → panggilan) dan bisa dipetakan secara diagnostik per fase. |
| **Kenapa tidak pakai regresi linear?** | Untuk pelacakan pengetahuan, regresi linear tetap butuh data latih (kena *cold start*), bisa memprediksi peluang di luar 0–1 karena jawaban siswa biner (0/1), dan tidak memodelkan perubahan penguasaan siswa secara sekuensial per soal seperti aturan deterministik LogiTrace. Untuk dosis–respons (E6), dipakai korelasi (Pearson/Spearman) karena $n = 39$ kecil dan variabel dosis rawan non-normal serta multikolinear. |
| **Apa itu NEDV dan siapa yang memvalidasinya?** | NEDV (*Non-Equivalent Dependent Variable*) adalah 4 butir kontrol bermateri Fiber Optik (TP 2.4–2.5) yang **tidak diajarkan** dalam tes yang sama untuk mendeteksi efek latihan tes (*testing effect*) atau kematangan: jika VoIP naik signifikan sedangkan NEDV tidak ($p > 0{,}05$), validitas internal menguat. Desain ini mapan dan dirujuk dari **Shadish, Cook, & Campbell (2002)**, **Cook & Campbell (1979)**, **Coryn & Hobson (2011)**, serta diformalkan sebagai *negative control outcome* oleh **Lipsitch et al. (2010)**. |
| **Kenapa tidak uji coba butir dulu?** | Kalender sekolah sebelum 12 Januari tidak cukup untuk kelas non-sampel. Mitigasinya dua lapis: validitas isi Aiken's V ≥ 0,70 oleh 2 penelaah (`P1` dosen & `P2` guru) sebelum intervensi, lalu analisis butir dari pre-test ($n=39$) dengan skrip aturan gugur yang sudah dibekukan di Git (`aturan-analisis-butir-beku`) sebelum post-test. |
| **Kenapa A dan B tidak bersilang?** | Kalau bersilang, tiap bentuk hanya dikerjakan ±19 siswa saat pre-test sehingga korelasi butir-total tidak stabil. Dengan tidak bersilang, $n = 39$ utuh pada Bentuk A; kesetaraan A–B diperiksa khusus lewat lembar Kesetaraan oleh penelaah. |
| **Kenapa RAG di muka, bukan real-time?** | Secara definisi (Lewis et al., 2020), RAG adalah pembangkitan berbasis dokumen retrieval — waktunya tidak harus real-time. Di muka memberi 3 manfaat: kelas jalan luring (< 50 ms) tanpa internet, tidak ada risiko API lambat/putus, dan 324 petunjuk sempat ditelaah guru sebelum dilihat siswa. |
| **Data siswa aman dari DeepSeek?** | Aman: opsi jawaban, kunci, dan data siswa **tidak pernah dikirim** ke DeepSeek. Semua data siswa tersimpan lokal di SQLite laptop peneliti dengan kode anonim `std_01`–`std_39`. |
| **Angka kunci yang perlu diingat** | **39** siswa · **20** PC (1:2) · **4–5** pertemuan (@ 3 JP) · **9** KC · **27** indikator · **108** butir bank · **324** petunjuk RAG (**54** subsampel `D1` E2) · **2** penelaah (`P1`/`V1` & `P2`/`V2`) · **96** potongan KB · **24** butir/tes (20 target + 4 NEDV, skor 0/1/2, maks 40 & 8) · **6** butir kalibrasi lintas sesi · irisan **546** prediksi (E3 full lintas sesi) · **$d_z \approx 0{,}46$ / $r \ge 0{,}436$** · **132** test lulus · uji beban **0 galat** (p95 **0,07 s**). |
