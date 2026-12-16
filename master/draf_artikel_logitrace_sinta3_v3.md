# Rancang Bangun dan Studi Kelayakan Teknis LogiTrace: Evaluasi Formatif Adaptif Berbasis Aturan dan RAG Pra-Kelas untuk SMK TKJ

**Design and Technical Feasibility Study of LogiTrace: A Rule-Based Adaptive Formative Assessment System with Pre-Generated BM25-RAG Hints for Vocational Computer Networking Classes**

Fajari Arkan Fadhlurrahman¹*, Munir¹, Wahyudin¹  
¹ Program Studi Pendidikan Ilmu Komputer, Fakultas Pendidikan Matematika dan Ilmu Pengetahuan Alam, Universitas Pendidikan Indonesia, Bandung, Indonesia  
\* Penulis Korespondensi: fajariarkan@upi.edu

---

## Abstrak

Asesmen formatif adaptif di SMK menghadapi data satu kelas yang kecil serta kendala koneksi, sehingga pelacakan pengetahuan neural sulit dilatih dan diaudit. Penelitian *Design Science Research* ini merancang dan mengevaluasi **kelayakan teknis** LogiTrace, sistem web evaluasi formatif adaptif materi layanan *Voice over IP* (VoIP) pada *Station Rotation* di SMK TKJ. LogiTrace memadukan pelacakan penguasaan tanpa-latih atas 9 *knowledge component* (KC) bertaut graf prasyarat (13 sisi) berhisteresis mingguan dan penghalang progresif, seleksi Zona Perkembangan Proksimal, 108 butir kontekstual, penanda tebakan cepat *server*, serta pencatatan fokus. *Pipeline* Okapi BM25 (96 potongan) dan DeepSeek (`deepseek-chat`, `temperature = 0`) dijalankan **pra-kelas** untuk membangkitkan 324 petunjuk dan 108 label, disaring *guard* kebocoran termasuk akronim 3 huruf, lalu disajikan luring via *access point* lokal dengan cadangan 189 petunjuk statis. Tolok ukur laptop 4-*core* mencatat komputasi L3 sub-milidetik (rerata pembaruan 0,0018 ms; seleksi 0,0958 ms). Simulasi *in-silico* 200 siswa (5.200 prediksi) menunjukkan histeresis menurunkan penguncian ulang 7 hari dari 29,1% ke 0%, penghalang progresif meniadakan paparan dini `V09` (19 ke 0), dan akurasi melampaui BKT apriori (0,6038 vs 0,5935; Brier 0,2516 vs 0,2604). Pembangkitan pra-kelas berselatensi p50 1,47 s (maks 6,07 s) dengan 4/324 (1,2%) draf LLM tertahan *guard* dan 648/648 cek statis lolos. Uji beban 39 siswa dengan SQLite WAL menghasilkan 0 galat kunci (p95 tes 65,1 ms; petunjuk 117,9 ms; submit kuis 530,4 ms) serta 132 uji otomatis lulus. Validasi pakar dan uji lapangan menjadi agenda Januari 2027.

**Kata Kunci:** *asesmen formatif adaptif; knowledge tracing tanpa-latih; retrieval-augmented generation; petunjuk bertingkat; station rotation; sekolah menengah kejuruan*

## Abstract

Adaptive formative assessment in vocational high schools faces small single-classroom samples and constrained connectivity, limiting neural knowledge tracing. This Design Science Research study designs and evaluates the **technical feasibility** of LogiTrace, a web-based adaptive formative assessment system for Voice over IP (VoIP) competencies under Station Rotation in vocational networking (*TKJ*) classes. The system integrates a training-free mastery estimator over 9 knowledge components linked by a 13-edge prerequisite DAG with weekly hysteresis and progressive barrier relaxation, Zone of Proximal Development item selection, 108 contextual items, server-measured rapid-guess flagging, and focus logging. Okapi BM25 retrieval (96 chunks) paired with DeepSeek (`deepseek-chat`, `temperature = 0`) executes **ahead of class** to pre-generate 324 hints and 108 labels, screened by a literal-leakage guard including 3-letter acronyms, and served offline over a local access point with 189 static fallback hints. On a 4-core laptop, L3 execution stays sub-millisecond (mean mastery update 0.0018 ms; selection 0.0958 ms). In-silico simulation of 200 students (5,200 predictions) confirms hysteresis cuts 7-day DAG re-locking from 29.1% to 0%, progressive relaxation eliminates premature capstone `V09` exposure (19 to 0), and accuracy exceeds prior-parameterized BKT (0.6038 vs 0.5935; Brier 0.2516 vs 0.2604). Pre-generation latency is 1.47 s at p50 (max 6.07 s), rejecting 4/324 (1.2%) LLM drafts while passing 648/648 static checks. Concurrent 39-student load testing under SQLite WAL eliminates locking errors (9 to 0; p95 test 65.1 ms, hint 117.9 ms, quiz submit 530.4 ms), with all 132 tests passing. Expert validation and field trials await January 2027.

**Keywords:** *adaptive formative assessment; training-free knowledge tracing; retrieval-augmented generation; scaffolded hints; station rotation; vocational high school*

---

## 1. Pendahuluan

Evaluasi formatif adaptif berperan sentral dalam menuntaskan penguasaan konsep secara bertahap karena mengarahkan umpan balik diagnostik pada saat belajar masih berlangsung (Black & Wiliam, 1998; Sadler, 1989). Pada program keahlian Teknik Komputer dan Jaringan (TKJ) Kurikulum Merdeka Fase F, khususnya materi layanan *Voice over IP* (VoIP), peserta didik dituntut menghubungkan parameter konfigurasi infrastruktur (pengalamatan IP, akun *Session Initiation Protocol* [SIP], *dial plan*, dan kualitas suara) dengan gejala kegagalan panggilan di laboratorium. Dalam rancangan pembelajaran *Station Rotation* (Horn & Staker, 2014), satu kelas dibagi ke **Zona A** untuk praktikum perangkat keras/lunak jaringan dan **Zona B** untuk evaluasi formatif adaptif pada peramban, sementara guru berkeliling (*roving teacher*) membimbing siswa berdasarkan petunjuk diagnostik waktu-nyata.

Observasi pendahuluan pada kelas XI TKJ 1 beranggotakan 39 siswa di sebuah SMK mitra di Kota Bandung (18 November 2026; identitas sekolah disamarkan untuk peninjauan *double-blind*) memperlihatkan dua tantangan praksis. Pertama, rasio komputer yang tersedia (17 dari 22 unit normal saat observasi, diperbaiki menuju 20 unit praktik agar rotasi setengah kelas berlangsung 1:1) memicu ketimpangan kerja berpasangan (*dominant-passive pair*), sementara saat konfigurasi gagal, siswa cenderung langsung memanggil guru alih-alih menelusuri bukti kerusakan—pola *executive help-seeking* (Nelson-Le Gall, 1981). Kedua, kuis latihan yang tersedia bersifat seragam dan tidak menyesuaikan tingkat penguasaan per konsep maupun menandai tebakan asal klik.

### 1.1 Tinjauan Pustaka dan Posisi Riset

Pemodelan siswa adaptif dalam *Intelligent Tutoring Systems* (ITS) bertumpu pada tradisi psikologi kognitif dan pengukuran komputasional. Gagasan Zona Perkembangan Proksimal (ZPD) Vygotsky (1978) membedakan kemampuan pemecahan masalah mandiri dari potensi dengan perancah terbimbing; Murray dan Arroyo (2002) memformalkan ZPD secara komputasional agar sistem memilih tugas dengan probabilitas keberhasilan menantang tanpa menimbulkan kejenuhan maupun frustrasi. Dari sisi pelacakan penguasaan (*knowledge tracing* / KT), *Bayesian Knowledge Tracing* (BKT; Corbett & Anderson, 1994) memakai *Hidden Markov Model* biner per keterampilan, sedangkan model *Elo* adaptif (Klinkenberg et al., 2011; Pelánek, 2016) memperbarui kemampuan siswa dan tingkat kesulitan butir secara *online* tanpa pralatih masif. Pendekatan alternatif seperti *Constraint-Based Modeling* (Mitrovic, 2012) memodelkan pelanggaran aturan domain secara eksplisit, dan pengintegrasian graf prasyarat pakar terbukti membantu interpretabilitas pelacakan penalaran (Nkambou et al., 2023).

Pada dekade mutakhir, *Deep Knowledge Tracing* (DKT; Piech et al., 2015) beserta arsitektur neural lanjut mencapai akurasi tinggi pada korpus raksasa seperti ASSISTments dan EdNet (Abdelrahman et al., 2023; Shen et al., 2024). Namun, model neural mengalami degradasi tajam pada skenario *cold-start* dan kelas tunggal berskala puluhan siswa, bahkan pendekatan transfer LLM lintas domain seperti CLST baru mencapai AUC 0,635–0,689 pada 8 siswa dan masih membutuhkan *fine-tuning* LoRA pada data sumber (Jung et al., 2025). Kondisi satu rombongan belajar SMK ($n = 39$) di Indonesia menuntut mekanisme pelacakan pengetahuan *training-free* berbasis parameter apriori agar siap berjalan sejak interaksi pertama dan rumusnya dapat diaudit guru. Pada ranah nasional, kajian *computerized adaptive testing* (Sumunaringtyas et al., 2026) masih menyoroti seleksi tes sumatif berbasis kalibrasi IRT prapengujian, sementara riset pembelajaran VoIP di SMK TKJ (Nabila & Wibawa, 2025) umumnya terfokus pada penyediaan LMS dan modul proyek tanpa mesin pelacak penguasaan konsep maupun pemodelan prasyarat antar-KC.

Di dimensi dukungan belajar (*scaffolding*), literatur pencarian bantuan ITS menegaskan *assistance dilemma* bahwa bantuan berlebihan justru menghambat pembentukan keterampilan mandiri (Aleven et al., 2016). Studi acak terkontrol oleh Pardos dan Bhandari (2024) membuktikan bahwa petunjuk berbantuan LLM dapat menghasilkan capaian belajar setara tutor manusia, tetapi menuntut pengendalian ketat atas halusinasi dan kebocoran solusi melalui pengecekan konsistensi keluaran. *Retrieval-Augmented Generation* (RAG; Lewis et al., 2020) berbasis pencocokan leksikal deterministik Okapi BM25 (Robertson & Zaragoza, 2009) dan pembimbingan bertingkat *"guiding, not solving"* (Wang et al., 2026; Zhao et al., 2026) menawarkan pembumian materi kurikulum tanpa ketergantungan basis data vektor. Namun demikian, memanggil API LLM secara langsung saat jam pelajaran memunculkan risiko latensi konkurensi, putusnya koneksi, kebocoran jawaban, dan paparan data pribadi anak (Republik Indonesia, 2022). Terakhir, ketidaktulusan respons siswa saat mengerjakan evaluasi berbasis komputer menuntut penyaringan tebakan cepat (*response-time effort*; Wise & Kong, 2005; Wise, 2017) serta instrumen diagnostik dua tingkat untuk menangkap miskonsepsi alasan konseptual (Treagust, 1988).

### 1.2 Kontribusi Penelitian

LogiTrace menjembatani kesenjangan tersebut dengan memisahkan tahap pembangkitan AI dari penyajian ruang kelas luring. Artikel ini menyajikan perancangan artefak dan **studi kelayakan teknis** sebelum implementasi kelas melalui lima kontribusi:
1. **Mesin penguasaan deterministik tanpa-latih** atas 9 KC VoIP bertaut graf prasyarat (13 sisi) yang dilengkapi histeresis mingguan antarsesi, relaksasi penghalang progresif pada *fallback* DAG, serta deduplikasi lintas pertemuan.
2. **Evaluasi *in-silico* komparatif (200 siswa sintetis; 5.200 prediksi)** yang menguji LogiTrace terhadap BKT apriori, Elo adaptif, dan *baseline* sederhana, sekaligus mengkuantifikasi efek perbaikan bug relaksasi/histeresis dan batas analitis model (inversi Guttman serta *over-promotion* tebakan).
3. **Arsitektur BM25-RAG pra-kelas + penyajian luring (`pregenerated`)** dengan DeepSeek `deepseek-chat` dan 189 petunjuk statis cadangan, memindahkan latensi LLM keluar dari jam kelas serta melindungi terhadap kebocoran harfiah termasuk opsi akronim 3 huruf.
4. **Ketahanan basis data lokal untuk 39 siswa serentak** dengan SQLite mode *Write-Ahead Logging* (WAL), penyajian aset lokal tanpa CDN, penggerbang persetujuan elektronik (`consent.py`), serta pewaktuan tebakan cepat dan pelacakan fokus berbasis *server*.
5. **Paket reproduktibilitas teknis** berisi skrip tolok ukur L3, simulasi komparatif, uji beban serentak 39 siswa, dan 132 uji otomatis pada 21 modul.

Validasi isi pakar (*Aiken's V*), telaah mutu petunjuk (`ICC`), akurasi prediksi pada log interaksi manusia, skor *System Usability Scale* (Brooke, 1996), dan dampak hasil belajar siswa bukan bagian dari ruang lingkup artikel teknis ini dan disiapkan sebagai agenda uji lapangan Januari 2027.

---

## 2. Metode Penelitian

### 2.1 Kerangka Design Science Research

Penelitian menerapkan enam aktivitas *Design Science Research Methodology* Peffers et al. (2007) dengan kriteria evaluasi artefak mengacu pada Hevner et al. (2004):
1. **Identifikasi masalah dan motivasi:** keterbatasan data rombel tunggal ($n = 39$), perilaku *executive help-seeking*, kerapuhan pemanggilan LLM *real-time* di ruang kelas SMK, serta keharusan menjaga keandalan *server* lokal dan pelindungan data.
2. **Tujuan solusi (kriteria evaluasi teknis K1–K5):**
   - **K1:** komputasi pembaruan penguasaan, peluruhan, seleksi ZPD progresif, dan pengambilan petunjuk statis berjalan `< 10 ms` per operasi;
   - **K2:** simulasi akses serentak 39 siswa pada SQLite lokal bebas galat penguncian (`0` galat), saji petunjuk pra-kelas luring `< 500 ms` pada tempo kelas, dan isolasi tenggat keras `≤ 3,0 s` jika mode *live* opsional diaktifkan;
   - **K3:** `0` pelanggaran kebocoran kunci maupun teks opsi (termasuk akronim alfabetis 3 huruf) pada 648 pasangan uji petunjuk statis–butir, serta penolakan otomatis kebocoran pada draf LLM;
   - **K4:** minimisasi data oleh rancangan (opsi, kunci, dan identitas siswa tidak pernah masuk ke *prompt* LLM), penyensoran pola PII keluar, serta gerbang persetujuan elektronik siswa;
   - **K5:** keutuhan pelacakan pembelajaran—kalibrasi sekali lintas sesi, tidak ada pengulangan butir antarpertemuan, pelabelan tebakan cepat berbasis *server* (`3.000–10.000 ms`) dan *focus event* tanpa memodifikasi penguasaan $m$, serta validitas langkah penyaringan penghalang DAG dan histeresis mingguan.
3. **Perancangan dan pengembangan:** §2.2–§2.5.
4. **Demonstrasi:** aplikasi penuh FastAPI + SQLite WAL + aset luring, beserta lingkungan uji basis data terisolasi.
5. **Evaluasi teknis:** protokol K1–K5 dan simulasi komparatif (§2.6).
6. **Komunikasi:** publikasi artikel ini beserta kode dan rekaman hasil mentah di repositori terbuka.

### 2.2 Arsitektur Tiga Lapis LogiTrace

LogiTrace disusun dalam arsitektur tiga lapis yang memisahkan struktur kurikulum, bank instrumen, dan eksekusi layanan kelas (Gambar 1):

![Arsitektur tiga lapis LogiTrace pada konfigurasi penyajian luring pra-generasi](figures/gambar_1_arsitektur_logitrace.png)

*Gambar 1. Arsitektur tiga lapis LogiTrace pada konfigurasi penyajian luring pra-generasi.*

Bundel antarmuka peramban (CSS Tailwind terkompilasi dan generator QR Code lokal) ditanam langsung di dalam proyek agar *server* dapat beroperasi di atas *access point* Wi-Fi terisolasi tanpa sambungan internet selama sesi kelas.

### 2.3 Basis Pengetahuan, DAG, dan Bank Instrumen (L1–L2)

Tujuan Pembelajaran TP 2.3 (*Menerapkan instalasi dan konfigurasi layanan Voice over IP*) dipecah menjadi **9 KC** (Tabel 1) yang mengikuti alur konseptual, simulasi Cisco Packet Tracer, serta implementasi *softswitch* Asterisk pada Debian Linux.

*Tabel 1. Sembilan Knowledge Components layanan VoIP (TP 2.3).*

| Kode | ID Sistem | Cakupan Konsep |
|:---|:---|:---|
| V01 | `VOIP_CONCEPT` | Komponen VoIP: *softswitch*/IP-PBX, IP *phone*, *softphone*, dan ATA |
| V02 | `VOIP_SIGNALING` | Protokol pensinyalan SIP (port 5060, kode balasan) dan SCCP Cisco (port 2000) |
| V03 | `VOIP_NETWORK` | IP statis server, DHCP klien, dan mode adaptor VM *Bridge* vs NAT |
| V04 | `VOIP_SIM_CISCO` | Simulasi Packet Tracer: *DHCP pool* `option 150`, `telephony-service`, `ephone-dn`, VLAN suara |
| V05 | `VOIP_SERVER_SETUP` | Server Debian: `interfaces`, `isc-dhcp-server`, `INTERFACESv4`, cadangan, verifikasi layanan |
| V06 | `VOIP_DIALPLAN` | Konfigurasi Asterisk: `sip.conf`, `extensions.conf`, kesesuaian *context*, muat ulang layanan |
| V07 | `VOIP_CLIENT_REG` | Registrasi klien Zoiper5, IP *phone* Yealink, dan ATA analog; status *Registered* |
| V08 | `VOIP_QOS` | Kualitas layanan suara: *latency*, *jitter*, *packet loss*, *codec*, dan pengujian WinMTR |
| V09 | `VOIP_TROUBLESHOOT` | Diagnosis berlapis: jaringan → registrasi klien → pembentukan panggilan & kualitas |

Struktur prasyarat disusun dalam graf asiklik berarah (DAG) berakar tunggal pada `V01` dengan **13 sisi** (Tabel 2 dan Gambar 2). Pemeriksaan graf menunjukkan bahwa secara jangkauan statis murni (*transitive reduction*), dua sisi (`V03→V07` melalui `V03→V05→V06→V07`, serta `V07→V09` melalui `V07→V08→V09`) memiliki jalur tidak langsung sehingga reduksi transitif minimal berjumlah 11 sisi. Meski demikian, ke-13 sisi dipertahankan pada tahap desain karena dalam pelacakan dengan peluruhan temporal antarminggu, sisi langsung `V03→V07` memastikan siswa tetap menguasai pengalamatan jaringan sebelum registrasi klien, dan `V07→V09` menegakkan syarat langsung kesiapan klien saat menuju *troubleshooting* terpadu meskipun penguasaan subkonsep QoS (`V08`) berfluktuasi. Seluruh 13 sisi tersebut akan diverifikasi ahli materi TKJ pada tahap validasi instrumen.

*Tabel 2. Sisi graf prasyarat DAG (induk → anak, 13 sisi).*

| Induk | Anak | | Induk | Anak |
|:---|:---|:--|:---|:---|
| V01 | V02 | | V06 | V07 |
| V01 | V03 | | V03 | V07 |
| V03 | V04 | | V07 | V08 |
| V02 | V04 | | V04 | V09 |
| V03 | V05 | | V07 | V09 |
| V05 | V06 | | V08 | V09 |
| V02 | V06 | | | |

![Graf prasyarat DAG 9 KC layanan VoIP dengan 11 sisi reduksi transitif dan 2 sisi langsung](figures/gambar_2_dag_voip.png)

*Gambar 2. Graf prasyarat DAG 9 KC layanan VoIP (11 sisi reduksi transitif dan 2 sisi pengaman langsung di bawah peluruhan).*

Korpus basis pengetahuan untuk retrieval (`kb_voip.json`) berjumlah **96 potongan** terstruktur dari deskripsi KC (9), rumusan indikator (27), miskonsepsi (27), kartu gejala (10), skenario gangguan (8), dan ringkasan prosedur jobsheet (15). Bank soal formatif memuat **108 butir** pilihan ganda empat opsi (4 butir per indikator; 12 butir per KC dengan proporsi 4 mudah, 4 sedang, dan 4 sulit). Setiap butir memiliki empat label draf: KC, indikator (27), level kognitif Bloom revisi **C1–C5** (Anderson & Krathwohl, 2001), dan salah satu dari lima fase *troubleshooting* Jonassen dan Hung (2006)—pengenalan gejala (11 butir), konstruksi ruang masalah (39), perumusan hipotesis (16), pengujian hipotesis (18), serta tindakan korektif dan verifikasi (24). Pada Tabel 3, `V02` bermuatan C1–C4 (`C5 = 0`) karena berfokus pada interpretasi protokol pensinyalan dan port standar sebelum siswa merangkai evaluasi konfigurasi pada `V03–V09`, sedangkan `V09` menyertakan 4 butir `C2` untuk menguji pemaknaan awal gejala lintas lapisan sebelum siswa mengevaluasi tindakan korektif (`C3–C5`). Di Zona B, butir adaptif berformat pilihan ganda satu tingkat dipilih demi kecepatan umpan balik formatif; keterbatasan format satu tingkat dalam menangkap miskonsepsi alasan diatasi dengan memisahkan pengukuran capaian belajar ke tes *two-tier* di luar kuis adaptif.

*Tabel 3. Sebaran draf level kognitif Bloom C1–C5 per KC (jumlah butir; total = 108).*

| KC | C1 | C2 | C3 | C4 | C5 | Total |
|:---|:-:|:-:|:-:|:-:|:-:|:-:|
| V01 | 2 | 3 | 3 | 2 | 2 | 12 |
| V02 | 3 | 3 | 2 | 4 | 0 | 12 |
| V03 | 1 | 1 | 3 | 5 | 2 | 12 |
| V04 | 2 | 2 | 4 | 3 | 1 | 12 |
| V05 | 2 | 2 | 5 | 2 | 1 | 12 |
| V06 | 2 | 2 | 3 | 3 | 2 | 12 |
| V07 | 2 | 2 | 4 | 2 | 2 | 12 |
| V08 | 2 | 3 | 2 | 3 | 2 | 12 |
| V09 | 0 | 4 | 3 | 3 | 2 | 12 |
| **Total** | **16** | **22** | **29** | **27** | **14** | **108** |

**Validasi struktur otomatis dan instrumen pre/post.** Skrip `validate_voip_bank.py` memverifikasi sebaran kunci tepat **27 kali** per huruf A–D, ketersediaan `hint_item` pada seluruh 108 butir, dan rasio panjang opsi anti-isyarat menebak. Untuk mengukur hasil belajar di kelas, disusun tes paralel *two-tier* (Treagust, 1988) Bentuk A (pre-test) dan Bentuk B (post-test) secara tidak bersilang (masing-masing 20 butir target pada 5 fase Jonassen + 4 butir kontrol topik non-target *Non-Equivalent Dependent Variable* [NEDV] fiber optik, skor `2/1/0`). Skrip `validate_voip_prepost.py` menggunakan perbandingan urutan karakter `difflib.SequenceMatcher` untuk memastikan kemiripan teks *stem* tes dengan bank formatif berada `< 0,60`, selain mengonfirmasi sebaran kunci A–D (`6/6/6/6`), alasan `1–3` (`8/8/8`), dan distribusi Bloom identik di kedua bentuk (`C2 = 5, C3 = 7, C4 = 10, C5 = 2`). Karena keterbatasan kalender semester sekolah untuk uji coba terpisah, jaminan pra-kelas mengandalkan validasi isi *Aiken's V* (Aiken, 1985) oleh 2 penelaah (1 dosen ahli dan 1 guru mitra) serta aturan analisis butir empiris terbekukan dari data *pre-test* Bentuk A.

### 2.4 Mesin Pelacakan Penguasaan Tanpa-Latih dan Seleksi ZPD (L3)

Istilah *knowledge tracing tanpa-latih* pada LogiTrace merujuk pada model pelacakan penguasaan deterministik berbasis parameter apriori—artinya parameter laju tidak dilatih dari data siswa lokal—sehingga langsung operasional pada interaksi pertama. Penguasaan siswa $s$ pada KC $k$ berada di selang $m_{s,k} \in [0{,}02;\, 0{,}98]$ dengan prior awal $m_0 = 0{,}25$. Enam butir pembuka dari empat KC awal (urutan kesulitan `1, 1, 2, 2, 3, 3` pada `V01`–`V04`) dikerjakan sekali saja sepanjang seluruh sesi pertemuan (`Pertemuan 1–5`) sebagai protokol kalibrasi terstandar, dan butir yang sudah dijawab disaring secara global antarpertemuan agar tidak muncul ulang, sementara bonus eksplorasi KC baru dihitung per sesi berjalan.

Peluang menjawab benar dimodelkan dengan fungsi logistik $\hat{p}(q) = \sigma(\mathrm{logit}(m_{s,k_q}) + \theta_{d_q})$ dengan $\theta_1 = +0{,}9$, $\theta_2 = 0$, dan $\theta_3 = -0{,}9$, sedangkan pembaruan pasca-respons ($r \in \{0, 1\}$) mengikuti:
$$m_t = \begin{cases} m_{t-1} + \alpha_d(1 - m_{t-1})\,h, & r = 1 \\ m_{t-1} - \gamma_d\,m_{t-1}, & r = 0 \end{cases}$$
di mana $\alpha_d = \alpha_0(1 + \beta(d-1))$, $\gamma_d = \gamma_0(1 + \beta(3-d))$, $\alpha_0 = 0{,}30$, $\gamma_0 = 0{,}25$, $\beta = 0{,}40$, dan faktor bantuan $h = 0{,}5$ jika *server* mencatat permintaan petunjuk pada butir dan sesi yang sama ($h = 1{,}0$ bila mandiri). Pada pembacaan skor antarsesi, peluruhan temporal mengikuti $m_k(t) = m_k(t_\text{last})\exp(-\Delta t_\text{hari}/\tau)$ dengan $\tau = 60$ hari (`cognitive.py`). Penanda tebakan cepat (`rte.py`) menetapkan ambang per butir sebesar $0{,}30$ dari estimasi waktu baca (*stem* + empat opsi pada laju 200 kata per menit) yang diklem pada selang $[3{,}0;\, 10{,}0]$ detik; respons di bawah ambang ditandai *server* dan **tidak mengubah $m$**, sementara perpindahan visibilitas peramban (`< 3` detik diabaikan) dikirim via `navigator.sendBeacon`.

**Perbaikan histeresis mingguan dan penghalang progresif pada `ZPDSelector`.** Untuk menutup celah perilaku pada jadwal pertemuan mingguan (jeda 7 hari) dan siswa berkemampuan lemah, dilakukan dua perbaikan mekanisme pada `zpd_selector.py` dan `student_quiz.py`:
1. **Histeresis gerbang prasyarat DAG (`0,60 / 0,50`):** Syarat pembukaan awal induk DAG tetap $m \ge 0{,}60$. Namun, setelah penguasaan tersimpan sebelum peluruhan (`persisted_mastery`) di sesi sebelumnya mencapai $\ge 0{,}60$, prasyarat dianggap tetap terbuka selama nilai terukur pasca-peluruhan tidak turun di bawah batas lantai histeresis `0,50`. Mekanisme ini mencegah peluruhan 7 hari ($\exp(-7/60) \approx 0{,}890$, mis. `0,65 → 0,5784`) mengunci kembali anak KC yang sudah terbuka antarpertemuan mingguan tanpa menghilangkan fungsi penguncian ulang bila siswa benar-benar gagal berturut-turut hingga $< 0{,}50$.
2. **Relaksasi penghalang progresif (*progressive barrier fallback*):** Seleksi tetap meminimalkan $|\hat{p}(q) - 0{,}72| - 0{,}05\,\mathbb{I}_\text{KC belum tersentuh di sesi} + 0{,}10\,\mathbb{I}_\text{KC sama}$ pada pita $0{,}60 \le \hat{p}(q) \le 0{,}85$ (dengan pelepasan batas pita bila pita kosong, mis. pada $m_0 = 0{,}25$ sebelum mencapai $0{,}379$). Apabila seluruh kandidat yang syarat induknya terpenuhi habis terjawab sementara induk tetap `< 0,60`, `ZPDSelector` tidak lagi melepaskan seluruh bank ke dalam himpunan kandidat, melainkan hanya membuka lapisan KC dengan pasangan `(jumlah_induk_belum_terpenuhi, kedalaman_topologis_DAG)` terkecil—sehingga siswa yang gagal di `V01` dialihkan secara bertahap ke lapisan terdekat (`V02`/`V03`) dan tidak langsung melompat ke KC puncak `V09`.

### 2.5 Pipeline RAG Pra-Kelas, Guard Akronim, dan Tata Kelola Privasi

*Pipeline* `tools/rag_pregenerate.py` membumikan pembangkitan AI secara terstruktur di tahap persiapan pra-kelas memakai **Okapi BM25** ($k_1 = 1{,}5$, $b = 0{,}75$, pemacu *KC boost* $= 1{,}5\times$ skor $+ 0{,}5$, $k = 4$ potongan per soal dari 96 potongan `kb_voip.json`) serta **DeepSeek** (`deepseek-chat` pada `https://api.deepseek.com/chat/completions`, `temperature = 0`), dengan batas zona kepercayaan (*trust boundary*) yang memisahkan proses pra-kelas dari penyajian luring di sekolah (Gambar 3). Penyebutan "petunjuk Sokratik" pada arsitektur ini merujuk pada perancah tiga tingkat terkurasi tetap per `(butir, tingkat)` (Tingkat 1: fokus gejala; Tingkat 2: langkah antara; Tingkat 3: kerangka berpikir sistematis, maks. 40 kata) sebelum nanti diekstensi menjadi dialog adaptif terhadap opsi salah.

![Alur dua tahap pembangkitan BM25-RAG pra-kelas dan penyajian luring bawaan](figures/gambar_3_alur_rag_pragen.png)

*Gambar 3. Alur dua tahap pembangkitan BM25-RAG pra-kelas dan penyajian luring bawaan (`pregenerated`) beserta batas zona kepercayaan.*

Pada jam pelajaran (`LOGITRACE_HINT_MODE=pregenerated`), `HintService` menyajikan petunjuk RAG hanya jika berstatus `ditinjau_guru` atau `divalidasi_pakar` dan lolos verifikasi ulang `AnswerLeakageGuard`; jika tidak, sistem beralih berurutan ke 189 petunjuk statis terkurasi. **Penguatan *guard* akronim teknis (`guardrails.py`):** selain frasa terlarang ($\le 60$ kata), kunci ($\ge 3$ karakter), dan teks opsi umum ($\ge 4$ karakter), `AnswerLeakageGuard` kini mengecek **opsi alfabetis berpanjang `≥ 3` karakter** (`MIN_ACRONYM_OPTION_CHARS = 3`) sehingga akronim pendek VoIP seperti `SIP`, `RTP`, `BYE`, dan `NAT` ikut tertahan tanpa menimbulkan penolakan palsu pada angka port 2 digit (`53`, `80`). Satu petunjuk statis KC umum (`VOIP_SIGNALING` tingkat 2) yang menyebut kata `SIP` diselaraskan menjadi *"protokol pensinyalan"* (`hints_voip.json`) agar seluruh 648 pasangan uji statis tetap bebas bocor. Apabila mode *live* opsional diaktifkan, `SecureLLMClient` mempertahankan satu klien `httpx.AsyncClient` bersama per *event loop* dan tenggat waktu keras `3,0 s` berbasis `asyncio.wait` dengan pembatalan tugas terlepas. Layanan ringkasan sesi (**T3**) memasangkan tutor sebaya ($m \ge 0{,}70$ ke maks. dua rekan $m \le 0{,}45$) dan menuliskan narasi penutup dari angka kelas terukur saja lewat templat `deterministic_t3_engine` tanpa memanggil internet.

**Tata kelola data dan yurisdiksi pemrosesan AI.** Pada tahap pra-kelas, panggilan API `deepseek-chat` berlangsung di peladen luar yurisdiksi Indonesia (`api.deepseek.com`), namun hanya memproses teks soal, KC, indikator, dan potongan modul pembelajaran—opsi jawaban, kunci, dan identitas siswa tidak pernah dikirimkan. Pada sisi aplikasi lokal selama kelas luring, data peserta didik disimpan dengan kode anonim (`std_01`–`std_39`), kata sandi/PIN ter-*hash*, serta penggerbang persetujuan elektronik (`consent.py`, versi `v1-2026-12`; menolak akses tanpa persetujuan dengan `403 CONSENT_REQUIRED`) yang secara jujur menjelaskan pemrosesan teks soal pra-kelas di DeepSeek serta hak siswa menolak menuju LKPD tanpa akibat nilai (Republik Indonesia, 2022). Basis data SQLite lokal belum memakai enkripsi *at-rest* tingkat berkas; pengendalian risiko bertumpu pada isolasi fisik laptop peneliti, ketiadaan kolom nama/NISN di skema SQLite, pemusnahan berkas uji sintetis, serta penyimpanan arsip penelitian pasca-pengambilan data dalam media terenkripsi sesuai masa retensi akademik pasca-kelulusan. Dari sisi etika pedagogis (*anti-surveillance* dan *orchestration load*), log keluar aplikasi maupun tebakan cepat hanya berfungsi sebagai penanda triase antrean bagi *roving teacher* (*human-in-the-loop*), tidak memotong skor rapor, dan tidak ditampilkan terbuka ke layar siswa. Demonstrasi antarmuka aplikasi pada sisi siswa Zona B dan dasbor triase guru menggunakan data peragaan sintetis disajikan pada Gambar 4.

![Demonstrasi antarmuka kuis siswa dan dasbor triase roving teacher dengan data sintetis](figures/gambar_4_antarmuka_logitrace.png)

*Gambar 4. Demonstrasi antarmuka LogiTrace (data peragaan sintetis): (a) layar kuis kontekstual dan petunjuk tiga tingkat siswa Zona B; (b) dasbor triase roving teacher yang menampilkan antrean bimbingan dan peringatan tebakan cepat.*

### 2.6 Protokol Evaluasi Teknis dan Simulasi Komparatif

Seluruh eksekusi diukur pada laptop Windows 11 berspesifikasi AMD Ryzen 3 7320U (4 *core*/8 *thread*), RAM 8 GB, tanpa GPU diskret, dengan Python 3.13.14, `FastAPI 0.162.2`, `Uvicorn 0.54.0`, `SQLAlchemy 2.1.8`, `aiosqlite 0.22.1`, dan `SQLite 3.50.4`:
1. **K1 — Tolok ukur mesin L3 (`evals/benchmark_l3_engine.py`):** 10.000 iterasi (pemanasan 200 iterasi, *seed* 42) pasca-pembaruan `ZPDSelector` dan `guardrails.py` pada 108 butir bank VoIP, melaporkan `Min`, `Rerata (SD)`, `p50`, `p95`, `p99`, dan `Maks`.
2. **Simulasi *in-silico* komparatif (`evals/simulate_l3_vs_baselines.py`):** 200 siswa sintetis (`seed = 2027`) dengan kemampuan umum $\theta_s \sim \mathcal{N}(0, 1)$ yang dipropagasikan sepanjang topologi DAG 9 KC (`dag_voip.json`), mengerjakan 4 pertemuan mingguan (@ 8 butir, jeda $\Delta t = 7$ hari, total `5.200` prediksi pasca-kalibrasi di atas 108 butir nyata `items_voip.json`) dengan model respons pilihan ganda 4 opsi realistis $P(r=1) = 0{,}25 + (1 - 0{,}25 - 0{,}10)\,\sigma(\mathrm{logit}(L^*_{s,k}) + \theta_d)$. Membandingkan **LogiTrace L3** versus **BKT apriori standar** ($P(L_0)=0{,}25, P(T)=0{,}15, P(G)=0{,}25, P(S)=0{,}10$), **Elo adaptif** (prior `logit(0,25)`, langkah $K = 0{,}50$; Klinkenberg et al., 2011; Pelánek, 2016), **Difficulty-Only**, dan **Class Base Rate** pada akurasi, *Brier score*, *Log-Loss*, *ROC-AUC*, dan pemulihan penguasaan laten ($r, \text{MAE}$), sekaligus ablasi histeresis 7 hari dan penghalang `V09`.
3. **K2 — Profil pembangkitan RAG & uji beban 39 siswa (`tools/rag_pregenerate.py`, `tools/uji_beban.py`, `test_secure_client.py`):** mengukur distribusi latensi API nyata DeepSeek pada 108 butir (24 Nov 2026), membandingkan kinerja FastAPI + SQLite dalam-proses (`39` siswa tes awal + `20` siswa Zona B) antara Pra-WAL vs pasca-WAL (`6 Des 2026`), dan memverifikasi regresi tenggat `17` permintaan serentak pada server tiruan 5 s.
4. **K3–K5 — Guard, PII, K5 *runtime*, dan verifikasi otomatis (`pytest`):** audit ulang seluruh `648` kombinasi cek petunjuk statis–butir dan `324` luaran `hints_rag_voip.json` dengan *guard* akronim 3 huruf mutakhir, pengukuran kesepakatan label draf ($\kappa$ Cohen, 1960), statistik ambang RTE pada 108 butir VoIP, serta eksekusi **`132` uji otomatis pada `21` modul**.

---

## 3. Hasil dan Pembahasan

### 3.1 Kinerja Mesin Deterministik L3 (K1)

Tabel 4 menyajikan hasil pengukuran terbaru pasca-penambahan relaksasi penghalang progresif pada `ZPDSelector` dan pengecekan akronim 3 huruf pada `AnswerLeakageGuard` (`evals/results/l3_engine_20261215_180232.json`). Penambahan pemeriksaan topologis DAG menaikkan rerata seleksi butir secara moderat dari versi awal (`0,057 ms` → `0,0958 ms`, `p95 = 0,1232 ms`, `SD = 0,0161 ms`), namun seluruh operasi masih bertahan **80 kali di bawah batas K1 (`< 10 ms`)**.

*Tabel 4. Latensi per operasi mesin deterministik L3 mutakhir (`n = 10.000`; satuan milidetik).*

| Operasi | Min | Rerata (SD) | p50 | p95 | p99 | Maks |
|:---|---:|---:|---:|---:|---:|---:|
| Peluruhan + $\hat{p}$ + pembaruan $m$ | 0,0015 | 0,0018 (0,0006) | 0,0017 | 0,0021 | 0,0030 | 0,0333 |
| Seleksi butir ZPD progresif + DAG (108 butir) | 0,0666 | 0,0958 (0,0161) | 0,0932 | 0,1232 | 0,1464 | 0,3011 |
| Petunjuk statis + *guard* akronim 3-huruf | 0,0181 | 0,0440 (0,0158) | 0,0437 | 0,0566 | 0,0679 | 0,4649 |

### 3.2 Batas Analitis Parameter Laju & Simulasi Komparatif BKT/Elo

**Analisis batas analitis model aturan.** Tabel 5 meringkas konsekuensi pilihan $\alpha_0 = 0{,}30$ dari $m_0 = 0{,}25$ pada skenario berurutan $d = 2$ (sebagai ilustrasi sifat fungsi pembaruan; pada implementasi nyata selektor memprioritaskan $d = 1$ selama $m < 0{,}379$). Sejalan dengan kajian kritis atas aturan deterministik ini, empat batas analitis dicatat secara terbuka:
1. **Inversi Guttman dua langkah:** dari $m_0 = 0{,}25$, menjawab benar butir mudah lalu salah butir sulit (`d=1 benar → d=3 salah`) menghasilkan $m = 0{,}35625$ (tertahan di bawah gerbang DAG `0,60`), sedangkan pola inkonsisten (`d=1 salah → d=3 benar`) menghasilkan $m = 0{,}60325$ dan lolos gerbang DAG karena bobot $\gamma_1 = 0{,}45$ vs $\alpha_3 = 0{,}54$ berskala asimetris.
2. **Titik tetap tebakan acak 25% pada $d = 3$:** di bawah tebakan acak murni 1 dari 4 opsi pada soal sulit ($\alpha_3 = 0{,}54, \gamma_3 = 0{,}25$), kesetimbangan $\mathbb{E}[\Delta m] = 0$ berada pada $m^* = (0{,}25 \times 0{,}54) / (0{,}25 \times 0{,}54 + 0{,}75 \times 0{,}25) = \mathbf{0{,}4186}$ (`> m_0 = 0,25`), artinya tebakan murni pada butir sulit tidak serta-merta menekan estimasi di bawah prior.
3. **Risiko *over-promotion* kandidat tutor (`0,748 > 0,70`):** dua jawaban benar mandiri beruntun pada $d=2$ membawa siswa ke $m = 0{,}748$ (peluang dua tebakan kebetulan $1/16$ per siswa atau $\approx 72{,}5\%$ setidaknya muncul sekali di kelompok 20 siswa), yang hanya tersaring oleh RTE jika dilakukan secara tergesa.
4. **Titik asimtot peluruhan:** `apply_temporal_decay` meluruh eksponensial menuju batas bawah `0,02` alih-alih kembali ke prior `0,25`; pada naskah implementasi hal ini diredam di sisi gerbang prasyarat lewat histeresis `0,50`.

*Tabel 5. Ilustrasi jumlah jawaban benar beruntun ($d = 2$) dari $m_0 = 0{,}25$ hingga $m \ge 0{,}60$.*

| $\alpha_0$ | Berbantuan ($h = 0{,}5$) | Mandiri ($h = 1$) |
|:---:|:---:|:---:|
| 0,10 | 9 butir ($m = 0{,}610$) | 5 butir ($m = 0{,}647$) |
| 0,20 | 5 butir ($m = 0{,}647$) | 2 butir ($m = 0{,}611$) |
| **0,30** | **3 butir ($m = 0{,}630$)** | **2 butir ($m = 0{,}748$)** |
| 0,40 | 2 butir ($m = 0{,}611$) | 1 butir ($m = 0{,}670$) |
| 0,50 | 2 butir ($m = 0{,}683$) | 1 butir ($m = 0{,}775$) |

**Hasil simulasi *in-silico* komparatif dan ablasi (`evals/results/sim_l3_vs_baselines.json`).** Pada 5.200 interaksi pasca-kalibrasi dari 200 siswa sintetis dengan tingkat benar rata-rata `0,6517` (dipengaruhi lantai tebakan 4 opsi $g = 0{,}25$), Tabel 6 menyajikan perbandingan kinerja prediktif, pemulihan penguasaan laten (910 status KC terukur pada akhir Sesi 4), dan dampak kuantitatif perbaikan bug.

*Tabel 6. Hasil simulasi in-silico 200 siswa (5.200 prediksi pasca-kalibrasi; g = 0,25, s = 0,10) dan ablasi perbaikan.*

| Model / Pembanding | Akurasi | Brier Score | Log-Loss | ROC-AUC | Pemulihan Laten ($r$ / MAE) |
|:---|---:|---:|---:|---:|:---|
| **LogiTrace L3** (histeresis + penghalang progresif) | **0,6038** | **0,2516** | **0,7165** | 0,5702 | $r = 0{,}4043$ / $\text{MAE} = 0{,}2324$ |
| **BKT Apriori** ($P(L_0)=0{,}25, P(T)=0{,}15, G=0{,}25, S=0{,}10$) | 0,5935 | 0,2604 | 0,7452 | 0,5108 | $r = 0{,}3971$ / $\text{MAE} = 0{,}2475$ |
| **Elo Adaptif** (prior `logit(0,25)`, $K = 0{,}50$) | 0,5127 | 0,2670 | 0,7331 | **0,6120** | $r = \mathbf{0{,}4332}$ / $\text{MAE} = 0{,}2492$ |
| **Difficulty-Only** ($\sigma(\theta_d)$ tanpa penguasaan siswa) | 0,6337 | 0,2425 | 0,6790 | 0,5871 | — |
| **Class Base Rate** (rerata kumulatif *online*) | **0,6517** | **0,2268** | **0,6460** | 0,5152 | — |

| Uji Ablasi & Batas Kualitatif Simulasi | Pra-Perbaikan | Pasca-Perbaikan | Keterangan |
|:---|---:|---:|:---|
| **Penguncian ulang DAG jeda 7 hari** (795 cek induk terlewati) | 231 (**29,06%**) | **0 (0,00%)** | Histeresis `0,50` meniadakan *relock* mingguan |
| **Paparan dini `V09`** pada kohort lemah ($n = 46$, $\theta \le -0{,}75$) | 19 kasus | **0 kasus** | Penghalang progresif menahan lompatan ke puncak DAG |
| **Over-promotion tutor** ($m \ge 0{,}70$ saat $L^* < 0{,}45$, $n = 910$) | — | 18 (**1,98%**) | Efek tebakan 25%; perlu pengawasan guru T3 |
| **Inversi Guttman 2 langkah** (`d1+/d3−` vs `d1−/d3+`) | 0,35625 vs 0,60325 | 0,35625 vs 0,60325 | Diakui terbuka sebagai batas aturan heuristik |

Dua temuan ilmiah penting muncul secara jernih dari Tabel 6. Pertama, ablasi membuktikan kedua perbaikan kode berdampak langsung: histeresis memangkas penguncian ulang antarminggu dari **29,06% menjadi 0%**, sementara penghalang progresif meniadakan sepenuhnya **19 paparan dini `V09`** pada siswa lemah. Kedua, dalam komparasi model tanpa-latih, **LogiTrace L3 mengungguli BKT apriori** di semua empat metrik prediktif dan pemulihan penguasaan laten ($r = 0{,}4043$, $\text{MAE} = 0{,}2324$), tetapi kalah dari *Elo adaptif* dalam urutan diskriminasi (`AUC = 0,6120` vs `0,5702`; $r = 0{,}4332$) dan mencatat *Brier score* lebih tinggi daripada `Class Base Rate` (`0,2516` vs `0,2268`) maupun `Difficulty-Only` (`0,2425`). Penyebabnya terkuantifikasi jelas: karena $\hat{p}$ LogiTrace (maupun prior *Elo* di `logit(0,25)`) memetakan $m_0 = 0{,}25$ tanpa menyertakan lantai tebakan acak 4 opsi ($g = 0{,}25$), prediksi probabilitas awal cenderung *under-confident* terhadap laju benar aktual di simulasi (`0,6517`) sehingga menaikkan galat kuadrat Brier meski diskriminasi antarindividu ($r = 0{,}404$) berjalan baik. Ketidakkalibrasian probabilitas awal inilah yang mendasari kewajiban evaluasi E3 pasca-kelas beserta analisis sensitivitas parameter $\alpha_0, \gamma_0, \tau$ pada data manusia nyata.

### 3.3 Pembangkitan RAG Pra-Kelas dan Uji Beban Konkurensi 39 Siswa (K2)

Pengukuran pada tahap persiapan (`tools/rag_pregenerate.py`, DeepSeek `deepseek-chat`, BM25 $k = 4$, `temperature = 0`, 24 Nov 2026) terangkum pada Tabel 7. Latensi pembangkitan 324 petunjuk mencatat `p50 = 1,47 s`, `p95 = 2,08 s`, namun ekor maksimum menyentuh **`6,07 s`**—bukti empiris mengapa inferensi LLM langsung berisiko melewati tenggat `3,0 s` di jam kelas dan mendukung pemindahan generasi ke tahap pra-kelas (`pregenerated`).

*Tabel 7. Profil pembangkitan RAG pra-kelas menggunakan DeepSeek (`deepseek-chat`, BM25 $k = 4$, $n = 108$ butir).*

| Tugas Pra-Kelas | Luaran | Rerata (s) | p50 (s) | p95 (s) | Maks (s) | Catatan Hasil Mutakhir |
|:---|:---|---:|---:|---:|---:|:---|
| Pembangkitan Petunjuk Sokratik | 324 petunjuk | 1,54 | 1,47 | 2,08 | 6,07 | Lolos *guard* mutakhir: 320/324 (98,8%); ditolak: **4/324 (1,2%)** |
| Usulan Pelabelan Kisi-Kisi | 108 rekaman | 1,21 | 1,18 | 1,70 | 2,05 | Kesepakatan vs draf: $\kappa_\text{KC} = 0{,}948$; $\kappa_\text{ind} = 0{,}923$; $\kappa_\text{Bloom} = 0{,}522$; $\kappa_\text{fase} = 0{,}596$; $\kappa_d = 0{,}222$ |

Uji beban penuh aplikasi dalam-proses (`tools/uji_beban.py`, 6 Des 2026) memperlihatkan efek mode SQLite WAL ketika `39` siswa mengerjakan tes awal serentak bersamaan dengan `20` siswa Zona B pada kuis adaptif (Tabel 8). Pada konfigurasi Pra-WAL (`jeda = 0,3 s`, 1.515 permintaan), muncul **9 galat `database is locked`**. Setelah mengaktifkan `PRAGMA journal_mode=WAL` dan `busy_timeout = 30.000 ms`, seluruh **1.625 permintaan burst (`jeda = 0,3 s`)** dan **1.724 permintaan tempo kelas (`jeda = 3,0 s`)** tuntas dengan **`0` galat**.

*Tabel 8. Perbandingan uji beban serentak 39 siswa tes awal + 20 siswa Zona B (`tools/uji_beban.py`, 6 Des 2026, mode `pregenerated`).*

| Skenario & *Endpoint* | Pra-WAL (`jeda=0,3 s`; 1.515 req) p50 / p95 / Maks (ms) [Galat] | WAL + Timeout (`jeda=0,3 s`; 1.625 req) p50 / p95 / Maks (ms) [Galat] | WAL Tempo Kelas (`jeda=3,0 s`; 1.724 req) p50 / p95 / Maks (ms) [Galat] |
|:---|---:|---:|---:|
| `tes: join` ($n = 39$) | 483,1 / 6.128,9 / 6.152,0 **[1]** | 147,7 / 3.731,0 / 5.468,5 **[0]** | 12,0 / 31,3 / 62,0 **[0]** |
| `tes: answer` ($n = 846$–$936$) | 444,0 / 1.964,2 / 6.582,2 **[4]** | 168,5 / 814,4 / 7.488,3 **[0]** | 16,9 / 65,1 / 757,7 **[0]** |
| `kuis: next` ($n = 226$–$240$) | 258,6 / 2.033,4 / 6.448,4 **[2]** | 265,2 / 763,7 / 1.902,9 **[0]** | 26,7 / 203,7 / 528,9 **[0]** |
| `kuis: hint` ($n = 72$–$76$) | 178,8 / 2.244,7 / 6.115,8 **[1]** | 176,8 / 757,5 / 1.179,4 **[0]** | 22,3 / 117,9 / 173,0 **[0]** |
| `kuis: submit` ($n = 224$–$240$) | 442,1 / 2.507,6 / 6.271,3 **[1]** | 702,9 / 1.355,2 / 2.625,8 **[0]** | 80,6 / 530,4 / 707,1 **[0]** |
| `kuis: focus` ($n = 46$–$52$) | 254,2 / 497,6 / 1.990,8 **[0]** | 574,6 / 1.188,1 / 2.050,9 **[0]** | 91,8 / 417,2 / 593,2 **[0]** |
| `guru: ambient` ($n = 24$–$71$) | 336,4 / 629,3 / 981,8 **[0]** | 227,7 / 726,1 / 913,7 **[0]** | 27,1 / 222,3 / 323,6 **[0]** |
| `guru: tests` ($n = 24$–$71$) | 108,6 / 483,4 / 506,6 **[0]** | 72,6 / 243,2 / 305,7 **[0]** | 5,6 / 24,4 / 88,2 **[0]** |
| **Total Galat Kuncian DB** | **9 galat** | **0 galat** | **0 galat** |

**Penjelasan ekor latensi `kuis: submit`, `kuis: focus`, dan uji burst (`jeda = 0,3 s`).** Berbeda dari `tes: answer` (`p95 = 65,1 ms`) yang hanya mencatat satu baris respons tes, `kuis: submit` (`p50 = 80,6 ms`; `p95 = 530,4 ms`; `maks = 707,1 ms`) mengeksekusi rangkaian baca/tulis pada beberapa tabel (*StudentAttempt*, *MasterySnapshot*, *Interaction* *append-only*, *HintEvent*, *FocusEvent*) diikuti secara sinkron oleh pembaruan status dasbor `compute_ambient_state(db)` dan *broadcast* WebSocket di dalam satu permintaan HTTP (`student_quiz.py`); pola yang sama menjelaskan `p95 = 417,2 ms` pada `kuis: focus` ketika menutup *focus event* dan memperbarui status *ambient*. Sementara itu, pada tempo ekstrem `jeda = 0,3 s` (yang mensimulasikan `59` penulis konkuren—melebihi `39` siswa nyata yang tidak pernah menjalankan pretest dan kuis bersamaan), `kuis: hint` menyentuh `p95 = 757,5 ms` (di atas ambang target luring `< 500 ms`) murni akibat antrean *single-writer lock* SQLite saat menulis baris log `HintEvent` dan `AgentLog`, bukan latensi jaringan. Pada jalur *live* opsional, `test_deadline_holds_under_17_concurrent_requests` mengonfirmasi `17` permintaan serentak terhadap server lambat (`5 s`) selesai dihentikan `< 0,7 s` (batas uji `0,4 s`). Pengukuran dalam-proses ini tetap menuntut uji lapangan Wi-Fi untuk menangkap gangguan fisik AP pada 39 ponsel nyata.

### 3.4 Kebocoran Jawaban, Kesepakatan Label, Kualitas Data K5, dan Uji Otomatis (K3, K4, K5)

**Pengendalian kebocoran jawaban (K3).** Sesudah penambahan penyaringan akronim 3 huruf dan penyesuaian satu kalimat petunjuk KC umum (`hints_voip.json`), audit menyeluruh atas seluruh **648 pasangan cek petunjuk statis–butir** (`108` butir × 6 kandidat) menghasilkan **`0/648` pelanggaran**, dan seluruh butir VoIP menerima petunjuk terkurasi di semua tiga tingkat tanpa menyentuh `GENERIC_HINT`. Sebaliknya, pada `324` luaran draf DeepSeek di `hints_rag_voip.json`, `AnswerLeakageGuard` terbaru meloloskan `320/324` (`98,8%`) dan menolak **`4/324` (`1,2%`)**: tiga kasus kebocoran kata kunci/opsi panjang (`secret` dan `username` pada `ITEM_VOIP_DIALPLAN_1_07`, `Latency` pada `ITEM_VOIP_QOS_1_08`) serta satu kasus opsi akronim 3 karakter **`SIP`** pada `ITEM_VOIP_SIGNALING_1_02` tingkat 2 (Tabel 9). Karena seluruh luaran RAG wajib melewati status tinjauan guru (`ditinjau_guru`) sekaligus pemeriksaan ulang *guard* di `HintService.get_rag_hint()` sebelum disajikan, keempat kasus tersebut terblokir otomatis dan jatuh ke `hint_item` statis yang bersih.

*Tabel 9. Contoh nyata petunjuk pra-kelas DeepSeek (deepseek-chat, 24 Nov 2026), statis terkurasi, dan penolakan guard.*

| Butir & Sumber | Konteks / *Guard* | Teks Petunjuk Nyata di Sistem |
|:---|:---|:---|
| **`V03` · Tingkat 1** (`ITEM_VOIP_NETWORK_1_01`) | RAG (`ind:IND-V03.2`, `kc:VOIP_NETWORK`, `mis:07`, `skenario:1`) — **Lolos** | *"Apa perbedaan peran antara server yang harus selalu bisa dihubungi dan perangkat klien yang jumlahnya banyak di jaringan VoIP?"* |
| *(Statis Indikator `IND-V03.2` L1)* | Statis — **Lolos** | *"Tanyakan perangkat mana yang perlu alamat tetap dan mana yang cukup menerima alamat otomatis."* |
| **`V07` · Tingkat 2** (`ITEM_VOIP_CLIENT_REG_1_01`) | RAG (`ind:IND-V07.1`, `kc:VOIP_CLIENT_REG`, `mis:19`, `jobsheet:B11`) — **Lolos** | *"Jika kamu melihat kolom SIP Server, alamat milik siapa yang seharusnya dimasukkan ke kolom itu agar klien dapat mendaftar?"* |
| *(Statis Butir `hint_item` L2)* | Statis — **Lolos** | *"Klien perlu tahu ke mana ia harus mendaftar."* |
| **`V09` · Tingkat 3** (`ITEM_VOIP_TROUBLESHOOT_1_01`) | RAG (`ind:IND-V09.1`, `gejala:05`, `mis:25`, `gejala:01`) — **Lolos** | *"Periksa berurutan: lapisan jaringan dulu, lalu registrasi, lalu panggilan; cocokkan gejala dengan tiap lapisan sebelum menyimpulkan."* |
| *(Statis Indikator `IND-V09.1` L3)* | Statis — **Lolos** | *"Periksa berurutan dari lapisan dasar; lapisan yang terbukti sehat tidak perlu diperiksa ulang."* |
| **`V02` · Tingkat 2** (`ITEM_VOIP_SIGNALING_1_02`) | RAG — **Ditolak *guard* baru** (`Option text: 'SIP'`) | *"Bandingkan port yang disebut pada perintah dengan port standar yang biasa dipakai SIP. Protokol mana yang cocok dengan port 2000?"* |
| **`V08` · Tingkat 2** (`ITEM_VOIP_QOS_1_08`) | RAG — **Ditolak *guard*** (`Direct answer: 'Latency'`) | *"Bandingkan tiga parameter pada topik: latency, jitter, dan packet loss. Manakah yang secara langsung menggambarkan keterlambatan suara dari satu pihak ke pihak lain?"* |

**Kesepakatan awal pelabelan RAG.** Pembandingan otomatis 108 usulan label `deepseek-chat` (`labels_rag_voip.json`) terhadap label draf sebelum tinjauan pakar mencatat kesepakatan $\kappa$ Cohen (Cohen, 1960) substansial pada KC ($\kappa = 0{,}948$ [103/108]) dan indikator ($\kappa = 0{,}923$ [100/108]), namun moderat pada fase Jonassen ($\kappa = 0{,}596$ [74/108]) dan Bloom ($\kappa = 0{,}522$ [68/108]), serta rendah pada estimasi kesulitan ($\kappa = 0{,}222$ [52/108])—menegaskan perlunya validasi ahli (`E1`) daripada penetapan otomatis.

**Kualitas data respons & keutuhan lintas sesi (K4–K5).** Audit pada 108 butir bank VoIP mencatat ambang waktu baca tebakan cepat (`rte.py`) merentang dari **`3.000 ms` hingga `6.120 ms`** (rerata **`3.949,2 ms`**; `27` butir terpotong pada batas bawah `3.000 ms` dan `0` butir menyentuh batas atas `10.000 ms`). Pengujian `test_rte.py`, `test_focus_events.py`, dan `test_multi_session_and_evals.py` mengonfirmasi bahwa waktu server mengalahkan klaim klien, pemuatan ulang halaman tidak me-*reset* jam server, tebakan cepat maupun *focus event* meninggalkan aplikasi menjaga $m$ tetap tidak berubah, kalibrasi 6 butir tidak berulang di Pertemuan 2–5, dan skrip `PIIScrubber` lulus pada seluruh 9 variasi format PII dan 3 teks teknis jaringan negatif. Rangkaian penuh `pytest -q` lulus **`132` uji dalam `51,84` detik** (`122` uji aktif sistem & VoIP + `10` uji regresi skema pada bank nirkabel rujukan awal; Tabel 10).

*Tabel 10. Cakupan uji otomatis terverifikasi (`pytest`, 132 kasus pada 21 modul, seluruhnya lulus).*

| Kelompok & Modul Uji | Kasus | Cakupan Fungsional Teruji |
|:---|---:|:---|
| **Sistem & Bank VoIP Aktif (`122` uji di 20 modul)** | | |
| `test_secure_client.py` | 21 | Penyensor PII (9 format + 3 negatif), batas *prompt*, masking kunci, *escape* HTML, tenggat 17 permintaan serentak, *fallback* |
| `test_backend_api.py` | 14 | Siklus kuis L3, integritas *append-only*, layanan petunjuk & T3, pelabelan T1, pemantauan server |
| `test_auth.py` | 12 | Login guru/siswa, rotasi kode kelas, *rate-limit* PIN, 1 sesi/perangkat, WebSocket guru, gerbang persetujuan KM-06, 39 kode |
| `test_cognitive_engine.py` | 7 | Fungsi *logit/sigmoid*, monotonisitas $\hat{p}$, penalti $h$ & $\gamma_d$, rentang $[0{,}02;\, 0{,}98]$, peluruhan Ebbinghaus |
| `test_prepost.py` | 7 | Alur penuh Bentuk A & B *two-tier*, payload tanpa kunci, pengecekan *append-only* tes & pemulihan koneksi |
| `test_guardrails.py` | 7 | Frasa terlarang, batas 60 kata, kebocoran kunci & opsi (termasuk **akronim 3 huruf** & keamanan angka 2 digit) |
| `test_multi_session_and_evals.py` | 6 | Kalibrasi sekali lintas sesi, deduplikasi antarpertemuan, evaluasi nyata E3/E6, & verifikasi simulasi BKT/Elo |
| `test_analisis_butir.py` | 6 | Aturan beku penyaringan pre-test & pemadanan gugur ke Bentuk B |
| `test_voip_bank.py` | 6 | Validator bank/tes VoIP, kelayakan 108×3 petunjuk kurasi, urutan kalibrasi, migrasi DB lama, API ujung-ke-ujung |
| `test_rte.py` | 5 | Ambang waktu baca RTE, pewaktuan server, perlindungan $m$ saat *rapid guess*, ketahanan muat ulang |
| `test_zpd_selector.py` | 5 | *Gating* DAG, seleksi pita ZPD, penalti/bonus KC, **penghalang progresif anti-V09**, & **histeresis peluruhan 7 hari** |
| `test_aiken_v.py`, `test_calibration.py`, & `test_rag_pipeline.py` | 12 | *Aiken's V* & diskret 2 penelaah (4); prior & urutan kalibrasi (4); BM25, RAG tanpa kunci & status tertinjau (4) |
| `test_e2_and_two_raters.py`, `test_sus.py`, & `test_demo_validator.py` | 9 | Subsampel 54 petunjuk & `ICC(2,1)` `e2_hint_quality` (3); skor SUS Brooke (3); DB demo terisolasi (3) |
| `test_instrumen_nontes.py`, `test_focus_events.py`, & `test_angket.py` | 5 | Rekap LORI/materi (2); pelacakan fokus `sendBeacon` (2); angket 3 butir (1) |
| **Regresi Bank Rujukan Awal (`10` uji di 1 modul)** | | |
| `test_item_bank.py` *(bank nirkabel rujukan awal)* | 10 | Regresi skema lama, validasi negatif JSON/duplikasi ID, konsistensi sumber DAG, 0 kebocoran statis rujukan |
| **Total Terverifikasi (`21` modul)** | **132** | **Seluruh `132` uji lulus (`0` gagal)** |

### 3.5 Pembahasan

Pemindahan *pipeline* BM25-RAG (`96` potongan + `deepseek-chat`) ke tahap pra-kelas luring menjawab dilema arsitektural antara kebutuhan pembumian kurikuler dan kendala ruang kelas SMK. Alih-alih mempertahankan *proxy* jaringan saat pembelajaran, pembangkitan terstruktur di muka menyerap variabilitas latensi API hingga `6,07 s`, memungkinkan peninjauan manusia (*human-in-the-loop*), menekan paparan lalu lintas ke peladen luar selama kelas menjadi nol, serta menyederhanakan ketahanan di laboratorium menjadi penyetelan transaksi SQLite WAL pada satu *worker* lokal. Kompensasi desain yang diakui adalah petunjuk *pregenerated* bersifat spesifik per butir dan tingkat, belum beradaptasi terhadap miskonsepsi opsi salah per individu seperti *live conversational tutor*.

Tabel 11 menempatkan LogiTrace terhadap pendekatan KT lain. Kendati simulasi *in-silico* memperlihatkan LogiTrace mengungguli BKT apriori pada akurasi, *Brier score*, dan *ROC-AUC*, hasil ini sekaligus menyingkap dua agenda penyempurnaan teoretis ke depan: penyertaan koreksi tebakan/kekeliruan pada $\hat{p}$ (atau penyesuaian kurva terhadap Brier score Elo) serta penanganan eksplisit asimetri Guttman.

*Tabel 11. Posisi LogiTrace terhadap pendekatan pemodelan siswa lain.*

| Aspek | DKT (Piech et al., 2015) | BKT (Corbett & Anderson, 1994) | Elo (Klinkenberg et al., 2011; Pelánek, 2016) | LogiTrace (L3 + RAG Pra-Kelas) |
|:---|:---|:---|:---|:---|
| Kebutuhan data latih awal | Besar | Parameter dapat ditetapkan apriori atau diestimasi | Prior sederhana / estimasi *online* | Tidak ada (prior $m_0 = 0{,}25$) |
| Interpretabilitas aturan | Rendah | Tinggi | Tinggi | Tinggi (rumus aritmetika eksplisit) |
| Pemodelan tebakan/kekeliruan | Implisit | Eksplisit ($G, S$) | Tidak eksplisit (logistik simetris tanpa asimtot $g, s$) | Belum di $\hat{p}$ (dimitigasi penanda RTE) |
| Struktur prasyarat domain | Tidak eksplisit | Tidak standar | Tidak standar (varian ekstensi) | DAG 13 sisi eksplisit + histeresis `0,50` & penghalang progresif |
| Bukti validasi prediktif | Luas (data besar) | Luas | Luas | Simulasi *in-silico* selesai (`AUC=0,570`); **uji lapangan E3 (Jan 2027)** |

---

## 4. Kesimpulan dan Agenda Riset

Studi rancang bangun ini menunjukkan bahwa LogiTrace **layak secara teknis dan siap beroperasi luring** di lingkungan laboratorium SMK terbatas: operasi inti L3 berjalan `< 0,1 ms`, *pipeline* RAG pra-kelas BM25 + DeepSeek memproduksi 324 petunjuk yang seluruh kebocorannya (`4/324`) tertahan oleh `AnswerLeakageGuard` (disertai `648/648` cek statis bebas bocor), pengaktifan mode SQLite WAL menghapus seluruh galat kunci pada uji beban serentak 39 siswa (`0` galat), perbaikan *progressive barrier* dan histeresis mingguan menutup cacat *relock* 7 hari (`29,1% → 0%`) serta paparan prematur `V09` (`19 → 0`) pada simulasi 200 siswa, dan `132` uji otomatis lulus tanpa gagal.

**Keterbatasan.** Lima batas penelitian tetap diakui terbuka:
1. Pengukuran teknis bersandar pada uji beban dalam-proses (`ASGITransport`) dan simulasi sintetis; kestabilan *access point* Wi-Fi pada 39 ponsel nyata dan akurasi prediksi pada log interaksi manusia (E3) menunggu pelaksanaan kelas.
2. Pada level formula L3, aturan heuristik masih menyisakan inversi Guttman dua langkah (`0,35625` vs `0,60325`), titik tetap tebakan acak $d=3$ (`0,4186`), peluruhan menuju `0,02`, serta celah *Brier calibration* pada $\hat{p}$ tanpa faktor tebakan (`0,2516` vs `0,2268` *base rate* pada simulasi).
3. Validitas pakar atas 13 sisi DAG, 108 butir, label kisi-kisi, dan 324 petunjuk baru diukur melalui kesepakatan awal AI–draf dan verifikasi otomatis, belum memperoleh skor pakar manusia (E1–E2) maupun uji PII korpus bebas skala besar.
4. Pencatatan keluar aplikasi tidak membedakan penguncian layar dari penggunaan perangkat kedua, sementara SQLite lokal belum memakai enkripsi *at-rest* tingkat berkas.
5. Sesuai arahan pembimbing atas regulasi UU Nomor 27 Tahun 2022 bagi siswa usia sekitar 17 tahun, uji lapangan mengandalkan izin resmi kampus dan sekolah beserta *assent* elektronik aplikasi tanpa surat penolakan (*opt-out*) orang tua terpisah; implikasi yuridis tersebut dicatat terbuka.

**Agenda Riset (Januari–Februari 2027).** Tahap lanjut mengoordinasikan empat kelompok pemangku kepentingan di sekolah mitra—siswa SMK (pengguna perangkat dan subjek data), guru produktif TKJ (*roving teacher* sekaligus penelaah petunjuk), pengelola laboratorium/wakil kepala bidang sarana-prasarana (penyiapan AP lokal terisolasi dan 20 unit praktik), serta pimpinan sekolah dan orang tua/wali (izin institusional dan transparansi tata kelola)—untuk mengeksekusi: (1) **E1 & E2**—validasi *Aiken's V* (Aiken, 1985) oleh 2 penelaah (1 dosen ahli & 1 guru mitra; pelaporan nilai diskret $n=2, c=4$ dan kesepakatan $\ge 3$), kesepakatan $\kappa$ pakar, serta telaah penuh 324 petunjuk guru dan subsampel berstrata 54 petunjuk dosen ahli (`evals/e2_hint_quality.py`, target `ICC(2,1) ≥ 0,70`); (2) **E3 & E5**—perbandingan prediksi interaksi nyata vs empat *baseline* (`evals/e3_predictive_accuracy.py`), gladi 11 langkah jaringan AP di SMK mitra Kota Bandung, SUS (Brooke, 1996; $n = 39$), dan wawancara guru; serta (3) **E6**—analisis butir terbekukan pre-test Bentuk A, *Safe N-Gain*, RM-ANOVA proporsi gain 5 fase, dosis-respons parsial, dan uji kontrol NEDV (`evals/e6_learning_impact.py`).

---

## Pernyataan

**Ketersediaan data dan kode.** Kode sumber aplikasi, korpus L1–L2, skrip `evals/benchmark_l3_engine.py`, `evals/simulate_l3_vs_baselines.py`, `tools/uji_beban.py`, serta data mentah hasil pengujian (`evals/results/`) tersedia di `https://github.com/fajar-i/skripsi` (commit acuan `b0346dd`; tautan disamarkan bila jurnal menerapkan *double-blind peer review*). Folder `old/evals_simulated/` menyimpan skrip rancangan awal dan tidak dipakai dalam artikel ini.

**Etika.** Studi teknis dan simulasi *in-silico* pada artikel ini tidak melibatkan partisipan manusia maupun data siswa nyata. Untuk implementasi kelas di SMK mitra Kota Bandung pada Januari 2027, penelitian berlandaskan izin resmi institusi kampus dan sekolah dengan persetujuan elektronik (*assent*) pada aplikasi (`consent.py`) yang wajib dicentang siswa tanpa surat *opt-out* wali, serta menjamin hak penuh menolak atau menarik diri menuju pembelajaran LKPD tanpa memengaruhi nilai rapor.

**Kontribusi penulis (CRediT).** **Fajari Arkan Fadhlurrahman**: Konseptualisasi, Metodologi, Perangkat Lunak, Validasi Teknis, Analisis Formal, Investigasi, Kurasi Data, Penulisan — Draf Awal, Visualisasi. **Munir** *(Pembimbing I — Pembimbing Instrumen)*: Supervisi, Validasi (pembimbingan konstruksi dan validasi instrumen), Penulisan — Peninjauan dan Penyuntingan. **Wahyudin** *(Pembimbing II — Pembimbing Desain Penelitian)*: Supervisi, Metodologi (pembimbingan desain penelitian), Penulisan — Peninjauan dan Penyuntingan.

**Konflik kepentingan.** Penulis menyatakan tidak terdapat konflik kepentingan.

**Pendanaan.** Penelitian dilaksanakan secara mandiri.

**Pernyataan penggunaan AI.** Penulis menggunakan asisten AI generatif berbasis LLM (Antigravity / Claude / Gemini) untuk membantu penulisan kode uji, verifikasi refaktor, dan penyuntingan struktur bahasa naskah, serta API DeepSeek (`deepseek-chat`, pemrosesan peladen luar Indonesia pada fase pra-kelas `tools/rag_pregenerate.py`) untuk membangkitkan draf petunjuk dan label dari teks soal dan basis pengetahuan tanpa pernah menerima opsi, kunci, maupun data siswa. Seluruh arsitektur, pemilihan parameter, simulasi, dan penarikan kesimpulan berada di bawah kendali dan tanggung jawab penuh penulis.

---

## Daftar Pustaka

Abdelrahman, G., Wang, Q., & Nunes, B. (2023). Knowledge tracing: A survey. *ACM Computing Surveys*, *55*(11), Article 224. https://doi.org/10.1145/3569576

Aiken, L. R. (1985). Three coefficients for analyzing the reliability and validity of ratings. *Educational and Psychological Measurement*, *45*(1), 131–142. https://doi.org/10.1177/0013164485451012

Aleven, V., Roll, I., McLaren, B. M., & Koedinger, K. R. (2016). Help helps, but only so much: Research on help seeking with intelligent tutoring systems. *International Journal of Artificial Intelligence in Education*, *26*(1), 205–223. https://doi.org/10.1007/s40593-015-0089-1

Anderson, L. W., & Krathwohl, D. R. (Eds.). (2001). *A taxonomy for learning, teaching, and assessing: A revision of Bloom's taxonomy of educational objectives*. Longman.

Black, P., & Wiliam, D. (1998). Assessment and classroom learning. *Assessment in Education: Principles, Policy & Practice*, *5*(1), 7–74. https://doi.org/10.1080/0969595980050102

Brooke, J. (1996). SUS: A ‘quick and dirty’ usability scale. In P. W. Jordan, B. Thomas, B. A. Weerdmeester, & A. L. McClelland (Eds.), *Usability evaluation in industry* (pp. 189–194). Taylor & Francis.

Cohen, J. (1960). A coefficient of agreement for nominal scales. *Educational and Psychological Measurement*, *20*(1), 37–46. https://doi.org/10.1177/001316446002000104

Corbett, A. T., & Anderson, J. R. (1994). Knowledge tracing: Modeling the acquisition of procedural knowledge. *User Modeling and User-Adapted Interaction*, *4*(4), 253–278. https://doi.org/10.1007/BF01099821

Hevner, A. R., March, S. T., Park, J., & Ram, S. (2004). Design science in information systems research. *MIS Quarterly*, *28*(1), 75–105. https://doi.org/10.2307/25148625

Horn, M. B., & Staker, H. (2014). *Blended: Using disruptive innovation to improve schools*. Jossey-Bass.

Jonassen, D. H., & Hung, W. (2006). Learning to troubleshoot: A new theory-based design architecture. *Educational Psychology Review*, *18*(1), 77–114. https://doi.org/10.1007/s10648-006-9001-8

Jung, H., Yoo, J., Yoon, Y., & Jang, Y. (2025). CLST: Cold-start mitigation in knowledge tracing by aligning a generative language model as a students' knowledge tracer. *Journal of Educational Data Mining*, *17*(2), 86–117. https://doi.org/10.48550/arXiv.2406.10296

Klinkenberg, S., Straatemeier, M., & van der Maas, H. L. J. (2011). Computer adaptive practice of maths ability using a new item response model for on the fly ability and difficulty estimation. *Computers & Education*, *57*(2), 1813–1824. https://doi.org/10.1016/j.compedu.2011.02.003

Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W., Rocktäschel, T., Riedel, S., & Kiela, D. (2020). Retrieval-augmented generation for knowledge-intensive NLP tasks. *Advances in Neural Information Processing Systems*, *33*, 9459–9474.

Mitrovic, A. (2012). Fifteen years of constraint-based tutors: What we have achieved and where we are going. *User Modeling and User-Adapted Interaction*, *22*(1–2), 39–72. https://doi.org/10.1007/s11257-011-9105-9

Murray, T., & Arroyo, I. (2002). Toward measuring and maintaining the zone of proximal development in adaptive instructional systems. In *Intelligent Tutoring Systems (ITS 2002), Lecture Notes in Computer Science* (Vol. 2363, pp. 749–758). Springer. https://doi.org/10.1007/3-540-47987-2_75

Nabila, A. F., & Wibawa, R. P. (2025). Pengembangan LMS “TKJZone” dengan Model PBL untuk Meningkatkan Kompetensi Administrator Jaringan dalam Konfigurasi VoIP (Studi Kasus Kelas XI TKJ di SMK Negeri 2 Lamongan). *IT-Edu: Jurnal Information Technology and Education*, *10*(3), 74–82. https://doi.org/10.26740/it-edu.v10i03.70868

Nelson-Le Gall, S. (1981). Help-seeking: An understudied problem-solving skill in children. *Developmental Review*, *1*(3), 224–246. https://doi.org/10.1016/0273-2297(81)90019-8

Nkambou, R., Brisson, J., Tato, A., & Robert, S. (2023). Learning logical reasoning using an intelligent tutoring system: A hybrid approach to student modeling. *Proceedings of the AAAI Conference on Artificial Intelligence*, *37*(13), 15930–15937. https://doi.org/10.1609/aaai.v37i13.26891

Pardos, Z. A., & Bhandari, S. (2024). ChatGPT-generated help produces learning gains equivalent to human tutor-authored help on mathematics skills. *PLOS ONE*, *19*(5), e0304013. https://doi.org/10.1371/journal.pone.0304013

Peffers, K., Tuunanen, T., Rothenberger, M. A., & Chatterjee, S. (2007). A design science research methodology for information systems research. *Journal of Management Information Systems*, *24*(3), 45–77. https://doi.org/10.2753/MIS0742-1222240302

Pelánek, R. (2016). Applications of the Elo rating system in adaptive educational systems. *Computers & Education*, *98*, 169–179. https://doi.org/10.1016/j.compedu.2016.03.017

Piech, C., Bassen, J., Huang, J., Ganguli, S., Sahami, M., Guibas, L. J., & Sohl-Dickstein, J. (2015). Deep knowledge tracing. *Advances in Neural Information Processing Systems*, *28*, 505–513.

Republik Indonesia. (2022). *Undang-Undang Republik Indonesia Nomor 27 Tahun 2022 tentang Pelindungan Data Pribadi*. Lembaran Negara Republik Indonesia Tahun 2022, No. 196. Sekretariat Negara.

Robertson, S., & Zaragoza, H. (2009). The probabilistic relevance framework: BM25 and beyond. *Foundations and Trends in Information Retrieval*, *3*(4), 333–389. https://doi.org/10.1561/1500000019

Sadler, D. R. (1989). Formative assessment and the design of instructional systems. *Instructional Science*, *18*(2), 119–144. https://doi.org/10.1007/BF00117714

Shen, S., Liu, Q., Huang, Z., Zheng, Y., Yin, M., Wang, M., & Chen, E. (2024). A survey of knowledge tracing: Models, variants, and applications. *IEEE Transactions on Learning Technologies*, *17*, 1898–1919. https://doi.org/10.1109/TLT.2024.3383325

Sumunaringtyas, M., Istiyono, E., & Ilmi, L. R. (2026). Computerized Adaptive Testing Berbasis IRT: Prinsip, Mekanisme, dan Simulasi Sederhana. *Jurnal Evaluasi Pendidikan*, *17*(1), 18–31. https://doi.org/10.21009/jep.v17i1.65078

Treagust, D. F. (1988). Development and use of diagnostic tests to evaluate students' misconceptions in science. *International Journal of Science Education*, *10*(2), 159–169. https://doi.org/10.1080/0950069880100204

Vygotsky, L. S. (1978). *Mind in society: The development of higher psychological processes*. Harvard University Press.

Wang, Y., Anand, C. S., & Tan, C. W. (2026). Guiding, not solving: Agentic scaffolding for LLM programming tutors. *CEUR Workshop Proceedings*, *4248*. https://ceur-ws.org/Vol-4248/

Wise, S. L. (2017). Rapid-guessing behavior: Its identification, interpretation, and implications. *Educational Measurement: Issues and Practice*, *36*(4), 52–61. https://doi.org/10.1111/emip.12165

Wise, S. L., & Kong, X. (2005). Response time effort: A new measure of examinee motivation in computer-based tests. *Applied Measurement in Education*, *18*(2), 163–183. https://doi.org/10.1207/s15324818ame1802_2

Zhao, H., Wu, Y., Lu, Z., Yu, X., Miao, W., & Chen, L. (2026). SageJavon: A scalable AI tutor for personalized programming learning. *Information Processing & Management*, *63*(5), Article 104605. https://doi.org/10.1016/j.ipm.2025.104605
