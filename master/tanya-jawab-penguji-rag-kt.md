# Bank Tanya–Jawab Penguji
## Pendamping untuk: *Desain Sistem RAG-KT "LogiTrace" (Versi VoIP, per Desember 2026)*

**Cara pakai:** hafalkan **angka** dan **satu kalimat pembuka** tiap jawaban. Sisanya cukup dipahami — penguji menilai apakah Anda tahu batas penelitian Anda, bukan apakah Anda hafal naskah.

---

## 0. Lima aturan menjawab

1. **Jawab dulu, jelaskan kemudian.** Satu kalimat jawaban, baru alasan. Jangan membuka dengan latar belakang.
2. **Sebut angka.** "39 siswa", "9 KC, 27 indikator, 108 butir", "seluruh interaksi adaptif lintas sesi (irisan 546 prediksi)", "2 penelaah (P1 dosen & P2 guru)", "Aiken's V ≥ 0,70", "κ ≥ 0,60", "ICC(2,1) ≥ 0,70 (54 subsampel D1)", "132 test lulus". Angka membuat jawaban terasa dikerjakan, bukan dikarang.
3. **Akui batas lebih dulu.** Setiap kali ada celah (tanpa kelas kontrol, tanpa uji coba terpisah, bentuk A/B tidak bersilang, risiko UU PDP pada persetujuan elektronik), sebutkan sebelum ditanyakan. Penguji berhenti menekan ketika Anda sudah menyebutnya.
4. **Jangan berdebat tentang istilah.** Jika penguji memakai istilah berbeda, terima dan jelaskan maksud Anda.
5. **Bila tidak tahu, katakan tidak tahu** — lalu sebutkan bagaimana Anda akan mengetahuinya. Itu jawaban yang dihargai; mengarang tidak.

### Tiga kalimat yang jangan pernah diucapkan

- ❌ *"Model saya akurat 80%."* → Anda tidak punya angka itu sebelum data terkumpul.
- ❌ *"Hasilnya bisa digeneralisasi ke seluruh SMK di Indonesia."* → tidak bisa dibela.
- ❌ *"Ini sama seperti ChatGPT."* → menghancurkan seluruh argumen Anda sendiri.

---

# A. Kebaruan dan posisi

**Q1. "Apa novelty penelitian Anda?"**

> **Jawab:** Tiga hal. Pertama, **adaptasi tanpa pelatihan (training-free)**: kebutuhan data bergeser dari korpus perilaku siswa ke korpus konten kurikulum (96 potongan materi VoIP), sehingga domain vokasi yang tidak punya dataset publik tetap dapat dilayani. Kedua, **pemetaan berlapis KC × indikator × level Bloom × fase troubleshooting Jonassen**, sehingga status pengetahuan dapat dilaporkan hingga fase penalaran diagnosis, bukan sekadar skor total. Ketiga, **pengukuran batas yang transparan**: saya melaporkan di mana pendekatan tanpa-latih ini gagal dan di mana ia bekerja, bukan sekadar mengklaim ia berjalan.

**Q2. "Apa bedanya dengan CLST yang juga mengatasi cold start?"**

> **Jawab:** CLST tetap **melatih** model — Mistral-7B dengan LoRA pada korpus siswa lain. Saya menghapus tahap pelatihan pada data perilaku siswa seluruhnya. Konsekuensinya: CLST hanya bisa masuk domain yang punya korpus transfer; pendekatan saya masuk domain vokasi SMK yang tidak punya korpus. Saya juga tidak mengklaim mengalahkan CLST — CLST sendiri hanya mencapai AUC 0,635–0,689 pada 8 siswa.

**Q3. "Bukankah ini cuma chatbot dengan RAG?"**

> **Jawab:** Chatbot menjawab pertanyaan terbuka; LogiTrace punya tiga hal yang tidak dimiliki chatbot. (1) **Status penguasaan eksplisit** per KC yang diperbarui dengan aturan deterministik yang dapat diaudit (< 10 ms). (2) **Pemilih butir adaptif** yang menargetkan pita peluang benar 0,60–0,85 sambil menjaga prasyarat DAG. (3) **Pipeline RAG di muka yang terkendali** — retrieval BM25 ke basis pengetahuan kurikulum, pembangkitan DeepSeek, pemeriksa kebocoran jawaban, dan telaah guru sebelum dipakai di kelas.

**Q4. "Bukankah ini cuma prompt engineering? LLM-nya bukan Anda yang buat."**

> **Jawab:** Betul, LLM-nya bukan kontribusi saya — sama seperti LSTM pada DKT 2015 bukan kontribusi penulisnya. Yang saya bangun adalah basis pengetahuan kurikulum VoIP (9 KC, 27 indikator, 96 potongan), pipeline RAG di muka yang dapat ditelusuri (sumber retrieval, model, hash prompt), aturan penguasaan deterministik + penjaga kualitas data respons (tebakan cepat & keluar aplikasi), serta evaluasi enam jalur (E1–E6) untuk mengukur batas pendekatan tanpa-latih.

**Q5. "Kenapa tidak memakai DKT saja, kan sudah terbukti?"**

> **Jawab:** Karena DKT membutuhkan korpus perilaku besar. Dengan 39 siswa dan 9 KC, melatih DKT berarti ratusan parameter per interaksi — model akan menghafal siswa, bukan konsep. Selain itu tidak ada dataset publik untuk kurikulum VoIP SMK. Saya tidak mengklaim mengalahkan DKT; saya mengklaim sistem dapat dijalankan pada kondisi ketika DKT tidak layak dijalankan.

---

# B. Metode dan sampling

**Q6. "Sampel Anda mewakili populasi apa?"**

> **Jawab:** Populasi targetnya siswa kelas XI TKJ pada SMK dengan keterbatasan laboratorium komputer (rasio 1:2). Populasi terjangkaunya seluruh siswa kelas XI TKJ 1 SMKN 4 Bandung tahun ajaran 2026/2027 — **39 orang** — dan **seluruhnya diteliti**. Jadi pada tingkat rombel ini statusnya **sensus**, bukan sampel: tidak ada *sampling error* di kelas tersebut. Terhadap sekolah lain saya tidak mengklaim generalisasi statistik, melainkan transferabilitas bersyarat.

**Q7. "Kenapa memilih SMKN 4 Bandung dan kelas XI TKJ 1?"**

> **Jawab:** Pemilihan *purposive* karena fenomena penelitian benar-benar ada di sana: rasio lab 20 PC untuk 39 siswa (1:2) yang memicu *dominant-passive pair*, pola pencarian bantuan siswa yang langsung memanggil guru (teramati pada observasi 18 November 2026), serta rekomendasi guru mitra bahwa kelas XI TKJ 1 paling banyak mengalami kesulitan pada evaluasi formatif. Keterangan guru tersebut saya laporkan sebagai penilaian guru, bukan bukti kuantitatif karena rekap nilai tidak tersedia.

**Q8. "39 siswa itu cukup?"**

> **Jawab:** Untuk **sensus** kelas ya. Untuk **daya uji**, saya sudah menghitung *power analysis* (dua arah, $\alpha = 0{,}05$, daya 80%): dengan $n = 39$, efek terkecil yang dapat dideteksi secara andal pada *paired t-test* adalah $d_z \approx 0{,}46$, sedangkan pada korelasi dosis-respons adalah $r \ge 0{,}436$ (ambang $r = 0{,}35$ memiliki daya uji ~59,2%). Saya mencantumkan batas resolusi ini secara eksplisit agar tidak mengklaim efek kecil yang memang tidak bisa dideteksi.

**Q9. "Purposive atau convenience?"**

> **Jawab:** Purposive pada tingkat lokasi (karena keberadaan fenomena rasio 1:2 dan materi VoIP TP 2.3), **sensus** pada tingkat kelas. Keterjangkauan lokasi tetap saya akui di keterbatasan, bukan disembunyikan.

**Q10. "Kenapa hanya satu sekolah?"**

> **Jawab:** Tiga alasan: unit analisisnya satu rombel utuh dengan fenomena spesifik; penelitian pengembangan mengejar kedalaman rekayasa dan evaluasi produk (enam jalur E1–E6); dan menambah sekolah tanpa kendali guru yang seragam hanya menambah variabel perancu di luar kapasitas skripsi.

**Q11. "Berapa lama penelitiannya?"**

> **Jawab:** Intervensi tatap muka berlangsung **4–5 pertemuan** (@ 3 JP / ±135 menit) mulai **±12 Januari 2027** pada materi Layanan VoIP (TP 2.3), dalam rangkaian peta jalan pengembangan dan evaluasi 14 minggu.

---

# C. Model, RAG, dan validitas

**Q12. "Model Anda tidak dilatih. Dari mana Anda tahu ia benar?"**

> **Jawab:** Dari empat jalur yang tidak membutuhkan pelatihan data siswa. (1) **E1 — Validitas isi & pemetaan:** Aiken's V ≥ 0,70 oleh 2 penelaah (1 dosen ahli `P1` dan 1 guru TKJ mitra `P2`; karena pada $n = 2, c = 4$ nilai $V$ bersifat diskret $\{0;\ 0{,}167;\ 0{,}333;\ 0{,}500;\ 0{,}667;\ 0{,}833;\ 1{,}00\}$, nilai $V$ dilaporkan secara deskriptif beserta persentase kesepakatan kedua skor $\ge 3$) pada 108 butir bank + 48 butir tes, serta Cohen's κ ≥ 0,60 antara label pipeline RAG dan konsensus pakar. (2) **E2 — Mutu petunjuk:** telaah guru pada seluruh 324 petunjuk + subsampel berstrata 54 petunjuk (2 butir × 9 KC × 3 tingkat, berkas `D1`) yang dinilai dosen ahli terhadap skor guru memakai `evals/e2_hint_quality.py` dengan target ICC(2,1) ≥ 0,70. (3) **E3 — Akurasi prediksi pasca-kalibrasi:** seluruh interaksi adaptif non-RTE lintas sesi (serta irisan butir 7–20 / maks. 546 untuk komparabilitas) dibandingkan empat model pembanding tanpa pelatihan (*base rate*, *running accuracy*, *difficulty-only*, dan *BKT prior standar*). (4) **E4 — Reproduktifitas pipeline RAG & efektivitas guard** pada `temperature = 0`.

**Q13. "Mana angka akurasinya?"**

> **Jawab:** Evaluasi E3 (`evals/e3_predictive_accuracy.py`) menguji **seluruh interaksi adaptif pasca-kalibrasi non-RTE** lintas pertemuan, serta melaporkan irisan 14 butir adaptif pertama (butir 7–20; maksimal **546 prediksi** = 39 siswa × 14 butir) untuk komparabilitas. Saya membandingkannya dengan empat model pembanding tanpa pelatihan: *base rate* kelas sekuensial, *running accuracy* siswa sekuensial, *difficulty-only* ($\sigma(\theta_d)$), dan **BKT prior standar** ($p_{L_0}=0{,}25, p_T=0{,}15, p_G=0{,}25, p_S=0{,}10$). Klaim saya adalah keunggulan ≥ 5 poin persentase dengan interval kepercayaan 95% berbasis **cluster bootstrap level siswa** (1.000 iterasi *resampling* siswa, bukan baris) serta uji signifikansi berpasangan **pada unit siswa yang independen** (*Paired t* / Wilcoxon, $n \le 39$), dilengkapi Uji McNemar *pooled* sebagai pelengkap beranotasi.

**Q14. "Kenapa tidak melaporkan AUC saja seperti penelitian lain?"**

> **Jawab:** AUC tetap dilaporkan bersama Brier Score dan Akurasi Klasifikasi. Karena beberapa prediksi berasal dari siswa yang sama (berklaster), interval kepercayaan ketiga metrik dihitung memakai *cluster bootstrap* level siswa; dengan jumlah siswa $n = 39$, interval kepercayaan AUC bisa lebih lebar sehingga Akurasi Klasifikasi dan Brier Score langsung mencerminkan ketepatan keputusan pemilih butir ZPD.

**Q15. "Bagaimana cold start-nya?"**

> **Jawab:** Enam butir kalibrasi terstandar (2 mudah, 2 sedang, 2 sulit dari minimal 4 KC termasuk akar DAG), diberi tanda `is_calibration = true`, dijalankan **hanya sekali per siswa lintas sesi** secara kumulatif (bila Sesi 1 belum genap 6 butir, sisanya dituntaskan di awal Sesi 2; sesi selanjutnya langsung masuk mode adaptif ZPD tanpa kalibrasi ulang dan tanpa pengulangan butir). Penguasaan awal seluruh 9 KC ditetapkan 0,25 lalu diperbarui dengan aturan yang sama. KC yang belum terukur diberi estimasi awal dari prasyarat DAG dan ditandai berkeyakinan rendah di dasbor guru; pada $m_0 = 0{,}25$, $\hat{p}(0{,}25, d=1) = 0{,}4505$ (*pita ZPD* $\ge 0{,}60$ baru tercapai saat $m \ge 0{,}3788$), sehingga bila pita ketat kosong atau akar DAG habis sebelum prasyarat $\ge 0{,}60$, `ZPDSelector` mengaktifkan mode relaksasi terkendali (`allow_relaxation = True`) agar sesi tidak buntu dan rasionya dicatat dalam *treatment fidelity*.

**Q16. "Kalau pipeline RAG salah memberi label KC?"**

> **Jawab:** Ada dua penjaga. Pertama, seluruh 108 butir ditelaah oleh 2 penelaah (1 dosen ahli `P1` dan 1 guru kejuruan TKJ mitra `P2`) sebelum kelas berlangsung (KM-03), dan status butir baru menjadi `divalidasi_pakar` setelah lolos Aiken's V ≥ 0,70 (yakni minimal berpasangan skor 3 dan 4, $V = 0{,}833$, sedangkan pasangan 3 dan 3 / $V = 0{,}667$ ditelaah ulang bersama); label RAG dibandingkan terhadap konsensus pakar pada E1 (uji awal terhadap label draf: κ KC = 0,95, indikator = 0,92). Kedua, dampaknya terlokalisasi: label hanya menentukan KC mana yang diperbarui, sehingga tidak merusak model latih karena memang tidak ada model yang dilatih.

**Q17. "Bagaimana kalau petunjuknya membocorkan jawaban?"**

> **Jawab:** Ada tiga lapis pengaman. Pertama, opsi jawaban dan kunci **tidak pernah dikirim** ke DeepSeek. Kedua, pemeriksa kebocoran otomatis (*leakage guard*, termasuk penyaringan akronim alfabetis 3 huruf seperti `SIP`, `RTP`, `NAT`, `BYE`) menolak petunjuk yang memuat kebocoran harfiah (3 dari 324 pada uji awal 24 Nov 2026, bertambah menjadi **4 dari 324** pasca-penguatan akronim `SIP`; seluruh 648 pasangan uji statis lulus aman). Ketiga, seluruh 324 petunjuk ditelaah guru mitra (`Setuju/Revisi/Tolak` + skor 1–4) sebelum dipakai di kelas, terutama untuk menangkap kebocoran makna pada petunjuk tingkat 2.

**Q18. "Kenapa RAG dijalankan di muka, bukan real-time saat kelas? Apakah itu masih RAG?"**

> **Jawab:** Ya, masih RAG. Merujuk Lewis et al. (2020), RAG adalah pembangkitan yang dikondisikan pada dokumen hasil retrieval; waktu pembangkitan bukan syarat definisinya. Pipeline LogiTrace mengambil potongan relevan dari basis pengetahuan VoIP (96 potongan) memakai BM25 lalu membangkitkan petunjuk/label dengan DeepSeek (`deepseek-chat`). Menjalankannya di muka memberi tiga keuntungan nyata: kelas berjalan **luring tanpa internet** (< 50 ms), bebas risiko latensi/gangguan API, dan setiap petunjuk sempat ditelaah guru sebelum dilihat siswa.

**Q19. "Dari mana angka parameter α, γ, dan θ pada aturan penguasaan?"**

> **Jawab:** Nilai dasar heuristik apriori yang wajar, bukan hasil optimasi pada data. Karena tidak dilakukan uji coba terpisah sebelum intervensi (KM-02), saya mengevaluasi ketahanan sistem lewat analisis sensitivitas pasca-intervensi (misalnya variasi $\alpha_0$ dan waktu paruh lupa $\tau$). Jika akurasi tetap stabil, hasilnya tidak bergantung pada penyetelan halus.

**Q20. "Aturan penguasaan itu bisa disebut model?"**

> **Jawab:** Ya — model pelacakan pengetahuan heuristik deterministik yang transparan. Setiap parameter punya arti pedagogis (laju belajar, laju penurunan, penalti bantuan $h = 0{,}5$, batas $m \in [0{,}02; 0{,}98]$). Seluruh riwayat dapat direkonstruksi 100% dari log `append-only` tanpa kotak hitam.

---

# D. Instrumen & validasi (KM-01, KM-02, KM-03, KM-07)

**Q21. "Kenapa tidak memakai TOLT seperti rancangan awal?"**

> **Jawab:** Karena TOLT (Tobin & Capie, 1981) berbasis eksperimen sains-matematika (bandul, kelereng) yang jauh dari konteks konfigurasi layanan jaringan SMK. Saya menggantinya dengan **lima fase penalaran troubleshooting Jonassen & Hung (2006)** (identifikasi gejala, konstruksi ruang masalah, perumusan hipotesis, pengujian hipotesis, serta tindakan korektif dan verifikasi) yang autentik untuk domain VoIP, dipadukan dengan level kognitif Bloom revisi (C1–C5).

**Q22. "Bagaimana struktur tes pre-test dan post-test Anda?"**

> **Jawab:** Dua bentuk paralel: **Bentuk A untuk pre-test** dan **Bentuk B untuk post-test**. Masing-masing terdiri atas **20 butir target** dua tingkat (5 fase Jonassen × 4 butir) ditambah **4 butir kontrol NEDV** (fiber optik TP 2.4–2.5) = **24 butir** per bentuk, dikerjakan dalam 30–40 menit (usul 40 menit).

**Q23. "Bagaimana penskorannya?"**

> **Jawab:** Penskoran bergradasi polikotomis tiga tingkat (0, 1, 2) mengacu Treagust (1988) dan Azwar (2012): skor **2** jika jawaban dan alasan benar; **1** jika salah satu benar; **0** jika keduanya salah atau kosong. Skor maksimal target **40 poin** (maks 8 per fase), sedangkan skor NEDV (**maks 8 poin**) dianalisis terpisah.

**Q24. "Kenapa tidak ada uji coba butir di kelas lain? Bagaimana Anda menjamin validitas empirisnya?"**

> **Jawab:** Karena keterbatasan waktu kalender sekolah sebelum intervensi 12 Januari 2027 (KM-02). Mitigasinya dua lapis: (1) sebelum intervensi, seluruh 108 butir bank + 48 butir tes divalidasi isi oleh 2 penelaah (`P1` dosen ahli & `P2` guru TKJ mitra) memakai **Aiken's V ≥ 0,70** (dilaporkan deskriptif beserta kesepakatan $\ge 3$, KM-03) plus lembar **Kesetaraan A–B**; (2) analisis butir empiris dijalankan **hanya pada data pre-test Bentuk A (n = 39)** dengan aturan gugur yang **dikodekan dan dibekukan** (di-commit + hash SHA-256 tercatat di `analisis_butir_prepost.py`) sebelum pre-test berlangsung (KM-07). Statistik post-test dilaporkan tetapi **tidak pernah dipakai** untuk menggugurkan butir, sehingga menutup bias analisis.

**Q25. "Kenapa Bentuk A dan B tidak dibagikan bersilang (counterbalanced)?"**

> **Jawab:** Karena tanpa uji coba terpisah, analisis butir pre-test membutuhkan sampel sebesar mungkin. Jika bersilang, tiap bentuk hanya dikerjakan ±19–20 siswa sehingga korelasi butir-total dan Cronbach's α sangat tidak stabil. Dengan tidak bersilang (KM-01), Bentuk A dikerjakan seluruh **39 siswa**. Konsekuensinya — perbedaan kesukaran antarbentuk bisa tercampur dengan peningkatan — dikendalikan lewat pasangan butir paralel yang ditelaah kesetaraannya oleh penelaah, dan sisanya saya catat jujur di keterbatasan.

**Q26. "SUS cukup untuk mengukur kepraktisan?"**

> **Jawab:** Untuk persepsi siswa, ya — SUS 10 butir baku (tertanam di aplikasi tepat setelah post-test) dapat dibandingkan dengan ambang 68 dan skala kata sifat Bangor et al. (2008, 2009). Untuk sisi guru, saya melengkapinya dengan **pedoman wawancara semi-terstruktur** (kepraktisan dasbor, beban kerja, kegunaan penanda tebakan cepat & keluar aplikasi) serta **lembar observasi keterlaksanaan + tally** per pertemuan.

---

# E. Desain dan kausalitas

**Q27. "Kenapa tidak ada kelas kontrol?"**

> **Jawab:** Keterbatasan jumlah rombel paralel yang seragam dan pertimbangan ekuitas agar tidak ada kelas yang sengaja ditahan dari inovasi. Saya tidak menyebut ini eksperimen murni — ini **pra-eksperimen satu kelompok** dengan enam mekanisme kontrol internal: dua bentuk tes paralel A/B, **4 butir kontrol NEDV** (fiber optik), **analisis dosis-respons non-sirkular** terkontrol skor *pre-test*, penegasan konstruk penalaran, kode anonim, dan indikator kualitas data respons (RTE & keluar aplikasi).

**Q28. "N-Gain saja cukup?"**

> **Jawab:** Tidak, karena N-Gain peka terhadap skor awal dan pada sub-tes 3–4 butir berisiko pembagian nol ($0/0$) atau nilai negatif ekstrem. Melalui `evals/e6_learning_impact.py`, saya melaporkan gain mentah, *Aggregate Hake N-Gain*, *Safe Individual N-Gain* (dengan pengecualian aman kasus *ceiling* $S_{\text{pre}} = S_{\text{maks}}$), ukuran efek berpasangan Cohen's $d_z$, interval kepercayaan 95%, serta profil $d_z$ per fase Jonassen bersama RM-ANOVA atas **proporsi gain terstandar ($\Delta\% = (S_{\text{post}} - S_{\text{pre}})/S_{\text{maks,fase}}$)** atau Uji Friedman.

**Q29. "Bagaimana Anda tahu peningkatan bukan efek tes atau hanya efek 1 PC : 1 siswa?"**

> **Jawab:** Efek tes dikendalikan oleh **4 butir NEDV** (materi fiber optik yang tidak diajarkan; bila NEDV ikut naik signifikan, efek tes terdeteksi) dan penggunaan **Bentuk B** yang berbeda kasus dari Bentuk A. Sedangkan kontribusi spesifik LogiTrace di dalam ekosistem 1 PC : 1 siswa diuji lewat **analisis dosis-respons non-sirkular** (`evals/e6_learning_impact.py`): korelasi antara paparan perilaku sah di Zona B (jumlah butir non-RTE, volume butir ZPD, jumlah petunjuk, serta proporsi RTE) dengan capaian *post-test* sambil **mengontrol skor *pre-test* melalui korelasi parsial** ($r_{\text{parsial}}$). Estimasi penguasaan akhir $m$ tidak dicampur sebagai variabel dosis karena dipengaruhi skor benar/salah siswa itu sendiri.

**Q30. "Efek Hawthorne / efek kebaruan (novelty effect)?"**

> **Jawab:** Tidak bisa dihilangkan sepenuhnya, apalagi pada observasi pendahuluan terlihat siswa antusias pada alat baru. Mitigasinya: hipotesis tidak disampaikan ke siswa, tren keterlibatan (RTE dan jumlah butir) dari pertemuan pertama ke terakhir dilaporkan, dan efek kebaruan dicatat di keterbatasan §3.7.

**Q31. "4–5 pertemuan cukup untuk mengubah kemampuan bernalar?"**

> **Jawab:** Bukan untuk mengubah disposisi logika umum — saya tidak mengklaim itu. Yang diukur adalah **penalaran troubleshooting spesifik domain VoIP** (TP 2.3), di mana 4–5 pertemuan (@ 3 JP) cukup untuk melihat perubahan performa diagnosis berlapis.

---

# F. Teknis, jaringan lab, dan privasi (KM-04, KM-05, KM-06)

**Q32. "Berapa latensinya?"**

> **Jawab:** Mesin penguasaan dan pemilih butir deterministik di bawah **10 ms**. Penyajian petunjuk berjalan pada mode `pregenerated` langsung dari lokal di bawah **50 ms** tanpa internet. Pada uji beban 39 siswa serentak (SQLite mode WAL + `busy_timeout` 30 detik), tercatat **0 galat** dengan p95 kirim jawaban tes **0,07 detik**. Latensi DeepSeek saat pembangkitan di muka (p50 = 1,5 detik, p95 = 2,2 detik) tidak memengaruhi jalannya kelas.

**Q33. "Berapa biayanya?"**

> **Jawab:** Sangat rendah dan hanya terjadi sekali di muka (pembangkitan 108 label + 324 petunjuk lewat API DeepSeek sebelum kelas dimulai). Selama kelas berlangsung biaya operasional API adalah **nol** karena memakai mode `pregenerated`. Seluruh biaya API dicatat transparan pada jalur E5.

**Q34. "Bagaimana jika Wi-Fi sekolah bermasalah atau bentrok dengan jaringan praktik VoIP?"**

> **Jawab:** LogiTrace **tidak** memakai Wi-Fi sekolah dan **tidak** dicolokkan ke switch praktik VoIP (yang berisi 20 VM server DHCP Asterisk). Saya menyiapkan **AP/router khusus tanpa koneksi internet (WAN kosong)** untuk ponsel siswa, dengan laptop server tersambung kabel LAN ber-IP tetap (`192.168.50.10`). Gladi teknis dilakukan sebelum pelaksanaan, dilengkapi cadangan daya dan salinan DB lewat `cadangkan_db.py`.

**Q35. "Bagaimana privasi siswa dan kepatuhan UU PDP?"**

> **Jawab:** Seluruh data siswa (kode anonim `std_01`–`std_39`, jawaban, waktu respons, persetujuan) tersimpan eksklusif di SQLite lokal laptop peneliti dan **tidak pernah dikirim ke DeepSeek**. DeepSeek hanya memproses teks materi/butir di muka (tanpa opsi/kunci/data siswa) di server luar Indonesia, dan hal ini dijelaskan secara terbuka pada halaman persetujuan aplikasi.

**Q36. "Persetujuan hanya centang di aplikasi tanpa tanda tangan orang tua — bagaimana dengan UU PDP?"**

> **Jawab:** Saya mengakui risikonya secara terbuka di Bab 3 (§3.6 dan §3.7 keterbatasan no. 12). Pertimbangannya: siswa berusia ±17 tahun, data yang dicatat anonim tanpa data pribadi sensitif yang keluar dari laptop, tidak ada data siswa yang dikirim ke LLM, dan kegiatan merupakan bagian pembelajaran reguler; siswa bebas menolak (tetap belajar dengan LKPD) atau mundur kapan saja tanpa akibat nilai. Saat bimbingan proposal, dosen pembimbing menetapkan bahwa perizinan resmi kampus (UPI) dan sekolah (SMKN 4 Bandung) beserta *assent* elektronik di aplikasi memadai tanpa menambah surat pemberitahuan orang tua (*opt-out*) terpisah. Namun karena UU No. 27 Tahun 2022 tetap mengategorikan usia di bawah 18 tahun sebagai anak, aspek hukum ini tetap saya laporkan secara jujur dalam bagian keterbatasan penelitian.

**Q37. "Kalau guru tidak membuka dasbor?"**

> **Jawab:** Itu akan terekam pada data kesetiaan perlakuan (*treatment fidelity*) dan catatan observasi keterlaksanaan + wawancara guru. Jika penggunaan dasbor rendah, hal tersebut dilaporkan jujur sebagai temuan implementasi, bukan disembunyikan.

**Q38. "Bisa dipakai di sekolah atau mata pelajaran lain?"**

> **Jawab:** Ya, secara arsitektur bersifat *plug-in* pada data: mengganti materi cukup dengan menyusun dokumen KC, indikator, bank soal, dan menjalankan pipeline RAG di muka tanpa mengubah kode mesin L3 (dimensi *Reusability* pada LORI 2.0).

---

# G. Lapangan

**Q39. "Siswa bisa saling mencontek atau asal klik?"**

> **Jawab:** Pada kuis adaptif, butir yang disajikan berbeda antar siswa sesuai estimasi penguasaan, dan ada dua penanda kualitas data: **tebakan cepat (RTE)** berbasis waktu baca server (tidak mengubah $m$ dan muncul di dasbor guru) serta **pencatatan keluar aplikasi** (`focus_events`). Pada tes pre/post, data seluler dimatikan dan pengerjaan diawasi langsung.

**Q40. "Kalau ada siswa tanpa ponsel atau baterai habis?"**

> **Jawab:** Disiapkan terminal daya/power-bank di meja dan perangkat cadangan; bila terpaksa berpasangan, data dicatat terpisah dan dikeluarkan dari analisis individual (jumlahnya dilaporkan).

**Q41. "Guru sudah sibuk; ini menambah beban?"**

> **Jawab:** Beban utama ada di tahap persiapan (telaah soal dan petunjuk sebelum kelas). Saat kelas berjalan, guru cukup memantau satu layar dasbor ("Bantu sekarang" dan topik yang perlu dibahas ulang) tanpa input manual per siswa. Dampak nyata pada beban kerja guru dievaluasi langsung melalui wawancara pasca-intervensi.

**Q42. "Bagaimana kalau listrik atau laptop bermasalah di tengah sesi?"**

> **Jawab:** Setiap respons kuis dan tes langsung disimpan ke SQLite secara *append-only* per butir (siswa dapat melanjutkan dari butir terakhir setelah muat ulang). Basis data dicadangkan setiap selesai pertemuan lewat `cadangkan_db.py`, dan LKPD kertas tersedia sebagai cadangan darurat.

---

# H. Kontribusi dan batas

**Q43. "Apa kontribusi teoretisnya, bukan hanya produk?"**

> **Jawab:** Dua hal: (1) bukti empiris sejauh mana pelacakan pengetahuan tanpa korpus perilaku (*training-free KT*) berbasis konten kurikulum + aturan deterministik dapat memprediksi respons siswa SMK dibandingkan empat *baseline* tanpa pelatihan (termasuk *BKT prior standar*); (2) operasionalisasi penalaran troubleshooting lima fase Jonassen dalam sistem evaluasi formatif adaptif kejuruan.

**Q44. "Apa yang bisa direplikasi sekolah lain?"**

> **Jawab:** Skema dokumen KC/indikator, pipeline RAG BM25 + pemeriksa kebocoran, mesin penguasaan deterministik, lembar validasi Aiken's V/LORI, serta panduan jaringan AP terisolasi — semuanya terbuka di repositori. Sekolah cukup menyusun konten materinya sendiri.

**Q45. "Saran penelitian lanjutan?"**

> **Jawab:** Empat: (1) kuasi-eksperimen dengan kelas pembanding; (2) uji retensi jangka panjang (3–6 bulan); (3) perbandingan langsung dengan model DKT terlatih ketika korpus interaksi sudah cukup besar; (4) kalibrasi ambang tebakan cepat secara normatif dari data lapangan.

---

# I. Pertanyaan yang paling menekan

**Q46. "Apa bagian terlemah dari penelitian Anda?"**

> **Jawab:** Empat hal utama yang semuanya saya tulis di §3.7: tidak ada kelompok kontrol luar; satu sekolah/satu rombel; tidak ada uji coba butir terpisah sehingga analisis butir dilakukan pada pre-test (mitigasi: Aiken's V + aturan gugur dibekukan sebelum post-test); serta pembagian tes A/B tidak bersilang (mitigasi: telaah kesetaraan A–B).

**Q47. "Kalau hasilnya negatif (misalnya E3 tidak mengalahkan baseline), apa kontribusinya?"**

> **Jawab:** Tetap bernilai ilmiah dan lebih jujur. Hasil negatif pada E3 menunjukkan batas konkret pendekatan tanpa-latih di domain vokasi — informasi penting bagi peneliti dan sekolah sebelum mengadopsi sistem serupa.

**Q48. "Kenapa judul proposal masih menyebut Deep Knowledge Tracing, padahal mesinnya deterministik?"**

> **Jawab:** Judul awal disusun sebelum keputusan pergeseran ke aturan deterministik + RAG di muka; pada revisi proposal Bab 1–3 per 13 Desember 2026 (*tracked changes* ronde-2) sudah dipasang **Opsi A** (*Pengembangan Sistem Evaluasi Formatif Adaptif Berbasis Knowledge Tracing Tanpa-Latih dan RAG ...*) agar 100% selaras isi, dan saat ini menunggu pengesahan resmi dosen pembimbing.

**Q49. "Kalau LLM atau DeepSeek tidak boleh dipakai?"**

> **Jawab:** Sistem inti tetap berjalan penuh. DeepSeek hanya dipakai di muka untuk membantu membangkitkan draf label dan petunjuk. Mesin utama (pelacakan penguasaan deterministik, pemilihan butir ZPD + DAG, RTE, tes pre/post, dasbor guru) tidak bergantung pada LLM sama sekali, dan petunjuk bisa ditulis manual oleh guru.

**Q50. "Kenapa penelitian ini layak dipertahankan sebagai skripsi?"**

> **Jawab:** Karena berangkat dari masalah nyata hasil observasi di SMKN 4 Bandung (rasio 1:2 dan pola pencarian bantuan eksekutif), dirancang sesuai kondisi riil lab (tanpa internet, 39 ponsel serentak, SQLite lokal), dan setiap klaimnya punya protokol bukti yang transparan dan dibekukan sebelum data diambil — termasuk pengakuan jujur atas batas-batasnya.

---

## Lampiran: angka yang harus Anda hafal

| Angka | Arti |
|:--|:--|
| **39** | Jumlah siswa XI TKJ 1 SMKN 4 Bandung (sensus; 20 PC = rasio 1:2) |
| **±12 Jan 2027** | Awal intervensi materi Layanan VoIP (TP 2.3) |
| **4–5** | Jumlah pertemuan tatap muka (@ 3 JP / ±135 menit) |
| **9** | Jumlah Knowledge Components (KC) VoIP (dengan 13 sisi DAG) |
| **27** | Jumlah indikator kompetensi (3 per KC; Bloom C1–C5 + 5 fase Jonassen) |
| **108** | Butir bank soal formatif (4 per indikator; 12 per KC: 4 mudah, 4 sedang, 4 sulit) |
| **324** | Petunjuk Sokratik RAG (108 butir × 3 tingkat; dibangkitkan di muka via BM25 + DeepSeek) |
| **96** | Potongan basis pengetahuan VoIP untuk retrieval BM25 |
| **24** | Butir per bentuk tes (20 target + 4 NEDV fiber optik; Bentuk A pre, Bentuk B post, tidak bersilang) |
| **40 / 8** | Skor maksimal tes target (20 × 2) dan NEDV (4 × 2), penskoran polikotomis 0/1/2 |
| **6** | Butir kalibrasi cold-start (`is_calibration = true`, dikeluarkan dari E3) |
| **546** | Irisan 14 butir adaptif pertama pasca-kalibrasi (39 siswa × butir 7–20); E3 utama memakai seluruh interaksi adaptif non-RTE lintas sesi |
| **0,60–0,85** | Pita peluang benar ZPD untuk pemilihan butir adaptif |
| **V ≥ 0,70** | Target validitas isi Aiken's V dari 2 penelaah (`P1` dosen & `P2` guru; $n = 2$ diskret deskriptif + kesepakatan $\ge 3$) |
| **κ ≥ 0,60** | Target kesepakatan label pipeline RAG vs konsensus pakar (E1) |
| **ICC(2,1) ≥ 0,70** | Target kesepakatan penilai (`D1` dosen vs guru) pada subsampel 54 petunjuk (E2) |
| **SUS ≥ 68** | Target skor kepraktisan pengguna (E5) |
| **0,46 / 0,436** | Daya uji 80% ($n = 39, \alpha = 0{,}05$): beda berpasangan $d_z \approx 0{,}46$; korelasi dosis-respons $r \ge 0{,}436$ ($r = 0{,}35$ hanya ~59,2%) |
| **132** | Total uji otomatis (`pytest`) yang lulus (`122` sistem/VoIP + `10` regresi rujukan) |
| **< 10 ms / < 50 ms** | Latensi mesin deterministik L3 (< 10 ms) & saji petunjuk `pregenerated` (< 50 ms) |
| **0 galat / 0,07 s** | Hasil uji beban 39 siswa serentak (SQLite WAL; p95 kirim jawaban tes 0,07 detik) |
