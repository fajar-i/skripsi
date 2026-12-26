# Catatan Keputusan Metodologis

**Penelitian:** LogiTrace — evaluasi formatif adaptif dalam pembelajaran Station Rotation, materi layanan VoIP (TP 2.3), XI TKJ 1 SMKN 4 Bandung, 39 siswa, mulai ±12 Januari 2027.
**Dibuat:** 25 November 2026 (KM-07 ditambahkan 6 Desember 2026; KM-08 ditambahkan 16 Desember 2026). **Status:** keputusan peneliti (dosen pembimbing meminta instrumen diselesaikan; cara diserahkan ke peneliti selama valid). KM-05 butir teknis disepakati dengan guru mitra.

Setiap keputusan ditulis dengan format: masalah, pilihan yang dipertimbangkan, keputusan, alasan dan rujukan, serta dampaknya ke instrumen. Bila keputusan berubah, tambahkan entri baru dan tandai entri lama sebagai digantikan; jangan menghapusnya.

---

## KM-01. Pembagian bentuk tes A/B: tidak bersilang

**Masalah.** Tes penalaran troubleshooting VoIP disusun dalam dua bentuk paralel (A dan B, masing-masing 20 butir target dua tingkat dan 4 butir kontrol NEDV). Rancangan awal membagikannya bersilang: separuh kelas mengerjakan A saat pre-test dan B saat post-test, separuh lainnya sebaliknya. Karena tidak ada uji coba butir (KM-02), analisis butir hanya bisa memakai data pre-test, sehingga ukuran sampel per bentuk menjadi penentu.

**Pilihan yang dipertimbangkan.**
1. Bersilang: absen ganjil A→B, absen genap B→A.
2. Tidak bersilang: semua siswa mengerjakan A saat pre-test dan B saat post-test.
3. Satu bentuk saja (A) untuk pre-test dan post-test.

**Keputusan.** Pilihan 2: semua siswa mengerjakan **Bentuk A pada pre-test** dan **Bentuk B pada post-test**.

**Alasan dan rujukan.**
- Dengan pilihan 1, setiap bentuk hanya dikerjakan ±19–20 siswa saat pre-test. Korelasi butir-total dan koefisien reliabilitas pada n ≈ 20 sangat tidak stabil, sehingga keputusan menggugurkan butir menjadi tidak dapat dipertanggungjawabkan. Pilihan 2 memberi n = 39 untuk satu bentuk.
- Pilihan 3 menghilangkan perbedaan antarbentuk, tetapi memperbesar efek pengujian (siswa mengingat soal yang sama), ancaman utama pada desain satu kelompok pretest-posttest (Shadish, Cook, & Campbell, 2002).
- Konsekuensi pilihan 2: perbedaan kesukaran antarbentuk tercampur dengan perubahan dari pre-test ke post-test. Hal ini dikendalikan melalui rancangan bentuk paralel per pasangan butir (fase Jonassen, KC, indikator, level kognitif, dan tingkat kesulitan sama; konteks kasus berbeda) serta telaah kesetaraan oleh penelaah, sesuai prinsip bentuk paralel dalam teori tes klasik (Crocker & Algina, 1986). Sisa ancamannya dilaporkan sebagai keterbatasan.

**Dampak ke instrumen.**
- `apps/logitrace/data/voip/pre_post_test_voip.json`: kolom `administration.counterbalancing` diganti menjadi "A untuk pre-test, B untuk post-test, semua siswa".
- Aplikasi (to-do C1): mode pre-test selalu menyajikan Bentuk A, mode post-test Bentuk B.
- Lembar telaah `tes_pre_post_voip_telaah.xlsx`: lembar **Kesetaraan** wajib diisi penelaah, karena kini menjadi satu-satunya bukti kesetaraan bentuk.
- Proposal §3.3.1 (mekanisme kontrol 1), §3.4.2, dan Lampiran 4: kata "bersilang/counterbalanced" diganti; keterbatasan ditambah satu butir tentang perbedaan bentuk.
- Butir kontrol NEDV ikut mengikuti pola yang sama (versi A saat pre-test, versi B saat post-test).

---

## KM-02. Analisis butir tanpa uji coba: aturan ditetapkan dari data pre-test, sebelum post-test

**Masalah.** Waktu tidak cukup untuk uji coba butir di kelas non-sampel sebelum 12 Januari 2027. Validitas empiris, reliabilitas, tingkat kesukaran, dan daya pembeda tes tetap harus dilaporkan, dan keputusan menggugurkan butir tidak boleh dipengaruhi hasil post-test.

**Pilihan yang dipertimbangkan.**
1. Uji coba di kelas lain pada Desember (ditolak karena waktu).
2. Analisis butir pada data pre-test dan post-test sekaligus, lalu menggugurkan butir yang buruk.
3. Analisis butir hanya pada data pre-test, dengan aturan gugur yang ditetapkan dan didokumentasikan sebelum post-test.
4. Tidak menggugurkan butir sama sekali; hanya melaporkan statistiknya.

**Keputusan.** Pilihan 3. Aturan berikut ditetapkan sekarang, sebelum data apa pun dikumpulkan:
- **Data:** skor pre-test Bentuk A (n = 39), skor polikotomis 0/1/2 per butir.
- **Statistik yang dihitung:** indeks kesukaran p (rerata skor ÷ 2), korelasi butir-total terkoreksi, Cronbach's α total dan α bila butir dihapus, serta proporsi pemilih setiap pengecoh tier 1 dan alasan tier 2.
- **Butir digugurkan bila** korelasi butir-total terkoreksi **negatif**, **atau** korelasi < 0,10 **dan** penghapusannya menaikkan α.
- **Indeks kesukaran rendah saja bukan alasan menggugurkan butir.** Pre-test dikerjakan sebelum materi diajarkan, jadi banyak butir wajar terlihat sangat sukar.
- **Pasangan ikut gugur.** Bila butir A-k digugurkan, pasangannya B-k juga digugurkan, dan butir itu dikeluarkan dari skor pre-test maupun post-test.
- **Statistik post-test** dihitung dan dilaporkan, tetapi **tidak** dipakai untuk menggugurkan butir.
- **Batas:** maksimum 4 dari 20 butir target boleh gugur (minimal 3 butir per fase tetap tersisa). Bila lebih dari itu, semua butir dipertahankan dan masalahnya dilaporkan sebagai keterbatasan.

**Alasan dan rujukan.**
- Memakai data post-test untuk memilih butir memberi peneliti kesempatan memilih butir yang "menunjukkan peningkatan", sebuah bias analisis. Menetapkan aturan di muka menutup celah itu.
- Batas korelasi butir-total dan prosedur α-bila-dihapus mengikuti praktik teori tes klasik (Crocker & Algina, 1986; Azwar, 2012). Ambang 0,10 lebih longgar daripada pedoman umum 0,20–0,30 (Ebel & Frisbie, 1991), karena pre-test sebelum pembelajaran memiliki varians rendah dan n = 39.
- Bank butir formatif (108 butir) dianalisis terpisah dari log LogiTrace setelah intervensi, karena jumlah responsnya jauh lebih besar.

**Dampak ke instrumen.**
- Skrip analisis butir (to-do B3) mengikuti aturan ini apa adanya dan menyimpan hasilnya sebelum post-test dilaksanakan.
- Proposal §2.8.5 dan §3.4.3: kriteria "valid jika r_xy > r_tabel" diganti dengan aturan di atas; ditambahkan kalimat bahwa tidak dilakukan uji coba terpisah.
- Proposal §3.7: keterbatasan baru tentang analisis butir tanpa uji coba.
- Artikel: pelaporan reliabilitas mencantumkan bahwa α dihitung dari pre-test.

---

## KM-03. Validitas isi: Aiken's V dari 2 penelaah (1 dosen ahli + 1 guru TKJ mitra)

**Masalah.** Tanpa uji coba, bukti validitas isi menjadi satu-satunya bukti validitas sebelum intervensi. Butir bank formatif dan tes pre/post disusun dengan bantuan AI dan belum ditelaah pakar.

**Pilihan yang dipertimbangkan.**
1. Telaah kualitatif oleh guru saja.
2. Aiken's V dari 2–3 penelaah dengan skala 1–4.
3. CVR Lawshe, yang membutuhkan lebih banyak panelis.

**Keputusan.** Pilihan 2, dan **ditetapkan bersama dosen pembimbing (`Poin 2` bimbingan): panel terdiri atas `2` penelaah — `1` dosen ahli (`P1`) dan `1` guru kejuruan TKJ mitra (`P2`)**. Setiap butir dinilai 1–4 untuk kesesuaian dengan indikator; kejelasan bahasa dan berfungsinya pengecoh dicatat sebagai komentar. Butir dengan V < 0,70 direvisi atau diganti sebelum 12 Januari.

**Alasan dan rujukan.**
- Aiken's V dirancang untuk penilaian rating oleh sedikit penelaah (Aiken, 1985) dan sudah tercantum dalam rencana E1 proposal.
- **Implikasi matematis $n = 2, c = 4$:** Karena nilai $V = \Sigma(r - 1)/[2 \times 3]$ hanya mengambil nilai diskret $\{0;\ 0{,}167;\ 0{,}333;\ 0{,}500;\ 0{,}667;\ 0{,}833;\ 1{,}00\}$, butir berstatus lolos ($V \ge 0{,}70$) apabila skor berpasangan $(3,4)$ ($V = 0{,}833$) atau $(4,4)$ ($V = 1{,}00$), sedangkan pasangan $(3,3)$ ($V = 0{,}667$) atau lebih rendah masuk antrean revisi/telaah ulang. Sesuai Aiken (1985), tabel signifikansi memerlukan lebih banyak penilai, sehingga pada $n = 2$ nilai $V$ dilaporkan **secara deskriptif** dilengkapi tingkat kesepakatan penelaah (*kedua skor $\ge 3$*).
- Beban penelaah dijaga: yang dinilai adalah 108 butir bank + 40 butir target tes (2 bentuk × 20) + 8 butir NEDV, dengan satu skor per butir.

**Dampak ke instrumen.**
- Lembar telaah pakar (`P1` Dosen, `P2` Guru) + skrip `tools/aiken_v.py` (to-do B2): dibuat dari `kisi_kisi_bank_soal_voip.xlsx` dan `tes_pre_post_voip_telaah.xlsx`; rekap melaporkan distribusi nilai diskret $V$ dan kesepakatan $\ge 3$.
- `label_status` butir diubah menjadi `divalidasi_pakar` setelah lolos.
- Label pakar sekaligus menjadi rujukan pembanding untuk label hasil RAG (KM-04, jalur E1).

---

## KM-04. DeepSeek, RAG dijalankan di muka, dan mode petunjuk pregenerated

**Masalah.** Proposal mengklaim kebaruan RAG-KT, tetapi sistem sebelumnya tidak memiliki tahap retrieval yang nyata. Pemanggilan LLM saat kelas berlangsung juga berisiko pada latensi, ketersediaan internet di lab, dan mutu petunjuk yang tidak sempat ditelaah.

**Pilihan yang dipertimbangkan.**
1. LLM real-time melalui 9router (rancangan lama).
2. LLM real-time melalui DeepSeek dengan retrieval.
3. **RAG dijalankan sebelum kelas** (retrieve → generate → guard → telaah guru), hasilnya disajikan saat kelas tanpa internet.
4. Petunjuk sepenuhnya ditulis manual tanpa LLM.

**Keputusan.** Pilihan 3 dengan **DeepSeek** (`deepseek-chat`) sebagai penyedia, dan mode runtime `pregenerated` sebagai bawaan. Mode `live` (pilihan 2) tetap tersedia tetapi tidak dipakai dalam intervensi.

**Alasan dan rujukan.**
- RAG didefinisikan sebagai pembangkitan yang dikondisikan pada dokumen hasil retrieval (Lewis et al., 2020); waktu pembangkitan tidak menjadi syarat. Pipeline LogiTrace memenuhinya: basis pengetahuan kurikulum (96 potongan: KC, indikator, miskonsepsi, kartu gejala, skenario gangguan, langkah jobsheet), retrieval BM25 (Robertson & Zaragoza, 2009), lalu pembangkitan oleh DeepSeek. Setiap petunjuk menyimpan daftar sumber, model, waktu, dan hash prompt sehingga dapat ditelusuri.
- Hasil uji 24 November 2026 (108 butir): latensi p50 1,5 detik, p95 2,2 detik, maksimum 6,1 detik per panggilan berurutan; beban 20 siswa serentak belum diuji. Pembangkitan di muka menghilangkan risiko ini dan memungkinkan kelas berjalan tanpa internet.
- Telaah guru sebelum petunjuk dipakai menjaga prinsip *guiding, not solving* (Wang et al., 2026): pemeriksa otomatis hanya menangkap kebocoran harfiah (3/324 awal 24 Nov, bertambah menjadi **4 dari 324** pasca-penguatan *guard* akronim 3 huruf `SIP`, sementara `648/648` cek statis aman), sedangkan kebocoran makna perlu dinilai manusia.
- Kunci jawaban dan opsi tidak pernah dikirim ke LLM; data siswa tidak pernah dikirim. Teks butir diproses di server DeepSeek di luar Indonesia, sehingga dicantumkan pada bagian etika dan pelindungan data.

**Dampak ke instrumen.**
- **E1 (validitas pemetaan):** Cohen's κ antara label hasil RAG (`data/voip/rag/labels_rag_voip.json`) dan label pakar (KM-03), menggantikan "pelabelan LLM real-time". Hasil awal terhadap label draf: KC κ = 0,95; indikator 0,92; fase 0,60; Bloom 0,52; kesulitan 0,22.
- **E2 (mutu petunjuk):** skor mutu holistik 1–4 berbasis empat kriteria dari telaah guru atas 324 petunjuk (`telaah_petunjuk_rag_voip.xlsx`), ditambah penilaian **subsampel berstrata 54 petunjuk** (`18` butir × `3` tingkat lintas `9` KC; `telaah_petunjuk_rag_voip_subsampel_D1.xlsx`) oleh **1 dosen ahli (`D1`)** & guru untuk menghitung `ICC(2,1)` dan *weighted κ* melalui `evals/e2_hint_quality.py`.
- **E4 (reliabilitas LLM):** dirumuskan ulang menjadi reproduktifitas pipeline (pembangkitan ulang subsampel pada temperature 0) dan efektivitas guard, bukan perbandingan multi-penyedia.
- **E5:** latensi real-time tidak lagi menjadi kriteria utama; yang diukur latensi mesin deterministik dan ketersediaan petunjuk.
- Proposal §1.1, §2.4.2, §2.8.2, §3.2.2, §3.5, §3.6: 9router diganti DeepSeek; klaim embedding/pgvector dihapus; alur pipeline RAG di muka ditambahkan.

---

## KM-05. Teknis pelaksanaan: AP khusus tanpa internet, 4–5 pertemuan, durasi pre-test

**Masalah.** Ponsel siswa (Zona B) harus dapat menjangkau laptop server LogiTrace tanpa bercampur dengan jaringan praktik VoIP, yang berisi banyak server DHCP di VM. Jumlah pertemuan dan durasi pre-test juga menentukan beban tes.

**Pilihan yang dipertimbangkan.**
1. Memakai Wi-Fi sekolah atau jaringan lab yang sama dengan praktik.
2. AP/router khusus tanpa internet untuk ponsel siswa dan laptop server.
3. Hotspot ponsel peneliti.

**Keputusan.** Pilihan 2: AP khusus, port WAN tidak tersambung, DHCP dari AP, laptop server tersambung kabel ke port LAN AP dengan IP tetap, firewall laptop dibuka untuk port aplikasi, dan laptop tidak dicolokkan ke switch lab VoIP. **Disepakati dengan guru:** jumlah pertemuan (4 atau 5) dan durasi pre-test (30 atau 40 menit).

**Alasan dan rujukan.**
- Mode petunjuk `pregenerated` (KM-04) membuat kelas tidak membutuhkan internet.
- Jaringan terpisah mencegah konflik alamat dengan 20 VM Asterisk dan memisahkan lalu lintas asesmen dari praktik.
- Hotspot ponsel tidak andal untuk 20 perangkat serentak.
- Pre-test terdiri atas 24 butir dua tingkat; 30 menit berarti ±75 detik per butir sehingga ketat, dan 40 menit lebih aman. Bila hanya 4 pertemuan, post-test ditempatkan di akhir pertemuan 4 dan rotasi pertemuan itu dipersingkat.

**Dampak ke instrumen.**
- Panduan pemasangan AP dan uji koneksi 39 ponsel (to-do C4), gladi teknis sebelum libur Desember.
- Modul ajar v1: isian ⟦jumlah pertemuan⟧ dan durasi pre-test diisi setelah kesepakatan; jadwal pertemuan 4/5 menyesuaikan.
- Pengaturan aplikasi: batas waktu sesi pre-test/post-test mengikuti kesepakatan.
- Masalah terpisah yang juga harus disepakati dengan guru: alamat VM per meja (subnet berbeda atau switch terpisah), agar praktik di Zona A tidak saling bentrok.

---

## KM-06. Persetujuan partisipasi: centang syarat & ketentuan di aplikasi

**Masalah.** Data penelitian (kode anonim, jawaban, waktu jawab, petunjuk yang dibuka, keluar aplikasi) dikumpulkan dari siswa berusia ±17 tahun. Proposal awal menjanjikan *informed consent* tertulis dari orang tua/wali, yang memakan waktu sebelum 12 Januari.

**Pilihan yang dipertimbangkan.**
1. Formulir persetujuan tertulis orang tua/wali (rancangan proposal).
2. Centang syarat & ketentuan (assent) oleh siswa saat pertama masuk aplikasi.
3. Pilihan 2 ditambah pemberitahuan kepada orang tua melalui sekolah dengan opsi menolak (*opt-out*).

**Keputusan (peneliti 25 Nov 2026; diperkuat arahan pembimbing):** Pilihan 2: halaman syarat & ketentuan yang wajib dicentang siswa sebelum mengerjakan apa pun, berisi tujuan penelitian, data yang dicatat, pemrosesan teks soal oleh DeepSeek, hak menolak/mundur tanpa konsekuensi nilai, dan kontak peneliti. Waktu persetujuan dicatat per siswa. Saat bimbingan dosen (`Poin 4` notulensi), pembimbing menetapkan **"cukup gunakan izin kampus dan izin sekolah"** bersama persetujuan elektronik di aplikasi sehingga tidak perlu menambah surat *opt-out* wali.

**Alasan dan rujukan.** Siswa sudah berusia ±17 tahun, data yang disimpan anonim (kode siswa), tidak ada data pribadi yang dikirim ke penyedia LLM, kegiatan merupakan bagian pembelajaran reguler dengan surat izin resmi UPI dan SMKN 4 Bandung.

**Risiko yang dicatat.** UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi memperlakukan orang di bawah 18 tahun sebagai anak. Pertimbangan ketiadaan formulir tertulis wali tetap dicatat secara terbuka di keterbatasan §3.7 no. 12 sebagai dasar ilmiah dan akuntabilitas etis saat sidang. Proposal §3.6 butir 1 diselaraskan dengan keputusan ini.

**Dampak ke instrumen.**
- Aplikasi: halaman persetujuan + kolom waktu persetujuan pada data siswa (to-do WP6).
- Proposal §3.6 (etika): butir *informed consent* diganti; risiko dicantumkan di §3.7.

---

## KM-07. Rincian operasional aturan analisis butir (pelengkap KM-02)

**Masalah.** KM-02 menetapkan aturan gugur butir, tetapi beberapa situasi belum diatur: jawaban kosong karena waktu habis, butir yang skornya sama untuk semua siswa (lazim pada pre-test sebelum materi diajarkan), urutan perhitungan, cara memaknai "minimal 3 butir per fase", dan bukti bahwa aturan tidak diubah setelah data terkumpul. Semua hal ini harus diputuskan sebelum pre-test agar tidak dipilih setelah melihat hasil.

**Pilihan yang dipertimbangkan.**
1. Memutuskan rincian ini saat data sudah ada (ditolak: membuka peluang bias analisis).
2. Menetapkan rincian sekarang, menuliskannya dalam skrip, dan membekukan skrip sebelum pre-test.

**Keputusan (peneliti, 6 Des 2026).** Pilihan 2, dengan rincian:
- **Butir yang dianalisis:** 20 butir target. Butir kontrol NEDV dilaporkan secara deskriptif dan tidak pernah digugurkan.
- **Jawaban kosong** (waktu habis atau tes ditutup) diberi skor 0. Semua siswa yang memulai pre-test diikutkan, kecuali siswa yang menarik persetujuan (KM-06).
- **Butir tanpa variasi** (semua siswa memperoleh skor yang sama) tidak memiliki korelasi butir-total; butir ini ditandai tetapi tidak digugurkan, sejalan dengan prinsip KM-02 bahwa kesukaran saja bukan alasan gugur.
- **Satu putaran:** kriteria diterapkan sekali pada 20 butir; statistik tidak dihitung ulang setelah butir dikeluarkan untuk mencari kandidat baru.
- **"α naik"** berarti α bila butir dihapus lebih besar dari α 20 butir. Varians dihitung dengan pembagi n − 1.
- **Batas gugur:** bila kandidat lebih dari 4, atau menggugurkan kandidat menyisakan kurang dari 3 butir target pada salah satu fase Jonassen, tidak ada butir yang digugurkan; hal ini dilaporkan sebagai keterbatasan.
- **Statistik pelengkap** (dilaporkan, tidak dipakai menggugurkan): daya pembeda D (kelompok atas–bawah 27 %), proporsi pemilih setiap opsi tingkat 1 dan alasan tingkat 2, serta pengecoh yang dipilih kurang dari 5 % siswa.
- **Pembekuan:** aturan dikodekan dalam `apps/logitrace/tools/analisis_butir_prepost.py` dan di-commit sebelum pre-test. Setiap hasil analisis mencatat SHA-256 skrip; analisis post-test memberi peringatan bila skrip berbeda dari saat pre-test dianalisis.

**Alasan dan rujukan.**
- Menyamakan jawaban kosong dengan jawaban salah adalah praktik umum pada tes berbatas waktu dalam teori tes klasik (Crocker & Algina, 1986); mengeluarkan siswa yang tidak selesai justru mengurangi n yang sudah kecil.
- Prosedur satu putaran mencegah pengguguran beruntun yang menguntungkan α secara kebetulan pada n = 39.
- Batas per fase menjaga keterwakilan kelima fase Jonassen, yang menjadi dasar kisi-kisi tes.

**Dampak ke instrumen.**
- Skrip analisis butir (WP4) beserta test-nya (`tests/test_analisis_butir.py`).
- Proposal §3.4.3 dan §3.5: rincian ini ditambahkan pada uraian analisis butir (WP12).

---

## KM-08. Pengukuran metakognitif tambahan untuk penelitian lanjutan (tesis), tanpa mengubah perlakuan

**Masalah.** Peneliti mengikuti program percepatan studi (*fast track*) S1–S2 di prodi yang sama. Dosen pembimbing menyarankan agar data tesis diambil dalam pengumpulan data yang sama dengan skripsi, dengan menambahkan kompetensi kedua, yaitu metakognisi, di samping penalaran *troubleshooting*. Pedoman Penyelenggaraan Pendidikan UPI 2024 (Bab XII B.8.f) membolehkan tema skripsi dilanjutkan ke tesis secara berkesinambungan. Tambahan ini tidak boleh mengubah perlakuan yang diterima siswa, rancangan skripsi, maupun aturan analisis butir yang sudah dibekukan (KM-02, KM-07).

**Pilihan yang dipertimbangkan.**
1. Tes berpikir kritis terpisah (20–30 menit di pre-test dan post-test): ditolak karena konstruknya tumpang tindih dengan fase Jonassen, menambah beban tes, dan butuh validasi instrumen baru.
2. Angket efikasi diri terpisah: ditolak sebagai ukuran utama karena efikasi bukan inti metakognisi. Butir 3 angket yang sudah ada (I6) tetap dipakai sebagai data pelengkap.
3. **Butir keyakinan pada setiap butir tes pre/post, ditambah penilaian diri per KC setelah pre-test dan setelah post-test.**
4. Pertanyaan keyakinan juga pada kuis formatif LogiTrace: ditolak karena *prompt* metakognitif selama latihan merupakan perlakuan tambahan yang akan mengubah intervensi skripsi.

**Keputusan (peneliti bersama dosen pembimbing, rencana disetujui 16 Des 2026).** Pilihan 3, dengan rincian:
- **Butir keyakinan (*three-tier*).** Setiap butir tes (20 target + 4 NEDV per bentuk) diberi bagian 3 pada layar yang sama, sesudah bagian 1 (jawaban) dan bagian 2 (alasan): "Seberapa yakin kamu bahwa jawaban dan alasanmu benar?" dengan skala 1 = *Tidak yakin (menebak)*, 2 = *Kurang yakin*, 3 = *Yakin*, 4 = *Sangat yakin*. Satu keyakinan per butir, bukan per bagian. Tombol simpan aktif setelah ketiga bagian dipilih. Server menerima keyakinan kosong (nilai hilang, bukan 0).
- **Penilaian diri per KC.** Sembilan pernyataan (V01–V09) dengan skala 1–4, diisi setelah pre-test dan setelah post-test (keduanya retrospektif dan di luar batas waktu tes), sebelum angket singkat. Waktu pengisian sama di kedua titik supaya bisa dibandingkan. Tidak diisi sebelum pre-test, agar tidak memotong waktu tes.
- **Tidak ada pada kuis formatif.** Metakognisi selama intervensi diambil dari log yang sudah ada: petunjuk (`hint_events`), tebakan cepat (RTE), dan keluar aplikasi.
- **Tidak ditampilkan.** Siswa tidak melihat skor atau kalibrasinya. Panel guru hanya menampilkan jumlah keyakinan dan penilaian diri yang terisi, supaya cara mengajar tidak berubah karena data ini.
- **Saklar** `LOGITRACE_METAKOGNISI` (bawaan `on`). Bila izin pemakaian data untuk tesis tidak diberikan, saklar dimatikan dan alur skripsi kembali persis seperti rancangan awal.
- **Persetujuan siswa** naik ke versi `v2-2027-01`: menyebut data keyakinan dan penilaian diri, pemakaian data untuk tesis peneliti, dan kemungkinan wawancara terpisah (dengan persetujuan tersendiri).
- **Durasi tes** diusulkan naik dari 40 ke **45 menit**. Disepakati dengan guru seperti KM-05.

**Pemisahan dari skripsi.**
- Data keyakinan dan penilaian diri **tidak dipakai** dalam analisis skripsi dan **tidak dipakai** untuk menggugurkan butir. `tools/analisis_butir_prepost.py` tidak diubah. Kolom `confidence` ditambahkan di **akhir** CSV ekspor, dan skrip membaca kolom berdasarkan nama, sehingga hasil analisis butir tetap sama. Hal ini dijaga oleh test regresi.
- Laporan akhir skripsi (Bab 3) menyebut bahwa tes juga memuat butir keyakinan untuk penelitian lanjutan. Tesis menyatakan bahwa data *troubleshooting* juga dilaporkan di skripsi, dan mengutip angkanya tanpa analisis ulang yang berbeda.
- Butir yang digugurkan aturan KM-02/KM-07 juga dikeluarkan dari perhitungan kalibrasi di tesis.

**Alasan dan rujukan.**
- Kalibrasi (kesesuaian keyakinan dengan ketepatan jawaban) adalah ukuran pemantauan metakognitif yang lazim. Akurasi absolut, bias, dan resolusi dapat dihitung dari keyakinan per butir (Schraw, 2009) dalam kerangka pemantauan–kontrol (Nelson & Narens, 1990).
- Keyakinan per butir pada tes diagnostik bertingkat sudah lazim dalam bentuk *Certainty of Response Index* (Hasan, Bagayoko, & Kelley, 1999), sehingga tidak menambah butir baru yang perlu dianalisis dengan aturan KM-02.
- Penilaian keyakinan dapat sedikit memengaruhi cara siswa menjawab (reaktivitas; Double & Birney, 2019). Untuk mengurangi efek ini, keyakinan diminta **setelah** kedua bagian dipilih. Sisa risikonya dicatat sebagai keterbatasan di kedua naskah.

**Pembekuan rencana tesis.** Rumusan masalah, ukuran, dan rencana analisis tesis disimpan di dokumen privat peneliti (folder `tesis/`, tidak ikut ke repo publik). Sebelum pre-test, SHA-256 dokumen dan skrip analisis tesis dicatat di bawah ini dan di-commit, sebagai bukti bahwa rencana ditetapkan sebelum data ada.

| Berkas preregistrasi & skrip analisis | SHA-256 | Tanggal beku |
|---|---|---|
| `tesis/catatan/protokol_preregistrasi_KM09.md` | `796d7e4a319c97ddfd0740fcf3762bb938f3b07ae8ac1935d96f3fa1a4e1b361` | 16 Des 2026 |
| `tesis/instrumen/pedoman_wawancara_siswa.md` | `dba2ecc64492ef9bd038a69cc4cd3d68d709c385a5cedb884d547e1f5d1a0399` | 16 Des 2026 |
| `apps/logitrace/tools/tesis/_common.py` | `345c0d6353d34cc247be5e0455b97f3450076c4ef8c9170a3e981499eb833330` | 16 Des 2026 |
| `apps/logitrace/tools/tesis/kalibrasi.py` | `9c2e2ab4d1a20ab9e64be54494884895c047fe9d9235a58fe3ee2281372ba392` | 16 Des 2026 |
| `apps/logitrace/tools/tesis/bandingkan_gain.py` | `1ab045b5cf24fcfa1c531450cb9f101f8981db94158189f32ed351dd1c84b58e` | 16 Des 2026 |
| `apps/logitrace/tools/tesis/kt_vs_diri_vs_tes.py` | `3443d8910e0287bc07803a8b017b4f943e074f01b964b1baf88cfca8bc2c1926` | 16 Des 2026 |
| `apps/logitrace/tools/tesis/indikator_log.py` | `b68a7b2e149b1b13f9e9745124fda4b4fbe419ec7ddff50f4e48342cd7fdc89b` | 16 Des 2026 |

**Dampak ke instrumen.**
- Aplikasi: kolom `test_responses.confidence`, bagian 3 di layar tes, tabel `self_assessments` (penilaian diri per KC), router `/api/metakognisi`, kolom `confidence` di ekspor CSV, jumlah keterisian di panel guru, saklar `LOGITRACE_METAKOGNISI`, persetujuan `v2-2027-01`.
- Instrumen: butir keyakinan + 9 pernyataan penilaian diri divalidasi isi (Aiken's V, panel KM-03) lewat lembar tambahan kecil.
- Modul ajar: durasi pre/post-test mengikuti kesepakatan (usul 45 menit).
- Proposal skripsi tidak diubah. Satu kalimat ditambahkan di Bab 3 laporan akhir skripsi.

---

## KM-10. Gerbang Cakupan Topik Kumulatif per Pertemuan (`allowed_kc_ids`) & Pengamanan Reset Lintas-Sesi

**Masalah.** Implementasi awal `student_quiz.py` mengambil kandidat soal dari seluruh bank aktif (`V01`–`V09`) sejak Pertemuan 1 tanpa batasan topik pertemuan, sehingga siswa yang cepat lolos prasyarat di Pertemuan 1 berisiko memperoleh soal materi Pertemuan 2–4 (`V05`–`V09`) yang belum diajarkan. Sebaliknya, pembatasan ketat hanya pada KC hari itu (mis. P3 hanya `V06–V07`) dapat melumpuhkan remediasi prasyarat DAG dan peluruhan Ebbinghaus antarpertemuan. Selain itu, ditemukan ketidaksinkronan `V03` (`VOIP_NETWORK`) pada Modul Ajar v2 (dipindah ke P2) terhadap `dag_voip.json` (`V03 → V04`) dan 2 butir kalibrasi yang berada di `V03`, nilai bawaan `max_items = 20` melebihi alokasi Zona B (8–12 butir), serta aksi `reset-all`/`reset-student` yang sebelumnya turut mereset seluruh `MasterySnapshot` lintas sesi.

**Pilihan yang dipertimbangkan.**
1. Membuka seluruh bank 9 KC sejak Pertemuan 1 (rancangan kode awal; ditolak karena melanggar *constructive alignment* dan berisiko memicu tebakan cepat/RTE pada materi yang belum diajarkan).
2. Filter ketat hanya KC baru hari itu per pertemuan (ditolak karena memutus fungsi remediasi prasyarat DAG & peluruhan Ebbinghaus serta menyempitkan kolam ZPD).
3. **Gerbang Kumulatif Tertutup-Prasyarat (*Cumulative Prerequisite-Closed KC Gate*)** melalui kolom opsional `quiz_sessions.allowed_kc_ids` (JSON, `NULL` = seluruh bank) dengan bawaan `max_items = 12` per pertemuan dan pengamanan reset lintas-sesi.

**Keputusan (peneliti, 24 Des 2026).** Pilihan 3, dengan pemetaan tetap 4 pertemuan (plus P5 opsional):
- **Pertemuan 1 (`session_01`):** `allowed_kc_ids = [V01, V02, V03, V04]` (`max_items = 12`: 6 butir kalibrasi sekali lintas sesi yang seluruhnya berada di `V01–V04`, ditambah 6 butir adaptif). Pengantar `V03` (IPv4 & DHCP dasar, jembatan TP 2.1–2.2) dibuka sejak P1 agar subgraf `V01 → {V02, V03} → V04` tertutup dan selaras dengan 6 butir kalibrasi, sementara praktik VM *Bridged* (`IND-V03.3`) diperdalam di P2.
- **Pertemuan 2 (`session_02`):** `allowed_kc_ids = [V01, V02, V03, V04, V05]` (`max_items = 12`, fokus `V03, V05`, tetap mengizinkan remediasi prasyarat `V01–V04`).
- **Pertemuan 3 (`session_03`):** `allowed_kc_ids = [V01..V07]` (`max_items = 12`, fokus `V06, V07`, tetap mengizinkan remediasi `V02/V03/V05`).
- **Pertemuan 4 (`session_04`):** `allowed_kc_ids = [V01..V09]` (`max_items = 12`, fokus `V08, V09` & *troubleshooting* berlapis).
- **Dasbor & ringkasan guru:** `compute_ambient_state` (`class_avg`, *Top-3 Stuck Students*, heatmap) dan `SummaryService` (topik lemah/kuat & tutor sebaya) menghitung metrik hanya pada KC dalam `allowed_kc_ids` sesi aktif sehingga KC yang belum diajarkan tidak memicu peringatan semu.
- **Pengamanan reset lintas-sesi:** `reset-all` dan `reset-student` hanya mereset `MasterySnapshot` ke `0,25` pada sesi 1 saat belum ada interaksi lintas sesi (kecuali diminta eksplisit via `reset_mastery=true`), sehingga riwayat penguasaan P1–P(k−1) tetap utuh dan selaras dengan log `interactions` untuk E3 dan RM3 tesis.

**Alasan dan rujukan.**
- Mempertahankan *constructive alignment* (Biggs) tanpa mengubah satu pun rumus deterministik L3 (`cognitive.py`, `zpd_selector.py`), aturan analisis butir beku (`tools/analisis_butir_prepost.py`), maupun 5 skrip analisis tesis (KM-08/KM-09).
- Total 4 pertemuan × 12 butir = 48 butir per siswa (6 kalibrasi + 42 adaptif) tetap melampaui irisan 14 butir adaptif pertama (`butir 7–20`) pada E3 dan memberi ruang pilih ZPD `[0,60–0,85]` yang lapang.

**Dampak ke instrumen.**
- Aplikasi: kolom aditif `quiz_sessions.allowed_kc_ids`, preset 4 pertemuan di `content_bank.py` & `seeder.py`, filter cakupan di `student_quiz.py`, `teacher_ambient.py`, `summary_service.py`, endpoint `PATCH /api/sessions/{id}/scope`, pemilih KC + preset di UI guru (`frontend/teacher/`), pengamanan reset di `session_management.py`, serta 4 pertemuan terfiksasi pada `tools/prepare_demo_validator.py`.
- Modul ajar v2: pemetaan P1 menyertakan pengantar `V03` (`IND-V03.1`–`IND-V03.2`) dengan pendalaman VM *Bridged* (`IND-V03.3`) di P2.

---

## Keputusan terkait yang tercatat di tempat lain

| Hal | Status | Tempat |
|---|---|---|
| Materi intervensi VoIP (TP 2.3) | Disepakati guru | `draf_modul_ajar_voip_v1.md` |
| Bank 108 butir, 4 per indikator | Selesai | `apps/logitrace/data/voip/README.md` |
| TOLT diganti level Bloom + fase Jonassen | Selesai | proposal (tracked changes) |
| Penanda tebakan cepat dan keluar aplikasi | Selesai | `apps/logitrace/backend/app/engine/rte.py` |
| Judul skripsi | **Belum diputuskan** | `todo_logitrace_lanjutan.md` (A1) |

## Rujukan

Aiken, L. R. (1985). Three coefficients for analyzing the reliability and validity of ratings. *Educational and Psychological Measurement*, *45*(1), 131–142.
Azwar, S. (2012). *Penyusunan skala psikologi* (Edisi 2). Pustaka Pelajar.
Crocker, L., & Algina, J. (1986). *Introduction to classical and modern test theory*. Holt, Rinehart and Winston.
Double, K. S., & Birney, D. P. (2019). Reactivity to measures of metacognition. *Frontiers in Psychology*, *10*, 2755.
Ebel, R. L., & Frisbie, D. A. (1991). *Essentials of educational measurement* (5th ed.). Prentice Hall.
Hasan, S., Bagayoko, D., & Kelley, E. L. (1999). Misconceptions and the certainty of response index (CRI). *Physics Education*, *34*(5), 294–299.
Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W., Rocktäschel, T., Riedel, S., & Kiela, D. (2020). Retrieval-augmented generation for knowledge-intensive NLP tasks. *Advances in Neural Information Processing Systems*, *33*, 9459–9474.
Nelson, T. O., & Narens, L. (1990). Metamemory: A theoretical framework and new findings. *Psychology of Learning and Motivation*, *26*, 125–173.
Robertson, S., & Zaragoza, H. (2009). The probabilistic relevance framework: BM25 and beyond. *Foundations and Trends in Information Retrieval*, *3*(4), 333–389.
Schraw, G. (2009). A conceptual analysis of five measures of metacognitive monitoring. *Metacognition and Learning*, *4*(1), 33–45.
Shadish, W. R., Cook, T. D., & Campbell, D. T. (2002). *Experimental and quasi-experimental designs for generalized causal inference*. Houghton Mifflin.
Wang et al. (2026). Guiding, not solving: Agentic scaffolding for LLM programming tutors. ⟦lengkapi sesuai Daftar Pustaka proposal⟧
