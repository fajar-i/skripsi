**KNOWLEDGE TRACING UNTUK PEMECAHAN MASALAH DAN PEMROGRAMAN: TINJAUAN CAKUPAN PENALARAN LOGIS DAN BERPIKIR KOMPUTASIONAL**

**Fajari Arkan Fadhlurrahman¹\*, Jajang Kusnendar¹**
¹ Pendidikan Ilmu Komputer, Fakultas Pendidikan Matematika dan Ilmu Pengetahuan Alam, Universitas Pendidikan Indonesia, Bandung, Indonesia
Email Koresponden: fajariarkan@upi.edu

***ABSTRACT***
*Deep knowledge tracing (KT) models in adaptive learning systems traditionally read only correct and incorrect answers and capture little of the reasoning behind them. This scoping review (PRISMA-ScR) maps how 2021–2026 studies model problem solving and programming in KT for adaptive learning environments, and how far the evidence reaches logical reasoning and computational thinking (CT). One database (Scopus, exported 25 October 2026) returned 34 records. Full texts of 13 records could not be accessed, and of 21 reports assessed, four were excluded, leaving 17 articles. Seven articles used large language models (LLMs), all published in 2025–2026; the others used graph and hypergraph models, expert-informed sequential networks, and psychometric or tensor-factorization approaches. Task complexity was represented through problem-text difficulty, multiscale knowledge states, submission episodes, and solving-process traces, whereas affect was modeled explicitly by only one model. Evidence on intervention effects was scarce. Two retrieved articles, from one research group, addressed formal logical reasoning, and none of the 17 defined CT as a measurable construct. KT models have begun to represent problem-solving processes, but evidence for logical reasoning is thin and, for CT, was not found in the retrieved articles. Results are limited to one database and 17 articles.*

***Keywords:*** *adaptive learning, knowledge tracing, large language model, logical reasoning, problem solving*

**ABSTRAK**
Model *deep knowledge tracing* (KT) pada sistem pembelajaran adaptif umumnya hanya membaca jawaban benar atau salah sehingga kurang merekam penalaran di baliknya. Tinjauan cakupan (PRISMA-ScR) ini memetakan cara studi 2021–2026 memodelkan pemecahan masalah dan pemrograman dalam KT untuk lingkungan pembelajaran adaptif, serta seberapa jauh bukti menjangkau penalaran logis dan *computational thinking* (CT). Penelusuran pada satu basis data (Scopus, ekspor 25 Oktober 2026) menghasilkan 34 rekaman. Teks lengkap 13 rekaman tidak dapat diakses, dan dari 21 laporan yang dinilai, empat dikeluarkan sehingga 17 artikel disintesis. Tujuh artikel memakai *large language model* (LLM), seluruhnya terbit pada 2025–2026; artikel lain memakai model graf dan hipergraf, jaringan sekuensial berpengetahuan pakar, atau pendekatan psikometrik dan faktorisasi tensor. Kompleksitas tugas dimodelkan lewat kesulitan teks soal, status pengetahuan multiskala, episode submisi, dan jejak proses, sedangkan afek hanya dimodelkan eksplisit oleh satu model. Bukti efek intervensi langka dan berasal dari studi kecil berdurasi pendek. Dua artikel terbaca, dari satu kelompok peneliti, menangani penalaran logika formal, dan tidak ada dari 17 artikel yang mendefinisikan CT sebagai konstruk terukur. Model KT mulai merepresentasikan proses pemecahan masalah, tetapi bukti penalaran logis tipis dan, untuk CT, belum ditemukan pada artikel terbaca. Hasil terbatas pada satu basis data dan 17 artikel.

***Kata Kunci:*** knowledge tracing, large language model, pembelajaran adaptif, pemecahan masalah, penalaran logis

**PENDAHULUAN**

Sistem pembelajaran adaptif memilih soal, petunjuk, dan urutan materi berdasarkan perkiraan seberapa jauh siswa menguasai suatu konsep. Perkiraan itu dihasilkan oleh pelacakan pengetahuan, yaitu pemodelan keadaan pengetahuan siswa dari riwayat interaksinya. *Bayesian Knowledge Tracing* menjadi dasar pendekatan ini (Corbett & Anderson, 1995), dan Piech et al. (2015) memperkenalkan *Deep Knowledge Tracing* (DKT) yang memakai jaringan saraf berulang untuk menggantikan parameter probabilistik buatan tangan. Survei yang ada memetakan lintasan dari model probabilistik, ke jaringan memori dan atensi, hingga model berbasis graf (Abdelrahman et al., 2023; Shen et al., 2024).

Penerapan KT pada sistem nyata sudah lama berjalan. Survei Shen et al. (2024) merangkum penerapannya pada rekomendasi sumber belajar dan pembelajaran adaptif, serta pada gim edukasi dan proyek sains warga. Dalam sistem seperti itu, keluaran model langsung memengaruhi keputusan pedagogis: soal berikutnya, kapan siswa dinyatakan tuntas, dan kapan petunjuk diberikan. Estimasi yang keliru pada soal multi-langkah karenanya dapat membuat siswa tetap berlatih pada langkah yang sudah dikuasainya, atau berpindah ke materi yang belum siap ia hadapi.

Kurikulum saat ini menekankan keterampilan yang prosesnya berlangsung dalam banyak langkah: penalaran logis dan *computational thinking* (Wing, 2006); di Indonesia, Berpikir Komputasional menjadi salah satu dari empat elemen Capaian Pembelajaran mata pelajaran Informatika, di samping Literasi Digital, Analisis Data, serta Algoritma dan Pemrograman (Badan Standar, Kurikulum, dan Asesmen Pendidikan [BSKAP], 2025, Lampiran II). Menyelesaikan soal pemrograman atau pembuktian logika menuntut siswa menguraikan masalah, mencoba, gagal, memperbaiki, lalu mencoba lagi. Pelacakan yang hanya menyimpan nilai akhir benar atau salah membuang sebagian besar informasi tersebut.

Keterbatasan itu sudah dicatat dalam beberapa studi yang ditinjau di sini. Pada logika formal, Nkambou et al. (2023) melaporkan bahwa DKT standar tidak pernah memprediksi jawaban benar pada enam keterampilan inferensi tidak valid yang jarang dijawab benar peserta (F1 kelas "benar" = 0,0), dan F1 itu baru naik menjadi 0,47–0,80 pada model hibrida dengan jaringan Bayesian buatan pakar. Pada pemrograman, siswa mengirim banyak percobaan berturut-turut untuk satu soal, dan Wang et al. (2021) menunjukkan bahwa memperlakukan semua percobaan setara membuat model rentan terhadap fluktuasi jawaban. Huang et al. (2024) merumuskannya dari sisi pedagogis: siswa sering mengingat teori tetapi tidak mampu menerapkannya, sedangkan model monolitik tidak membedakan keduanya.

Survei KT umum (Abdelrahman et al., 2023; Shen et al., 2024) membahas KT lintas domain dan tidak menjadikan penalaran logis atau pemecahan masalah multi-langkah sebagai lensa analisis utama. Tinjauan terdahulu yang lebih sempit memang ada. Lei dan Mendes (2021) meninjau KT dalam pembelajaran pemrograman secara sistematis, sedangkan Cho et al. (2024, pracetak; 68 artikel terbit 2020–2024) serta Park dan Kim (2026) meninjau KT yang memanfaatkan LLM. Tinjauan ini berbeda pada lensanya: kami memetakan bagaimana pemecahan masalah dan penalaran direpresentasikan di dalam model, lintas arsitektur (sekuensial, graf dan hipergraf, psikometrik, LLM), serta seberapa jauh bukti menjangkau konstruk penalaran logis dan *computational thinking*. Menurut judul dan abstraknya, ketiga tinjauan itu tidak membingkai pertanyaannya demikian; penelusuran kami atas tinjauan terdahulu terbatas pada pencarian web dan tidak sistematis.

Pendekatan tinjauan cakupan dipilih karena literatur yang relevan beragam rancangannya (evaluasi luring, simulasi, prototipe, dan pilot di kelas), memakai dataset dan metrik yang tidak sebanding, dan jarang menamai konstruk targetnya secara eksplisit. Pertanyaan yang dapat dijawab dengan data seperti ini adalah apa yang sudah dimodelkan dan di mana celah buktinya, bukan seberapa besar efek model tertentu. Tinjauan ini menjawab tiga pertanyaan:

(1) RQ1. Informasi apa yang dimasukkan model KT untuk merepresentasikan pemecahan masalah dan penalaran siswa, dan dengan arsitektur apa (sekuensial, graf dan hipergraf, psikometrik, atau terintegrasi LLM)?
(2) RQ2. Bagaimana studi terkini memasukkan kompleksitas tugas dan dimensi afektif ke dalam ruang status pengetahuan?
(3) RQ3. Dataset dan metrik apa yang dominan, dan bagaimana model diwujudkan dalam intervensi sistem tutor cerdas (ITS) beserta bukti efektivitasnya?

Kontribusinya ada tiga: pengelompokan arsitektur untuk 17 studi, pemetaan cara kompleksitas dan afek dimodelkan, serta pemetaan dataset, metrik, dan bukti intervensi beserta batas perbandingannya. Tinjauan ini juga melaporkan seberapa banyak rekaman yang menyentuh konstruk target sebagai peta celah bukti.

**METODE PENELITIAN**

**Desain dan Kerangka Konsep**

Tinjauan ini dirancang sebagai tinjauan cakupan karena tujuannya memetakan cakupan dan celah bukti pada literatur yang beragam rancangannya, bukan memperkirakan besar efek. Pelaporan mengikuti PRISMA-ScR (Tricco et al., 2018) dengan diagram alir PRISMA 2020 (Page et al., 2021); daftar periksanya dilampirkan sebagai berkas pendamping. Sintesis dilakukan secara naratif tematik, dan meta-analisis tidak dilakukan karena dataset, rancangan evaluasi, dan metrik antarstudi berbeda. Tidak ada protokol tinjauan yang didaftarkan atau dipublikasikan sebelum pelaksanaan.

Pertanyaan dirumuskan dengan kerangka PCC (*Population–Concept–Context*): pembelajar yang berinteraksi dengan sistem pembelajaran adaptif atau tutor (*population*), pemodelan pengetahuan pada tugas pemecahan masalah, pemrograman, penalaran logis, atau CT (*concept*), dan lingkungan pembelajaran adaptif atau ITS pada literatur 2021–2026 berbahasa Inggris atau Indonesia (*context*). CT diartikan sebagai proses berpikir untuk merancang dan memecahkan masalah secara efektif dan efisien dengan mengadopsi cara kerja ilmu komputer (Wing, 2006). Untuk ekstraksi, CT dioperasionalkan melalui dekomposisi, pengenalan pola, abstraksi, dan algoritma. Komponen-komponen ini mengacu pada daftar keterampilan CT dalam tinjauan Shute et al. (2017), yang memuat dekomposisi, abstraksi, algoritma, *debugging*, iterasi, dan generalisasi; pengenalan pola dalam operasionalisasi kami dipetakan ke generalisasi. Sebuah artikel dianggap mendefinisikan CT sebagai konstruk hanya bila penulisnya sendiri membingkai komponen pengetahuannya sebagai salah satu pilar tersebut, bukan sekadar sebagai topik kurikulum pemrograman seperti *loop*, struktur data, atau rekursi. Penalaran logis diartikan sebagai proses berpikir sistematis yang menghubungkan premis untuk mencapai kesimpulan yang valid, dengan bentuk deduktif, induktif, dan abduktif (Johnson-Laird, 1999; Hayes & Heit, 2018; Douven, 2025). Artikel logika formal yang terbaca (Nkambou et al., 2023; Tato & Nkambou, 2022) beroperasi pada penalaran deduktif (*modus ponens* dan *modus tollens*); penalaran dalam pemrograman dan matematika dicatat sebagai pemecahan masalah. Definisi kerja ini ditetapkan sesudah ekstraksi data, sehingga bersifat pasca-hoc dan dapat memengaruhi artikel mana yang dihitung menangani konstruk target.

**Strategi Penelusuran**

Penelusuran dilakukan pada Scopus dengan string berikut, dan ekspor 34 rekaman dilakukan pada 25 Oktober 2026.

```text
TITLE-ABS-KEY ( ( "Deep Knowledge Tracing" OR "Knowledge Tracing" )
AND ( "Adaptive Learning" OR "Intelligent Tutoring System" OR "Personalized Learning" OR "ITS" )
AND ( "Logical Reasoning" OR "Logical Thinking" OR "Problem Solving" OR "Computational Thinking" ) )
AND PUBYEAR > 2020 AND DOCTYPE ( ar OR cp ) AND LANGUAGE ( english OR indonesian )
```

Dua penelusuran tambahan pada 16 November 2026 menunjukkan dua hal. Pertama, tanpa istilah "ITS" hasilnya 32 rekaman; akronim itu dapat cocok dengan kata ganti *its* sehingga menjaring rekaman yang tidak mengandung konsep yang dimaksud (misalnya Huang et al., 2024, yang tetap dipertahankan karena memenuhi kriteria inklusi secara substantif). Kedua, tanpa istilah "Problem Solving" hasilnya delapan rekaman, seluruhnya menyebut penalaran logis atau CT. String utama pada hari itu menghasilkan satu rekaman tambahan (Ren et al., 2026; KT berbasis graf heterogen pada kursus daring) yang dinilai dari judul dan abstrak dan tidak dimasukkan karena fokusnya bukan proses pemecahan masalah atau domain target. Penelusuran dengan konsep kedua yang diperluas, sinonim pemrograman, dan basis data tambahan tidak dilakukan, dan hal itu dicatat sebagai keterbatasan.

**Kriteria Kelayakan dan Alur Seleksi**

Kriteria inklusi: (a) studi membahas pelacakan atau pemodelan pengetahuan siswa dalam konteks pembelajaran adaptif atau ITS; (b) domainnya terkait penalaran logis, pemecahan masalah, pemrograman, atau CT; (c) berbahasa Inggris atau Indonesia. Kriteria eksklusi: (a) di luar konteks pendidikan; (b) tanpa komponen pemodelan atau algoritma pelacakan; (c) duplikat; (d) survei atau tinjauan (ditambahkan setelah pengumpulan data, sebagai penyimpangan dari rancangan awal). Laporan yang teks lengkapnya tidak dapat diakses dicatat sebagai *reports not retrieved* dan tidak disintesis.

Penelusuran menghasilkan 34 rekaman. Pemeriksaan duplikasi serta judul dan abstrak tidak mengeliminasi satu rekaman pun, sehingga 34 laporan dicari teks lengkapnya. Sebanyak 13 laporan tidak diperoleh karena teks lengkapnya tidak dapat diakses melalui akses institusi penulis, repositori terbuka, maupun korespondensi dengan penulis. Sisanya, 21 laporan, dinilai kelayakannya. Empat dikeluarkan: tiga karena tidak memuat komponen pelacakan pengetahuan (Liang et al., 2023; Shukla et al., 2026; Wang et al., 2024) dan satu karena berupa survei (Shen et al., 2024), sehingga 17 artikel disintesis (Gambar 1).

[SISIPKAN GAMBAR: diagram alir PRISMA 2020 dengan angka: identifikasi 34 (Scopus), duplikat 0, disaring 34, dieksklusi 0, dicari teks lengkap 34, tidak dapat diakses 13, dinilai kelayakan 21, dieksklusi 4 (tanpa komponen KT 3; survei 1), disertakan 17]

**Gambar 1. Diagram alir PRISMA 2020 (diadaptasi dari Page et al., 2021)**

**Ekstraksi Data, Penilaian Mutu, dan Penggunaan AI**

Setiap artikel diekstrak ke matriks berisi identitas dan tahun, domain dan definisi komponen pengetahuan, arsitektur inti, pendekatan inovatif, dataset, metrik dan nilai utama, status implementasi ITS, serta temuan kunci. Seleksi dilakukan oleh satu penelaah (penulis) dengan bantuan otomasi AI (Claude Opus 5.5) pada tahap penyaringan dan penilaian kelayakan, sehingga tidak ada penyaringan ganda independen. Ekstraksi dilakukan dengan agen AI (Antigravity dengan Gemini 3.8 Flash) terhadap 21 PDF yang dikonversi ke teks Markdown. Hasilnya diperiksa dengan skrip pencocokan string (81 token kunci), lalu oleh agen AI terhadap tabel hasil pada PDF, lalu oleh penulis secara manual terhadap 72 dari 74 butir log verifikasi pada PDF asli. Pemeriksaan penulis menemukan enam koreksi (sekitar 8%), yang telah diterapkan. Penilaian mutu memakai lembar lima kriteria buatan sendiri yang berlaku untuk seluruh artikel: (K1) dataset atau sampel disebut beserta ukurannya, (K2) pembanding disertakan, (K3) nilai metrik dilaporkan numerik, (K4) uji statistik atau sebaran mendukung klaim keunggulan, dan (K5) sistem atau model diuji pada pembelajar, bukan hanya pada log, simulasi, atau korpus. Lembar ini dinilai oleh agen AI tanpa pemeriksaan ulang penulis, tidak dijumlahkan menjadi skor, dan tidak dipakai untuk mengeksklusi artikel.

Sintesis dilakukan dalam tiga langkah: artikel dikode menurut inti arsitektur (RQ1), jenis informasi tambahan yang dimasukkan model dicatat (kesulitan, proses, memori, afek) (RQ2), serta dataset, metrik, dan status implementasi ditabulasi dengan perbandingan kuantitatif hanya dalam dataset yang sama (RQ3).

**HASIL DAN PEMBAHASAN**

**Karakteristik Studi**

Tabel 1 merangkum 17 artikel yang disintesis. Distribusi tahun terbitnya adalah 2021 (1 artikel), 2022 (1), 2023 (2), 2024 (3), 2025 (3), dan 2026 (7); sepuluh dari 17 terbit pada 2025–2026. Berdasarkan domain, enam artikel berfokus pada pemrograman, enam pada pemecahan masalah matematika, dua pada penalaran logika formal, dan tiga pada pemahaman bacaan atau lintas domain. Sembilan artikel berupa makalah prosiding dan delapan artikel jurnal. Dua belas artikel mengevaluasi model secara luring pada log atau korpus, dua diuji pada pembelajar dalam sistem hidup atau kelas (Wang et al., 2026; Zhao et al., 2026), satu berupa prototipe (Jadhav et al., 2023), satu berupa simulasi (Xia et al., 2026), dan satu berupa rancangan konseptual (Samonte et al., 2024).

*Tabel 1. Karakteristik 17 artikel yang disintesis.*

| Artikel | Domain | Inti model | Metrik utama |
|:--|:--|:--|:--|
| Wang et al. (2021) | Pemrograman, MOOC | Faktorisasi tensor berbasis peringkat (GRATE) | AUC 0,7035 (MasteryGrids) |
| Tato & Nkambou (2022) | Logika formal; penalaran sosio-moral | DKT + jaringan Bayesian via atensi | ACC 0,82 (Logic-Muse) |
| Nkambou et al. (2023) | Logika formal | DINA + DKT + jaringan Bayesian | ACC 0,82 |
| Huang et al. (2024) | Matematika | PSKT (tiga fase penyelesaian) | AUC 0,775–0,825 |
| Samonte et al. (2024) | Pemrograman | DAS3H + *case-based reasoning* (rancangan) | N/A |
| Jadhav et al. (2023) | Matematika (diskalkulia) | BKT + DAG (prototipe) | Deskriptif |
| Xu et al. (2024) | Lintas domain | *Feature crosses* + graf heterogen | Selisih AUC 0,31–3,01% vs. GIKT |
| Jung et al. (2025) | Lintas domain | CLST (Mistral-7B + LoRA) | AUC 0,557–0,722 (*cold-start*) |
| Yang et al. (2025) | Pemrograman | DPKT (CodeBERT, GAT, kesulitan dari LLM) | AUC 0,754–0,768 |
| Zhang et al. (2025) | Pemahaman bacaan | Faktorisasi tensor + GAN dan GPT-4o | RMSE 0,3715–0,4545 |
| Shao et al. (2026) | Pemrograman | MIE+MLPKT (LLM, multiskala) | AUC 0,838–0,893 |
| Wang et al. (2026) | Pemrograman | SHARP (scaffolding Sokratik + KT) | *Task success* 92–98% |
| Zhao et al. (2026) | Pemrograman | SageJavon (RAG, LLM, GIKT) | ACC 0,761–0,793 |
| Li (2026) | Matematika | STGNN-MKT (graf spatio-temporal) | AUC 0,901 (ASSIST09) |
| Huang et al. (2026) | Matematika | AHGKT (hipergraf afektif) | AUC 0,799–0,829 |
| Park et al. (2026) | Matematika | STATUSKT (OCR + pipeline LLM) | AUC 0,585–0,677 |
| Xia et al. (2026) | Matematika | *Fast-forwarding* + BKT (simulasi) | *Overpractice* turun hingga 35,7% |

Penilaian mutu memperlihatkan pola yang konsisten. Dataset atau sampel (K1) dinyatakan lengkap pada 15 dari 17 artikel dan pembanding (K2) pada 14, tetapi dukungan statistik terhadap klaim keunggulan (K4) hanya lengkap pada dua artikel (Huang et al., 2024; Park et al., 2026), sebagian pada tujuh, dan tidak ada pada enam. Pengujian pada pembelajar (K5) lengkap hanya pada satu artikel (Zhao et al., 2026). Klaim keunggulan model pada korpus ini karenanya lebih sering bertumpu pada selisih metrik tunggal daripada pada uji formal atau bukti dari pembelajar.

**RQ1: Pengelompokan Arsitektur dan Informasi Masukan**

Artikel dikelompokkan menurut arsitektur intinya (tidak saling lepas karena beberapa model memadukan komponen): terintegrasi LLM (6 artikel; Jung et al., 2025; Park et al., 2026; Shao et al., 2026; Wang et al., 2026; Yang et al., 2025; Zhao et al., 2026), psikometrik, probabilistik, dan faktorisasi (5; Jadhav et al., 2023; Samonte et al., 2024; Wang et al., 2021; Xia et al., 2026; Zhang et al., 2025), jaringan sekuensial atau atensi dengan pengetahuan pakar atau fitur (4; Huang et al., 2024; Nkambou et al., 2023; Tato & Nkambou, 2022; Xu et al., 2024), dan graf atau hipergraf (2; Huang et al., 2026; Li, 2026). Bila Zhang et al. (2025) yang memakai GPT-4o untuk augmentasi data dihitung, tujuh artikel memakai LLM, seluruhnya terbit pada 2025–2026.

*Jaringan sekuensial dan atensi.* Tato dan Nkambou (2022) menyuntikkan jaringan Bayesian buatan pakar logika ke LSTM-DKT lewat atensi. Pada data Logic-Muse (294 partisipan), Nkambou et al. (2023) mendapati akurasi menaik bertahap: 0,65 untuk jaringan Bayesian saja, 0,74 untuk DKT, 0,80 untuk DKT dengan penyamaran fungsi rugi, dan 0,82 untuk model hibrida penuh. Xu et al. (2024) menyilangkan fitur kesulitan soal, konsep laten, dan identitas soal, dengan embedding dari graf heterogen, dan melaporkan peningkatan AUC terhadap GIKT sebesar 0,31% (ASSIST09), 3,01% (ASSIST12), dan 0,59% (EdNet) tanpa uji statistik pada teks hasil. Huang et al. (2024) memisahkan penguasaan teori dari kemampuan menerapkan lewat tiga tahap (sebelum, selama, dan sesudah penyelesaian), dengan keunggulan signifikan (uji-t, p < 0,05) pada lima dataset; selisih AUC terhadap pembanding terbaik berkisar +0,002 sampai +0,028.

*Psikometrik dan faktorisasi.* Wang et al. (2021) mengelompokkan percobaan berulang menjadi episode dan menerapkan regularisasi peringkat pada faktorisasi tensor; pada MasteryGrids AUC-nya 0,7035 dibanding DKT 0,6968, tetapi keunggulan terhadap DKT dan DKVMN tidak signifikan secara statistik. Xia et al. (2026) memakai BKT pada tingkat langkah, dan Jadhav et al. (2023) memakai BKT berbasis graf asiklik terarah untuk anak yang berpotensi mengalami diskalkulia, tanpa evaluasi prediktif. Samonte et al. (2024) mengusulkan rancangan tutor pemrograman berbasis DAS3H yang belum diimplementasikan. Zhang et al. (2025) menggabungkan faktorisasi tensor dengan data sintetis (GAN dan GPT-4o) untuk data yang 64,6–89,9% hilang pada pemahaman bacaan orang dewasa.

*Graf dan hipergraf.* Li (2026) membangun graf heterogen siswa–soal–titik pengetahuan dengan atensi sadar meta-path dan konvolusi temporal berpagar kelupaan. Huang et al. (2026) memakai hipergraf dua tingkat: satu lapisan untuk relasi soal–konsep dan satu untuk empat status afektif.

*Terintegrasi LLM.* Hanya satu artikel (Jung et al., 2025) memakai LLM sebagai pelacak itu sendiri (Mistral-7B dengan LoRA, KT dirumuskan sebagai tugas bahasa). Yang lain memakainya sebagai sumber fitur atau komponen sistem: anotasi kesulitan teks soal (Yang et al., 2025), ekstraksi penyebab kesalahan dan skor parsial (Shao et al., 2026), distilasi tulisan tangan menjadi indikator kemahiran (Park et al., 2026), petunjuk Sokratik (Wang et al., 2026), dan tutor pemrograman Java dengan RAG (Zhao et al., 2026).

Pola yang paling terlihat bukan penggantian LSTM oleh LLM, melainkan pergeseran sumber informasi, dari identitas butir soal ke teks soal, kode siswa, dan jejak tulisan tangan. Empat artikel yang membaca teks soal, kode, atau tulisan tangan (Yang et al., 2025; Jung et al., 2025; Shao et al., 2026; Park et al., 2026) seluruhnya terbit pada 2025–2026 dan memakai LLM. Sembilan artikel memasukkan struktur konsep, enam memasukkan kode atau jejak proses, empat memodelkan kelupaan, dan satu memodelkan afek.

**RQ2: Kompleksitas Tugas, Penalaran, dan Afek**

*Kesulitan dan struktur proses.* Yang et al. (2025) memisahkan kesulitan memahami teks soal dari kesulitan konsep pengetahuan, keduanya dianotasi LLM. Shao et al. (2026) mengganti label biner dengan skor parsial 0–1 dan status pengetahuan pada tiga tingkat (konsep, soal, penalaran kode), dengan AUC 0,8926 (Code-S), 0,8738 (Code-F), dan 0,8380 (BePKT). AUC itu dihitung setelah skor kontinu dibinarisasi pada 0,5, sehingga tidak setara dengan AUC pada label biner artikel lain; selisihnya terhadap pembanding terbaik hanya 0,008–0,015. Park et al. (2026) mengubah jejak tulisan tangan menjadi indikator kemahiran matematika. Menambahkan teks proses mentah justru menurunkan AUC pada enam dari sepuluh model, sedangkan indikator terstruktur menaikkan AUC pada kesepuluh model, tetapi kecil (0,0008–0,0200), dengan dua model tidak signifikan dan AUC absolut hanya 0,585–0,677. Pada skenario *cold-start*, AUC STATUSKT lebih rendah dari baseline pada tiga model.

*Penalaran logis.* Dua artikel menangani logika formal dengan mengkodekan 16 tipe item pada empat bentuk inferensi dan tiga tingkat konten, dengan sembilan keterampilan inti dalam Q-matriks (Nkambou et al., 2023; Tato & Nkambou, 2022). Keduanya berasal dari kelompok yang sama dan memakai data 294 partisipan yang sama, sehingga diperlakukan sebagai satu klaster studi dan bukan dua bukti independen. Pada keterampilan yang sangat mudah (*modus ponens* dan *modus tollens*), model hibrida tidak membantu: F1 untuk jawaban salah tetap 0,0–0,19. Artikel 2023 menyebut peningkatan "signifikan" tanpa uji statistik atau sebaran.

*Dependensi konsep dan memori.* Li (2026) memodelkan prasyarat antarkonsep lewat graf dan penurunan penguasaan lewat gerbang kelupaan (AUC 0,872 pada sampel berinterval lebih dari 30 hari). Huang et al. (2024), Samonte et al. (2024), dan Xu et al. (2024) juga memasukkan peluruhan memori.

*Afek.* Huang et al. (2026) adalah satu-satunya model KT yang memodelkan status afektif (bosan, konsentrasi, bingung, frustrasi), dengan AUC 0,8289 (ASSIST09), 0,8103 (ASSIST12), dan 0,7986 (ASSIST17). Label afek pada ASSIST12 dan ASSIST17 berasal dari detektor tanpa sensor, jadi merupakan prediksi, bukan observasi. Peningkatan AUC terhadap pembanding terbaik adalah 5,49% pada ASSIST12 tetapi hanya 0,88% pada ASSIST17; abstrak menyebut peningkatan signifikan, tetapi ujinya tidak ditemukan di teks. Tidak satu pun artikel memodelkan afek pada tugas penalaran logika atau pemrograman.

*Computational thinking.* Tidak ada dari 17 artikel yang mendefinisikan komponen pengetahuannya sebagai konstruk CT. Enam artikel pemrograman mendekatinya hanya lewat konsep pemrograman (*loop*, rekursi, struktur data) atau milestone pemecahan galat. Penelusuran tanpa istilah "Problem Solving" menghasilkan delapan rekaman yang menyebut penalaran logis atau CT; empat terbaca dan empat tidak diperoleh. Pernyataan ini karenanya berlaku untuk artikel terbaca, bukan untuk seluruh literatur.

**RQ3: Dataset, Metrik, dan Intervensi ITS**

ASSISTments dipakai oleh enam artikel empiris, EdNet oleh tiga, dan sisanya memakai dataset sendiri atau khusus domain. Dataset penalaran logika (Logic-Muse) bersumber dari satu kelompok peneliti, dan tidak ada dataset terbuka yang dipakai bersama oleh lebih dari satu kelompok untuk penalaran logis. Sembilan artikel melaporkan AUC; metrik lain mencakup akurasi, RMSE, F1, dan *task success rate*. Karena dataset, pembagian data, dan pembanding berbeda, Tabel 2 hanya membandingkan model pada dataset yang sama.

*Tabel 2. AUC pada dataset yang dipakai bersama.*

| Dataset | Model | AUC | ACC | Versi data yang dinyatakan |
|:--|:--|:--:|:--:|:--|
| ASSISTments2009 | STGNN-MKT (Li, 2026) | 0,901 | 0,845 | Tidak dinyatakan; subset 1.000 siswa |
| ASSISTments2009 | AHGKT (Huang et al., 2026) | 0,8289 | 0,7941 | *skill-builder* terkoreksi |
| ASSISTments2012 | PSKT (Huang et al., 2024) | 0,8252 | 0,7838 | Duplikasi tidak dibahas |
| ASSISTments2012 | AHGKT (Huang et al., 2026) | 0,8103 | 0,7936 | Pengguna < 3 rekaman dibuang |
| ASSISTments2017 | PSKT (Huang et al., 2024) | 0,8182 | 0,7503 | Duplikasi tidak dibahas |
| ASSISTments2017 | AHGKT (Huang et al., 2026) | 0,7986 | 0,7336 | Tidak ditelaah |

*Catatan.* Nilai berasal dari protokol dan pembagian data yang berbeda, sehingga tabel ini bukan peringkat model. Keandalan berkas awal ASSIST09 telah dipertanyakan, sedangkan versi *skill-builder* yang diperbarui menghilangkan rekaman duplikat (Xu et al., 2024). Hanya Huang et al. (2026) pada tabel ini yang menyatakan memakai versi terkoreksi, sehingga AUC 0,901 milik Li (2026) tidak dapat dipastikan bebas dari masalah itu.

AUC 0,901 pada ASSIST09 (Li, 2026) adalah yang tertinggi pada dataset itu di korpus, tetapi artikel tersebut memakai subset 1.000 siswa dengan pembagian data yang tidak dirinci, dan teksnya tidak konsisten (peningkatan akurasi 5,3–6,7% pada abstrak berbanding 8,3% pada teks; pembanding terbaik disebut DGKT 0,832 padahal tabel memuat DGMN 0,849). Nilai ini perlu dicermati sebelum disimpulkan sebagai keunggulan arsitektur. Pada pemrograman, DPKT mencapai AUC 0,754–0,768 pada empat bahasa di CodeNet (Yang et al., 2025) dan MIE+MLPKT 0,838–0,893 pada tiga dataset lain (Shao et al., 2026); keduanya tidak dapat dibandingkan langsung. Pada data sedikit, Jung et al. (2025) melaporkan AUC *cold-start* 0,557–0,722 untuk 8–64 siswa; peningkatan hingga 24,52% pada Assist09 setara selisih terhadap DKT, sedangkan terhadap pembanding terbaik selisihnya 11,9% (8 siswa) dan 4,1–5,2% (32–64 siswa).

*Bukti intervensi.* Hanya dua artikel yang mengujikan sistem pada pembelajar. Wang et al. (2026) menguji AskCodey pada benchmark 50 soal dengan siswa simulasi LLM (*task success* 98%, 94%, dan 92% untuk satu sampai tiga *bug* versus 84%, 72%, dan 72% pada TreeInstruct), lalu pada pilot 42 siswa (penyelesaian tugas 78%; kepercayaan diri *debugging* naik dari 4,2 ke 5,8, p < 0,001) tanpa kelompok kontrol. Zhao et al. (2026) menguji SageJavon pada 85 mahasiswa dengan desain *crossover* terhadap mesin pencari: beban kognitif lebih rendah, serta pemahaman konsep, transfer pengetahuan, dan metakognisi lebih tinggi, tetapi seluruhnya berupa skala persepsi diri, dengan banyak uji tanpa koreksi perbandingan ganda dan beberapa nilai p mendekati 0,05. Xia et al. (2026) melaporkan lompatan langkah mengurangi latihan berlebih hingga 35,7% pada selektor soal *mastery hard*, tetapi hanya dari simulasi pelajar pada satu domain. Tidak satu pun studi melaporkan capaian belajar tertunda, dan hasil kuat pada tutor LLM berasal dari benchmark dengan siswa simulasi.

**Laporan yang Tidak Dapat Diakses**

Teks lengkap 13 laporan tidak dapat diperoleh, tetapi abstrak dan kata kuncinya tersedia dari ekspor Scopus, sehingga cakupan topiknya dapat dipetakan tanpa mengklaim temuan. Empat laporan menyentuh konstruk target: dua dari klaster Logic-Muse (Nkambou et al., 2021; Tato & Nkambou, 2026), satu menyebut pelacakan pengetahuan pada CT (Hooshyar, 2024), dan satu merancang diagnosis awal dengan tes CT pada prototipe yang belum divalidasi (Guevara et al., 2026). Sembilan laporan lain berupa model KT umum atau khusus domain. Menurut abstrak, tujuh di antaranya hanya memakai frasa "problem solving" sebagai deskripsi umum KT, sedangkan dua (Das & Cheng, 2025, pada pemrograman; Li et al., 2025, yang memodelkan kemampuan pemecahan masalah di samping penguasaan soal) tampak menjadikan pemecahan masalah sebagai fokus. Informasi ini tidak mengubah temuan tentang 17 artikel terbaca dan tidak dipakai sebagai bukti kinerja.

**Pembahasan**

*Dari skor biner ke diagnosis proses.* Pola yang menghubungkan banyak artikel adalah upaya menambah informasi yang diterima model: Shao et al. (2026) mengganti label lulus-gagal dengan alasan kesalahan dan skor parsial, Park et al. (2026) memasukkan jejak penyelesaian, Huang et al. (2024) membedakan mengingat dari menerapkan, dan Wang et al. (2021) membedakan percobaan dalam satu soal. Kesesuaian ini dengan keterbatasan DKT yang dicatat pada Pendahuluan bersifat deskriptif, bukan pengujian. Bukti bahwa pergeseran ini meningkatkan prediksi ada tetapi tidak seragam: pada Park et al. (2026) kenaikan AUC hanya 0,001–0,020 dan dua model tidak signifikan, sedangkan pada Shao et al. (2026) dataset dan 18 pembandingnya berbeda dari studi lain sehingga besar manfaatnya tidak dapat dipindahkan. Kesimpulan yang aman adalah bahwa informasi proses membantu, bukan bahwa satu arsitektur unggul.

Korpus ini condong ke matematika dan pemrograman. Penalaran logika formal hanya diwakili dua artikel dari satu klaster studi (dan tiga rekaman bertopik serupa tidak dapat diakses), dan CT tidak didefinisikan sebagai konstruk oleh artikel terbaca mana pun. Judul tinjauan ini karenanya membingkainya sebagai pemetaan model KT untuk pemecahan masalah dan pemrograman beserta jangkauan buktinya terhadap kedua konstruk, bukan sebagai bukti bahwa KT sudah mengukur CT.

*Komponen yang saling melengkapi.* Graf dan hipergraf menangkap relasi antarkonsep, LLM membaca makna teks soal, kode, dan tulisan tangan, dan struktur pakar memberi batas yang dapat diaudit pada data kecil. Korpus ini tidak mendukung narasi bahwa satu arus menggantikan yang lain; beberapa model menggabungkannya (Yang et al., 2025; Zhao et al., 2026), dan studi ablasi lintas arus tidak ditemukan. Peran keluaran KT dalam sistem juga bergeser dari prediksi menjadi keputusan pedagogis: modul KT mengatur tingkat petunjuk Sokratik (Wang et al., 2026), memicu pelompatan langkah (Xia et al., 2026), dan memilih latihan pada pita keberhasilan menengah (Zhao et al., 2026). Hanya sedikit yang menguji apakah keputusan itu menghasilkan belajar yang lebih baik daripada tanpa KT, sehingga ada celah antara akurasi prediksi dan dampak pedagogis.

*Cold-start, keterjelasan, dan biaya.* Tiga strategi untuk data langka muncul: transfer semantik dari LLM (Jung et al., 2025), pengetahuan pakar (Nkambou et al., 2023; Tato & Nkambou, 2022), dan data sintetis (Zhang et al., 2025), tetapi belum pernah dibandingkan pada dataset yang sama. Keluaran yang dapat dibaca guru hanya disajikan sebagian artikel (Huang et al., 2024; Park et al., 2026; Tato & Nkambou, 2022), dan model berbasis LLM belum dilaporkan diuji keterjelasannya oleh guru. Latensi atau biaya inferensi tidak tercatat padahal beberapa model memakai LLM 7 miliar parameter atau rantai OCR dan GPT, sehingga kelayakan di server kampus atau sekolah di Indonesia tidak dapat dinilai.

*Implikasi bagi rancangan ITS.* Perancang ITS pemrograman dapat menyimpan alasan kesalahan dan skor parsial, bukan hanya status lulus atau gagal (Shao et al., 2026), dan memakai LLM untuk membimbing, bukan menjawab (Wang et al., 2026); keduanya hipotesis rancangan, karena buktinya baru berupa benchmark siswa simulasi dan pilot tanpa kontrol. Pada domain berdata kecil seperti logika formal, struktur domain buatan pakar tampak relevan (Nkambou et al., 2023; satu dataset 294 partisipan tanpa uji signifikansi). Sistem yang memakai sinyal afektif atau fisiologis memerlukan perlindungan privasi dan persetujuan pengguna. Bagi guru dan dosen, pertanyaan yang layak diajukan sebelum mengadopsi sistem adalah bukti apa yang ada dari pembelajar, bagaimana data siswa dilindungi, dan apakah keluarannya dapat dibaca. Korpus ini tidak memuat studi pada konteks Indonesia.

*Keterbatasan.* Pertama, penelusuran hanya memakai Scopus dan tidak diulang pada basis data lain, sehingga hasilnya memetakan korpus teks lengkap dari satu basis data. Kedua, 13 dari 34 laporan (38%) tidak dapat diakses teks lengkapnya, dan alasan akses, bukan mutu, yang menentukan keterlibatannya. Bias ini terlihat pada data: Springer menyumbang tujuh dari 13 laporan yang tidak diperoleh tetapi hanya satu dari 17 yang disintesis, dan empat dari 13 laporan itu menyentuh penalaran logis atau CT, sehingga sedikitnya bukti logika formal tidak dapat digeneralisasi. Ketiga, istilah luas seperti "ITS" dan "Problem Solving" pada string penelusuran menjaring KT umum, termasuk tiga artikel tanpa modul KT dan satu survei yang kemudian dikeluarkan. Keempat, lembar penilaian mutu dibuat sendiri dan dinilai agen AI tanpa pemeriksaan ulang penulis. Kelima, nilai metrik diambil dari matriks ekstraksi hasil agen AI; pemeriksaan manual atas 72 dari 74 butir menemukan enam koreksi, sehingga kesalahan serupa pada detail di luar log tidak dapat dikesampingkan, dan tidak ada penelaah manusia kedua. Keenam, seleksi dilakukan satu penelaah dengan otomasi AI tanpa penyaringan ganda independen atau validasi terhadap penilaian manusia kedua. Ketujuh, tujuh dari 17 artikel terbit pada 2026 dan sebagian mungkin belum melalui seluruh proses penerbitan, dan sebagian teks lengkap berasal dari salinan repositori yang dapat berbeda dari versi terbit. Kedelapan, kriteria eksklusi untuk survei ditambahkan setelah pengumpulan data dan keempat laporan konteks dikeluarkan setelah isinya dibaca, keduanya penyimpangan dari rancangan awal. Terakhir, tinjauan ini membatasi bahasa pada Inggris dan Indonesia.

**KESIMPULAN**

Dari 17 artikel yang disintesis, enam terintegrasi LLM sebagai inti model, lima memakai pendekatan psikometrik atau faktorisasi, empat memakai jaringan sekuensial atau atensi dengan struktur tambahan, dan dua memakai model graf atau hipergraf. Seluruh tujuh artikel yang memakai LLM terbit pada 2025–2026, tetapi mayoritas memakainya sebagai penyedia fitur atau komponen sistem, bukan sebagai pelacak (RQ1). Kompleksitas tugas dimodelkan lewat kesulitan teks soal, status pengetahuan multiskala, episode submisi, dan jejak proses. Bukti logika formal terbatas pada dua artikel dari satu klaster studi, afek hanya dimodelkan eksplisit oleh satu model, dan CT tidak didefinisikan sebagai konstruk oleh artikel terbaca mana pun (RQ2). ASSISTments paling sering dipakai, sembilan artikel melaporkan AUC, perbandingan lintas studi dibatasi oleh perbedaan dataset dan protokol, dan bukti intervensi berasal dari studi kecil berdurasi pendek serta simulasi (RQ3).

Terhadap tujuan awal, bukti yang ada mendukung klaim terbatas: model KT mulai merepresentasikan proses pemecahan masalah dan pemrograman, tetapi bukti untuk penalaran logis formal tipis dan, untuk CT, belum ditemukan pada artikel yang terbaca. Hasil ini dibatasi oleh satu basis data dan 17 artikel, sehingga tidak boleh diperluas menjadi pernyataan tentang seluruh literatur KT.

**REKOMENDASI**

Agenda riset yang diusulkan: (1) protokol evaluasi terstandar yang melaporkan pembagian data, pembanding, dan prapemrosesan secara seragam agar AUC dapat dibandingkan; (2) dataset terbuka untuk penalaran logika formal dan pemrograman yang dikumpulkan lintas kelompok, dengan definisi komponen pengetahuan yang merujuk pada konstruk CT; (3) uji dampak belajar longitudinal dengan capaian tertunda, ukuran sampel, dan kelompok kontrol yang memadai; (4) pelaporan biaya komputasi dan latensi untuk model berbasis LLM dan sensor; (5) pengujian keterjelasan keluaran model bersama guru; (6) perluasan pemodelan afek ke tugas penalaran, serta pengujian model hibrida simbolik-neural pada domain lain dan perbandingannya dengan pendekatan LLM; dan (7) pembaruan tinjauan dengan beberapa basis data, penyaringan dan ekstraksi ganda oleh penelaah manusia, serta pengambilan 13 laporan yang belum dapat diakses.

**UCAPAN TERIMAKASIH**

Penelitian ini tidak menerima pendanaan khusus dari lembaga pemberi dana mana pun, dan penulis menyatakan tidak ada konflik kepentingan. Kontribusi penulis: konseptualisasi, metodologi, investigasi, kurasi data, dan penulisan draf awal oleh F.A.F.; penulisan, reviu, penyuntingan, dan supervisi oleh J.K. Matriks ekstraksi 21 artikel, log verifikasi manual (74 butir), daftar rekaman yang tidak dapat diakses, lembar penilaian mutu, dan daftar periksa PRISMA-ScR tersedia sebagai suplemen atau atas permintaan kepada penulis korespondensi. Tinjauan ini memakai data dari publikasi dan tidak melibatkan subjek manusia secara langsung.

**PERNYATAAN PENGGUNAAN KECERDASAN BUATAN (AI)**

Alat AI generatif digunakan pada beberapa tahap penyusunan tinjauan ini: seleksi rekaman (Claude Opus 5.5), ekstraksi data dari 21 artikel (Antigravity dengan Gemini 3.8 Flash), penilaian kelengkapan pelaporan pada lembar penilaian mutu (agen AI), pemanduan langkah pemeriksaan manual dan penyusunan lembar log verifikasi 74 butir (Claude), koreksi angka pada artikel sumber dengan bantuan AI, serta penyusunan draf naskah dari matriks ekstraksi dan penyuntingan bahasa (Claude, Anthropic). Penulis memeriksa 72 butir nilai dan deskripsi kunci terhadap PDF sumber dan bertanggung jawab penuh atas keakuratan, orisinalitas, dan isi akhir naskah.

**DAFTAR PUSTAKA**

Abdelrahman, G., Wang, Q., & Nunes, B. (2023). Knowledge tracing: A survey. *ACM Computing Surveys, 55*(11), Article 224. https://doi.org/10.1145/3569576

Badan Standar, Kurikulum, dan Asesmen Pendidikan. (2025). *Keputusan Kepala Badan Standar, Kurikulum, dan Asesmen Pendidikan Kementerian Pendidikan Dasar dan Menengah Nomor 046/H/KR/2025 tentang Capaian Pembelajaran pada Pendidikan Anak Usia Dini, Jenjang Pendidikan Dasar, dan Jenjang Pendidikan Menengah*. Kementerian Pendidikan Dasar dan Menengah. https://kurikulum.kemdikdasmen.go.id

Cho, Y., AlMamlook, R. E., & Gharaibeh, T. (2024). *A systematic review of knowledge tracing and large language models in education: Opportunities, issues, and future research* [Pracetak]. arXiv. https://arxiv.org/abs/2412.09248

Corbett, A. T., & Anderson, J. R. (1995). Knowledge tracing: Modeling the acquisition of procedural knowledge. *User Modeling and User-Adapted Interaction, 4*(4), 253–278. https://doi.org/10.1007/BF01099821

Guevara, R., Villavicencio, M., & Benavides, D. (2026). Work-in-progress: LOGIA - A proposal for a learning framework supported by generative AI for logical reasoning in programming. In *Proceedings of the IEEE Global Engineering Education Conference (EDUCON)*. IEEE. https://doi.org/10.1109/EDUCON67543.2026.11574488

Hooshyar, D. (2024). Temporal learner modelling through integration of neural and symbolic architectures. *Education and Information Technologies, 29*(1), 1119–1146. https://doi.org/10.1007/s10639-023-12334-y

Das, R., & Cheng, Q. (2025). GraphRAG-augmented mastery modeling for student programming learning trajectory prediction and explanation via fuzzy clustering. In *2025 IEEE International Conference on Data Mining Workshops (ICDMW)* (pp. 3263–3268). IEEE. https://doi.org/10.1109/ICDMW69685.2025.00441

Douven, I. (2025). Abduction. In E. N. Zalta & U. Nodelman (Eds.), *The Stanford Encyclopedia of Philosophy* (Fall 2025 ed.). https://plato.stanford.edu/archives/fall2025/entries/abduction/

Hayes, B. K., & Heit, E. (2018). Inductive reasoning 2.0. *WIREs Cognitive Science, 9*(3), Article e1459. https://doi.org/10.1002/wcs.1459

Huang, C., Cheng, X., Wang, Y., Zeng, H., Huang, X., & Huang, Q. (2026). Affect is key: Enhancing knowledge tracing with hypergraph-based affective state modeling. *Expert Systems with Applications, 331*, Article 133323. https://doi.org/10.1016/j.eswa.2026.133323

Huang, T., Ou, X., Yang, H., Hu, S., Geng, J., Hu, J., & Xu, Z. (2024). Remembering is not applying: Interpretable knowledge tracing for problem-solving processes. In *MM 2024: Proceedings of the 32nd ACM International Conference on Multimedia* (pp. 3151–3159). Association for Computing Machinery. https://doi.org/10.1145/3664647.3681049

Jadhav, D., Chettri, S. K., Tripathy, A. K., Ghate, O., Chaudhari, R., & Avhad, S. (2023). Unlocking math potential: EDSense - A personalized intervention tool for children with dyscalculia. In *Proceedings of the 3rd International Conference on Advanced Computing Technologies and Applications (ICACTA 2023)*. IEEE. https://doi.org/10.1109/ICACTA58201.2023.10393795

Johnson-Laird, P. N. (1999). Deductive reasoning. *Annual Review of Psychology, 50*, 109–135. https://doi.org/10.1146/annurev.psych.50.1.109

Jung, H., Yoon, Y., Yoo, J., & Jang, Y. (2025). CLST: Cold-start mitigation in knowledge tracing by aligning a generative language model as a students' knowledge tracer. *Journal of Educational Data Mining, 17*(2), 86–117. https://jedm.educationaldatamining.org/index.php/JEDM/article/view/854

Lei, P. I. S., & Mendes, A. J. (2021). A systematic literature review on knowledge tracing in learning programming. In *Proceedings of the 2021 IEEE Frontiers in Education Conference (FIE)* (pp. 1–7). IEEE. https://doi.org/10.1109/FIE49875.2021.9637323

Li, Q., Yuan, X., Yue, J., Shen, X., Liang, R., Liu, S., & Yan, Z. (2025). Dual-view multi-scale cognitive representation for deep knowledge tracing. *Knowledge-Based Systems, 310*, Article 113010. https://doi.org/10.1016/j.knosys.2025.113010

Li, X. (2026). Knowledge tracing in mathematical problem-solving processes: A spatio-temporal graph neural network approach. *International Journal of Information and Communication Technology, 27*(14), 23–41. https://doi.org/10.1504/IJICT.2026.152071

Liang, Z., Yu, W., Rajpurohit, T., Clark, P., Zhang, X., & Kalyan, A. (2023). Let GPT be a math tutor: Teaching math word problem solvers with customized exercise generation. In *Proceedings of the 2023 Conference on Empirical Methods in Natural Language Processing* (pp. 14384–14396). Association for Computational Linguistics. https://doi.org/10.18653/v1/2023.emnlp-main.889

Nkambou, R., Brisson, J., Robert, S., & Tato, A. (2021). Learning logical reasoning: Improving the student model with a data driven approach. *Lecture Notes in Computer Science, 12677*, 60–67. https://doi.org/10.1007/978-3-030-80421-3_7

Nkambou, R., Brisson, J., Tato, A., & Robert, S. (2023). Learning logical reasoning using an intelligent tutoring system: A hybrid approach to student modeling. *Proceedings of the AAAI Conference on Artificial Intelligence, 37*(13), 15930–15937. https://doi.org/10.1609/aaai.v37i13.26891

Page, M. J., McKenzie, J. E., Bossuyt, P. M., Boutron, I., Hoffmann, T. C., Mulrow, C. D., Shamseer, L., Tetzlaff, J. M., Akl, E. A., Brennan, S. E., Chou, R., Glanville, J., Grimshaw, J. M., Hróbjartsson, A., Lalu, M. M., Li, T., Loder, E. W., Mayo-Wilson, E., McDonald, S., … Moher, D. (2021). The PRISMA 2020 statement: An updated guideline for reporting systematic reviews. *BMJ, 372*, Article n71. https://doi.org/10.1136/bmj.n71

Park, J., Kang, S., Park, J., Kim, J., Shin, J., Park, S., & Yu, Y. (2026). Tracing mathematical proficiency through problem-solving processes. In *Findings of the Association for Computational Linguistics: ACL 2026* (pp. 19251–19269). Association for Computational Linguistics. https://doi.org/10.18653/v1/2026.findings-acl.961

Park, S., & Kim, H. (2026). A comprehensive survey and taxonomy on large language model-based knowledge tracing. *Lecture Notes in Computer Science, 15723*, 246–258. https://doi.org/10.1007/978-3-031-98281-1_20

Piech, C., Bassen, J., Huang, J., Ganguli, S., Sahami, M., Guibas, L. J., & Sohl-Dickstein, J. (2015). Deep knowledge tracing. *Advances in Neural Information Processing Systems, 28*, 505–513. https://papers.nips.cc/paper/2015/hash/bac9162b47c56fc8a4d2a519803d51b3-Abstract.html

Ren, Y., Chen, Z., Du, Z., & Jiang, X. (2026). Dynamic heterogeneous graph-structured knowledge tracing with multi-behavior integration and temporal forgetting. *Scientific Reports*.

Samonte, M. J. C., Evangelista, R. C. B., & Marcelo, D. N. B. (2024). Adapting DAS3H model for a personalized distributed practice schedule to improve long-term memorization in designing an intelligent programming language tutor. In *Proceedings of the 2024 9th International Conference on Distance Education and Learning (ICDEL 2024)* (pp. 75–82). Association for Computing Machinery. https://doi.org/10.1145/3675812.3675854

Shao, M., Zhang, T., Yin, Y., Wu, W., Li, Z., Yu, M., Leng, F., & Yu, G. (2026). Leveraging LLM and multiscale knowledge states to improve knowledge tracing in programming tasks. In *WWW 2026: Proceedings of the ACM Web Conference 2026* (pp. 7378–7389). Association for Computing Machinery. https://doi.org/10.1145/3774904.3792525

Shen, S., Liu, Q., Huang, Z., Zheng, Y., Yin, M., Wang, M., & Chen, E. (2024). A survey of knowledge tracing: Models, variants, and applications. *IEEE Transactions on Learning Technologies, 17*, 1898–1919. https://doi.org/10.1109/TLT.2024.3383325

Shukla, A., Bajpai, S., Modi, C., & Siddharth, S. (2026). GuideAI: A real-time personalized learning solution with adaptive interventions. In *Proceedings of the 31st International Conference on Intelligent User Interfaces (IUI '26)* (pp. 1218–1234). Association for Computing Machinery. https://doi.org/10.1145/3742413.3789125

Shute, V. J., Sun, C., & Asbell-Clarke, J. (2017). Demystifying computational thinking. *Educational Research Review, 22*, 142–158. https://doi.org/10.1016/j.edurev.2017.09.003

Tato, A., & Nkambou, R. (2022). Infusing expert knowledge into a deep neural network using attention mechanism for personalized learning environments. *Frontiers in Artificial Intelligence, 5*, Article 921476. https://doi.org/10.3389/frai.2022.921476

Tato, A., & Nkambou, R. (2026). Leveraging LLMs for Bayesian and deep knowledge tracing in the Logic-Muse intelligent tutoring system. *Lecture Notes in Computer Science, 15723*, 182–191. https://doi.org/10.1007/978-3-031-98281-1_14

Tricco, A. C., Lillie, E., Zarin, W., O'Brien, K. K., Colquhoun, H., Levac, D., Moher, D., Peters, M. D. J., Horsley, T., Weeks, L., Hempel, S., Akl, E. A., Chang, C., McGowan, J., Stewart, L., Hartling, L., Aldcroft, A., Wilson, M. G., Garritty, C., … Straus, S. E. (2018). PRISMA extension for scoping reviews (PRISMA-ScR): Checklist and explanation. *Annals of Internal Medicine, 169*(7), 467–473. https://doi.org/10.7326/M18-0850

Wang, C., Sahebi, S., Zhao, S., Brusilovsky, P., & Moraes, L. O. (2021). Knowledge tracing for complex problem solving: Granular rank-based tensor factorization. In *UMAP 2021: Proceedings of the 29th ACM Conference on User Modeling, Adaptation and Personalization* (pp. 179–188). Association for Computing Machinery. https://doi.org/10.1145/3450613.3456831

Wang, X., Liu, S., & Adams, P. (2024). Design and implementation of an AI-enhanced heuristic learning system in a virtual realm. In *Proceedings of the 2024 8th International Conference on Digital Technology in Education (ICDTE 2024)* (pp. 255–263). Association for Computing Machinery. https://doi.org/10.1145/3696230.3696231

Wang, Y., Anand, C. S., & Tan, C. W. (2026). Guiding, not solving: Agentic scaffolding for LLM programming tutors. *CEUR Workshop Proceedings, 4248*, 1–10. https://ceur-ws.org/Vol-4248/paper1.pdf

Wing, J. M. (2006). Computational thinking. *Communications of the ACM, 49*(3), 33–35. https://doi.org/10.1145/1118178.1118215

Xia, M., Schmucker, R., Borchers, C., & Aleven, V. (2026). Optimizing mastery learning by fast-forwarding over-practice steps. *Lecture Notes in Computer Science, 16063*, 549–563. https://doi.org/10.1007/978-3-032-03870-8_37

Xu, L., Wang, Z., Zhang, S., Yuan, X., Wang, M., & Chen, E. (2024). Modeling student performance using feature crosses information for knowledge tracing. *IEEE Transactions on Learning Technologies, 17*, 1390–1403. https://doi.org/10.1109/TLT.2024.3381045

Yang, L., Sun, X., Li, H., Xu, R., & Wei, X. (2025). Difficulty aware programming knowledge tracing via large language models. *Scientific Reports, 15*(1), Article 11475. https://doi.org/10.1038/s41598-025-96540-3

Zhang, L., Lin, J., Sabatini, J., Borchers, C., Weitekamp, D., Cao, M., Hollander, J., Hu, X., & Graesser, A. C. (2025). Data augmentation for sparse multidimensional learning performance data using generative AI. *IEEE Transactions on Learning Technologies, 18*, 145–164. https://doi.org/10.1109/TLT.2025.3526582

Zhao, H., Wu, Y., Lu, Z., Yu, X., Miao, W., & Chen, L. (2026). SageJavon: A scalable AI tutor for personalized programming learning. *Information Processing & Management, 63*(5), Article 104605. https://doi.org/10.1016/j.ipm.2025.104605
