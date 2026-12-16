**PROPOSAL SKRIPSI**

**PENGEMBANGAN SISTEM EVALUASI FORMATIF ADAPTIF BERBASIS KNOWLEDGE TRACING TANPA-LATIH DAN RAG DALAM PEMBELAJARAN STATION ROTATION UNTUK MENINGKATKAN PENALARAN TROUBLESHOOTING LAYANAN VOIP SISWA SMK**

Disusun untuk memenuhi salah satu syarat memperoleh gelar Sarjana Pendidikan (S.Pd.) pada Program Studi Pendidikan Ilmu Komputer

*[Logo Universitas Pendidikan Indonesia — lihat `proposal_skripsi_bab_1_2_3_revisi_voip.docx`]*

Oleh:

**Fajari Arkan Fadhlurrahman**

**NIM. [disamarkan]**

**PROGRAM STUDI PENDIDIKAN ILMU KOMPUTER**

**FAKULTAS PENDIDIKAN MATEMATIKA DAN ILMU PENGETAHUAN ALAM**

**UNIVERSITAS PENDIDIKAN INDONESIA**

**BANDUNG**

**2026**

**KATA PENGANTAR**

Puji dan syukur senantiasa penulis panjatkan ke hadirat Tuhan Yang Maha Esa atas limpahan rahmat dan karunia-Nya sehingga penulis dapat menyelesaikan penyusunan naskah proposal skripsi ini sebagai salah satu syarat akademis untuk menempuh mata kuliah Skripsi pada Program Studi Pendidikan Ilmu Komputer, FPMIPA, Universitas Pendidikan Indonesia.

Proposal ini merancang pengembangan sistem evaluasi formatif adaptif **LogiTrace** (*Training-Free Knowledge Tracing* berbasis basis pengetahuan kurikulum, *Retrieval-Augmented Generation* di muka, dan aturan penguasaan deterministik) yang diintegrasikan ke dalam pembelajaran *Station Rotation* dengan strategi *Device-Purpose Split* untuk melatih kemampuan *Logical Thinking* siswa kelas XI TKJ 1 SMKN 4 Bandung pada materi layanan *Voice over IP* (VoIP).

Penulis menyampaikan rasa hormat dan terima kasih yang mendalam kepada:

1. Bapak/Ibu Dosen Pembimbing Skripsi Departemen Pendidikan Ilmu Komputer FPMIPA UPI yang senantiasa meluangkan waktu, memberikan bimbingan yang kritis, arahan metodologis yang ketat, serta motivasi berharga bagi penyempurnaan desain penelitian ini.

2. Ketua dan Sekretaris Departemen Pendidikan Ilmu Komputer FPMIPA UPI beserta seluruh jajaran dosen dan tenaga kependidikan atas bekal keilmuan dan fasilitasi selama masa perkuliahan.

3. Bapak Yofi Fikri Islami Anshary, S.Pd., selaku guru kejuruan Konsentrasi Keahlian Teknik Komputer dan Jaringan (TKJ) SMKN 4 Bandung, atas keterbukaan kemitraan, wawasan empiris kondisi laboratorium, dan kerja sama selama studi pendahuluan.

4. Kedua orang tua dan keluarga tercinta atas untaian doa yang tiada putus, pengorbanan, kasih sayang, dan dukungan moral material yang senantiasa menjadi sumber kekuatan penulis.

5. Rekan-rekan mahasiswa Program Studi Pendidikan Ilmu Komputer FPMIPA UPI angkatan 2023 atas diskusi ilmiah, solidaritas, dan kebersamaan dalam proses akademik.

Penulis menyadari bahwa naskah proposal ini masih memiliki keterbatasan. Kritik dan masukan yang membangun sangat penulis harapkan demi kesempurnaan implementasi penelitian di masa mendatang. Semoga karya ini dapat memberikan sumbangsih nyata bagi inovasi teknologi pendidikan kejuruan di Indonesia.

Bandung, 2026

Penulis,

**Fajari Arkan Fadhlurrahman**

NIM. [disamarkan]

**DAFTAR ISI**

- **KATA PENGANTAR**
- **BAB I PENDAHULUAN:** 1.1 Latar Belakang · 1.2 Rumusan Masalah · 1.3 Tujuan Penelitian · 1.4 Manfaat Penelitian · 1.5 Struktur Organisasi Skripsi
- **BAB II TINJAUAN PUSTAKA:** 2.1 Peta Literatur SLR · 2.2 Evaluasi Formatif & ZPD · 2.3 Pelacakan Pengetahuan (BKT, DKT, Training-Free RAG-KT) · 2.4 Arsitektur Tiga Lapis LogiTrace (L1–L3) · 2.5 Blended Learning *Station Rotation* & *Device-Purpose Split* · 2.6 *Logical Thinking* & 5 Fase *Troubleshooting* Jonassen · 2.7 Layanan VoIP (TP 2.3) · 2.8 Kajian Metodologis · 2.9 Penelitian Terdahulu · 2.10 Kerangka Berpikir
- **BAB III METODOLOGI PENELITIAN:** 3.1 Jenis & Model ADDIE · 3.2 Prosedur R&D (Studi Pendahuluan, Tahap ADDIE, Pelaporan) · 3.3 Desain Uji Coba & Subjek Sensus · 3.4 Instrumen Pengumpulan Data (Non-Tes, Bank Soal & Tes A/B, CTT, Skema DB) · 3.5 Rencana Evaluasi E1–E6 & Kesetiaan Perlakuan · 3.6 Etika & Keamanan Data · 3.7 Keterbatasan · 3.8 Jadwal & Peta Jalan
- **DAFTAR PUSTAKA**
- **LAMPIRAN:** Lampiran 1 (LORI 2.0) · Lampiran 2 (Ahli Materi VoIP) · Lampiran 3 (SUS) · Lampiran 4 (Kisi-kisi Tes *Troubleshooting*) · Lampiran 5 (Contoh Dokumen KC & DAG)

**BAB I
PENDAHULUAN**

**1.1 Latar Belakang Masalah**

Industri jaringan komputer menuntut lulusan Sekolah Menengah Kejuruan (SMK) tidak hanya terampil mengoperasikan perangkat, tetapi juga memiliki kemampuan berpikir logis (*logical thinking*) untuk menganalisis kausalitas sistem dan mendiagnosis gangguan teknis (Bohle Carbonell et al., 2014; Wardani et al., 2022; Wing, 2006). Amanat pendidikan kejuruan dalam UU No. 20 Tahun 2003 (Republik Indonesia, 2003) menuntut pembelajaran ditopang evaluasi formatif yang bersifat diagnostik—mendeteksi miskonsepsi sejak dini dan menyediakan umpan balik terarah agar siswa berkembang menjadi praktisi adaptif, bukan sekadar penghafal prosedur (Black & Wiliam, 1998; Hattie & Timperley, 2007; Sadler, 1989).

Di lapangan, evaluasi formatif SMK masih didominasi tes seragam dan statis yang mengabaikan perbedaan kecepatan belajar, sementara praktik laboratorium kerap terjebak pada penyelesaian tugas mekanis tanpa pemahaman logika (Robins et al., 2003; Sudira, 2017). Kondisi ini terkonfirmasi melalui studi pendahuluan di SMKN 4 Bandung (Konsentrasi Keahlian TKJ). Berdasarkan wawancara dengan guru kejuruan (Bapak Yofi Fikri Islami Anshary, S.Pd.) dan observasi kelas XI TKJ 1 pada mata pelajaran Teknologi Jaringan Kabel dan Nirkabel (18 November 2026), kelas ini dinilai guru paling banyak mengalami kesulitan evaluasi formatif dibandingkan kelas paralel (penilaian guru tanpa rekap nilai). Saat praktik terhenti, sebagian besar siswa langsung memanggil guru—termasuk untuk kendala yang penjelasannya sudah tersedia pada lembar kerja—dan jarang menelusuri sumber secara mandiri; pola ini mencerminkan pencarian bantuan eksekutif alih-alih instrumental (Nelson-Le Gall, 1981). Disepakati bersama guru bahwa intervensi berfokus pada layanan *Voice over IP* (VoIP) TP 2.3 pada Januari 2027 karena menuntut diagnosis berlapis (jaringan, registrasi, lalu panggilan).

Kesenjangan tersebut diperberat oleh keterbatasan fasilitas laboratorium: 20 unit PC untuk 39 siswa (rasio rata-rata 1:2) memicu fenomena pasangan dominan-pasif, sehingga siswa pasif sulit dinilai penguasaan individunya dan bimbingan diagnostik guru baru terjadi saat remedial akhir (Truitt & Ku, 2018).

Untuk mempersonalisasi asesmen, literatur AIEd mengajukan paradigma *Knowledge Tracing* (KT) guna memetakan penguasaan konsep secara sekuensial (Corbett & Anderson, 1994; Piech et al., 2015; Abdelrahman et al., 2023; Shen et al., 2024). Namun, Tinjauan Sistematis (SLR) terhadap 21 artikel Scopus (2021–2026) mengungkap tiga celah kritis:

1. **Keterbatasan DKT pada Data Terbatas (*Small Data Regime*):** Model *Deep Knowledge Tracing* (DKT) menuntut ratusan ribu interaksi; pada skala satu kelas SMK (39 siswa), pelatian jaringan saraf mengalami *overfitting* parah dan gagal memprediksi penalaran langka ($F_1 = 0{,}0$; Nkambou et al., 2023), sementara pendekatan transfer seperti CLST pada 8 siswa baru mencapai AUC 0,635–0,689 dan tetap butuh *fine-tuning* LoRA (Jung et al., 2025).

2. **Ketiadaan Konstruk Penalaran Logis Domain Kejuruan:** Mayoritas studi memakai dataset matematika atau pemrograman umum (seperti ASSISTments dan EdNet); hanya dua studi dari satu kelompok peneliti yang membahas logika formal (Nkambou et al., 2023; Tato & Nkambou, 2022), dan belum ada yang mengukur *logical thinking* pada kurikulum jaringan vokasi.

3. **Kesenjangan Prediksi Luring dan Intervensi Kelas Nyata:** Sebagian besar riset KT hanya menguji akurasi pada log luring tanpa kontrol desain kelas nyata (Shukla et al., 2026; Wang et al., 2024, 2026; Zhao et al., 2026), dan tutor LLM sering langsung memberi jawaban akhir sehingga merusak pergulatan kognitif produktif (*productive struggle*) siswa (Wang et al., 2026).

Menjawab ketiga celah tersebut, penelitian ini menggeser kebutuhan data dari korpus perilaku siswa ke korpus konten kurikulum melalui sistem **LogiTrace** (*Training-Free Knowledge Tracing*). LogiTrace memadukan *Retrieval-Augmented Generation* (RAG) berbasis BM25 dan LLM terbekukan (DeepSeek) pada pipeline pra-kelas untuk pelabelan semantik ganda dan penyusunan petunjuk Sokratik (*Guiding, Not Solving*; mode *pregenerated* luring di kelas), dengan aturan pembaruan penguasaan deterministik yang transparan (< 1 ms). Secara instruksional, LogiTrace diorkestrasikan melalui *blended learning* tipe *Station Rotation* satu ruangan dengan strategi *Device-Purpose Split*: separuh kelas mengerjakan kuis adaptif mandiri di ponsel pribadi bersama bimbingan guru bergerak (*roving teacher*), sementara separuh lainnya berpraktik fisik di lab dengan rasio ideal 1 PC : 1 siswa tanpa waktu transisi antar-ruangan (*zero transit loss*).

Berdasarkan landasan tersebut, penelitian pengembangan (*Research and Development*) ini berjudul:

***"Pengembangan Sistem Evaluasi Formatif Adaptif Berbasis Knowledge Tracing Tanpa-Latih dan RAG dalam Pembelajaran Station Rotation untuk Meningkatkan Penalaran Troubleshooting Layanan VoIP Siswa SMK"***

**1.2 Rumusan Masalah**

Berdasarkan batasan masalah dan identifikasi kesenjangan di atas, rumusan masalah dalam penelitian ini dirumuskan sebagai berikut:

1. Bagaimana rancang bangun sistem web evaluasi formatif adaptif LogiTrace berbasis arsitektur tiga lapis (*Knowledge Base*, *Item Indexing*, dan *Deterministic Runtime Engine* dengan agen RAG tiga pemicu) yang terintegrasi ke dalam model pembelajaran *Station Rotation*?

2. Bagaimana kelayakan (validitas isi, mutu petunjuk, dan kepraktisan) sistem LogiTrace berdasarkan penilaian ahli materi dan ahli media mengacu pada rubrik LORI 2.0, kesepakatan pelabelan semantik Cohen's $\kappa$, serta respons penerimaan siswa menggunakan instrumen *System Usability Scale* (SUS)?

3. Bagaimana akurasi prediksi status penguasaan konsep sistem LogiTrace pada fase pasca-kalibrasi apabila dibandingkan secara empiris terhadap empat model pembanding tanpa pelatihan (*base rate*, *running accuracy*, *difficulty-only model*, dan *BKT prior standar*)?

4. Bagaimana peningkatan kemampuan *Logical Thinking* siswa setelah mengikuti model pembelajaran *Station Rotation* berbantuan LogiTrace sebagai satu kesatuan ekosistem pembelajaran terpadu, bagaimana profil ukuran efek peningkatannya di seluruh fase kognitif penalaran troubleshooting Jonassen (*Symptom Recognition*, *Problem Space Construction*, *Fault Hypothesis Generation*, *Hypothesis Testing & Evaluation*, dan *Corrective Action & Verification*), serta bagaimana kontribusi spesifik interaksi digital siswa dianalisis melalui hubungan dosis-respons (*dosage-response*)?

**1.3 Tujuan Penelitian**

Berdasarkan rumusan masalah tersebut, tujuan yang hendak dicapai dalam penelitian ini adalah:

1. Menghasilkan produk web evaluasi formatif adaptif LogiTrace dengan arsitektur tiga lapis yang menghubungkan basis pengetahuan kurikulum, pelabelan otomatis LLM, mesin inferensi penguasaan deterministik, dan tiga pemicu agen RAG ke dalam sintaks pembelajaran *Station Rotation*.

2. Menguji kelayakan sistem LogiTrace ditinjau dari validitas media dan materi berbasis LORI 2.0, konsistensi pelabelan pakar versus model, mutu pedagogis petunjuk Sokratik, serta tingkat kepraktisan pengguna (*usability*) berbasis skor SUS.

3. Mengukur dan membuktikan akurasi prediktif sistem LogiTrace pasca-kalibrasi secara ketat terhadap empat model *baseline* tanpa pelatihan (tiga pembanding non-KT dan *BKT prior standar*) menggunakan metrik akurasi, *Brier score*, AUC, uji berpasangan level siswa, *cluster bootstrap*, serta McNemar pelengkap.

4. Menganalisis besaran peningkatan kemampuan *Logical Thinking* siswa melalui analisis *N-Gain* dan ukuran efek berpasangan *Cohen's* $d_z$, memetakan profil keseimbangan peningkatan di seluruh fase kognitif penalaran troubleshooting Jonassen melalui analisis komparatif ukuran efek dan uji Repeated Measures ANOVA, serta membuktikan kontribusi empiris interaksi sistem melalui analisis hubungan dosis-respons (*dosage-response relationship*).

**1.4 Manfaat Penelitian**

1. **Manfaat Teoretis:** Membuktikan kelayakan *Training-Free Knowledge Tracing* pada domain kejuruan tanpa korpus perilaku besar serta menyumbangkan pemetaan ganda *Knowledge Component* (KC) × indikator kompetensi, level kognitif Bloom revisi, dan fase *troubleshooting* Jonassen pada layanan VoIP.
2. **Manfaat Praktis bagi Sekolah dan Guru:** Mengatasi rasio lab 1 PC : 2 siswa menjadi 1:1 melalui *Device-Purpose Split* tanpa pengadaan perangkat baru, serta membekali guru dengan dasbor orkestrasi kelas *real-time* untuk bimbingan diagnostik terarah.
3. **Manfaat Praktis bagi Siswa:** Menyediakan latihan adaptif sesuai ZPD, bantuan Sokratik bertahap tanpa membocorkan jawaban, dan kesempatan penuh mengoperasikan PC saat praktikum mandiri.

**1.5 Struktur Organisasi Skripsi**

- **BAB I Pendahuluan:** Latar belakang empiris SMKN 4 Bandung dan 3 celah SLR, rumusan masalah, tujuan, manfaat, serta struktur penulisan.
- **BAB II Tinjauan Pustaka:** Landasan evaluasi formatif dan ZPD, pergeseran dari BKT/DKT ke *Training-Free RAG-KT*, arsitektur L1–L3, *Station Rotation*, penalaran *troubleshooting* Jonassen, materi layanan VoIP (TP 2.3), landasan metodologis, matriks 21 studi SLR, dan kerangka berpikir.
- **BAB III Metodologi Penelitian:** Prosedur R&D ADDIE, desain pra-eksperimen satu kelompok (tes A/B dan kontrol NEDV), sensus 39 siswa XI TKJ 1, instrumen tes/non-tes, jalur evaluasi E1–E6, etika data, keterbatasan, dan jadwal 14 minggu.
- **BAB IV Hasil Penelitian dan Pembahasan:** Hasil perancangan sistem, validasi ahli & telaah guru (E1–E2), akurasi prediksi vs 4 *baseline* (E3), reproduktifitas RAG (E4), kepraktisan SUS (E5), dan dampak *Logical Thinking* serta dosis-respons (E6).
- **BAB V Kesimpulan, Implikasi, dan Rekomendasi:** Simpulan, implikasi pedagogis-teknologis, keterbatasan, dan saran riset lanjutan.

**BAB II
TINJAUAN PUSTAKA**

**2.1 Peta Literatur dan Paradigma Pergeseran Data Berbasis SLR (2021–2026)**

Penelitian ini dibangun di atas sintesis kritis **Tinjauan Sistematis (Systematic Literature Review / SLR)** terhadap 21 artikel Scopus (2021–2026) yang mengkaji penerapan *Knowledge Tracing* (KT) dalam pemodelan penalaran logis, pemecahan masalah, dan pemrograman pada lingkungan pembelajaran adaptif dan ITS. Peta konseptual yang menghubungkan domain kejuruan teknik jaringan komputer dengan inovasi pemodelan kognitif cerdas tanpa pelatihan (*Training-Free Knowledge Tracing*) diilustrasikan pada Gambar 2.1.

*[Gambar 2.1 — lihat ilustrasi pada `proposal_skripsi_bab_1_2_3_revisi_voip.docx`]*

**Gambar 2.1** Peta Konseptual Integrasi Sistem LogiTrace dalam Pembelajaran Kejuruan

Berdasarkan sintesis SLR, literatur KT mutakhir dikelompokkan ke dalam empat arus arsitektur utama:

1. **Model Psikometrik, Probabilistik, dan Faktorisasi:** Menangani data jarang dan granularitas langkah tanpa jaringan saraf berulang (Jadhav et al., 2023; Samonte et al., 2024; Wang et al., 2021; Xia et al., 2026; Zhang et al., 2025).

2. **Model Sekuensial dan Atensi Berpengetahuan Pakar:** Mengintegrasikan struktur graf konsep atau jaringan Bayesian buatan pakar untuk menstabilkan DKT pada sampel kecil (Huang et al., 2024; Nkambou et al., 2023; Tato & Nkambou, 2022; Xu et al., 2024).

3. **Model Graf dan Hipergraf Spasio-Temporal:** Memodelkan relasi tingkat tinggi antarkonsep serta dimensi afektif siswa (Huang et al., 2026; Li, 2026).

4. **Model Terintegrasi Large Language Models (LLM):** Memanfaatkan kekuatan representasi semantik LLM untuk anotasi kesulitan teks soal, ekstraksi penyebab kesalahan, dan penyusunan petunjuk Sokratik (Jung et al., 2025; Liang et al., 2023; Park et al., 2026; Shao et al., 2026; Shukla et al., 2026; Wang et al., 2026; Yang et al., 2025; Zhao et al., 2026).

Tabel 2.1 mempertegas perbandingan paradigma antara DKT konvensional dengan sistem LogiTrace yang dikembangkan dalam penelitian ini.

**Tabel 2.1** Perbandingan Paradigma: DKT Konvensional vs Sistem LogiTrace (RAG-KT)

| **Dimensi Komparasi** | **Model Jaringan Saraf (DKT / RNN)** | **Sistem LogiTrace (RAG-KT)** |
| --- | --- | --- |
| **Hakikat Pemodelan Kognitif** | Estimasi probabilitas variabel laten (*latent state*) dari data perilaku masa lalu via *backpropagation* | Pembaruan status penguasaan berbasis aturan heuristik deterministik dipadukan dengan indeks semantik kurikulum |
| **Model Prediksi** | Jaringan saraf tiruan dilatih pada 100.000+ data interaksi | Tidak ada pelatihan model (*training-free*); aturan penguasaan deterministik eksplisit (< 1 ms) |
| **Representasi Pengetahuan** | Tersirat (*implicit*) di dalam matriks bobot jaringan numerik | Tertulis eksplisit dalam dokumen basis pengetahuan kurikulum yang dapat dibaca manusia |
| **Adaptasi Materi Baru** | Menuntut pengumpulan dataset baru dan pelatihan ulang (*retraining*) | Cukup menyunting dan memperbarui dokumen basis pengetahuan kurikulum |
| **Pemahaman Butir Soal** | Ko-okurensi statistik biner jawaban benar/salah | Representasi semantik: potongan basis pengetahuan kurikulum diambil dengan BM25 lalu LLM membaca teks soal bersama konteks hasil retrieval |
| **Kebutuhan Data Minimum** | Korpus perilaku siswa berskala besar (*behavioral corpus*) | Korpus konten kurikulum yang terstruktur (*content corpus*) |
| **Metrik Evaluasi Utama** | Nilai global AUC (*Area Under ROC Curve*) | Akurasi pemetaan pakar ($\kappa$), akurasi prediksi pasca-kalibrasi, reliabilitas sistem |
| **Transparansi / Keterlacakan** | Kotak hitam (*black box*); sulit diverifikasi logikanya | Deterministik transparan; setiap pembaruan nilai penguasaan memiliki arti pedagogis dan dapat diaudit |

Kalimat kunci yang melandasi kebaruan ini adalah: *"Kebutuhan data bergeser dari korpus perilaku siswa ke korpus konten kurikulum."* Pergeseran inilah yang memungkinkan domain pendidikan vokasi yang tidak memiliki dataset publik berskala besar tetap dapat menerapkan asesmen adaptif cerdas secara valid.

**2.2 Evaluasi Formatif Adaptif dan Scaffolding Sokratik**

**2.2.1 Konsep dan Fungsi Evaluasi Formatif Diagnostik**

Evaluasi pendidikan membedakan dua orientasi utama: evaluasi sumatif (*assessment of learning*) yang bertujuan menetapkan vonis nilai akhir, dan evaluasi formatif (*assessment for learning*) yang berfungsi memperbaiki proses pembelajaran yang sedang berjalan (Black & Wiliam, 1998; Shute, 2008). Dalam konteks pendidikan kejuruan, evaluasi formatif mengemban fungsi diagnostik yang vital (Sudira, 2017). Evaluasi formatif diagnostik bertujuan mendeteksi miskonsepsi kognitif siswa sedini mungkin agar tidak berakumulasi menjadi kegagalan performa unjuk kerja di laboratorium.

Umpan balik formatif yang berkualitas harus memenuhi siklus *Feed Up* (kejelasan target kompetensi), *Feed Back* (posisi pemahaman saat ini), dan *Feed Forward* (rekomendasi tindakan perbaikan) (Hattie & Timperley, 2007). Dalam sistem LogiTrace, ketiga fungsi ini dioperasionalkan secara otomatis: sistem mendeteksi titik anomali penalaran siswa, memperbarui status penguasaan konsep, dan mengarahkan siswa ke materi prasyarat atau memberikan bantuan terarah.

**2.2.2 Personalisasi Pembelajaran dan Asesmen Adaptif dalam ZPD**

Personalisasi pembelajaran bertumpu pada teori perkembangan kognitif sosial Vygotsky (1978), khususnya konsep *Zone of Proximal Development* (ZPD). ZPD mendefinisikan rentang antara kemampuan pemecahan masalah mandiri siswa dengan tingkat kemampuan potensial yang dapat dicapai melalui bimbingan orang dewasa atau rekan sebaya yang lebih kompeten. Agar pembelajaran berlangsung efektif di dalam ZPD, lingkungan belajar harus menyediakan bantuan bertahap (*scaffolding*) yang dapat memudar (*fading*) seiring meningkatnya kemandirian siswa (Wood et al., 1976).

Mengadopsi prinsip desain dari Wang et al. (2026) dalam sistem SHARP (*Socratic Hinting for AI-Reinforced Programming*), bantuan pedagogis AI tidak boleh bertindak sebagai penjawab langsung (*direct solver*) yang merampas otonomi pembelajar. Oleh karena itu, bantuan Sokratik pada LogiTrace disajikan secara berjenjang dalam tiga level: Level 1 (mengarahkan fokus perhatian), Level 2 (memberikan satu langkah penalaran perantara), dan Level 3 (menyajikan kerangka konseptual penyelesaian). Bantuan ini dirancang secara ketat dengan pengaman kebocoran (*leakage guard*) agar tidak membocorkan kunci jawaban akhir, sehingga proses pergulatan kognitif produktif (*productive struggle*) siswa tetap terpelihara (Wang et al., 2026).

**2.3 Pelacakan Pengetahuan: Dari BKT, DKT, Menuju RAG-KT Tanpa Pelatihan**

**2.3.1 Konsep Knowledge Tracing dan Keterbatasan Model Berbasis Korpus Perilaku**

*Knowledge Tracing* (KT) memetakan status penguasaan pengetahuan siswa secara sekuensial dari riwayat interaksi soal $X = (x_1, x_2, \dots, x_t)$ untuk memprediksi peluang keberhasilan pada butir berikutnya $x_{t+1}$ (Corbett & Anderson, 1994; Abdelrahman et al., 2023). Pendekatan klasik *Bayesian Knowledge Tracing* (BKT) memakai *Hidden Markov Model* dengan asumsi independensi keterampilan yang kaku, sedangkan *Deep Knowledge Tracing* (DKT) berbasis jaringan *LSTM* menuntut ratusan ribu interaksi (Piech et al., 2015; Shen et al., 2024). Pada skala satu kelas kejuruan (39 siswa), melatih DKT memicu *overfitting* parah dan gagal memprediksi penalaran langka ($F_1 = 0{,}0$; Nkambou et al., 2023), sedangkan transfer generatif seperti CLST pada 8 siswa baru mencapai AUC 0,635–0,689 dan tetap menuntut *fine-tuning* LoRA (Jung et al., 2025).

**2.3.2 Klarifikasi Ontologis: Paradigma Training-Free Knowledge Tracing Berbasis Konten Kurikulum**

Secara ontologis, LogiTrace memiliki dua pembeda mendasar dibandingkan model KT konvensional:

1. **Aturan Heuristik Deterministik (Bukan Variabel Laten Neural):** BKT dan DKT mengestimasi variabel laten tersembunyi melalui *Expectation-Maximization* atau *backpropagation* dari ribuan sekuens perilaku (Corbett & Anderson, 1994; Piech et al., 2015; Abdelrahman et al., 2023). Sebaliknya, Lapisan 3 (L3) LogiTrace memperbarui status penguasaan $m_{s,k} \in [0{,}02;\ 0{,}98]$ secara deterministik berdasarkan tingkat kesulitan (*d*) dan kemandirian respons (*h*), sehingga terbebas dari gagal konvergensi, dieksekusi < 1 ms, transparan untuk diaudit (*white-box*), dan mudah disesuaikan saat materi berubah.

2. **Representasi Semantik Berbasis Konten Kurikulum (RAG):** Kekakuan psikometrik statis dihindari dengan memindahkan representasi kognitif ke basis pengetahuan L1 dan indeks leksikal BM25 + LLM terbekukan (*frozen LLM*) di L2. Kecerdasan sistem berakar pada pemahaman konten kurikulum (pemetaan ganda KC × indikator × level kognitif serta petunjuk Sokratik), bukan hafalan statistik pola jawaban siswa.

**2.4 Arsitektur Tiga Lapis Sistem LogiTrace Berlandaskan Temuan SLR**

Sistem LogiTrace dirancang menggunakan arsitektur modular tiga lapis (*Three-Tier Architecture*), sebagaimana dimodelkan pada Gambar 2.2:

*[Gambar 2.2 — lihat ilustrasi pada `proposal_skripsi_bab_1_2_3_revisi_voip.docx`]*

**Gambar 2.2** Arsitektur Tiga Lapis Sistem LogiTrace

**2.4.1 Lapisan 1 (L1) — Basis Pengetahuan (Knowledge Base)**

Basis pengetahuan disusun bersama oleh peneliti dan guru kejuruan untuk materi layanan VoIP (TP 2.3), terdiri atas:

1. 9 Dokumen Knowledge Components (KC): Mendefinisikan unit pengetahuan materi layanan VoIP (konsep dan komponen VoIP, protokol pensinyalan SIP dan SCCP, jaringan untuk VoIP, simulasi telepon IP Cisco, penyiapan server softswitch, extension dan dial plan Asterisk, registrasi klien, kualitas layanan suara, serta troubleshooting registrasi dan panggilan). Setiap KC memuat tiga indikator kompetensi (27 indikator) yang diturunkan dari TP 2.3.

2. **Graf Prasyarat Terarah (Prerequisite DAG):** Menetapkan urutan dependensi logis antar-konsep. Aturan pemakaian sistem: suatu butir soal hanya dapat disajikan kepada siswa apabila **seluruh KC prasyaratnya telah mencapai estimasi penguasaan $m \ge 0{,}60$** (disertai **histeresis lantai 0,50** pasca-pembukaan agar peluruhan mingguan 7 hari tidak mengunci ulang gerbang). Mekanisme ini mengadopsi prinsip optimasi penguasaan materi (*mastery learning*) dari Xia et al. (2026) guna mencegah latihan berlebih (*over-practice*).

3. Kisi-kisi Indikator dan Level Kognitif: Setiap indikator dipetakan ke level kognitif Taksonomi Bloom revisi (C1–C5; Anderson & Krathwohl, 2001) dan fase troubleshooting Jonassen dan Hung (2006). Pemetaan ini menggunakan fase troubleshooting Jonassen alih-alih dimensi *Test of Logical Thinking* (TOLT), karena butir TOLT berbasis penalaran matematis-sains yang kurang sesuai dengan konteks konfigurasi layanan jaringan.

4. Bank Petunjuk Terkurasi: Petunjuk Level 1 dan Level 3 per indikator serta petunjuk Level 2 per butir, ditelaah guru dan diuji oleh pengaman kebocoran jawaban, sebagai rujukan dan cadangan agen RAG.

**2.4.2 Lapisan 2 (L2) — Indeks Butir dan Pelabelan Semantik Otomatis**

Mengadopsi paradigma *Retrieval-Augmented Generation* (Lewis et al., 2020) dan pemisahan kesulitan teks soal dari kesulitan konsep (Yang et al., 2025), setiap butir dalam bank soal (108 butir; 4 butir per indikator) diproses di muka melalui tiga langkah:

• **Pengindeksan Basis Pengetahuan (BM25):** Seluruh 96 potongan basis pengetahuan L1 (KC, indikator, miskonsepsi, kartu gejala, skenario gangguan, dan langkah jobsheet) diindeks memakai BM25 (Robertson & Zaragoza, 2009) secara luring dan deterministik tanpa basis data vektor maupun layanan *embedding*.

• **Pelabelan Semantik Otomatis:** LLM (DeepSeek) pada pipeline RAG di muka membaca teks butir bersama konteks hasil retrieval BM25 (tanpa opsi, kunci jawaban, maupun data siswa), lalu menghasilkan JSON terstruktur berisi `kc_utama`, `kc_sekunder`, `indikator_id`, `level_bloom`, `fase_jonassen`, tingkat kesulitan (1 = mudah, 2 = sedang, 3 = sulit), alasan ringkas, dan keyakinan (0,0–1,0).

• **Kendali Mutu & Jejak Audit:** Hasil `labels_rag_voip.json` menyimpan daftar sumber retrieval, model, waktu, dan hash prompt untuk dibandingkan terhadap konsensus panel ahli (Jalur E1). Status validasi butir (`label_status`) diperbarui menjadi `divalidasi_pakar` setelah lolos telaah pakar (Aiken's V ≥ 0,70).

**2.4.3 Lapisan 3 (L3) — Mesin Runtime Deterministik dan Agen RAG Tiga Pemicu**

***A. Model Peluang Benar***

Untuk setiap siswa $s$ dan komponen pengetahuan $k$, sistem menyimpan satu nilai status penguasaan kontinu $m_{s,k} \in [0{,}02;\ 0{,}98]$. Peluang keberhasilan siswa menjawab benar butir soal $q$ dengan tingkat kesulitan $d_q \in \{1, 2, 3\}$ dihitung melalui fungsi logistik:

$$\hat{p}(q) = \sigma\big(\mathrm{logit}(m_{s,k_q}) + \theta_{d_q}\big)$$

Di mana $\mathrm{logit}(m) = \ln\left(\frac{m}{1-m}\right)$, $\sigma(z) = \frac{1}{1 + e^{-z}}$, serta bobot tingkat kesulitan ditetapkan: $\theta_1 = +0{,}9$ (butir mudah), $\theta_2 = 0{,}0$ (butir sedang), dan $\theta_3 = -0{,}9$ (butir sulit).

***B. Aturan Pembaruan Penguasaan Deterministik***

Setelah siswa merespons butir soal, nilai penguasaan diperbarui secara instan (< 1 ms) menggunakan aturan deterministik:

$$m \leftarrow \begin{cases} m + \alpha_d (1 - m) h, & \text{jika respons benar } (r = 1) \\ m - \gamma_d m, & \text{jika respons salah } (r = 0) \end{cases}$$

Parameter pembaruan diatur secara proporsional terhadap tingkat kesulitan butir:

$$\alpha_d = \alpha_0 \big(1 + \beta(d - 1)\big), \qquad \gamma_d = \gamma_0 \big(1 + \beta(3 - d)\big)$$

Dengan parameter dasar terstandar: $\alpha_0 = 0{,}30$, $\gamma_0 = 0{,}25$, $\beta = 0{,}4$, serta faktor bobot bantuan petunjuk:

$$h = \begin{cases} 1{,}0, & \text{jika benar mandiri tanpa petunjuk} \\ 0{,}5, & \text{jika benar setelah memanfaatkan petunjuk} \end{cases}$$

Tabel 2.2 merinci nilai laju kenaikan ($\alpha_d$) dan penurunan ($\gamma_d$) berdasarkan tingkat kesulitan.

**Tabel 2.2** Parameter Pembaruan Penguasaan Berdasarkan Tingkat Kesulitan Butir Soal

| **Tingkat Kesulitan Butir (***d***)** | **Laju Kenaikan** $\alpha_d$ **(Benar)** | **Laju Penurunan** $\gamma_d$ **(Salah)** | **Karakteristik Pedagogis** |
| --- | --- | --- | --- |
| **Tingkat 1 (Mudah)** | 0,30 | 0,45 | Salah pada soal mudah menurunkan estimasi penguasaan lebih tajam |
| **Tingkat 2 (Sedang)** | 0,42 | 0,35 | Keseimbangan bobot kenaikan dan penurunan standar |
| **Tingkat 3 (Sulit)** | 0,54 | 0,25 | Berhasil menjawab soal sulit meningkatkan estimasi penguasaan secara signifikan |

Perlu ditegaskan bahwa parameter $\alpha_0 = 0{,}30$, $\gamma_0 = 0{,}25$, $\beta = 0{,}4$, serta bobot kesulitan $\theta_1 = +0{,}9$, $\theta_2 = 0{,}0$, $\theta_3 = -0{,}9$ pada penelitian ini diposisikan sebagai **nilai dasar heuristik apriori (baseline heuristic parameters)**. Karena tidak dilakukan uji coba terpisah sebelum intervensi (KM-02), kestabilan estimasi terhadap pilihan parameter dasar ini **dievaluasi melalui analisis sensitivitas** pasca-intervensi.

Mengadopsi prinsip peluruhan memori Ebbinghaus dari Li (2026) dan Samonte et al. (2024), efek keterlupaan temporal dimodelkan saat sistem membaca profil penguasaan:

$$m_k(t) = m_k(t_{\text{akhir}}) \cdot \exp\left(-\frac{t - t_{\text{akhir}}}{\tau_k}\right), \qquad \tau_k = 60 \text{ hari}$$

Setelah pembaruan, nilai penguasaan selalu dibatasi pada interval tertutup $[0{,}02;\ 0{,}98]$. Karakteristik matematis aturan ini menjamin transparansi penuh: jawaban benar tidak pernah menurunkan *m*, jawaban salah tidak pernah menaikkan *m*, dan seluruh histori dapat direkonstruksi murni dari data log.

***C. Algoritma Pemilihan Butir Adaptif***

Mengacu pada prinsip ZPD pada platform SageJavon (Zhao et al., 2026) dan efisiensi belajar Xia et al. (2026), sistem menyeleksi butir soal berikutnya dari himpunan kandidat yang memenuhi kriteria:

1. Belum pernah dijawab oleh siswa pada seluruh sesi sebelumnya maupun sesi berjalan (deduplikasi lintas sesi);

2. Seluruh konsep prasyarat pada DAG telah mencapai penguasaan *m ≥ 0,60*; serta

3. Nilai estimasi peluang benar *p̂* berada dalam **pita sasaran optimal** **$0{,}60 \le \hat{p} \le 0{,}85$**.

Sistem memilih butir *q* yang meminimalkan fungsi penalti:

$$\text{Skor}(q) = |\hat{p}(q) - 0{,}72| - 0{,}05 \cdot \mathbb{I}(\text{KC belum tersentuh sesi ini}) + 0{,}10 \cdot \mathbb{I}(\text{KC sama dengan butir sebelumnya})$$

Pita sasaran 0,60–0,85 dengan nilai tengah 0,72 dipilih karena memberikan tantangan instruksional optimal di mana siswa tidak merasa frustrasi (probabilitas *< 0,60*) dan tidak mengalami kebosanan (probabilitas *> 0,85*). Perlu dicatat bahwa pada awal sesi ($m_0 = 0{,}25$), peluang sukses maksimum pada butir mudah ($d = 1$) adalah $\hat{p} = 0{,}4505$ (pita $\hat{p} \ge 0{,}60$ baru dicapai saat $m \ge 0{,}3788$). Apabila pita ketat $[0{,}60;\ 0{,}85]$ kosong atau seluruh kandidat terbuka yang syarat prasyaratnya terpenuhi telah habis terjawab sementara induk masih $< 0{,}60$, `ZPDSelector` beralih ke **mode relaksasi terkendali** (`allow_relaxation = True`) serta **relaksasi penghalang progresif** yang hanya membuka lapisan KC terdekat dengan `(jumlah induk belum terpenuhi, kedalaman topologis DAG)` terkecil sehingga siswa tidak melompat prematur ke KC puncak `VOIP_TROUBLESHOOT`; rasio aktivasi relaksasi ini dicatat sebagai indikator *treatment fidelity* (§3.5.7).

***D. Protokol Kalibrasi Cold-Start***

Untuk mengatasi permasalahan ketiadaan riwayat belajar pada awal keikutsertaan siswa (*cold-start*), pada **satu fase kalibrasi awal lintas sesi**:

1. Seluruh 9 KC diberi nilai awal prioritas rendah $m_k = 0{,}25$.

2. Siswa secara terstandar mengerjakan **6 butir soal kalibrasi** (2 mudah, 2 sedang, 2 sulit) yang mencakup minimal 4 KC materi pertemuan pertama, termasuk akar DAG (`VOIP_CONCEPT`). Kalibrasi ini dijalankan **hanya sekali per siswa** secara kumulatif (bila belum genap 6 butir pada Sesi 1, sisanya dituntaskan di awal Sesi 2; pertemuan berikutnya langsung masuk ke mode adaptif ZPD tanpa kalibrasi ulang dan tanpa pengulangan butir).

3. Nilai penguasaan diperbarui menggunakan aturan yang sama. KC yang belum terukur langsung diestimasi dari nilai rata-rata klaster prasyarat terdekat dan ditandai dengan status keyakinan: rendah (arsir pada dasbor guru).

4. Setelah genap 6 butir kalibrasi, sistem beroperasi dalam mode adaptif penuh. Seluruh interaksi berlabel `is_calibration = true` secara ketat dikeluarkan dari evaluasi akurasi prediksi model guna menghindari bias evaluasi.

***E. Penjagaan Kualitas Data Respons***

1. **Penanda Tebakan Cepat (*Response-Time Effort*):** Jawaban yang masuk lebih cepat dari 30% perkiraan waktu baca (200 kata/menit, dibatasi 3–10 detik per butir dari panjang teks soal dan opsi) ditandai sebagai tebakan cepat oleh server (Wise & Kong, 2005). Tebakan cepat tetap dicatat, tidak mengubah *m*, dan ditampilkan pada dasbor guru.

2. **Pencatatan Keluar Aplikasi:** Halaman soal mencatat waktu dan durasi perpindahan tab/aplikasi (tanpa merekam aktivitas luar LogiTrace, dan diberitahukan kepada siswa) sebagai indikator kualitas data di dasbor guru tanpa mengubah *m*.

***F. Tiga Pemicu Layanan RAG dan Pengamanan 5 Lapis***

Layanan RAG dan orkestrasi kelas beroperasi pada tiga fungsi terikat (*fixed triggers*, Tabel 2.3), dilengkapi pengamanan berlapis (*Defense-in-Depth*): (1) **`PIIScrubber` pra-kirim** menyensor pola data sensitif sebelum payload keluar; (2) **kredensial sisi server (`.env`) & transport terpisah**—HTTPS (TLS) untuk panggilan keluar ke DeepSeek saat pembangkitan di muka, dan AP lokal luring tanpa internet untuk ponsel siswa di kelas; (3) **batas waktu ketat (SLA)** 3,0 detik untuk T2 serta 5,0 detik untuk T3 dengan fallback deterministik lokal; (4) **`AnswerLeakageGuard` & anti-XSS (`html.escape`)** memverifikasi panjang ≤ 60 kata serta ketiadaan kebocoran kata kunci, teks opsi ($\ge 4$ karakter), maupun akronim alfabetis 3 karakter (`SIP`, `RTP`, `NAT`, `BYE`); dan (5) **mode *pregenerated* luring (< 50 ms)** yang menyajikan 324 petunjuk terkurasi guru langsung dari berkas lokal (mode *live* nonaktif di kelas).

**Tabel 2.3** Spesifikasi Tiga Fungsi Layanan RAG dan Orkestrasi Sistem LogiTrace

| **Fungsi / Pemicu** | **Kondisi Pemicu** | **Konteks Retrieval / Masukan** | **Aksi dan Batasan Keluaran (*Guardrail*)** |
| --- | --- | --- | --- |
| **T1 — Pelabelan Butir (Pra-Kelas)** | Dijalankan di muka pada bank butir (atau saat guru menambah butir baru berkeyakinan *< 0,60*). | Potongan basis pengetahuan L1 (9 KC, 27 indikator, miskonsepsi, kartu gejala, dan jobsheet) via BM25. | Menghasilkan JSON usulan KC, indikator, level Bloom, fase Jonassen, dan kesulitan via pipeline RAG DeepSeek untuk pembandingan pakar. |
| **T2 — Bantuan Sokratik** | Siswa klik "Petunjuk" ATAU salah 2× berturut-turut pada KC yang sama. | Di muka: KB hasil BM25. Saat kelas: berkas petunjuk `pregenerated` terkurasi (< 50 ms). | Prinsip *Guiding, Not Solving* (Wang et al., 2026): petunjuk Sokratik level 1–3, ≤ 60 kata, lolos *leakage guard*; mode *live* nonaktif di kelas. |
| **T3 — Ringkasan Sesi & Orkestrasi Guru** | Akhir sesi pembelajaran (ringkasan sesi) dan pembaruan WebSocket saat guru memantau dasbor. | Matriks agregat 9 KC, log interaksi sesi, serta kartu prioritas **Top-3 Stuck Students**. | Ringkasan naratif sesi & rekomendasi *peer tutoring* (1–2 *mentee* per tutor) via LLM atau `deterministic_t3_engine` luring, plus kartu *Top-3 Stuck Students* berbasis aturan. |

**2.5 Model Pembelajaran Blended Learning Tipe Station Rotation**

**2.5.1 Konsep Dasar Blended Learning dan Model Rotasi**

*Blended learning* didefinisikan sebagai desain instruksional yang memadukan secara harmonis antara pembelajaran tatap muka di ruang kelas dengan pembelajaran daring berbasis teknologi digital yang memberikan kendali kepada siswa atas kecepatan belajarnya (Graham, 2006). Mengacu pada taksonomi baku dari Horn dan Staker (2014) di *Christensen Institute*, model rotasi (*Rotation Model*) dibedakan menjadi beberapa varian, dengan varian utama mencakup *Station Rotation* dan *Lab Rotation*. Karakteristik pembeda mendasar terletak pada batas ruang fisik: *Station Rotation* secara teoretis mensyaratkan seluruh rotasi aktivitas berlangsung di dalam **satu ruang kelas/laboratorium fisik yang sama (within a single classroom or laboratory)**, sedangkan rotasi yang melibatkan perpindahan gedung/ruangan terpisah diklasifikasikan sebagai *Lab Rotation*.

Oleh sebab itu, guna menjaga kemurnian definisi teoretis model serta mengeliminasi hilangnya waktu instruksional akibat mobilisasi siswa (*zero transit loss*), penelitian ini menerapkan model **Station Rotation Satu Ruangan (Single-Room Station Rotation)** yang diimplementasikan secara terpadu di dalam Laboratorium Komputer sekolah mitra (Truitt & Ku, 2018).

**2.5.2 Sintaks Pembelajaran Station Rotation Satu Ruangan Terpadu**

Di dalam laboratorium komputer, ruang belajar ditata ke dalam **dua zona terpadu** yang menjalankan tiga fungsi stasiun secara simultan (Tabel 2.4). Peran guru bergerak (*roving teacher*) di Zona B menghilangkan stigma pemisahan siswa ke meja remedial khusus sekaligus mencegah friksi logistik perpindahan tempat duduk.

**Tabel 2.4** Sintaks dan Karakteristik Zonasi Pembelajaran *Station Rotation* Satu Ruangan

| **Zona Aktivitas / Stasiun** | **Lingkungan Fisik & Media** | **Peran Peserta Didik** | **Peran Pendidik / Sistem LogiTrace** |
| --- | --- | --- | --- |
| **Zona A: Praktik Lab Mandiri** | Meja komputer lab; 20 PC (rasio 1 PC : 1 siswa), IP phone, ATA, & VM Asterisk. | Praktik konfigurasi VoIP sesuai titik cek dan memverifikasi panggilan dua arah. | Guru memantau sepintas (*single-glance supervision*); siswa menguji hipotesis yang dilatih di Zona B. |
| **Zona B1: Evaluasi Adaptif Mandiri** | Meja non-PC; *smartphone* pribadi terhubung ke Web LogiTrace. | Mengerjakan kuis adaptif pada pita ZPD, menerima umpan balik, & mengakses petunjuk Sokratik. | LogiTrace memilih butir pada pita *0,60 ≤ p̂ ≤ 0,85*, memperbarui *m*, dan menyajikan petunjuk T2 (*pregenerated*). |
| **Zona B2: Bimbingan Terarah Guru** | Terintegrasi di Zona B; dasbor guru *real-time* (WebSocket). | Mendiskusikan miskonsepsi secara privat bersama guru di meja masing-masing. | Guru bergerak (*roving teacher*) mendatangi siswa prioritas (*Top-3 Stuck Students*) dengan *stealth targeted scaffolding*. |

Alokasi waktu per pertemuan (3 JP / ±135 menit) dibagi menjadi:

1. **Fase Pembuka (10 Menit):** Apersepsi dan titik cek praktik. Pertemuan pertama mencontohkan tangga bantuan dan melaksanakan *pre-test* Bentuk A (30–40 menit sesuai kesepakatan guru); pertemuan terakhir ditutup *post-test* Bentuk B, pengisian ulang butir ke-3 angket, dan SUS.

2. **Fase Rotasi (2 × 50 Menit + transisi 1–2 menit):** Kelas dibagi tetap menjadi Kelompok A (20 siswa) dan Kelompok B (19 siswa) yang berotasi satu kali di ruangan yang sama (*zero transit loss*) dengan urutan bergantian antarpertemuan. Di Zona B, siswa mengerjakan 8–12 butir adaptif (±20 menit), menganotasi potongan konfigurasi keliru, serta mengikuti tangga bantuan bertingkat (kartu gejala → petunjuk LogiTrace/rujukan → teman → guru dengan slip bantuan).

3. **Fase Refleksi & Penutup (20 Menit):** Ulasan kelas berbasis ringkasan sesi otomatis dan rekomendasi *peer tutoring* dari layanan T3.

**2.5.3 Strategi Device-Purpose Split untuk Mengatasi Rasio Lab (1 PC : 2 Siswa)**

Strategi *Device-Purpose Split* memisahkan peran perangkat agar hambatan rasio lab 1:2 teratasi secara sistemik: ponsel pribadi di Zona B menjamin jejak data kognitif murni individual (*pure individual cognitive trace*), sedangkan pembagian 50% rombel di Zona A menyediakan rasio **1 PC : 1 Siswa**. Perbaikan rasio 1:1 ini bukan variabel perancu eksternal, melainkan rekayasa desain instruksional (*deliberate instructional design*) inti dari model *Station Rotation*.

**2.6 Kemampuan Logical Thinking dalam Bidang Jaringan Komputer**

**2.6.1 Hakikat Logical Thinking dan Perkembangan Kognitif Formal**

Berpikir logis (*logical thinking*) merupakan kemampuan operasional mental untuk menghubungkan premis, menganalisis relasi kausalitas, menarik kesimpulan yang valid berdasarkan kaidah inferensi yang konsisten, serta merumuskan strategi sistematis dalam memecahkan masalah kompleks (Inhelder & Piaget, 1958; Jonassen, 2006; Piaget, 1972). Dalam teori perkembangan intelektual Piaget, peserta didik jenjang SMK (usia 16–17 tahun) secara kronologis berada pada tahap perkembangan operasional formal yang ditandai oleh kemampuan penalaran hipotesis-deduktif, pengisolasian variabel, dan penarikan kesimpulan kausal (Lawson, 1985; Valanides, 1999).

Sebagaimana dicatat dalam tinjauan sistematis (SLR) pada Bab I, literatur AIEd terkini sangat minim mendefinisikan *computational thinking* atau *logical thinking* sebagai konstruk terapan yang terukur (kebanyakan hanya diukur sebagai keberhasilan sintaks kode program atau logika silogisme simbolik murni yang kaku) (Tato & Nkambou, 2022; Wang et al., 2026; Zhao et al., 2026). Oleh karena itu, penelitian ini mengisi celah fundamental tersebut dengan mengadopsi kerangka kerja penalaran pemecahan masalah teknis (*cognitive troubleshooting*) yang autentik dan teruji.

**2.6.2 Kerangka Kerja Penalaran Kausal dan Troubleshooting Jonassen & Hung (2006)**

Dalam pendidikan kejuruan teknologi komputer, kemampuan berpikir logis kurang tepat diukur memakai instrumen sains abstrak seperti *Test of Logical Thinking* (TOLT) Piagetian (Tobin & Capie, 1981). Jonassen (2006) serta Jonassen dan Hung (2006) menegaskan bahwa manifestasi paling autentik dari berpikir logis di ranah teknologi adalah **penalaran *troubleshooting*** berbasis model mental kausal. Dari tiga kelompok komponen arsitektur mereka (*system knowledge*, *cognitive processes*, dan *problem characteristics*), penelitian ini mengukur **Kelompok 2 (Lima Fase Kognitif Troubleshooting)**: (1) *Symptom Recognition*, (2) *Problem Space Construction*, (3) *Fault Hypothesis Generation*, (4) *Hypothesis Testing & Evaluation*, serta (5) *Corrective Action & Verification*.

**2.6.3 Operasionalisasi 5 Fase Kognitif Troubleshooting pada Materi Layanan VoIP TKJ**

Operasionalisasi kelima fase kognitif tersebut ke dalam domain konfigurasi dan *troubleshooting* layanan VoIP SMK dirinci pada Tabel 2.5.

**Tabel 2.5 Operasionalisasi 5 Fase Kognitif Troubleshooting Jonassen (2006) dalam Domain Layanan VoIP TKJ**

| **Fase Kognitif Jonassen (2006)** | **Definisi Kognitif Baku** | **Manifestasi Keterampilan pada Materi Layanan VoIP** | **Indikator Perilaku Siswa yang Terukur** |
| --- | --- | --- | --- |
| **1. Symptom Recognition** | Mengamati dan membedakan anomali perilaku sistem dari kondisi normal. | **Membaca Status Klien dan Kode Balasan SIP: Membedakan IP phone tanpa alamat IP, klien yang gagal terdaftar (Registration failed, 401/403, timeout), dan klien terdaftar yang panggilannya gagal (404, 486).** | Siswa mampu mengidentifikasi gejala secara presisi dan menentukan lapisan (jaringan, registrasi, atau panggilan) yang sudah terbukti berfungsi. |
| **2. Problem Space Construction** | Mengisolasi batas subsistem masalah dan mengendalikan variabel uji. | **Isolasi Lapisan Jaringan, Registrasi, dan Panggilan: Memastikan keterjangkauan server (ping, mode adapter VM) sebelum memeriksa kredensial akun, lalu dial plan.** | Siswa mampu memetakan ruang masalah dengan memeriksa lapisan secara berurutan tanpa mengubah konfigurasi secara acak. |
| **3. Fault Hypothesis Generation** | Merumuskan dugaan kausal penyebab gangguan berbasis model mental fisik. | **Penalaran Kausal Konfigurasi Server: Menghubungkan gejala dengan penyebab seperti INTERFACESv4 kosong, adapter VM NAT, secret tidak cocok, context berbeda, atau konfigurasi belum dimuat ulang.** | Siswa mampu merumuskan hipotesis logis mengenai akar penyebab gangguan berdasarkan keterkaitan berkas konfigurasi server dan klien. |
| **4. Hypothesis Testing & Evaluation** | Menguji hipotesis diagnostik dan memperhitungkan probabilitas kondisi sistem. | **Pengujian Dugaan dengan Pengamatan Pembeda: Memilih perintah atau pengamatan (sip show peers, dialplan show, log syslog, WinMTR) yang membedakan dugaan.** | Siswa mampu menguji dugaan gangguan dengan pengamatan yang hasilnya berbeda bila dugaan benar atau salah, termasuk menilai kualitas jalur (latency, jitter, packet loss). |
| **5. Corrective Action & Verification** | Merencanakan tindakan perbaikan optimal dan memverifikasi pemulihan link. | **Perbaikan dan Verifikasi Panggilan: Memperbaiki konfigurasi, memuat ulang layanan, lalu menguji panggilan dua arah.** | Siswa mampu memilih perbaikan yang menghilangkan penyebab (bukan sekadar memulihkan snapshot) dan memverifikasi layanan dari sisi pengguna. |

**2.7 Materi Layanan Voice over IP (VoIP) sebagai Domain Pengetahuan**

**2.7.1 Kedudukan Kurikuler: Capaian Pembelajaran (CP) dan Alur Tujuan Pembelajaran (ATP) Fase F TKJ**

Domain pengetahuan penelitian ini merujuk elemen **Teknologi Jaringan Kabel dan Nirkabel** Fase F Konsentrasi Keahlian TKJ berdasarkan Keputusan Kepala BSKAP Nomor 033/H/KR/2022, yang mencakup instalasi/perawatan jaringan kabel-nirkabel (**TP 2.1–2.2**), layanan *Voice over IP* (**TP 2.3**), serta jaringan dan perbaikan fiber optik (**TP 2.4–2.5**). Dalam 4–5 pertemuan (@ 3 JP), cakupan materi dibagi dua:

1. **Materi Target Intervensi (TP 2.3 — Layanan VoIP):** Diturunkan menjadi enam sub-tujuan (**TP 2.3.1–2.3.2**: konsep, protokol pensinyalan SIP/SCCP, simulasi Cisco Packet Tracer; **TP 2.3.3–2.3.5**: penyiapan server Asterisk, extension/dial plan, registrasi klien hingga panggilan dua arah; **TP 2.3.6**: diagnosis gangguan berlapis dan verifikasi). TP 2.1 dan TP 2.2 yang sudah dipelajari pada semester ganjil berfungsi sebagai kompetensi prasyarat.

2. **Materi Kontrol *Non-Equivalent Dependent Variable* (NEDV):** Diambil dari **TP 2.4 & TP 2.5** (Jaringan dan Perbaikan Fiber Optik, 4 butir kontrol) yang sengaja tidak diajarkan hingga *post-test* selesai untuk mengendalikan ancaman efek tes dan kematangan alami.

**2.7.2 Konsep, Komponen, dan Protokol Pensinyalan VoIP**

Voice over Internet Protocol (VoIP) adalah layanan yang mengubah suara menjadi data digital, memecahnya menjadi paket, dan mengirimkannya melalui jaringan IP (Kurose & Ross, 2021). Layanan VoIP di laboratorium SMK tersusun atas komponen dan protokol berikut:

• Server softswitch dan klien: server softswitch atau IP-PBX (Asterisk pada Debian) mendaftarkan akun extension dan mengarahkan panggilan berdasarkan dial plan (Van Meggelen et al., 2007); kliennya berupa IP phone (Yealink), softphone (Zoiper), dan ATA yang menyambungkan telepon analog ke jaringan IP.

• Protokol pensinyalan: SIP (port 5060) menangani registrasi (REGISTER), pembentukan (INVITE), dan pengakhiran (BYE) panggilan serta memberi kode balasan bertingkat 1xx–6xx (Rosenberg et al., 2002). IP phone Cisco pada simulasi Packet Tracer memakai SCCP (port 2000) melalui telephony-service. Kedua protokol dipakai dalam jobsheet rujukan sekolah, sehingga perbedaannya perlu ditegaskan untuk mencegah miskonsepsi.

**2.7.3 Penyiapan Server Softswitch dan Registrasi Klien**

Penyiapan layanan mengikuti jobsheet praktik sekolah dan menuntut pemahaman keterkaitan antarkonfigurasi:

• Jaringan server: server diberi alamat IP statis, sedangkan IP phone memperoleh alamat dari isc-dhcp-server yang hanya melayani interface yang disebut pada INTERFACESv4. Mesin virtual harus terhubung dalam mode Bridge ke jaringan lab agar permintaan DHCP dari IP phone dapat dijawab.

• Akun dan dial plan: setiap extension didefinisikan pada sip.conf (username, secret, host, context) dan diarahkan pada extensions.conf. Context akun harus sama dengan nama konteks dial plan, dan Asterisk harus dimuat ulang setelah konfigurasi diubah. Siswa kerap mengalami disorientasi ketika membedakan status terdaftar (Registered) dengan kemampuan menelepon, karena keduanya bergantung pada lapisan yang berbeda.

**2.7.4 Kualitas Layanan Suara dan Troubleshooting Berlapis**

Gangguan layanan VoIP didiagnosis dengan memeriksa tiga lapisan secara berurutan, karena setiap lapisan bergantung pada lapisan di bawahnya:

• Jaringan, registrasi, dan panggilan: klien tanpa alamat IP menandakan masalah DHCP atau sambungan VM; klien yang memperoleh IP tetapi gagal terdaftar menandakan masalah kredensial atau alamat server (balasan 401/403 atau timeout); klien terdaftar yang gagal menelepon menunjuk ke dial plan atau context (balasan 404 Not Found).

• Kualitas suara: setelah panggilan tersambung, kualitas ditentukan oleh latency (anjuran ≤ 150 ms satu arah; International Telecommunication Union [ITU], 2003), jitter, packet loss, dan pilihan codec (G.711 ±64 kbps, G.729 ±8 kbps). Siswa mengukur jalur dengan WinMTR untuk membedakan gangguan jalur dari gangguan konfigurasi.

**2.8 Kajian Metodologis**

**2.8.1 Model Pengembangan Sistem R&D (Borg & Gall, Judijanto et al., ADDIE Branch)**

Penelitian ini merupakan penelitian pengembangan (*Research and Development* / R&D) pendidikan (Borg & Gall, 1983; Richey & Klein, 2007). Mengacu pada Judijanto et al. (2024), alur penelitian memadukan tahapan umum R&D dengan tahapan khusus pengembangan produk menggunakan model **ADDIE** (*Analysis, Design, Development, Implementation, Evaluation*; Branch, 2009) agar konstruksi perangkat lunak dan desain pembelajaran terintegrasi secara iteratif.

**2.8.2 Arsitektur Perangkat Lunak Web Ringan dan Kedaulatan Data Lokal**

Sistem dibangun menggunakan tumpukan web ringan (*HTML/JavaScript* dengan *Tailwind CSS* responsif *mobile-first*, *backend* asinkron *FastAPI*, serta basis data lokal *SQLite* mode WAL berintegritas *append-only*). Pemrosesan LLM (DeepSeek) pada pipeline RAG di muka dipisahkan sepenuhnya dari penyimpanan data siswa luring agar kelas tetap berjalan mandiri tanpa internet melalui mode *pregenerated* (spesifikasi pengembangan dirinci pada §3.2.2 dan §3.4.4).

**2.8.3 Instrumen Evaluasi Kualitas Media (Validitas LORI 2.0 & Usabilitas SUS)**

Kualitas media dievaluasi menggunakan adaptasi **LORI 2.0** (Leacock & Nesbit, 2007) yang mencakup sembilan dimensi baku (kualitas konten, keselarasan tujuan, umpan balik dan adaptasi, motivasi, desain presentasi, kemudahan interaksi, aksesibilitas, penggunaan kembali, dan kepatuhan standar). Tingkat kepraktisan pengguna akhir diukur melalui **System Usability Scale (SUS)** 10 butir (Brooke, 1996) dan ditafsirkan menggunakan skala predikat serta penerimaan Bangor et al. (2008, 2009).

**2.8.4 Desain Penelitian Pra-Eksperimen (One-Group Pretest-Posttest Design & Sensus Kelas)**

Penelitian ini menggunakan desain **Pra-Eksperimen *One-Group Pretest-Posttest Design*** (Sugiyono, 2019; Creswell, 2014; Shadish et al., 2002):

$$
\begin{array}{ccccc}
O_1 & \longrightarrow & X & \longrightarrow & O_2
\end{array}
$$

Dengan $O_1$ sebagai *pre-test*, $X$ sebagai perlakuan *Station Rotation* berbantuan LogiTrace, dan $O_2$ sebagai *post-test* (*within-subjects*), setiap siswa menjadi kontrol bagi dirinya sendiri untuk mereduksi variansi antarsubjek. Pemilihan sekolah/kelas memakai *purposive sampling* atas rasio lab 1:2 dan rekomendasi guru, lalu melibatkan seluruh 39 siswa kelas XI TKJ 1 sebagai **sensus kelas** (*complete census*).

**2.8.5 Asesmen Kemampuan Kognitif dan Analisis Kualitas Butir Tes (Teori Tes Klasik / CTT)**

Pengukuran *Logical Thinking* memakai tes pilihan ganda dua tingkat (*two-tier multiple-choice*) berbasis lima fase *troubleshooting* Jonassen dan Hung (2006) dengan penskoran polikotomis tiga tingkat (0, 1, 2; Treagust, 1988; Azwar, 2012) guna memperluas varians dan menangkap penalaran kausal serta miskonsepsi. Validitas sebelum intervensi mengandalkan validitas isi melalui **Aiken's V** (Aiken, 1985), sedangkan analisis psikometrik empiris berpedoman pada Teori Tes Klasik (Crocker & Algina, 1986; Azwar, 2012): korelasi butir-total terkoreksi, reliabilitas **Cronbach's Alpha ($\alpha$)** untuk skor polikotomis (Field, 2018), indeks kesukaran, daya pembeda kelompok atas–bawah (Ebel & Frisbie, 1991), serta efektivitas distraktor. Rincian operasional tes paralel A/B, kontrol NEDV, dan pembekuan aturan gugur butir dijelaskan pada §3.4.2–§3.4.3.

**2.8.6 Teknik Pengumpulan Data dan Skala Pengukuran (Skala Likert 4 Poin)**

Pengumpulan data memadukan observasi, wawancara, tes kognitif, dan angket (Sugiyono, 2019). Instrumen validasi ahli memakai **Skala Likert 4 poin** (1 = Sangat Tidak Layak hingga 4 = Sangat Layak) untuk menghindari bias kecenderungan memusat (Likert, 1932).

**2.8.7 Teknik Analisis Data Statistik (N-Gain, Uji Prasyarat, Paired t-Test, dan Repeated Measures ANOVA Antar-Dimensi)**

1. **Normalized Gain (*N-Gain*) & Ukuran Efek:** Dihitung memakai rumus Hake (1998, 1999) $g = \frac{S_{\text{post}} - S_{\text{pre}}}{S_{\text{maks}} - S_{\text{pre}}}$ (Tinggi $g \ge 0{,}70$; Sedang $0{,}30 \le g < 0{,}70$; Rendah $g < 0{,}30$) baik pada tingkat agregat maupun individual (dengan pengecualian aman serta pelaporan bila terdapat kasus *ceiling* $S_{\text{pre}} = S_{\text{maks}}$), dilengkapi ukuran efek berpasangan *Cohen's* $d_z$.
2. **Uji Prasyarat & Uji Beda:** Normalitas selisih skor diuji dengan **Shapiro-Wilk** (Shapiro & Wilk, 1965; Razali & Wah, 2011; unggul untuk $N \le 50$); perbandingan *pre–post* diuji memakai **Paired Sample t-Test** atau **Wilcoxon Signed-Rank Test** (Siegel, 1956) pada $\alpha = 0{,}05$.
3. **Keseimbangan Antar-Dimensi:** Karena kelima fase diukur pada subjek yang sama (*within-subjects*), digunakan **One-Way Repeated Measures ANOVA** atas **proporsi gain terstandar per fase ($\Delta\% = (S_{\text{post}} - S_{\text{pre}}) / S_{\text{maks,fase}}$)** bersama uji sferisitas **Mauchly** dan koreksi **Greenhouse-Geisser / Huynh-Feldt** (atau **Uji Friedman** jika tidak normal) (Field, 2018; Girden, 1992; Siegel, 1956). Penggunaan proporsi gain menghindari pembagian nol ($0/0$) dan distorsi *negative N-Gain* pada sub-tes 3–4 butir, serta tetap adil bila ada butir gugur `KM-07`, dilengkapi analisis profil ukuran efek $d_z$ agar terhindar dari *Accepting the Null Fallacy* (prosedur rinci pada §3.5.6).

**2.9 Kajian Penelitian Terdahulu yang Relevan (Matriks Sintesis Literatur 21 Artikel SLR)**

Sebagai landasan posisi kebaruan (*novelty*) penelitian ini, dilakukan sintesis terhadap artikel-artikel kunci dari korpus Tinjauan Sistematis (SLR) 2021–2026, sebagaimana disajikan pada Tabel 2.6.

**Tabel 2.6** Matriks Komparasi dan Sintesis Penelitian Terdahulu yang Relevan dari Korpus SLR

| **Peneliti & Tahun** | **Judul Penelitian & Sumber** | **Model AI / Pendekatan** | **Temuan Kunci** | **Relevansi Desain dengan LogiTrace** | **Celah (*Gap*) yang Diisi oleh Penelitian Ini** |
| --- | --- | --- | --- | --- | --- |
| **Nkambou et al. (2023)** | *Learning Logical Reasoning Using an ITS: A Hybrid Approach* (AAAI 2023) | CDM-DINA + DKTm + Bayesian Network (BN) buatan pakar | DKT murni gagal pada inferensi langka ($F_1 = 0{,}0$); injeksi struktur pakar meningkatkan akurasi ke 0,82 pada 294 partisipan. | Landasan L1: Struktur basis pengetahuan pakar (DAG & KC) mutlak dibutuhkan untuk menstabilkan model pada data kecil. | Meneliti logika formal murni; belum menyentuh domain terapan kejuruan layanan VoIP (TKJ). |
| **Tato & Nkambou (2022)** | *Infusing Expert Knowledge Into a Deep Neural Network* (Frontiers in AI) | DKT + Jaringan Bayesian via mekanisme atensi | Mengatasi kelangkaan data dengan menyuntikkan model kognitif pakar logika ke representasi laten. | Menegaskan bahwa struktur pakar adalah kompensasi ilmiah terbaik atas keterbatasan korpus data perilaku. | Evaluasi luring pada data kuesioner; belum diintegrasikan ke orkestrasi fisik kelas kejuruan. |
| **Wang et al. (2026)** | *Guiding, Not Solving: Agentic Scaffolding for LLM Tutors* (CEUR AIED 2026) | SHARP: Multi-model scaffolding Sokratik + KT | LLM yang memberikan jawaban langsung merusak *productive struggle*; petunjuk berjenjang menghasilkan *task success* 92–98%. | Landasan Agen T2: Menerapkan prinsip *Guiding, Not Solving* dengan *leakage guard* pencegah bocornya kunci jawaban. | Diterapkan pada *competitive programming*; belum dikontekstualisasikan untuk melacak 5 fase penalaran *troubleshooting* Jonassen. |
| **Zhao et al. (2026)** | *SageJavon: A Scalable AI Tutor for Programming* (IPM 2026) | SageJavon: LLM + RAG + GIKT pada Taksonomi Bloom | Rekomendasi latihan pada pita probabilitas menengah (ZPD) menurunkan beban kognitif dan meningkatkan retensi. | Landasan Pemilih Butir: Menyeleksi butir adaptif pada pita peluang keberhasilan optimal *0,60 ≤ p̂ ≤ 0,85*. | Evaluasi berbasis persepsi diri; pembandingnya mesin pencari Baidu, bukan tutor adaptif lain. |
| **Jung et al. (2025)** | *CLST: Cold-Start Mitigation in Knowledge Tracing* (JEDM 2025) | CLST: Mistral-7B + LoRA fine-tuning lintas domain | Mengatasi *cold start* menggunakan LLM; namun AUC pada 8 siswa hanya mencapai 0,635–0,689. | Menunjukkan batas performa transfer LLM dan perlunya kalibrasi terstandar pada awal sesi. | Masih menuntut korpus data siswa domain sumber untuk *fine-tuning*; LogiTrace sepenuhnya *training-free*. |
| **Huang et al. (2024)** | *Remembering is Not Applying: Interpretable KT* (ACM MM 2024) | PSKT: Model sekuensial tiga fase (Pre, During, Post) | Membedakan mengingat teori dari menerapkan pemecahan masalah; menghasilkan parameter kognitif yang dapat ditafsirkan. | Landasan L3: Menghindari fluktuasi drastis penguasaan melalui aturan pembaruan berbasis bukti unjuk kerja. | Diuji pada matematika sekolah umum; tidak mengatasi kendala fasilitas komputasi laboratorium kejuruan. |
| **Xia et al. (2026)** | *Optimizing Mastery Learning by Fast-Forwarding* (LNCS 2026) | Fast-Forwarding BKT pada dependensi langkah | Melompati langkah yang telah dikuasai memangkas latihan berlebih (*over-practice*) hingga 35,7%. | Landasan Gerbang DAG: Butir soal hanya disajikan bila seluruh konsep prasyarat mencapai *m ≥ 0,60*. | Evaluasi berbasis simulasi data siswa; belum diuji pada intervensi siswa nyata di kelas fisik. |
| **Li (2026)** | *Knowledge Tracing in Math: Spatio-Temporal GNN* (IJICT 2026) | STGNN-MKT + gerbang kelupaan Ebbinghaus | Pemodelan prasyarat graf dan peluruhan memori menghasilkan prediksi stabil pada interval > 30 hari. | Landasan Peluruhan Memori: Menerapkan fungsi peluruhan retensi memori temporal *τ = 60* hari. | Menuntut komputasi graf yang kompleks; LogiTrace menyederhanakannya ke dalam aturan deterministik instan. |
| **Yang et al. (2025)** | *Difficulty Aware Programming KT via LLMs* (Sci. Rep. 2025) | DPKT: CodeBERT + anotasi kesulitan teks via LLM | Memisahkan kesulitan teks soal dari kesulitan konsep pengetahuan meningkatkan akurasi prediksi. | Landasan L2: Memanfaatkan LLM untuk pelabelan semantik dan estimasi kesulitan butir soal dari teks. | Model tetap menuntut pelatihan jaringan saraf berulang; tidak menyelesaikan persoalan *small data*. |
| **Shao et al. (2026)** | *Leveraging LLM and Multiscale Knowledge States* (ACM WWW 2026) | MIE + MLPKT: LLM DeepSeek + status multiskala | Mengganti skor biner dengan skor parsial dan ekstraksi vektor penyebab kesalahan via LLM meningkatkan AUC. | Mempertegas peran LLM sebagai pengekstrak alasan kesalahan dan pendiagnosis miskonsepsi. | Menggunakan model LLM raksasa via API komersial yang menimbulkan kendala latensi dan biaya tinggi di sekolah. |

Berdasarkan telaah sintesis pada Tabel 2.6, **tiga kebaruan utama (novelty) dari penelitian ini** adalah:

1. **Adaptasi Tanpa Pelatihan (Training-Free KT):** Menggeser kebutuhan data dari korpus perilaku siswa ke korpus konten kurikulum, menyelesaikan kebuntuan penerapan KT pada domain kejuruan tanpa dataset pelatihan publik.

2. **Pelabelan Semantik Ganda KC $\times$ Fase Troubleshooting Jonassen:** Mengoperasionalkan penalaran logis ke dalam pemetaan ganda komponen pengetahuan teknis dan dimensi berpikir logis formal.

3. **Pengukuran Batas Empiris (Boundary Testing):** Melaporkan secara jujur batas-batas ketidakmampuan pendekatan tanpa-latih melalui perbandingan ketat terhadap empat model *baseline*.

**2.10 Kerangka Berpikir (Conceptual Framework)**

Kerangka berpikir penelitian berangkat dari kesenjangan evaluasi formatif statis serta rasio laboratorium 1:2 pada kelas XI TKJ 1, yang diatasi melalui ekosistem *Training-Free RAG-KT* dalam pembelajaran *Station Rotation* (Gambar 2.3).

| **Tahap Kerangka** | **Inti Kondisi & Rancangan** |
| --- | --- |
| **1. Kondisi Awal** | Evaluasi formatif kejuruan masih seragam dan non-diagnostik; keterbatasan lab (1 PC : 2 siswa) memicu pasangan dominan-pasif; DKT tidak layak dijalankan karena ketiadaan korpus perilaku masif; belum ada instrumen KT untuk penalaran *troubleshooting* jaringan SMK. |
| **2. Tindakan / Pengembangan (R&D)** | **LogiTrace (3 Lapis):** L1 (9 KC, 27 indikator, DAG prasyarat, 96 potongan KB), L2 (BM25 + DeepSeek di muka untuk 108 label & 324 petunjuk *pregenerated*), L3 (pembaruan penguasaan deterministik < 1 ms, ZPD 0,60–0,85, 6 butir *cold-start*, & layanan T1–T3 berpenjaga). **Orkestrasi *Station Rotation*:** Zona A praktik 1 PC : 1 siswa & Zona B kuis adaptif via ponsel + *roving teacher* tanpa transisi antar-ruangan. |
| **3. Kondisi Akhir yang Diharapkan** | Sistem valid (Aiken's V, Cohen's $\kappa$, LORI 2.0, ICC) & praktis (SUS ≥ 68); akurasi prediksi melampaui 4 *baseline* (termasuk BKT prior standar); peningkatan *Logical Thinking* dan pemetaan profil 5 fase Jonassen + dosis-respons terverifikasi pada kelas nyata. |

**Gambar 2.3** Kerangka Berpikir Pengembangan Sistem LogiTrace dalam Pembelajaran Kejuruan

**BAB III
METODOLOGI PENELITIAN**

**3.1 Jenis dan Model Pengembangan Penelitian (Model ADDIE)**

Penelitian ini merupakan penelitian pengembangan (*Research and Development* / R&D) pendidikan (Borg & Gall, 1983; Richey & Klein, 2007) untuk menghasilkan dan menguji kelayakan sistem web evaluasi formatif adaptif **LogiTrace** dalam pembelajaran *Station Rotation* guna meningkatkan *Logical Thinking* siswa SMK. Prosedur mengadopsi model instruksional **ADDIE** (*Analysis, Design, Development, Implementation, Evaluation*; Branch, 2009) yang dipadukan dengan tahapan umum penelitian R&D menurut Judijanto et al. (2024), sebagaimana dirinci pada §3.2.

**3.2 Prosedur Penelitian dan Pengembangan Sistem LogiTrace**

Prosedur penelitian diorganisasikan ke dalam **tiga alur utama** (Judijanto et al., 2024):

**3.2.1 Tahap Studi Pendahuluan (General Research Phase)**

Tahap ini mencakup telaah kritis hasil Tinjauan Sistematis (SLR) terhadap 21 artikel Scopus (2021–2026) mengenai keterbatasan DKT pada data kecil, observasi kondisi laboratorium komputer di SMKN 4 Bandung, wawancara guru kejuruan, identifikasi fenomena pasangan dominan-pasif, serta penyusunan proposal penelitian. Studi pendahuluan dilengkapi observasi kelas pada 18 November 2026 (pola pencarian bantuan siswa) serta telaah jobsheet VoIP yang dipakai sekolah untuk menentukan cakupan materi intervensi.

**3.2.2 Tahap Pengembangan Sistem LogiTrace (Model ADDIE)**

***A. Tahap Analisis (Analysis)***

1. **Analisis Kebutuhan Instruksional:** Mengonfirmasi kendala rasio lab 1:2, ketersediaan gawai pintar siswa, kebutuhan jaringan lokal terisolasi (AP khusus tanpa internet agar terpisah dari jaringan praktik VoIP), serta kesulitan belajar praktik jaringan kelas XI TKJ 1 yang dilaporkan guru.

2. Analisis Kurikulum & Dekomposisi Pengetahuan: Mendekomposisi TP 2.3 layanan VoIP ke dalam 9 KC, 27 indikator kompetensi, dan graf dependensi prasyarat (DAG), dengan merujuk Capaian Pembelajaran, ATP guru, dan jobsheet praktik.

3. Analisis Karakteristik Kognitif dan Perilaku Belajar: Mengidentifikasi kesulitan penalaran diagnosis siswa, khususnya pada fase konstruksi ruang masalah dan pengujian hipotesis (memisahkan gangguan jaringan, registrasi, dan panggilan), serta pola pencarian bantuan yang langsung bergantung pada guru.

***B. Tahap Perancangan (Design)***

1. Perancangan Arsitektur L1 (Basis Pengetahuan): Menulis 9 dokumen KC, 1 graf dependensi DAG, kisi-kisi 27 indikator dengan level kognitif Bloom revisi dan fase Jonassen, serta korpus basis pengetahuan (96 potongan) dan bank petunjuk terkurasi, mengadopsi struktur pakar Nkambou et al. (2023).

2. Perancangan Arsitektur L2 (Indeks Butir & Pipeline RAG di Muka): Merancang pengindeksan basis pengetahuan menggunakan BM25, format JSON pelabelan dan 324 petunjuk Sokratik hasil DeepSeek, pemeriksa kebocoran jawaban (leakage guard), serta lembar telaah guru, mengadopsi pemisahan kesulitan semantik Yang et al. (2025).

3. **Perancangan Arsitektur L3 (Mesin Runtime Deterministik & Layanan RAG):** Merancang mesin peluang benar, pembaruan penguasaan deterministik + peluruhan Ebbinghaus, seleksi butir ZPD (*0,60 ≤ p̂ ≤ 0,85*), kalibrasi *cold-start* 6 butir ($m_0 = 0{,}25$), penjagaan kualitas respons (*response-time effort* & keluar aplikasi), serta layanan T1–T3 dan kartu *Top-3 Stuck Students* WebSocket sesuai spesifikasi §2.4.3.

4. Perancangan Desain Instruksional: Menyusun Modul Ajar VoIP (TP 2.3) model Station Rotation dua zona yang menerapkan strategi Device-Purpose Split, dilengkapi tangga bantuan, titik cek praktik, kartu gejala → cek, dan slip bantuan.

***C. Tahap Pengembangan (Development)***

1. Rekayasa Perangkat Lunak *(Selesai per 15 Des 2026)*: Mengembangkan antarmuka web responsif (bundel lokal 100% luring tanpa CDN eksternal), API backend (FastAPI), basis data SQLite (mode WAL), pipeline RAG di muka berbasis BM25 dan DeepSeek (`deepseek-chat`) dengan mode penyajian *pregenerated* (< 50 ms tanpa internet), pemeriksa kebocoran jawaban (`AnswerLeakageGuard`), sensor data pribadi pra-kirim (`PIIScrubber`), mode tes pre/post, halaman persetujuan partisipasi (KM-06), kuesioner SUS & angket 3 butir, 39 akun siswa beserta kartu login QR, pelacakan kalibrasi/deduplikasi lintas sesi, histeresis DAG mingguan serta penghalang progresif, simulasi *in-silico* pembanding BKT/Elo (`evals/simulate_l3_vs_baselines.py`), skrip evaluasi E2/E3/E6, serta alat demo terisolasi (`demo_validator.db`). Sistem telah melewati **132 uji otomatis (`pytest`)** dan uji beban awal 39 siswa serentak dengan **0 galat** (*p95* kirim jawaban tes **0,07 detik**).

2. Konstruksi Bank Butir Soal & Perangkat Pembelajaran *(Selesai disusun; menunggu telaah)*: Menyusun bank butir soal adaptif sebanyak 108 butir kontekstual (4 butir per indikator; 12 butir per KC dengan 4 mudah, 4 sedang, dan 4 sulit) mengadopsi paradigma *Automated Item Generation* (AIG) berbantuan model bahasa besar berbasis dokumen L1 (Liang et al., 2023; Zhang et al., 2025). Butir menyajikan situasi praktik (pesan galat, potongan konfigurasi, status klien), diperiksa otomatis lalu disunting peneliti. Selain itu telah disusun tes *troubleshooting* VoIP 20 butir dua tingkat paralel (Bentuk A dan B) beserta 4 butir kontrol NEDV, 324 petunjuk & 108 label RAG di muka, perangkat pembelajaran VoIP v2 (Modul Ajar v2, 7 perangkat cetak siswa `00`–`06`, dan 4 dek slide Media Ajar P1–P4), serta skrip analisis (`aiken_v.py`, `rekap_validasi_ahli.py`, `analisis_butir_prepost.py`, `evals/e2_hint_quality.py`, `evals/e3_predictive_accuracy.py`, `evals/e6_learning_impact.py`).

3. **Validasi Ahli & Telaah Guru *(Sedang berjalan per 15 Des 2026)*:** Paket instrumen telaah dan validasi — meliputi lembar Aiken's V & kesetaraan A–B (`P1`–`P2`; 1 dosen ahli & 1 guru mitra), lembar validasi ahli media LORI 2.0 & ahli materi (`V1`–`V2`), lembar telaah 324 petunjuk RAG guru (`telaah_petunjuk_rag_voip.xlsx`), serta **subsampel 54 petunjuk (`D1` dosen ahli)** — telah dikemas untuk dinilai oleh dosen ahli dan guru mitra guna merevisi butir (`V < 0,70`) serta melengkapi isian konfirmasi guru sebelum gladi laboratorium.

***D. Tahap Implementasi (Implementation)***

1. **Sesi Orientasi & Pre-Test:** Sosialisasi sistem kepada siswa dan pelaksanaan *pre-test* kemampuan *Logical Thinking* (tes troubleshooting VoIP Bentuk A untuk seluruh siswa, tidak bersilang, diikuti angket singkat 3 butir).

2. **Pelaksanaan Sesi Intervensi:** Melaksanakan 4–5 pertemuan tatap muka (@ 3 JP) materi layanan VoIP mulai ±12 Januari 2027 secara terpadu di dalam laboratorium komputer sekolah mitra. Pada setiap sesi, siswa mengikuti sintaks *Station Rotation* satu ruangan yang terbagi ke dalam Zona A (Praktik Lab Mandiri rasio 1 PC : 1 Siswa) dan Zona B (Evaluasi Adaptif Mandiri via ponsel cerdas pribadi berbantuan bimbingan guru bergerak). Kelancaran teknis di Zona B ditopang oleh fasilitas penunjang berupa **titik akses (Access Point) Wi-Fi lokal terisolasi khusus LogiTrace** (port WAN tidak tersambung, laptop server terhubung kabel LAN dengan IP tetap dan terpisah dari switch jaringan praktik VoIP, sehingga menjamin respons intranet < 50 ms tanpa konflik DHCP VM dan mencegah distraksi digital siswa) serta ketersediaan unit daya baterai cadangan (*power-bank* dan terminal daya meja).

3. **Sesi Post-Test & Pengisian SUS:** Pelaksanaan *post-test* kemampuan *Logical Thinking* (tes troubleshooting VoIP Bentuk B paralel untuk seluruh siswa, dilanjutkan pengisian ulang butir ke-3 angket singkat dan kuesioner *System Usability Scale* [SUS] di aplikasi).

***E. Tahap Evaluasi (Evaluation)***

Mengintegrasikan evaluasi formatif pada setiap tahap ADDIE dan evaluasi sumatif pasca-implementasi melalui enam jalur evaluasi empiris (E1–E6).

**3.2.3 Tahap Akhir dan Pelaporan (Reporting Phase)**

Mengolah data transaksi log, menghitung metrik akurasi, menguji signifikansi statistik inferensial, membahas temuan empiris, dan menyusun laporan skripsi secara tuntas.

**3.3 Desain Uji Coba Produk dan Pembelajaran**

**3.3.1 Desain Pra-Eksperimen Satu Kelompok dengan Kontrol Efek Tes dan Bias Perancu**

Penelitian ini menerapkan desain **Pra-Eksperimen: One-Group Pretest-Posttest Design** (Sugiyono, 2019; Creswell, 2014; Shadish et al., 2002).

Secara ontologis, perlakuan intervensi *X* diposisikan sebagai **Satu Kesatuan Ekosistem Pembelajaran Sosio-Teknis (Integrated Socio-Technical Instructional Ecosystem)** yang memadukan model *Station Rotation* satu ruangan lab, strategi *Device-Purpose Split*, bimbingan terarah guru bergerak (*roving teacher*), dan kecerdasan adaptif sistem LogiTrace. Peneliti tidak mengklaim mengisolasi perangkat lunak LogiTrace di ruang hampa yang terlepas dari dinamika kelas nyata, melainkan menguji efektivitas terpadu paket pembelajaran tersebut di mana perbaikan rasio lab (1:1) merupakan bagian rekayasa instruksional yang sengaja diciptakan oleh model rotasi ini.

Untuk memitigasi ancaman validitas internal pada desain satu kelompok ini, diterapkan enam mekanisme kontrol:

1. **Dua Bentuk Tes Paralel (Bentuk A & B):** Seluruh 39 siswa mengerjakan Bentuk A saat *pre-test* dan Bentuk B saat *post-test* secara tidak bersilang (KM-01) agar sampel analisis butir pre-test penuh ($n = 39$), dengan kesetaraan antarbentuk dikendalikan melalui kisi-kisi paralel dan telaah penelaah (Crocker & Algina, 1986; rincian di §3.4.2).

2. **Penyisipan Butir *Non-Equivalent Dependent Variable* (NEDV):** Disisipkan 4 butir kontrol dari TP 2.4–2.5 (Instalasi dan Perbaikan Fiber Optik) yang sengaja tidak diajarkan hingga *post-test* selesai (dikonfirmasi dengan guru) untuk memisahkan efek intervensi TP 2.3 dari efek latihan tes (*testing effect*) maupun kematangan (*maturation*).

3. **Analisis Hubungan Dosis-Respons (*Dosage-Response*):** Karena seluruh 39 siswa memperoleh fasilitas lab 1:1 dan bimbingan guru yang sama, kontribusi komponen digital LogiTrace diuji melalui hubungan paparan perilaku sah di Zona B (jumlah butir adaptif sah non-RTE, volume butir pada pita ZPD, frekuensi petunjuk Sokratik, serta proporsi usaha RTE) terhadap capaian *post-test* dengan mengontrol skor *pre-test* via korelasi parsial, tanpa memasukkan estimasi penguasaan akhir *m* sebagai variabel dosis (rincian di §3.5.6).

4. **Penegasan Konstruk Penalaran *Troubleshooting*:** Tes mengukur penalaran diagnosis tertulis pada lima fase Jonassen, bukan keterampilan motorik kabel/perintah lab.

5. **Kode Anonim Siswa:** Analisis memakai kode anonim (`std_01`–`std_39`) untuk menjaga objektivitas dan privasi.

6. **Indikator Kualitas Data Respons:** Proporsi respons berusaha (*response-time effort*; Wise & Kong, 2005) dan frekuensi keluar aplikasi dilaporkan per sesi; tebakan cepat dikecualikan dari evaluasi prediksi (E3), sedangkan penurunan keterlibatan antarpertemuan dibahas sebagai indikasi *novelty effect*.

**3.3.2 Subjek, Tempat Penelitian, dan Analisis Kekuatan Statistik (Power Analysis)**

• **Tempat Penelitian:** SMK Negeri 4 Bandung (Konsentrasi Keahlian Teknik Komputer dan Jaringan / TKJ), Jl. Kliningan No. 6, Kota Bandung.

• **Subjek Penelitian (Sensus Kelas):** Seluruh siswa kelas **XI TKJ 1** tahun ajaran 2026/2027 yang berjumlah **39 orang siswa**. Karena seluruh siswa dalam rombel sasaran dilibatkan secara penuh, status sampel ini adalah **sensus populasi terjangkau**, sehingga tidak mengandung kesalahan penarikan sampel (*sampling error*) pada tingkat kelas tersebut. Generalisasi hasil penelitian diarahkan pada **transferabilitas bersyarat** bagi sekolah dengan karakteristik serupa (SMK dengan lab rasio 1:2), bukan generalisasi statistik populasi tanpa batas.

• **Analisis Kekuatan Statistik (Statistical Power Analysis):**

Berdasarkan kalkulasi kekuatan uji (power analysis) untuk uji beda rata-rata berpasangan (paired t-test, dua arah) dengan ukuran sampel n = 39, taraf signifikansi α = 0,05, dan kekuatan statistik yang ditargetkan sebesar 1 − β = 0,80, ukuran efek minimal yang dapat dideteksi secara andal oleh penelitian ini adalah $d_z \approx 0{,}46$. Untuk korelasi dosis-respons ($n = 39$, dua arah, $\alpha = 0{,}05$), daya uji 80% baru tercapai pada $r \ge 0{,}436$ (sedangkan ambang $r = 0{,}35$ memiliki daya uji ~59,2%). Peneliti mencantumkan batas sensitivitas statistik ini secara eksplisit agar pembaca mengetahui batas resolusi pengujian dan tidak mengklaim efek-efek kecil yang tidak terdeteksi.

**3.4 Instrumen Pengumpulan Data**

**3.4.1 Instrumen Non-Tes (Validasi Ahli, Observasi, Wawancara, & Angket)**

1. **Lembar Validasi Ahli Media (Adaptasi LORI 2.0):** Dinilai oleh dosen ahli pendidikan ilmu komputer / rekayasa perangkat lunak untuk mengevaluasi 9 dimensi baku LORI (Leacock & Nesbit, 2007) beserta dukungan penalaran logis (25 indikator, Skala Likert 4 poin; Likert, 1932) guna memverifikasi kelayakan arsitektur perangkat lunak, antarmuka responsif, dan fungsionalitas adaptif (Lampiran 1).

2. Lembar Validasi Ahli Materi dan Butir Soal: Dinilai oleh dosen ahli kurikulum pendidikan ilmu komputer/jaringan dan guru kejuruan senior untuk mengevaluasi kebenaran substansi konsep layanan VoIP, dekomposisi 9 KC dan 27 indikator, ketepatan level kognitif dan fase troubleshooting, serta kesahihan pedagogis bank 108 butir soal kuis adaptif dan tes troubleshooting VoIP (Lampiran 2).

3. **Kuesioner System Usability Scale (SUS):** Instrumen baku 10 butir pernyataan berskala 1–5 yang tertanam di aplikasi setelah *post-test* untuk mengukur kepraktisan sistem menurut persepsi 39 siswa (Brooke, 1996; Lampiran 3).

4. **Pedoman Wawancara Guru:** Wawancara semi-terstruktur kepada guru kejuruan untuk mengevaluasi kepraktisan implementasi dasbor orkestrasi kelas dan beban kerja pendidik.

5. **Lembar Observasi Keterlaksanaan & Tally:** Instrumen pengamatan 16 aspek sintaks *Station Rotation* per pertemuan (skor *Ya/Sebagian/Tidak*), catatan kendala teknis, dan tabel *tally* interaksi kelas.

6. **Angket Singkat Persepsi Siswa (3 Butir):** Instrumen 3 butir di aplikasi (diisi setelah *pre-test*, dan butir ke-3 diulang setelah *post-test*) untuk memantau kejelasan instruksi dan kenyamanan belajar di zona rotasi.

**3.4.2 Bank Butir Soal Kuis Adaptif dan Instrumen Tes Penalaran Troubleshooting Jaringan**

1. Bank Butir Soal Adaptif LogiTrace (108 Butir):

Disusun mencakup 9 KC dan 27 indikator dengan 4 butir per indikator, sehingga setiap KC memiliki 12 butir (4 mudah, 4 sedang, dan 4 sulit). Jumlah ini dihitung dari kebutuhan siswa (±10 butir per kunjungan Zona B dalam 4–5 pertemuan) ditambah cadangan untuk butir yang perlu direvisi atau diganti berdasarkan hasil telaah pakar (Aiken's V). Draf butir dibangkitkan dengan teknik Automated Item Generation (AIG) berbantuan model bahasa besar yang dikendalikan dokumen spesifikasi KC Lapisan 1 (Liang et al., 2023; Zhang et al., 2025), kemudian melalui pemeriksaan otomatis dan kurasi peneliti (Human-in-the-Loop Curation) sebelum diajukan ke panel ahli. Dilengkapi 6 butir kalibrasi terstandar (2 mudah, 2 sedang, 2 sulit dari 4 KC) yang diberi tanda is\_calibration = true.

2. **Instrumen Tes Kemampuan Logical Thinking Berbasis Penalaran Troubleshooting Jaringan:** Terdiri atas paket paralel Bentuk A (*pre-test*) dan Bentuk B (*post-test*) untuk seluruh 39 siswa secara tidak bersilang (KM-01), masing-masing memuat 20 butir target pilihan ganda dua tingkat (*two-tier*) untuk 5 fase Jonassen (4 butir per fase pada TP 2.3 VoIP; Lampiran 4) serta 4 butir kontrol NEDV fiber optik (TP 2.4–2.5). Setiap pasangan A–B setara dalam fase, KC, indikator, level kognitif, dan tingkat kesulitan dengan konteks kasus berbeda, serta ditelaah kesetaraannya oleh penelaah. Penskoran polikotomis tiga tingkat (Treagust, 1988; Azwar, 2012) memberi skor **2** (jawaban & alasan benar), **1** (salah satu benar), dan **0** (keduanya salah/kosong; rubrik rinci di Lampiran 4), menghasilkan rentang skor target **0–40 poin** (0–8 per fase), sedangkan skor NEDV (0–8) dianalisis terpisah sebagai kontrol validitas internal. Durasi tes 30–40 menit (usul 40 menit) disepakati dengan guru mitra.

**3.4.3 Pengujian Kualitas Butir Tes Berbasis Teori Tes Klasik (CTT)**

Karena keterbatasan waktu sebelum ±12 Januari 2027, tidak dilakukan uji coba butir terpisah (KM-02). Validitas sebelum intervensi dibuktikan melalui validitas isi oleh **2 penelaah (1 dosen ahli [`P1`] dan 1 guru kejuruan TKJ mitra [`P2`]; Aiken's V ≥ 0,70, KM-03)** dan telaah kesetaraan Bentuk A–B. Analisis empiris dijalankan hanya pada data *pre-test* Bentuk A (20 butir target, $n = 39$, skor 0/1/2) memakai skrip `analisis_butir_prepost.py` yang dibekukan sebelum *pre-test* (commit & hash SHA-256 tercatat; KM-07):

• **Validitas & Aturan Gugur Beku (KM-02, KM-07):** Dihitung korelasi butir-total terkoreksi satu putaran pada 20 butir target (4 butir NEDV tidak pernah digugurkan). Butir digugurkan bila korelasinya negatif atau `< 0,10` dan penghapusannya menaikkan Cronbach's α (pembagi $n - 1$). Jawaban kosong saat waktu habis/ditutup bernilai 0; butir tanpa variasi ditandai tanpa digugurkan; kesukaran rendah saja bukan alasan gugur. Jika A-$k$ gugur, pasangannya B-$k$ ikut gugur dari skor *pre-test* dan *post-test*. Batas maksimum 4 butir gugur dengan minimal 3 butir tersisa per fase Jonassen (jika melampaui batas, seluruh butir dipertahankan dan dicatat sebagai keterbatasan). Statistik *post-test* tetap dilaporkan, tetapi tidak dipakai menggugurkan butir.

• **Reliabilitas, Kesukaran, Daya Pembeda, & Distraktor:** Reliabilitas dihitung menggunakan Cronbach's Alpha (target $\alpha \ge 0{,}70$, minimal 0,60; Azwar, 2012; Crocker & Algina, 1986), sedangkan bank 108 butir formatif dianalisis pasca-intervensi dari log LogiTrace. Indeks kesukaran *p* (rerata ÷ 2), daya pembeda *D* kelompok atas–bawah 27% (Ebel & Frisbie, 1991), serta sebaran distraktor (< 5% ditandai) dilaporkan sebagai informasi pelengkap.

**3.4.4 Skema Basis Data dan Log Transaksi Interaksi (Append-Only)**

Sistem LogiTrace mencatat interaksi siswa ke dalam basis data SQLite (mode WAL dengan busy\_timeout 30 detik agar tahan akses serentak 39 siswa) dengan aturan integritas append-only (tabel log tidak boleh diubah atau dihapus) untuk menjamin transparansi audit. Tabel inti meliputi: students (termasuk kolom consent\_at dan consent\_version), kc, items, interactions, mastery\_snapshot, hint\_events, focus\_events, agent\_logs, quiz\_sessions, student\_attempts, test\_sessions, test\_attempts, test\_responses, sus\_responses, dan angket\_responses. Setiap baris interaksi juga menyimpan penanda tebakan cepat (is\_rapid\_guess), ambang waktunya, waktu respons yang diukur server, serta jumlah dan lama keluar aplikasi selama butir ditampilkan.

**3.5 Rencana Evaluasi Sistem Komprehensif (Jalur E1 hingga E6 Menjawab Agenda Riset SLR)**

Untuk menjawab rekomendasi agenda riset SLR mengenai perlunya protokol evaluasi terstandar, pelaporan biaya/latensi, dan uji dampak belajar yang dapat dipertanggungjawabkan, penelitian ini menerapkan **enam jalur evaluasi empiris terstruktur**:

| **Jalur** | **Fokus Evaluasi** | **Metrik & Target Utama** |
|---|---|---|
| **E1** | Validitas isi & akurasi pemetaan semantik | 108+48 butir; Aiken's $V \ge 0{,}70$ (**2 penelaah: `P1` dosen & `P2` guru**, $V$ diskret deskriptif + kesepakatan $\ge 3$) & Cohen's $\kappa \ge 0{,}60$ |
| **E2** | Mutu pedagogis 324 petunjuk Sokratik RAG | Telaah guru (324 petunjuk, skor mutu 1–4) + **subsampel 54 (`D1` dosen vs guru)** $\text{ICC}(2,1) \ge 0{,}70$ & *weighted $\kappa$* |
| **E3** | Akurasi prediksi pasca-kalibrasi vs 4 *baseline* | Interaksi adaptif lintas sesi (serta irisan butir 7–20 / maks. 546); keunggulan $\ge 5$ poin %, Brier, AUC, *cluster bootstrap*, uji level siswa, McNemar pelengkap |
| **E4** | Reproduktifitas pipeline RAG & efektivitas guard | 3× ulang pada $T = 0$ (konsistensi $\ge 95\%$), variasi prompt, guard & `PIIScrubber` |
| **E5** | Kelayakan teknis, latensi, & *usability* | L3 $< 10\text{ ms}$, *pregenerated* $< 50\text{ ms}$, SQLite WAL, $\overline{\text{SUS}} \ge 68{,}0$ |
| **E6** | Dampak belajar, profil 5 fase, & dosis-respons | *N-Gain*, Cohen's $d_z$, *Paired t*/Wilcoxon, RM-ANOVA (proporsi gain 5 fase), dosis-respons parsial, NEDV ($p > 0{,}05$) |

**3.5.1 Jalur E1 — Validitas Isi dan Akurasi Pemetaan Semantik (Cohen's Kappa & Aiken's V)**

• Tujuan: Menguji validitas isi bank butir dan tes oleh panel ahli serta akurasi pelabelan otomatis pipeline RAG di muka (Lapisan 2) tanpa memerlukan data respons siswa.

• Prosedur: Panel terdiri atas **2 penelaah** (**1 dosen ahli [`P1`] dan 1 guru kejuruan TKJ mitra [`P2`]**; KM-03) yang menilai kesesuaian indikator pada skala 1–4 serta memberi komentar kejelasan dan pengecoh untuk 108 butir bank formatif, 40 butir target tes (Bentuk A dan B), dan 8 butir NEDV, ditambah penilaian kesetaraan pasangan A–B. Label konsensus pakar sekaligus menjadi rujukan pembanding untuk label hasil pipeline RAG di muka (labels\_rag\_voip.json).

• Metrik & Target: Validitas isi dihitung memakai Aiken's $V = \Sigma(r - 1)/[n(c - 1)]$ ($n = 2, c = 4$; Aiken, 1985) via `tools/aiken_v.py`. Karena pada $n = 2$ nilai $V$ bersifat diskret ($\{0;\ 0{,}167;\ 0{,}333;\ 0{,}500;\ 0{,}667;\ 0{,}833;\ 1{,}00\}$) dan tabel signifikansi Aiken menuntut lebih banyak penilai, nilai $V$ dilaporkan **secara deskriptif** dilengkapi proporsi kesepakatan penelaah (*kedua skor $\ge 3$*); butir dengan $V < 0{,}70$ (termasuk pasangan skor $(3,3)$ yang bernilai $V = 0{,}667$) ditandai untuk ditelaah ulang/direvisi sebelum 12 Januari. Kesepakatan antara label pipeline RAG dan label konsensus pakar dihitung menggunakan Cohen's Kappa ($\kappa$) dengan target $\kappa \ge 0{,}60$; matriks konfusi disajikan untuk menganalisis misklasifikasi konsep.

**3.5.2 Jalur E2 — Evaluasi Kualitas Mutu Petunjuk Sokratik RAG (ICC)**

• **Tujuan:** Menilai mutu pedagogis dari petunjuk bantuan Sokratik yang dibangkitkan di muka oleh pipeline RAG (Pemicu T2) mengacu pada prinsip *Guiding, Not Solving* (Wang et al., 2026).

• Prosedur: Seluruh 324 petunjuk Sokratik (108 butir × 3 tingkat) yang dibangkitkan pipeline RAG di muka ditelaah oleh guru mitra (`telaah_petunjuk_rag_voip.xlsx`: keputusan Setuju/Revisi/Tolak serta **skor mutu holistik 1–4** yang memadukan empat kriteria: relevansi konsep, kesesuaian tingkat bantuan, ketiadaan kebocoran jawaban terutama kebocoran makna pada L2, dan kejelasan instruksi; petunjuk yang ditolak dibangkitkan ulang dan ditelaah kembali). Selain itu, **subsampel berstrata 54 petunjuk** (`18` butir × `3` tingkat lintas seluruh `9` KC; `telaah_petunjuk_rag_voip_subsampel_D1.xlsx`) dinilai independen oleh **dosen ahli (`D1`)** untuk mengukur konsistensi antar-penilai (`k = 2`).

• **Metrik & Target:** Konsistensi penilaian antar-penilai dihitung menggunakan *Intraclass Correlation Coefficient* model dua arah efek acak, pengukur tunggal, kesepakatan absolut: **ICC(2,1)** dengan target $\text{ICC}(2,1) \ge 0{,}70$ (Koo & Li, 2016) melalui `evals/e2_hint_quality.py`, dilengkapi *quadratic weighted $\kappa$* serta persentase kesepakatan sebagai pengaman kompresi varians skala 4 poin.

**3.5.3 Jalur E3 — Evaluasi Akurasi Prediksi Pasca-Kalibrasi terhadap Empat Model Pembanding**

• **Tujuan:** Menguji keandalan prediktif aturan penguasaan Lapisan 3 (L3) secara jujur dan objektif.

• Prosedur: Pada setiap siswa, 6 butir kalibrasi awal (`is_calibration = true`) dijalankan sekali lintas sesi dan secara ketat dikeluarkan dari evaluasi E3. Evaluasi akurasi dijalankan melalui `evals/e3_predictive_accuracy.py` atas **seluruh interaksi adaptif pasca-kalibrasi non-RTE** lintas pertemuan, serta melaporkan pula irisan 14 butir adaptif pertama (*butir 7–20*; paling banyak 14 × 39 = 546 prediksi) untuk komparabilitas.

• **Empat Model Pembanding Tanpa Pelatihan Ulang:**

1. *Base Rate Kelas:* Memprediksi peluang benar secara sekuensial (*online*) berdasarkan proporsi akumulasi jawaban benar kelas hingga langkah sebelum *t*.

2. *Running Accuracy Siswa:* Memprediksi berdasarkan proporsi jawaban benar kumulatif siswa bersangkutan hingga sebelum langkah *t*.

3. *Difficulty-Only Model:* Memprediksi keberhasilan murni berdasarkan bobot tingkat kesulitan $\sigma(\theta_d)$ tanpa status penguasaan siswa.

4. *BKT Prior Standar:* Model *Bayesian Knowledge Tracing* 4-parameter berbasis prior standar literatur ($p_{L_0} = 0{,}25$, $p_T = 0{,}15$, $p_G = 0{,}25$, $p_S = 0{,}10$; Corbett & Anderson, 1994) tanpa estimasi EM/pelatihan dari data lapangan.

• **Metrik & Pengujian Statistik:** Dihitung Akurasi Klasifikasi, *Brier Score* (Brier, 1950), dan AUC dengan interval kepercayaan 95% berbasis ***cluster bootstrap* pada level siswa** (1.000 iterasi *resampling* klaster siswa, bukan baris; Efron & Tibshirani, 1994). Karena beberapa prediksi dalam satu siswa saling berkorelasi, signifikansi keunggulan diuji terutama pada **unit siswa yang independen** (uji *Paired t* / Wilcoxon atas akurasi per siswa, $n \le 39$), sedangkan **Uji McNemar** *pooled* (McNemar, 1947) dilaporkan sebagai pelengkap beranotasi; target keunggulan minimal 5 poin persentase secara signifikan (*p < 0,05*).

**3.5.4 Jalur E4 — Pengujian Reproduktifitas Pipeline RAG dan Efektivitas Pengaman (DeepSeek)**

• Tujuan: Menguji reproduktifitas pipeline RAG di muka berbasis DeepSeek (deepseek-chat) dan efektivitas lapis pengaman (leakage guard serta PIIScrubber), menggantikan pengujian multi-penyedia real-time (KM-04).

• Prosedur: Menjalankan ulang pipeline RAG pada subsampel butir sebanyak 3 kali pengulangan pada temperature = 0 (target konsistensi ≥ 95% identik), menguji ketahanan terhadap dua variasi redaksi prompt, melaporkan tingkat penangkapan kebocoran harfiah oleh leakage guard (uji awal 24 November 2026: 3 dari 324 petunjuk ditolak guard, bertambah menjadi 4 dari 324 setelah penguatan penyaringan opsi akronim 3 huruf `SIP`, sementara seluruh 648 pasangan uji statis tetap bebas bocor) serta efektivitas penyensoran PIIScrubber.

**3.5.5 Jalur E5 — Evaluasi Kelayakan Teknis, Latensi, dan Usability Pengguna (SUS)**

• **Tujuan:** Menjawab rekomendasi agenda riset SLR mengenai pelaporan latensi teknis dan kelayakan implementasi pada perangkat keras sekolah.

• Pengukuran Teknis: Karena intervensi berjalan pada mode pregenerated tanpa internet, latensi panggilan LLM real-time tidak lagi menjadi kriteria utama (latensi pembangkitan di muka DeepSeek tetap dilaporkan: uji 24 November 2026 p50 = 1,5 detik, p95 = 2,2 detik). Pengukuran teknis difokuskan pada latensi mesin deterministik L3 (< 10 ms), waktu saji dan ketersediaan petunjuk pregenerated (< 50 ms), serta kestabilan server lokal SQLite mode WAL pada beban serentak 39 siswa melalui AP khusus tanpa internet (uji beban awal: 0 galat, p95 kirim jawaban tes 0,07 detik). Biaya pemakaian API DeepSeek untuk pembangkitan di muka dicatat secara transparan.

• **Pengukuran Usability:** Dihitung rata-rata skor SUS dari 39 siswa responden dengan rumus standar Brooke (1996) dan diklasifikasikan berdasarkan kriteria Bangor et al. (2008, 2009). Target: rata-rata skor $\overline{\text{SUS}} \ge 68{,}0$ (predikat minimal *Good*). Ditambah analisis kualitatif wawancara dengan guru kejuruan mitra.

**3.5.6 Jalur E6 — Analisis Dampak Belajar, Profil Keseimbangan Dimensi, dan Hubungan Dosis-Respons**

• **Tujuan:** Mengevaluasi peningkatan kemampuan berpikir logis siswa, memetakan profil keseimbangan peningkatan di seluruh fase kognitif penalaran troubleshooting Jonassen, serta membuktikan kontribusi empiris interaksi sistem melalui analisis hubungan dosis-respons (*dosage-response*).

• **Metrik Evaluasi:** Melalui skrip `evals/e6_learning_impact.py` (dengan opsi mengeluarkan pasangan butir gugur `KM-07`), dihitung gain skor mentah ($D = S_{\text{post}} - S_{\text{pre}}$), *Aggregate Hake N-Gain*, *Safe Individual N-Gain* (mengeluarkan dan melaporkan bila ada siswa mencapai batas atas $S_{\text{pre}} = S_{\text{maks}}$), serta ukuran efek berpasangan *Cohen's* $d_z$:

$$d_z = \frac{\bar{D}}{s_D}$$

• **Uji Hipotesis Komparatif:** Uji *Paired Sample t-Test* atau *Wilcoxon Signed-Rank Test* pada taraf $\alpha = 0{,}05$ setelah uji normalitas *Shapiro-Wilk* atas selisih skor.

• **Pemetaan Profil Keseimbangan Antar-Dimensi:** Peningkatan tiap fase Jonassen (*Symptom Recognition*, *Problem Space Construction*, *Fault Hypothesis Generation*, *Hypothesis Testing & Evaluation*, dan *Corrective Action & Verification*) distandarkan sebagai **proporsi gain** ($\Delta\% = (S_{\text{post}} - S_{\text{pre}}) / S_{\text{maks,fase}}$) sehingga terhindar dari pembagian nol ($0/0$) dan distorsi *negative N-Gain* serta tetap setara jika ada butir gugur pada salah satu fase. Karena kelima fase diukur pada 39 siswa yang sama (*within-subject*), digunakan **One-Way Repeated Measures ANOVA** atas proporsi gain pada $\alpha = 0{,}05$ dengan uji sferisitas **Mauchly** dan koreksi **Greenhouse-Geisser / Huynh-Feldt**, atau **Uji Friedman** jika tidak normal (Field, 2018; Girden, 1992; Siegel, 1956). Untuk mencegah *Accepting the Null Fallacy*, keseimbangan antar-fase dievaluasi melalui **analisis profil ukuran efek (*Cohen's* $d_z$) dan interval kepercayaan 95%**.

• **Analisis Hubungan Dosis-Respons:** Untuk menghindari bias sirkular antara kemampuan dan dosis, variabel dosis dibatasi pada **paparan perilaku sah** (`valid_items_count` non-RTE, `zpd_items_count` pada pita 0,60–0,85, `hint_events_count`, serta `rte_share`), lalu diuji hubungannya terhadap skor *post-test* dan *raw gain* via korelasi bivariat (*Pearson / Spearman*) serta **korelasi parsial terkontrol skor *pre-test* ($r_{\text{parsial}}$ mengontrol $O_1$)**. Estimasi penguasaan akhir *m* dipisahkan sebagai indikator deskriptif capaian akhir, bukan variabel dosis. Kriteria indikatif: $r \ge 0{,}35, p < 0,05$ (dengan pelaporan daya uji pada $n = 39$).

• **Verifikasi Kontrol NEDV:** Uji beda berpasangan pada 4 butir kontrol fiber optik (TP 2.4–2.5). Nilai *p > 0,05* mendukung bahwa kenaikan skor target (TP 2.3) bersumber dari intervensi, bukan efek tes atau kematangan.

**3.5.7 Pemantauan Kesetiaan Perlakuan (Treatment Fidelity)**

Untuk membuktikan bahwa sistem benar-benar beroperasi secara adaptif selama 4–5 pertemuan implementasi, peneliti wajib menghimpun dan melaporkan data kesetiaan perlakuan:

1. Distribusi tingkat kesulitan butir soal yang disajikan per sesi;

2. Frekuensi perpindahan pita peluang *p̂* per siswa;

3. Frekuensi pemanfaatan bantuan T2 (petunjuk level 1–3) dan ringkasan sesi T3;

4. **Korelasi antara estimasi penguasaan ($m$) dan tingkat kesulitan butir yang dipilih sistem:** nilai korelasi wajib bernilai **positif signifikan** (semakin tinggi *m*, sistem terbukti secara otomatis memilih butir soal yang lebih sukar); serta

5. Verifikasi bahwa tepat 6 butir kalibrasi disajikan **sekali per siswa lintas sesi** (tanpa kalibrasi ulang di pertemuan berikutnya) dan tanpa pengulangan butir antar-pertemuan;

6. Proporsi respons yang menunjukkan usaha (RTE) dan frekuensi keluar aplikasi per pertemuan; serta

7. Rasio aktivasi **mode relaksasi pita ZPD** (`allow_relaxation`) dan pelepasan gerbang prasyarat DAG apabila kandidat ketat kosong.

**3.6 Etika Penelitian dan Keamanan Data Siswa**

1. **Perizinan & Persetujuan Elektronik (KM-06):** Memperoleh izin resmi kampus dan SMKN 4 Bandung serta persetujuan elektronik (*assent*) wajib pada layar masuk pertama aplikasi (memuat tujuan penelitian, data yang dicatat, pemrosesan teks butir oleh DeepSeek tanpa data siswa, hak menolak/mundur, dan kontak peneliti; waktu serta versi persetujuan tercatat). Atas arahan pembimbing, perizinan resmi institusi dan persetujuan elektronik di aplikasi memadai tanpa formulir tertulis wali; siswa yang menolak tetap mengikuti pembelajaran dengan LKPD tanpa pencatatan data penelitian.

2. **Kedaulatan & Anonimitas Data:** Basis data aplikasi (`students`, log interaksi, dan tabel analisis) di laptop peneliti hanya menyimpan kode anonim (`std_01`–`std_39`), hash PIN 4 digit, dan hash token perangkat—nama asli hanya ada pada kartu/daftar cetak luring milik guru. Data siswa tidak pernah dikirim ke LLM; pemrosesan DeepSeek (`deepseek-chat`) hanya dilakukan di muka pada teks soal/KB dengan pengaman `PIIScrubber`, sementara kelas berjalan luring (< 50 ms, mode *pregenerated*) lewat AP terisolasi.

3. **Etika Dasbor & Pengunduran Diri:** Dasbor guru hanya menampilkan status penguasaan konsep dan indikator deskriptif kualitas data (respons cepat / keluar aplikasi yang sudah diberitahukan sejak awal), tanpa pelabelan sifat psikologis siswa. Siswa berhak mundur kapan saja tanpa konsekuensi nilai, dan log mentah dimusnahkan maksimal 1 tahun pasca-sidang.

**3.7 Keterbatasan Penelitian**

1. **Konteks Lokasi Tunggal:** Dilaksanakan pada satu sekolah, satu rombel, dan satu guru pengampu sehingga dampak tidak terisolasi penuh dari interaksi personal guru.
2. **Intervensi Majemuk (*Compound Treatment*):** Desain satu kelompok menguji paket ekosistem (*Station Rotation*, rasio 1:1, *roving teacher*, dan LogiTrace); kontribusi spesifik perangkat lunak diuji terpisah melalui analisis dosis-respons.
3. **Bias Penyusunan Basis Pengetahuan L1:** Disusun oleh peneliti bersama guru mitra; dimitigasi melalui telaah panel ahli pada Jalur E1.
4. **Konfigurasi Provider LLM:** Mutu pelabelan dan petunjuk pra-kelas bergantung pada `deepseek-chat` (`SecureLLMClient`); versi model, *prompt*, potongan BM25, dan `temperature = 0` dibekukan sepanjang penelitian.
5. **Ukuran Bank Soal (108 Butir):** Empat butir per indikator membuka peluang kemiripan konteks antarsesi yang berdekatan.
6. **Batas Generalisasi:** Bersifat transferabilitas bersyarat ke SMK berkarakteristik fasilitas sejenis (rasio lab 1:2), bukan generalisasi populasi luas.
7. **Retensi Jangka Panjang:** *Post-test* berjarak 1–2 minggu pasca-intervensi; retensi jangka panjang (3–6 bulan) di luar cakupan.
8. **Keterbatasan Penanda Kualitas Data:** Ambang tebakan cepat memakai estimasi kecepatan baca, sedangkan pencatatan keluar aplikasi tidak membedakan layar terkunci, perangkat kedua, atau layar terbagi.
9. **Efek Kebaruan:** Antusiasme awal siswa dapat menurun antarpertemuan dan dilaporkan lintas sesi.
10. **Tes A/B Tidak Bersilang (KM-01):** Seluruh 39 siswa mengerjakan Bentuk A (*pre-test*) dan B (*post-test*), sehingga potensi selisih kesukaran dikendalikan lewat pasangan paralel dan telaah kesetaraan.
11. **Analisis Butir Tanpa Uji Coba Terpisah (KM-02/KM-07):** Analisis psikometrik memakai data *pre-test* ($n = 39$) dengan skrip aturan gugur yang dibekukan sebelum *post-test*.
12. **Persetujuan Elektronik Siswa < 18 Tahun (KM-06):** Memakai *assent* elektronik siswa (±17 tahun) tanpa tanda tangan tertulis wali sesuai UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi (Republik Indonesia, 2022); berdasarkan arahan pembimbing saat bimbingan, perizinan resmi kampus/sekolah dan *assent* aplikasi dinyatakan memadai tanpa surat *opt-out* wali, sedangkan aspek UU PDP tetap dicatat secara terbuka.

**3.8 Jadwal dan Peta Jalan Penelitian (14 Minggu)**

Pelaksanaan penelitian pengembangan LogiTrace berlangsung selama rentang 14 minggu efektif (November 2026 hingga awal Februari 2027). Per **15 Desember 2026**, fase konstruksi sistem, bank butir, perangkat ajar, dan instrumen telah rampung; tahap validasi pakar/guru serta persiapan gladi lab sedang berjalan menjelang implementasi kelas pada Januari 2027, sebagaimana dipetakan pada Tabel 3.1.

**Tabel 3.1** Peta Jalan Pelaksanaan Penelitian Skripsi (Status per 15 Desember 2026)

| **Minggu / Periode** | **Fokus Kegiatan** | **Luaran & Tonggak Capaian** | **Status** |
| --- | --- | --- | --- |
| **1–2** *(Nov 2026)* | Basis Pengetahuan L1 & Observasi | Observasi XI TKJ 1 (18 Nov); 9 KC (`V01`–`V09`), 13 relasi DAG, 27 indikator (`C1`–`C5` & fase Jonassen), 96 potongan KB. | Selesai |
| **2–3** *(Nov 2026)* | Bank Butir & Pipeline RAG | 108 butir formatif + tes paralel A/B (20+4); 108 label & 324 petunjuk DeepSeek + BM25 (4 ditolak guard mutakhir; 648/648 statis aman). | Selesai |
| **4–5** *(Nov – awal Des)* | Aplikasi, Bundel Luring, & Perangkat | L3 (+ histeresis & penghalang progresif), WebSocket, tes A/B, persetujuan KM-06, SUS/angket, bundel tanpa CDN, perbaikan lintas sesi, skrip `e2`, `e3`, `e6`, & simulasi BKT/Elo, demo validator, 132 test lulus, uji beban 0 galat, Modul Ajar v2, 7 perangkat siswa, 4 PPTX, & instrumen validasi/observasi. | Selesai |
| **6** *(Des 2026)* | Validasi Ahli & Telaah Guru | Pengisian Aiken's V (`P1`–`P2`: 1 dosen & 1 guru), kesetaraan A–B, LORI 2.0 & materi (`V1`–`V2`), telaah 324 petunjuk guru + subsampel 54 (`D1` dosen), revisi butir `< 0,70`, & 11 isian Modul Ajar v2. | Berjalan |
| **7–8** *(Akhir Des – pra-12 Jan)* | Gladi Lab AP & Pembekuan | `.env` lokal, AP tanpa internet (≥ 45 klien), DB baru, 39 kartu login, gladi lab, & commit/tag beku `analisis_butir_prepost.py` (`KM-07`). | Siap Gladi |
| **9–12** *(±12 Jan 2027)* | Implementasi Kelas (4–5 Sesi) | Pre-test A → analisis butir pre-test → sesi *Station Rotation* (39 siswa XI TKJ 1) → Post-test B + SUS. | Terjadwal |
| **13–14** *(Akhir Jan – Awal Feb)* | Evaluasi E1–E6 & Bab IV–V | Analisis E1–E6 (Aiken's V, κ, ICC, *cluster bootstrap* + uji level siswa E3, *N-Gain*, RM-ANOVA proporsi gain, $d_z$, dosis-respons parsial, SUS) & finalisasi laporan. | Terjadwal |

**DAFTAR PUSTAKA**

Abdelrahman, G., Wang, Q., & Nunes, B. (2023). Knowledge tracing: A survey. *ACM Computing Surveys*, 55(11), Article 224, 1–37. https://doi.org/10.1145/3569576

Aiken, L. R. (1985). Three coefficients for analyzing the reliability and validity of ratings. *Educational and Psychological Measurement*, 45(1), 131–142. https://doi.org/10.1177/0013164485451012

Anderson, L. W., & Krathwohl, D. R. (Eds.). (2001). A taxonomy for learning, teaching, and assessing: A revision of Bloom's taxonomy of educational objectives. Longman.

Azwar, S. (2012). *Penyusunan skala psikologi* (Edisi ke-2). Pustaka Pelajar.

Bangor, A., Kortum, P. T., & Miller, J. A. (2008). An empirical evaluation of the System Usability Scale. *International Journal of Human-Computer Interaction*, 24(6), 574–594. https://doi.org/10.1080/10447310802205776

Bangor, A., Kortum, P., & Miller, J. (2009). Determining what individual SUS scores mean: Adding an adjective rating scale. *Journal of Usability Studies*, 4(3), 114–123.

Black, P., & Wiliam, D. (1998). Assessment and classroom learning. *Assessment in Education: Principles, Policy & Practice*, 5(1), 7–74. https://doi.org/10.1080/0969595980050102

Bohle Carbonell, K., Stalmeijer, R. E., Könings, K. D., O'Reilly, R., & van Merriënboer, J. J. (2014). How experts deal with novel situations: A review of adaptive expertise. *Educational Research Review*, 12, 14–29. https://doi.org/10.1016/j.edurev.2014.05.001

Borg, W. R., & Gall, M. D. (1983). *Educational research: An introduction* (4th ed.). Longman.

Branch, R. M. (2009). *Instructional design: The ADDIE approach*. Springer. https://doi.org/10.1007/978-0-387-09506-6

Brier, G. W. (1950). Verification of forecasts expressed in terms of probability. *Monthly Weather Review*, 78(1), 1–3.

Brooke, J. (1996). SUS: A ‘quick and dirty’ usability scale. In P. W. Jordan, B. Thomas, B. A. Weerdmeester, & A. L. McClelland (Eds.), *Usability evaluation in industry* (pp. 189–194). Taylor & Francis.

Cohen, J. (1960). A coefficient of agreement for nominal scales. *Educational and Psychological Measurement*, 20(1), 37–46. https://doi.org/10.1177/001316446002000104

Corbett, A. T., & Anderson, J. R. (1994). Knowledge tracing: Modeling the acquisition of procedural knowledge. *User Modeling and User-Adapted Interaction*, 4(4), 253–278. https://doi.org/10.1007/BF01099821

Creswell, J. W. (2014). *Research design: Qualitative, quantitative, and mixed methods approaches* (4th ed.). SAGE Publications.

Crocker, L., & Algina, J. (1986). Introduction to classical and modern test theory. Holt, Rinehart and Winston.

Ebel, R. L., & Frisbie, D. A. (1991). Essentials of educational measurement (5th ed.). Prentice Hall.

Efron, B., & Tibshirani, R. J. (1994). *An introduction to the bootstrap*. CRC Press.

Field, A. (2018). *Discovering statistics using IBM SPSS statistics* (5th ed.). SAGE Publications.

Girden, E. R. (1992). *ANOVA: Repeated measures*. SAGE Publications. https://doi.org/10.4135/9781412983419

Graham, C. R. (2006). Blended learning systems: Definition, current trends, and future directions. In C. J. Bonk & C. R. Graham (Eds.), *The handbook of blended learning: Global perspectives, local designs* (pp. 3–21). Pfeiffer Publishing.

Hake, R. R. (1998). Interactive-engagement versus traditional methods: A six-thousand-student survey of mechanics test data for introductory physics courses. *American Journal of Physics*, 66(1), 64–74. https://doi.org/10.1119/1.18809

Hake, R. R. (1999). Analyzing change/gain scores. *American Educational Research Association's Division D, Newsletter*, 1–4.

Hattie, J., & Timperley, H. (2007). The power of feedback. *Review of Educational Research*, 77(1), 81–112. https://doi.org/10.3102/003465430298487

Horn, M. B., & Staker, H. (2014). *Blended: Using disruptive innovation to improve schools*. Jossey-Bass.

Huang, C., Cheng, X., Wang, Y., Zeng, H., Huang, X., & Huang, Q. (2026). Affect is key: Enhancing knowledge tracing with hypergraph-based affective state modeling. *Expert Systems with Applications*, 331, Article 133323. https://doi.org/10.1016/j.eswa.2026.133323

Huang, T., Ou, X., Yang, H., Hu, S., Geng, J., Hu, J., & Xu, Z. (2024). Remembering is not applying: Interpretable knowledge tracing for problem-solving processes. In *Proceedings of the 32nd ACM International Conference on Multimedia (MM '24)* (pp. 3151–3159). Association for Computing Machinery. https://doi.org/10.1145/3664647.3681049

Inhelder, B., & Piaget, J. (1958). *The growth of logical thinking from childhood to adolescence*. Basic Books.

International Telecommunication Union. (2003). ITU-T Recommendation G.114: One-way transmission time. ITU.

Jadhav, D., Chettri, S. K., Tripathy, A. K., Ghate, O., Chaudhari, R., & Avhad, S. (2023). Unlocking math potential: EDSense - A personalized intervention tool for children with dyscalculia. In *Proceedings of the 3rd International Conference on Advanced Computing Technologies and Applications (ICACTA 2023)* (pp. 1–6). IEEE. https://doi.org/10.1109/ICACTA58201.2023.10393795

Jonassen, D. H., & Hung, W. (2006). Learning to troubleshoot: A new theory-based design architecture. Educational Psychology Review, 18(1), 77–114.

Judijanto, L., Muhammadiah, M. U., Utami, R. N., Suhirman, L., Laka, L., Boari, Y., ... Yunus, M. (2024). *Metodologi research and development: Teori dan penerapan metodologi RnD*. PT. Sonpedia Publishing Indonesia.

Jung, H., Yoo, J., Yoon, Y., & Jang, Y. (2025). CLST: Cold-start mitigation in knowledge tracing by aligning a generative language model as a students' knowledge tracer. *Journal of Educational Data Mining*, 17(2), 86–117.

Koo, T. K., & Li, M. Y. (2016). A guideline of selecting and reporting intraclass correlation coefficients for reliability research. *Journal of Chiropractic Medicine*, 15(2), 155–163. https://doi.org/10.1016/j.jcm.2016.02.012

Kurose, J. F., & Ross, K. W. (2021). *Computer networking: A top-down approach* (8th ed.). Pearson.

Lawson, A. E. (1985). A review of research on formal reasoning and science teaching. *Journal of Research in Science Teaching*, 22(7), 569–617. https://doi.org/10.1002/tea.3660220702

Leacock, T. L., & Nesbit, J. C. (2007). A framework for evaluating the quality of multimedia learning resources. *Educational Technology & Society*, 10(2), 44–59.

Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W., Rocktäschel, T., Riedel, S., & Kiela, D. (2020). Retrieval-augmented generation for knowledge-intensive NLP tasks. Advances in Neural Information Processing Systems, 33, 9459–9474.

Li, X. (2026). Knowledge tracing in mathematical problem-solving processes: A spatio-temporal graph neural network approach. *International Journal of Information and Communication Technology*, 27(14), 23–41. https://doi.org/10.1504/IJICT.2026.10076456

Liang, Z., Yu, W., Rajpurohit, T., Clark, P., Zhang, X., & Kalyan, A. (2023). Let GPT be a math tutor: Teaching math word problem solvers with customized exercise generation. In *Proceedings of the 2023 Conference on Empirical Methods in Natural Language Processing (EMNLP 2023)* (pp. 14384–14396). Association for Computational Linguistics. https://doi.org/10.18653/v1/2023.emnlp-main.889

Likert, R. (1932). A technique for the measurement of attitudes. *Archives of Psychology*, 140, 1–55.

McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions or percentages. *Psychometrika*, 12(2), 153–157. https://doi.org/10.1007/BF02295996

Nelson-Le Gall, S. (1981). Help-seeking: An understudied problem-solving skill in children. Developmental Review, 1(3), 224–246.

Nkambou, R., Brisson, J., Tato, A., & Robert, S. (2023). Learning logical reasoning using an intelligent tutoring system: A hybrid approach to student modeling. *Proceedings of the AAAI Conference on Artificial Intelligence*, 37(13), 15930–15937. https://doi.org/10.1609/aaai.v37i13.26891

Park, J., Kang, S., Park, J., Kim, J., Shin, J., Park, S., & Yu, Y. (2026). Tracing mathematical proficiency through problem-solving processes. In *Proceedings of the Annual Meeting of the Association for Computational Linguistics (ACL 2026)* (pp. 19251–19269). Association for Computational Linguistics.

Piaget, J. (1972). Intellectual evolution from adolescence to adulthood. *Human Development*, 15(1), 1–12. https://doi.org/10.1159/000271225

Piech, C., Bassen, J., Huang, J., Ganguli, S., Sahami, M., Guibas, L. J., & Sohl-Dickstein, J. (2015). Deep knowledge tracing. *Advances in Neural Information Processing Systems (NeurIPS 2015)*, 28, 505–513.

Razali, N. M., & Wah, Y. B. (2011). Power comparisons of Shapiro-Wilk, Kolmogorov-Smirnov, Lilliefors and Anderson-Darling tests. *Journal of Statistical Modeling and Analytics*, 2(1), 21–33.

Republik Indonesia. (2003). *Undang-Undang Republik Indonesia Nomor 20 Tahun 2003 tentang Sistem Pendidikan Nasional*. Lembaran Negara RI Tahun 2003, No. 78. Sekretariat Negara.

Republik Indonesia. (2022). Undang-Undang Republik Indonesia Nomor 27 Tahun 2022 tentang Pelindungan Data Pribadi. Lembaran Negara RI Tahun 2022, No. 196. Sekretariat Negara.

Richey, R. C., & Klein, J. D. (2007). *Design and development research: Methods, strategies, and issues*. Lawrence Erlbaum Associates.

Robertson, S., & Zaragoza, H. (2009). The probabilistic relevance framework: BM25 and beyond. Foundations and Trends in Information Retrieval, 3(4), 333–389.

Robins, A., Rountree, J., & Rountree, N. (2003). Learning and teaching programming: A review and discussion. *Computer Science Education*, 13(2), 137–172. https://doi.org/10.1076/csed.13.2.137.14200

Rosenberg, J., Schulzrinne, H., Camarillo, G., Johnston, A., Peterson, J., Sparks, R., Handley, M., & Schooler, E. (2002). SIP: Session Initiation Protocol (RFC 3261). Internet Engineering Task Force.

Sadler, D. R. (1989). Formative assessment and the design of instructional systems. *Instructional Science*, 18(2), 119–144. https://doi.org/10.1007/BF00117714

Samonte, M. J. C., Evangelista, R. C. B., & Marcelo, D. N. B. (2024). Adapting DAS3H model for a personalized distributed practice schedule to improve long-term memorization in designing an intelligent programming language tutor. In *Proceedings of the 2024 ACM International Conference on Education Technology and Computers* (pp. 75–82). Association for Computing Machinery. https://doi.org/10.1145/3675812.3675854

Shadish, W. R., Cook, T. D., & Campbell, D. T. (2002). *Experimental and quasi-experimental designs for generalized causal inference*. Houghton Mifflin.

Shao, M., Zhang, T., Yin, Y., Wu, W., Li, Z., Yu, M., Leng, F., & Yu, G. (2026). Leveraging LLM and multiscale knowledge states to improve knowledge tracing in programming tasks. In *WWW 2026: Proceedings of the ACM Web Conference 2026* (pp. 7378–7389). Association for Computing Machinery. https://doi.org/10.1145/3774904.3792525

Shapiro, S. S., & Wilk, M. B. (1965). An analysis of variance test for normality (complete samples). *Biometrika*, 52(3/4), 591–611. https://doi.org/10.1093/biomet/52.3-4.591

Shen, S., Liu, Q., Huang, Z., Zheng, Y., Yin, M., Wang, M., & Chen, E. (2024). A survey of knowledge tracing: Models, variants, and applications. *IEEE Transactions on Learning Technologies*, 17, 1898–1919. https://doi.org/10.1109/TLT.2024.3383325

Shukla, A., Bajpai, S., Modi, C., & Siddharth, S. (2026). GuideAI: A real-time personalized learning solution with adaptive interventions. In *Proceedings of the 31st International Conference on Intelligent User Interfaces (IUI '26)* (pp. 1218–1234). Association for Computing Machinery. https://doi.org/10.1145/3742413.3789125

Shute, V. J. (2008). Focus on formative feedback. *Review of Educational Research*, 78(1), 153–189. https://doi.org/10.3102/0034654307313795

Siegel, S. (1956). *Nonparametric statistics for the behavioral sciences*. McGraw-Hill.

Sudira, P. (2017). *TVET holistik: Pendekatan, model, dan praksis pendidikan kejuruan*. UNY Press.

Sugiyono. (2019). *Metode penelitian kuantitatif, kualitatif, dan R&D*. Alfabeta.

Tato, A., & Nkambou, R. (2022). Infusing expert knowledge into a deep neural network using attention mechanism for personalized learning environments. *Frontiers in Artificial Intelligence*, 5, Article 921476. https://doi.org/10.3389/frai.2022.921476

Tobin, K. G., & Capie, W. (1981). The development and validation of a group test of logical thinking. *Educational and Psychological Measurement*, 41(2), 413–423. https://doi.org/10.1177/001316448104100220

Treagust, D. F. (1988). Development and use of diagnostic tests to evaluate students' misconceptions in science. International Journal of Science Education, 10(2), 159–169.

Truitt, A. A., & Ku, H. Y. (2018). A case study of third grade students' perceptions of the station rotation blended learning model. *Educational Technology Research and Development*, 66(5), 1227–1249. https://doi.org/10.1007/s11423-018-9608-3

Valanides, N. (1999). Formal reasoning abilities and school success in selected science subjects of normal track and technical track Cypriot students. *School Science and Mathematics*, 99(8), 415–424. https://doi.org/10.1111/j.1949-8594.1999.tb17502.x

Van Meggelen, J., Madsen, L., & Smith, J. (2007). Asterisk: The future of telephony (2nd ed.). O'Reilly Media.

Vygotsky, L. S. (1978). *Mind in society: The development of higher psychological processes*. Harvard University Press.

Wang, C., Sahebi, S., Zhao, S., Brusilovsky, P., & Moraes, L. O. (2021). Knowledge tracing for complex problem solving: Granular rank-based tensor factorization. In *Proceedings of the 29th ACM Conference on User Modeling, Adaptation and Personalization (UMAP '21)* (pp. 179–188). Association for Computing Machinery. https://doi.org/10.1145/3450613.3456831

Wang, X., Liu, S., & Adams, P. (2024). Design and implementation of an AI-enhanced heuristic learning system in a virtual realm. In *Proceedings of the 2024 7th International Conference on Digital Technology in Education (ICDTE '24)* (pp. 255–263). Association for Computing Machinery. https://doi.org/10.1145/3696230.3696231

Wang, Y., Anand, C. S., & Tan, C. W. (2026). Guiding, not solving: Agentic scaffolding for LLM programming tutors. *CEUR Workshop Proceedings*, 4248, 1–10.

Wardani, R., Harun, H., & Wibawa, A. P. (2022). Vocational education in the industrial revolution 4.0: A systematic literature review. *International Journal of Information and Education Technology*, 12(9), 920–928. https://doi.org/10.18178/ijiet.2022.12.9.1706

Wing, J. M. (2006). Computational thinking. *Communications of the ACM*, 49(3), 33–35. https://doi.org/10.1145/1118178.1118215

Wise, S. L., & Kong, X. (2005). Response time effort: A new measure of examinee motivation in computer-based tests. Applied Measurement in Education, 18(2), 163–183.

Wood, D., Bruner, J. S., & Ross, G. (1976). The role of tutoring in problem solving. *Journal of Child Psychology and Psychiatry*, 17(2), 89–100. https://doi.org/10.1111/j.1469-7610.1976.tb00381.x

Xia, M., Schmucker, R., Borchers, C., & Aleven, V. (2026). Optimizing mastery learning by fast-forwarding over-practice steps. *Lecture Notes in Computer Science*, 16063, 549–563. https://doi.org/10.1007/978-3-032-03870-8_37

Xu, L., Wang, Z., Zhang, S., Yuan, X., Wang, M., & Chen, E. (2024). Modeling student performance using feature crosses information for knowledge tracing. *IEEE Transactions on Learning Technologies*, 17, 1390–1403. https://doi.org/10.1109/TLT.2024.3381045

Yang, L., Sun, X., Li, H., Xu, R., & Wei, X. (2025). Difficulty aware programming knowledge tracing via large language models. *Scientific Reports*, 15(1), Article 11475. https://doi.org/10.1038/s41598-025-96540-3

Zhang, L., Lin, J., Sabatini, J., Borchers, C., Weitekamp, D., Cao, M., Hollander, J., Hu, X., & Graesser, A. C. (2025). Data augmentation for sparse multidimensional learning performance data using generative AI. *IEEE Transactions on Learning Technologies*, 18, 145–164. https://doi.org/10.1109/TLT.2025.3526582

Zhao, H., Wu, Y., Lu, Z., Yu, X., Miao, W., & Chen, L. (2026). SageJavon: A scalable AI tutor for personalized programming learning. *Information Processing & Management*, 63(5), Article 104605. https://doi.org/10.1016/j.ipm.2025.104605

**LAMPIRAN**

**Lampiran 1. Kisi-kisi Rubrik Validasi Ahli Media (Adaptasi LORI 2.0)**

| **Aspek Penilaian (LORI 2.0)** | **Indikator Penilaian Operasional dalam Sistem Web LogiTrace** |
| --- | --- |
| **Kualitas Konten (Content Quality)** | Kebenaran logika penyajian butir adaptif dan ketepatan materi *scaffolding* Sokratik; sistem terbebas dari miskonsepsi teknis jaringan komputer. |
| **Keselarasan Tujuan (Learning Goal Alignment)** | Kesesuaian butir kuis dengan Capaian Pembelajaran (CP) Fase F dan indikator kompetensi TP 2.3.1–2.3.6 serta ringkasan per KC di dasbor guru. |
| **Umpan Balik & Adaptasi (Feedback & Adaptation)** | Ketepatan sistem dalam memperbarui estimasi status penguasaan (*m*), kecepatan algoritma pemilihan butir pada pita *0,60 ≤ p̂ ≤ 0,85*, serta ketepatan pemicuan agen RAG T2. |
| **Motivasi (Motivation)** | Kemampuan antarmuka kuis dan umpan balik formatif dalam memotivasi siswa untuk menyelesaikan tantangan logika secara mandiri tanpa putus asa. |
| **Desain Presentasi (Presentation Design)** | Kualitas estetika tata letak, keterbacaan tipografi teks, kejelasan potongan konfigurasi/pesan galat dan diagram layanan VoIP di layar ponsel, dan tata warna antarmuka pengguna (*UI*). |
| **Kemudahan Interaksi (Interaction Usability)** | Kemudahan navigasi tombol, responsivitas pemilihan opsi jawaban, kejelasan instruksi, serta ketiadaan galat interaksi antarmuka. |
| **Aksesibilitas (Accessibility)** | Aksesibilitas sistem pada peramban ponsel pintar (*mobile browser*), kecepatan waktu pemuatan halaman (*page load speed*), dan efisiensi konsumsi data lokal. |
| **Ketergunaan Ulang (Reusability)** | Bank butir, KC, dan petunjuk dapat diganti untuk materi lain tanpa mengubah kode program; aplikasi dapat dipakai pada rombongan belajar lain dengan pengaturan sederhana. |
| **Kepatuhan Standar (Standards Compliance)** | Kepatuhan struktur pengkodean web terhadap standar W3C, arsitektur RESTful API FastAPI, dan kestabilan komunikasi WebSocket pada dasbor guru. |
| **Dukungan Penalaran Logis (Logical Thinking Support)** | Keberadaan fitur dasbor guru yang memfasilitasi pendidik dalam mendeteksi dimensi penalaran logis yang belum dikuasai siswa secara seketika (*real-time*). |

**Lampiran 2. Kisi-kisi Rubrik Validasi Ahli Materi (Materi Layanan VoIP & Penalaran Troubleshooting)**

| **Aspek Penilaian** | **Indikator Penilaian Operasional** |
| --- | --- |
| **Substansi Materi Layanan VoIP** | Akurasi konsep komponen dan protokol VoIP (SIP vs SCCP); kebenaran konfigurasi server softswitch (IP statis, DHCP, option 150, sip.conf, extensions.conf); kebenaran prosedur registrasi klien dan troubleshooting berlapis. |
| **Kesesuaian dengan CP/ATP Fase F** | Sembilan KC dan 27 indikator mencakup TP 2.3.1–2.3.6 serta sebaran level kognitif butir (C1–C5) sesuai rumusan TP. |
| **Konstruksi Fase Troubleshooting Jonassen** | Keselarasan butir tes dengan 5 fase kognitif penalaran troubleshooting Jonassen & Hung (2006) serta ketepatan 4 butir kontrol NEDV (fiber optik) sebagai materi yang tidak diajarkan selama intervensi. |
| **Taksonomi Knowledge Components (KC)** | Ketepatan dekomposisi materi layanan VoIP ke dalam 9 KC yang atomik dan 27 indikator serta kesahihan 13 relasi ketergantungan pada graf dependensi prasyarat (DAG). |
| **Integrasi Sintaks Station Rotation** | Keterlaksanaan sintaks *Station Rotation* satu ruangan lab (Zona A: Praktik Lab Mandiri 1:1; Zona B: Evaluasi Adaptif Mandiri via ponsel cerdas dan bimbingan guru bergerak). |
| **Kualitas Soal & Rubrik Penskoran** | Kejelasan rumusan butir soal *two-tier*, ketepatan kunci jawaban, berfungsinya distraktor, serta objektivitas rubrik pedoman penskoran kognitif bergradasi polikotomis (Skor 0, 1, 2). |
| **Petunjuk Bertahap** | Gradasi petunjuk tingkat 1–3 dari arahan umum ke langkah lebih rinci, ketiadaan kebocoran jawaban, dan kesesuaian bahasa bagi siswa SMK. |

**Lampiran 3. Kuesioner System Usability Scale (SUS)**

Petunjuk: Berilah tanda centang ($\checkmark$) pada kolom skala yang paling sesuai dengan persepsi Anda (Skala 1 = Sangat Tidak Setuju hingga 5 = Sangat Setuju).

| **No** | **Butir Pernyataan Standar SUS (Brooke, 1996)** | **1 (STS)** | **2 (TS)** | **3 (N)** | **4 (S)** | **5 (SS)** |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Saya merasa ingin sering menggunakan sistem web LogiTrace ini dalam pembelajaran. |  |  |  |  |  |
| 2 | Saya merasa sistem web LogiTrace ini terlalu rumit untuk digunakan. |  |  |  |  |  |
| 3 | Saya merasa sistem web LogiTrace ini mudah digunakan. |  |  |  |  |  |
| 4 | Saya membutuhkan bantuan dari orang teknis untuk dapat menggunakan sistem web ini. |  |  |  |  |  |
| 5 | Saya merasa fitur-fitur pada sistem web LogiTrace ini terintegrasi dengan sangat baik. |  |  |  |  |  |
| 6 | Saya merasa ada terlalu banyak hal yang tidak konsisten pada sistem web LogiTrace ini. |  |  |  |  |  |
| 7 | Saya membayangkan bahwa kebanyakan orang akan dapat mempelajari sistem web ini dengan sangat cepat. |  |  |  |  |  |
| 8 | Saya merasa sistem web LogiTrace ini sangat membingungkan saat digunakan. |  |  |  |  |  |
| 9 | Saya merasa sangat percaya diri menggunakan sistem web LogiTrace ini. |  |  |  |  |  |
| 10 | Saya perlu membiasakan diri terlebih dahulu sebelum saya dapat mengoperasikan sistem web ini dengan lancar. |  |  |  |  |  |

**Lampiran 4. Kisi-kisi Instrumen Tes Kemampuan Logical Thinking Berbasis Penalaran Troubleshooting Jaringan**

Paket instrumen paralel Bentuk A (pre-test) dan Bentuk B (post-test) disajikan secara tidak bersilang untuk seluruh 39 siswa (KM-01). Masing-masing bentuk memuat 24 butir soal pilihan ganda beralasan dua tingkat (two-tier multiple choice), terdiri atas 20 butir materi target (5 fase Jonassen × 4 butir) dan 4 butir kontrol NEDV:

| **No** | **Fase Kognitif Troubleshooting (Jonassen, 2006)** | **Konteks Kasus Layanan VoIP & Kontrol Fiber Optik (TKJ)** | **Alur Capaian Kurikulum** | **Bentuk Soal** | **Butir Bentuk A** | **Butir Bentuk B** | **Skor Maks** |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1–4 | **1. Symptom Recognition** | Membedakan klien tanpa IP, gagal terdaftar, dan terdaftar tetapi gagal menelepon; membaca kode balasan SIP dan gejala kualitas suara. | **TP 2.3.6 (Troubleshooting VoIP)** | *Two-Tier* | A01–A04 | B01–B04 | 8 |
| 5–8 | **2. Problem Space Construction** | Memetakan komponen yang menyimpan akun dan dial plan; membedakan SIP dan SCCP; menelusuri dampak perubahan alamat atau nama interface server. | **TP 2.3.6 (Troubleshooting VoIP)** | *Two-Tier* | A05–A08 | B05–B08 | 8 |
| 9–12 | **3. Fault Hypothesis Generation** | Merumuskan dugaan penyebab: alamat SIP server lama, context tidak ada di dial plan, konfigurasi belum dimuat ulang, jalur penuh lalu lintas. | **TP 2.3.3–2.3.5 (Server & Klien)** | *Two-Tier* | A09–A12 | B09–B12 | 8 |
| 13–16 | **4. Hypothesis Testing & Evaluation** | Memilih pengamatan pembeda (sip show peers, dialplan show, syslog, sip set debug) dan menilai hasil WinMTR. | **TP 2.3.2–2.3.6** | *Two-Tier* | A13–A16 | B13–B16 | 8 |
| 17–20 | **5. Corrective Action & Verification** | Menentukan urutan verifikasi berlapis, urutan langkah penerapan konfigurasi, dan menilai mutu perbaikan. | **TP 2.3.3–2.3.5 (Server & Klien)** | *Two-Tier* | A17–A20 | B17–B20 | 8 |
| 21–24 | **Non-Equivalent Dependent Variable (NEDV - Kontrol)** | **Jaringan dan Perbaikan Fiber Optik: jenis kabel untuk jarak jauh, prinsip pemantulan internal total, persiapan fusion splicing, dan pembacaan OTDR (4 butir kontrol efek tes; materi tidak diajarkan selama intervensi VoIP).** | **TP 2.4 & TP 2.5** (Fiber Optik) | *Two-Tier* | VT_A_NEDV_01–04 | VT_B_NEDV_01–04 | 8 |

*Pedoman Penskoran Polikotomis:*

• **Skor 2**: Jawaban *tier* 1 Benar dan Alasan *tier* 2 Benar (Penalaran Ilmiah Matang).

• **Skor 1**: Jawaban *tier* 1 Benar namun Alasan *tier* 2 Keliru (Hafalan Prosedural Semu), ATAU Jawaban *tier* 1 Keliru akibat salah perhitungan teknis minor namun Alasan *tier* 2 Benar (Pemahaman Parsial).

• **Skor 0**: Jawaban dan Alasan Keliru keduanya, atau tidak menjawab (Tidak Menguasai Konsep).

*Skor Maksimal Total Tes Target (Butir 1–20) = 40 Poin (Skor per fase = 0 s.d. 8 poin).*

*Skor Butir NEDV (Butir 21–24, skor 0–2 per butir) dianalisis terpisah murni sebagai variabel kontrol validitas internal.*

**Lampiran 5. Contoh Struktur Dokumen Knowledge Component (KC) dan DAG Prasyarat**

```json
{
  "kc_id": "VOIP_DIALPLAN",
  "nama": "Extension dan Dial Plan Asterisk",
  "definisi": "Menyusun akun extension di sip.conf (username, secret, host, context) dan dial plan di extensions.conf yang mengarahkan nomor ke akun tujuan, lalu menerapkan perubahan dengan memuat ulang Asterisk.",
  "prasyarat": ["VOIP_SERVER_SETUP", "VOIP_SIGNALING"],
  "indikator": [
    "IND-V06.1 Menyusun akun extension di sip.conf (username, secret, host, context)",
    "IND-V06.2 Menyusun dial plan di extensions.conf yang mengarahkan nomor ke akun tujuan",
    "IND-V06.3 Menerapkan perubahan konfigurasi (restart/reload) dan menilai keamanan kredensial akun"
  ],
  "miskonsepsi_umum": [
    "Mengira akun yang sudah Registered pasti dapat menelepon semua nomor tanpa aturan dial plan",
    "Mengira perubahan sip.conf langsung berlaku tanpa memuat ulang Asterisk",
    "Menyamakan secret dengan nomor extension sehingga akun mudah disalahgunakan"
  ],
  "level_kognitif": ["C1", "C2", "C3", "C4", "C5"],
  "fase_jonassen_dominan": [
    "FAULT_HYPOTHESIS_GENERATION",
    "CORRECTIVE_ACTION_VERIFICATION"
  ]
}
```