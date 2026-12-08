"""Tracked-change revision of proposal Bab 1-3: VoIP (TP 2.3) + WP12 (KM-01..KM-07)."""
import sys
sys.path.insert(0, sys.argv[2])
from tracked import Doc

d = Doc(sys.argv[1], "Claude (revisi VoIP)", "2026-12-08T00:00:00Z")
fallbacks = []
T_TAG = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t"


def edit(sub, pairs, n=1):
    """Phrase replacements inside paragraph(s) containing `sub`; whole-paragraph rewrite if a phrase spans runs."""
    for p in d.find(sub, n):
        full = d.text(p)
        for old, _ in pairs:
            assert old in full, (old, full[:80])
        try:
            # dry check: every old must sit in one run
            for old, _ in pairs:
                if not any(old in "".join(t.text or "" for t in r.findall(T_TAG)) for r in d._live_runs(p)):
                    raise ValueError(old)
            for old, new in pairs:
                d.replace(p, old, new)
        except ValueError:
            new_full = full
            for old, new in pairs:
                new_full = new_full.replace(old, new)
            d.rewrite(p, new_full)
            fallbacks.append(full[:70])


def rw(sub, text, n=1):
    for p in d.find(sub, n):
        d.rewrite(p, text)


# ===================== DAFTAR ISI / LAMPIRAN titles (appear in TOC and body)
rw("2.6.3 Operasionalisasi 5 Fase Kognitif Troubleshooting pada Materi Jaringan Nirkabel TKJ",
   "2.6.3 Operasionalisasi 5 Fase Kognitif Troubleshooting pada Materi Layanan VoIP TKJ", n=2)
rw("2.7 Materi Teknologi Jaringan", "2.7 Materi Layanan Voice over IP (VoIP) sebagai Domain Pengetahuan", n=2)
rw("2.7.1 Konsep Dasar dan Topologi Jaringan Nirkabel", "2.7.2 Konsep, Komponen, dan Protokol Pensinyalan VoIP")
rw("2.7.2 Konfigurasi Perangkat Nirkabel, SSID, dan Keamanan Autentikasi", "2.7.3 Penyiapan Server Softswitch dan Registrasi Klien")
rw("2.7.3 Troubleshooting Konektivitas Nirkabel dan Pengujian Diagnostik ICMP", "2.7.4 Kualitas Layanan Suara dan Troubleshooting Berlapis")
rw("2.7.2 Konsep Dasar dan Topologi Jaringan Nirkabel", "2.7.2 Konsep, Komponen, dan Protokol Pensinyalan VoIP")
rw("2.7.3 Konfigurasi Perangkat Nirkabel", "2.7.3 Penyiapan Server Softswitch dan Registrasi Klien")
rw("2.7.4 Troubleshooting Konektivitas Nirkabel", "2.7.4 Kualitas Layanan Suara dan Troubleshooting Berlapis")
rw("Lampiran 2. Kisi-kisi Rubrik Validasi Ahli Materi (Materi Jaringan Nirkabel",
   "Lampiran 2. Kisi-kisi Rubrik Validasi Ahli Materi (Materi Layanan VoIP & Penalaran Troubleshooting)", n=2)

# ===================== KATA PENGANTAR / RINGKASAN
edit("Penyusunan penelitian ini berakar dari permasalahan empiris di lapangan",
     [("(34 siswa)", "(39 siswa)"),
      ("model bahasa besar (Large Language Model / LLM) lokal yang dibekukan (frozen)",
       "model bahasa besar (Large Language Model / LLM) yang dibekukan (frozen) melalui pipeline RAG di muka (DeepSeek)"),
      ("materi teknologi jaringan nirkabel", "materi layanan Voice over IP (VoIP)")])

# ===================== BAB I
rw("Fakta kesenjangan ini terkonfirmasi secara nyata melalui studi pendahuluan",
   "Fakta kesenjangan ini terkonfirmasi melalui studi pendahuluan di SMKN 4 Bandung pada Konsentrasi Keahlian Teknik "
   "Komputer dan Jaringan (TKJ). Berdasarkan wawancara dengan guru mata pelajaran kejuruan (Bapak Yofi Fikri Islami "
   "Anshary, S.Pd.) dan observasi kelas pada mata pelajaran Teknologi Jaringan Kabel dan Nirkabel di kelas XI TKJ 1 "
   "(18 November 2026), kelas tersebut dipilih atas rekomendasi guru, yang menilai kelas ini paling banyak "
   "mengalami kesulitan pada evaluasi formatif dibandingkan kelas paralel. Rekap nilai tidak tersedia, sehingga keterangan "
   "ini diperlakukan sebagai penilaian guru, bukan bukti kuantitatif. Observasi praktik juga mencatat pola "
   "pencarian bantuan yang khas: ketika praktik terhenti, sebagian besar siswa langsung memanggil guru, termasuk untuk "
   "kendala yang penjelasannya sudah tersedia pada lembar kerja, dan jarang menelusuri sendiri melalui lembar kerja, "
   "internet, atau alat bantu AI. Akibatnya, sebagian besar waktu guru tersita untuk berkeliling memastikan siswa "
   "bekerja, sementara siswa jarang melatih penalaran diagnosis secara mandiri. Pola ini sejalan dengan pembedaan antara "
   "pencarian bantuan instrumental (meminta petunjuk) dan pencarian bantuan eksekutif (meminta jawaban) "
   "(Nelson-Le Gall, 1981). Sesuai kesepakatan dengan guru mitra, materi intervensi penelitian ini adalah layanan Voice "
   "over IP (VoIP) pada TP 2.3 yang dijadwalkan pada Januari 2027. Materi ini menuntut penalaran berlapis ketika layanan "
   "gagal (jaringan, registrasi, lalu panggilan), sehingga sesuai untuk melatih diagnosis gangguan secara runtut.")
edit("Kondisi tersebut semakin diperberat oleh keterbatasan fasilitas laboratorium",
     [("Ketersediaan unit komputer di laboratorium berada pada rasio rata-rata 1 unit PC digunakan bersama oleh 2 orang siswa (1:2) yang dibagikan secara acak.",
       "Laboratorium menyediakan 20 unit PC untuk 39 siswa, sehingga rata-rata 1 unit PC digunakan bersama oleh 2 orang siswa (1:2).")])
edit("Model Deep Knowledge Tracing (DKT) monolitik konvensional",
     [("(34 siswa)", "(39 siswa)"), ("(~440 parameter per interaksi)", "(ratusan parameter per interaksi)")])
edit("Menghadapi ketiga kesenjangan tersebut",
     [("lokal yang dibekukan (frozen)",
       "yang dibekukan (frozen) melalui penyedia DeepSeek (deepseek-chat) pada pipeline RAG yang dijalankan di muka "
       "(retrieval BM25, pembangkitan, pemeriksa kebocoran, dan telaah guru) sehingga penyajian petunjuk di kelas "
       "berjalan luring dalam mode pregenerated"),
      ("Knowledge Component (KC) dan dimensi Logical Thinking",
       "Knowledge Component (KC), indikator kompetensi, level kognitif (Taksonomi Bloom revisi), dan fase troubleshooting")])
edit("Agar sistem perangkat lunak ini tidak terisolasi", [("(17 siswa)", "(±20 siswa)")])
edit("Memberikan bukti empiris bahwa pelacakan pengetahuan",
     [("dimensi TOLT pada domain rekayasa jaringan komputer",
       "indikator kompetensi, level kognitif Bloom revisi, dan fase troubleshooting Jonassen pada domain layanan jaringan komputer (VoIP)")])
edit("BAB II Tinjauan Pustaka: Menguraikan landasan teoretis",
     [("kerangka kerja TOLT, materi teknologi jaringan nirkabel", "kerangka penalaran troubleshooting Jonassen, materi layanan VoIP")])
edit("BAB III Metodologi Penelitian: Menjelaskan prosedur R&D",
     [("sensus 34 siswa", "sensus 39 siswa"), ("bank butir 180 soal", "bank butir 108 soal")])
edit("BAB IV Hasil Penelitian dan Pembahasan",
     [("profil penalaran TOLT", "profil fase troubleshooting Jonassen")])

# ===================== BAB II
rw("Representasi semantik: LLM membaca teks soal dan mencocokkan kemiripan vektor (embedding)",
   "Representasi semantik: potongan basis pengetahuan kurikulum diambil dengan BM25 lalu LLM membaca teks soal bersama konteks hasil retrieval")
edit("Pendekatan klasik Bayesian Knowledge Tracing (BKT)", [("(34 siswa)", "(39 siswa)")])
rw("3. Justifikasi Ilmiah untuk Skala Kelas Vokasi (34 Siswa):", "3. Justifikasi Ilmiah untuk Skala Kelas Vokasi (39 Siswa):")
edit("Penggunaan aturan pembaruan heuristik deterministik yang dipadukan", [("rombel 34 siswa", "rombel 39 siswa")])
edit("Meskipun mesin runtime L3 bersifat deterministik",
     [("dimensi Logical Thinking", "indikator kompetensi × level kognitif")])
rw("Basis pengetahuan disusun bersama oleh peneliti dan guru kejuruan",
   "Basis pengetahuan disusun bersama oleh peneliti dan guru kejuruan untuk materi layanan VoIP (TP 2.3), terdiri atas:")
rw("12 Dokumen Knowledge Components (KC)",
   "1. 9 Dokumen Knowledge Components (KC): Mendefinisikan unit pengetahuan materi layanan VoIP (konsep dan komponen "
   "VoIP, protokol pensinyalan SIP dan SCCP, jaringan untuk VoIP, simulasi telepon IP Cisco, penyiapan server "
   "softswitch, extension dan dial plan Asterisk, registrasi klien, kualitas layanan suara, serta troubleshooting "
   "registrasi dan panggilan). Setiap KC memuat tiga indikator kompetensi (27 indikator) yang diturunkan dari TP 2.3.")
rw("5 Dokumen Dimensi TOLT",
   "3. Kisi-kisi Indikator dan Level Kognitif: Setiap indikator dipetakan ke level kognitif Taksonomi Bloom revisi "
   "(C1–C6; Anderson & Krathwohl, 2001) dan fase troubleshooting Jonassen dan Hung (2006). Kisi-kisi ini menggantikan "
   "dimensi TOLT yang semula direncanakan, karena butir TOLT berbasis penalaran matematis-sains yang kurang sesuai "
   "dengan konteks konfigurasi layanan jaringan.")
rw("24 Dokumen Contoh Pengerjaan",
   "4. Bank Petunjuk Terkurasi: Petunjuk Level 1 dan Level 3 per indikator serta petunjuk Level 2 per butir, ditelaah "
   "guru dan diuji oleh pengaman kebocoran jawaban, sebagai rujukan dan cadangan agen RAG.")
edit("Mengadopsi temuan Yang et al. (2025) mengenai pemisahan",
     [("(target 180 butir)", "(108 butir; 4 butir per indikator)")])
edit("Pelabelan Semantik Otomatis: LLM lokal membaca",
     [("LLM lokal membaca teks butir soal dan kunci jawaban dengan menyertakan konteks basis pengetahuan",
       "LLM (DeepSeek) pada pipeline RAG di muka membaca teks butir soal bersama konteks basis pengetahuan hasil retrieval BM25 (tanpa opsi jawaban, kunci jawaban, maupun data siswa)"),
      ("dimensi_tolt", "indikator_id, level_bloom, fase_jonassen")])
rw("Vektorisasi Semantik (Text Embedding)",
   "• Pengindeksan dan Pencarian Basis Pengetahuan (BM25): Dokumen basis pengetahuan L1 (96 potongan: KC, indikator, "
   "miskonsepsi, kartu gejala, skenario gangguan, dan langkah jobsheet) diindeks menggunakan algoritma pencarian "
   "leksikal BM25 (Robertson & Zaragoza, 2009) untuk memasok konteks relevan ke LLM secara ringan dan luring tanpa "
   "memerlukan basis data vektor (pgvector/FAISS).")
rw("Kendali Mutu dan Jejak Audit",
   "• Kendali Mutu dan Jejak Audit: Label hasil pipeline RAG (labels_rag_voip.json) disimpan beserta daftar sumber "
   "retrieval, nama model, waktu, dan hash prompt, lalu dibandingkan terhadap konsensus panel ahli (Jalur E1). "
   "Status validasi butir (label_status) diperbarui menjadi divalidasi_pakar setelah lulus telaah pakar (Aiken's V ≥ 0,70).")
edit("Perlu ditegaskan bahwa parameter",
     [("Untuk menghindari volatilitas estimasi penguasaan yang terlalu sensitif atau terlalu lembam, "
       "parameter-parameter dasar ini akan ",
       "Karena tidak dilakukan uji coba terpisah sebelum intervensi (KM-02), kestabilan estimasi terhadap pilihan "
       "parameter dasar ini "),
      ("dikalibrasi dan disempurnakan secara empiris (empirically fine-tuned)",
       "dievaluasi melalui analisis sensitivitas"),
      (" pada tahap Uji Coba Terbatas (Kelompok Kecil, Minggu ke-7) berdasarkan analisis kurva karakteristik butir dan "
       "laju respons siswa.",
       " pasca-intervensi.")])
edit("Seluruh 12 KC diberi nilai awal", [("Seluruh 12 KC", "Seluruh 9 KC")])
edit("Siswa secara terstandar mengerjakan 6 butir soal kalibrasi",
     [("yang dipilih untuk mengukur konsep akar DAG", "yang mencakup minimal 4 KC materi pertemuan pertama, termasuk akar DAG")])
p = d.one("E. Tiga Pemicu Agen RAG Tetap")
d.insert_before(p, "E. Penjagaan Kualitas Data Respons", like=d.one("D. Protokol Kalibrasi Cold-Start"))
x = d.insert_before(p,
    "1. Penanda tebakan cepat (response-time effort): jawaban yang masuk lebih cepat daripada waktu yang dibutuhkan "
    "untuk membaca butir ditandai sebagai tebakan cepat (Wise & Kong, 2005). Ambang ditetapkan per butir dari panjang "
    "teks soal dan opsi (30% dari perkiraan waktu baca pada 200 kata per menit, dibatasi 3–10 detik) dan waktu diukur "
    "oleh server sejak butir ditampilkan. Tebakan cepat tetap dicatat, tetapi tidak mengubah estimasi penguasaan m, dan "
    "siswa yang menebak cepat ditampilkan pada dasbor guru agar didatangi.",
    like=d.one("Siswa secara terstandar mengerjakan 6 butir soal kalibrasi"))
d.insert_after(x,
    "2. Pencatatan keluar aplikasi: halaman soal melaporkan ketika siswa berpindah tab atau aplikasi dan ketika kembali. "
    "Yang dicatat hanya waktu dan lamanya, tanpa informasi aktivitas di luar LogiTrace; siswa diberi tahu bahwa hal ini "
    "tercatat. Data ini tidak mengubah estimasi penguasaan, tetapi ditampilkan pada dasbor guru dan dipakai sebagai "
    "indikator kualitas data.", like=x)
rw("E. Tiga Pemicu Agen RAG Tetap", "F. Tiga Pemicu Agen RAG Tetap")
rw("Dokumen 12 KC, 5 dimensi TOLT, dan 5 butir soal termirip",
   "Potongan basis pengetahuan L1 (9 KC, 27 indikator, miskonsepsi, kartu gejala, dan langkah jobsheet) hasil pencarian BM25.")
rw("Menghasilkan struktur JSON usulan KC, TOLT, dan kesulitan",
   "Menghasilkan struktur JSON usulan KC, indikator, level kognitif, fase Jonassen, dan kesulitan untuk dibandingkan dengan konsensus pakar.")
rw("Lapisan 5 (Graceful Fallback Instan < 50 ms)",
   "5. Lapisan 5 (Penyajian Petunjuk Pregenerated & Cadangan Luring < 50 ms): Karena seluruh 324 petunjuk Sokratik "
   "(108 butir × 3 tingkat) dibangkitkan melalui pipeline RAG di muka, melewati pemeriksa kebocoran (leakage guard), "
   "dan ditelaah guru sebelum kelas berlangsung, penyajian saat pembelajaran berjalan dalam mode pregenerated "
   "langsung dari berkas lokal/SQLite (< 50 ms) tanpa koneksi internet. Mode pemanggilan langsung (live) tetap "
   "tersedia secara teknis tetapi tidak dipakai selama intervensi.")
edit("Matriks agregat penguasaan 12 KC", [("12 KC", "9 KC")])

# Station Rotation
edit("Alokasi waktu per sesi pembelajaran (standar 90 menit)",
     [("(standar 90 menit)", "(3 JP atau ±135 menit, mengikuti modul ajar VoIP)")])
rw("Fase Pembuka & Diagnostik Awal (10 Menit)",
   "1. Fase Pembuka (10 Menit): Apersepsi, tujuan, dan titik cek praktik hari itu. Pada pertemuan pertama, guru "
   "mencontohkan tangga bantuan dan seluruh siswa mengerjakan pre-test Bentuk A (30–40 menit, sesuai kesepakatan guru); "
   "pada pertemuan terakhir, pertemuan ditutup dengan post-test Bentuk B dan pengisian angket SUS di aplikasi.")
rw("Fase Rotasi Stasiun (2 x 35 Menit = 70 Menit)",
   "2. Fase Rotasi Stasiun (2 × 50 Menit + 5 Menit transisi): Rombongan belajar dibagi menjadi dua kelompok tetap "
   "berdasarkan nomor absen (Kelompok A: 20 siswa; Kelompok B: 19 siswa) yang berotasi satu kali per pertemuan, dengan "
   "urutan kelompok yang bergantian antarpertemuan:")
edit("Putaran 1 (35 Menit)", [("(35 Menit)", "(50 Menit)")])
edit("Putaran 2 (35 Menit)", [("(35 Menit)", "(50 Menit)")])
edit("Fase Refleksi & Penutup (8–10 Menit)", [("(8–10 Menit)", "(20 Menit)")])
p = d.one("Fase Refleksi & Penutup")
d.insert_after(p,
    "Zona B tidak hanya berisi kuis: siswa mengerjakan 8–12 butir adaptif kontekstual (±20 menit), menganotasi potongan "
    "konfigurasi yang salah, dan merencanakan titik cek yang akan dicapai di Zona A. Menanggapi temuan observasi bahwa "
    "siswa cenderung langsung memanggil guru, setiap meja dilengkapi tangga bantuan (kartu gejala → cek, petunjuk "
    "LogiTrace atau internet/AI, teman, lalu guru dengan slip bantuan) yang dicontohkan guru pada pertemuan pertama.")
edit("Area meja komputer lab; Media: 17 Unit PC",
     [("17 Unit PC Laboratorium", "20 Unit PC Laboratorium"), ("perangkat router/AP fisik", "IP phone, ATA, dan VM server Asterisk")])
rw("Melaksanakan unjuk kerja konfigurasi jaringan nyata (Cisco Packet Tracer / Router Fisik)",
   "Melaksanakan unjuk kerja konfigurasi layanan VoIP (simulasi Cisco Packet Tracer, server Asterisk, registrasi IP phone "
   "dan softphone) dengan titik cek praktik, lalu memverifikasi panggilan dua arah.")

# Jonassen phases with VoIP examples
rw("1. Symptom Recognition (Identifikasi Gejala): Kemampuan mengamati",
   "1. Symptom Recognition (Identifikasi Gejala): Kemampuan mengamati, mengenali, dan membedakan perilaku anomali sistem "
   "yang menyimpang dari kondisi operasi normal (misal: membedakan IP phone yang tidak memperoleh alamat IP, yang "
   "memperoleh alamat tetapi gagal terdaftar, dan yang terdaftar tetapi gagal menelepon).")
rw("2. Problem Space Construction (Konstruksi Ruang Masalah): Kemampuan memetakan",
   "2. Problem Space Construction (Konstruksi Ruang Masalah): Kemampuan memetakan batas subsistem yang bermasalah, "
   "mengisolasi komponen yang relevan, serta mengendalikan variabel pengujian (misal: menentukan apakah gangguan berada "
   "pada lapisan jaringan, registrasi, atau panggilan sebelum mengubah konfigurasi).")
rw("3. Fault Hypothesis Generation (Perumusan Hipotesis Gangguan): Kemampuan merumuskan",
   "3. Fault Hypothesis Generation (Perumusan Hipotesis Gangguan): Kemampuan merumuskan dugaan logis mengenai akar "
   "penyebab kerusakan (fault state) berdasarkan model mental sistem dan penalaran kausal (misal: menduga "
   "ketidaksesuaian context akun dengan konteks dial plan ketika klien terdaftar tetapi panggilan dibalas 404 Not Found).")
rw("4. Hypothesis Testing & Evaluation (Pengujian & Evaluasi Hipotesis): Kemampuan merancang",
   "4. Hypothesis Testing & Evaluation (Pengujian & Evaluasi Hipotesis): Kemampuan merancang dan mengevaluasi tes "
   "diagnostik secara sistematis (misal: memilih satu pengamatan, seperti balasan timeout dibanding 403 Forbidden atau "
   "keluaran sip show peers, yang dapat membedakan dua dugaan sekaligus).")
rw("5. Corrective Action & Verification (Tindakan Korektif & Verifikasi): Kemampuan memilih",
   "5. Corrective Action & Verification (Tindakan Korektif & Verifikasi): Kemampuan memilih tindakan perbaikan yang "
   "menghilangkan penyebab, lalu memverifikasi bahwa layanan telah pulih secara tuntas (misal: memuat ulang konfigurasi "
   "Asterisk lalu membuktikan panggilan dua arah terdengar di kedua sisi).")
edit("Kelima fase kognitif penalaran troubleshooting Jonassen (2006) dikontekstualisasikan",
     [("konfigurasi dan perawatan jaringan nirkabel SMK", "konfigurasi dan troubleshooting layanan VoIP SMK")])
rw("Tabel 2.5 Operasionalisasi 5 Fase Kognitif Troubleshooting Jonassen (2006) dalam Domain Jaringan Nirkabel TKJ",
   "Tabel 2.5 Operasionalisasi 5 Fase Kognitif Troubleshooting Jonassen (2006) dalam Domain Layanan VoIP TKJ")
rw("Manifestasi Keterampilan pada Materi Jaringan Nirkabel", "Manifestasi Keterampilan pada Materi Layanan VoIP")
T4 = [
 ("Interpretasi Gejala Galat & Respons Protokol ICMP",
  "Membaca Status Klien dan Kode Balasan SIP: Membedakan IP phone tanpa alamat IP, klien yang gagal terdaftar "
  "(Registration failed, 401/403, timeout), dan klien terdaftar yang panggilannya gagal (404, 486).",
  "Siswa mampu mengidentifikasi karakteristik gejala",
  "Siswa mampu mengidentifikasi gejala secara presisi dan menentukan lapisan (jaringan, registrasi, atau panggilan) "
  "yang sudah terbukti berfungsi."),
 ("Isolasi Batas Masalah Klien vs Pemancar",
  "Isolasi Lapisan Jaringan, Registrasi, dan Panggilan: Memastikan keterjangkauan server (ping, mode adapter VM) "
  "sebelum memeriksa kredensial akun, lalu dial plan.",
  "Siswa mampu memetakan ruang masalah dengan menguji variabel klien",
  "Siswa mampu memetakan ruang masalah dengan memeriksa lapisan secara berurutan tanpa mengubah konfigurasi secara acak."),
 ("Penalaran Kausalitas Redaman Jarak & Hambatan Material (RSSI)",
  "Penalaran Kausal Konfigurasi Server: Menghubungkan gejala dengan penyebab seperti INTERFACESv4 kosong, adapter VM "
  "NAT, secret tidak cocok, context berbeda, atau konfigurasi belum dimuat ulang.",
  "Siswa mampu merumuskan hipotesis logis mengenai akar penyebab penurunan performa sinyal",
  "Siswa mampu merumuskan hipotesis logis mengenai akar penyebab gangguan berdasarkan keterkaitan berkas konfigurasi "
  "server dan klien."),
 ("Pengujian Keputusan Roaming & Evaluasi Tabrakan Sinyal",
  "Pengujian Dugaan dengan Pengamatan Pembeda: Memilih perintah atau pengamatan (sip show peers, dialplan show, log "
  "syslog, WinMTR) yang membedakan dugaan.",
  "Siswa mampu menguji dugaan gangguan melalui perhitungan probabilitas failover",
  "Siswa mampu menguji dugaan gangguan dengan pengamatan yang hasilnya berbeda bila dugaan benar atau salah, termasuk "
  "menilai kualitas jalur (latency, jitter, packet loss)."),
 ("Perencanaan Alokasi Kanal Non-Overlapping & Verifikasi Koneksi",
  "Perbaikan dan Verifikasi Panggilan: Memperbaiki konfigurasi, memuat ulang layanan, lalu menguji panggilan dua arah.",
  "Siswa mampu menentukan solusi konfigurasi fisik/logis yang bebas interferensi",
  "Siswa mampu memilih perbaikan yang menghilangkan penyebab (bukan sekadar memulihkan snapshot) dan memverifikasi "
  "layanan dari sisi pengguna."),
]
for a_sub, a_new, b_sub, b_new in T4:
    rw(a_sub, a_new)
    rw(b_sub, b_new)

# 2.7 curriculum
edit("Guna menjaga kelayakan instruksional dalam 4 sesi intervensi tatap muka",
     [("4 sesi intervensi tatap muka (@ 90 menit)", "4–5 pertemuan intervensi (@ 3 JP) pada Januari 2027")])
rw("Materi Target Intervensi (Fokus Pembelajaran 4 Sesi & 10 Butir Tes TOLT-Jaringan)", "1. Materi Target Intervensi:")
rw("Difokuskan secara mendalam pada alur Instalasi Jaringan Kabel dan Nirkabel",
   "Difokuskan pada TP 2.3 Menerapkan instalasi dan konfigurasi layanan Voice over IP (VoIP), yang diturunkan menjadi "
   "enam tujuan pembelajaran:")
rw("TP 2.1: Menerapkan instalasi jaringan kabel dan nirkabel (mencakup standar IEEE 802.11",
   "▪ TP 2.3.1–2.3.2: Menjelaskan konsep, komponen, dan protokol pensinyalan VoIP (SIP dan SCCP), lalu mengonfigurasi "
   "telepon IP pada simulasi Cisco Packet Tracer (DHCP pool, option 150, telephony-service, ephone-dn, voice VLAN). "
   "TP 2.3.3–2.3.5: Menyiapkan server softswitch Asterisk (IP statis, isc-dhcp-server), menyusun extension dan dial "
   "plan, serta meregistrasi softphone, IP phone, dan ATA hingga panggilan dua arah berhasil. TP 2.3.6: Mendiagnosis "
   "dan memperbaiki gangguan layanan VoIP secara runtut, lalu memverifikasi hasilnya.")
rw("TP 2.2: Menerapkan perawatan dan perbaikan jaringan kabel dan nirkabel (mencakup redaman",
   "▪ TP 2.1 dan TP 2.2 (instalasi serta perawatan jaringan kabel dan nirkabel) telah dipelajari pada semester ganjil "
   "dan berfungsi sebagai kompetensi prasyarat (pengalamatan IP, DHCP, dan pengujian konektivitas dengan ping).")
rw("Materi Kontrol Non-Equivalent Dependent Variable (NEDV, 6 Butir Soal Kontrol)",
   "2. Materi Kontrol Non-Equivalent Dependent Variable (NEDV, 4 Butir Soal Kontrol):")
edit("Diambil secara sah dari Tujuan Pembelajaran lain",
     [("selama 4 sesi intervensi nirkabel", "selama intervensi VoIP")])
d.delete_para(d.one("TP 2.3: Layanan Voice over IP / VoIP (2 butir soal kontrol)"))

# 2.7.2-2.7.4 body
rw("Standar teknologi Jaringan Area Lokal Nirkabel",
   "Voice over Internet Protocol (VoIP) adalah layanan yang mengubah suara menjadi data digital, memecahnya menjadi "
   "paket, dan mengirimkannya melalui jaringan IP (Kurose & Ross, 2021). Layanan VoIP di laboratorium SMK tersusun atas "
   "komponen dan protokol berikut:")
rw("Mode Ad-Hoc (IBSS)",
   "• Server softswitch dan klien: server softswitch atau IP-PBX (Asterisk pada Debian) mendaftarkan akun extension "
   "dan mengarahkan panggilan berdasarkan dial plan (Van Meggelen et al., 2007); kliennya berupa IP phone (Yealink), "
   "softphone (Zoiper), dan ATA yang menyambungkan telepon analog ke jaringan IP.")
rw("Mode Infrastruktur (BSS dan ESS)",
   "• Protokol pensinyalan: SIP (port 5060) menangani registrasi (REGISTER), pembentukan (INVITE), dan pengakhiran "
   "(BYE) panggilan serta memberi kode balasan bertingkat 1xx–6xx (Rosenberg et al., 2002). IP phone Cisco pada "
   "simulasi Packet Tracer memakai SCCP (port 2000) melalui telephony-service. Kedua protokol dipakai dalam jobsheet "
   "rujukan sekolah, sehingga perbedaannya perlu ditegaskan untuk mencegah miskonsepsi.")
rw("Pengoperasian jaringan nirkabel menuntut pemahaman terhadap parameter",
   "Penyiapan layanan mengikuti jobsheet praktik sekolah dan menuntut pemahaman keterkaitan antarkonfigurasi:")
rw("Service Set Identifier (SSID): Identitas unik jaringan nirkabel",
   "• Jaringan server: server diberi alamat IP statis, sedangkan IP phone memperoleh alamat dari isc-dhcp-server yang "
   "hanya melayani interface yang disebut pada INTERFACESv4. Mesin virtual harus terhubung dalam mode Bridge ke "
   "jaringan lab agar permintaan DHCP dari IP phone dapat dijawab.")
rw("Keamanan Nirkabel & Host Hardening",
   "• Akun dan dial plan: setiap extension didefinisikan pada sip.conf (username, secret, host, context) dan diarahkan "
   "pada extensions.conf. Context akun harus sama dengan nama konteks dial plan, dan Asterisk harus dimuat ulang setelah "
   "konfigurasi diubah. Siswa kerap mengalami disorientasi ketika membedakan status terdaftar (Registered) dengan "
   "kemampuan menelepon, karena keduanya bergantung pada lapisan yang berbeda.")
rw("Pengujian ketercapaian host (reachability) dievaluasi",
   "Gangguan layanan VoIP didiagnosis dengan memeriksa tiga lapisan secara berurutan, karena setiap lapisan bergantung "
   "pada lapisan di bawahnya:")
rw("Destination Host Unreachable (DHU): Berkorelasi",
   "• Jaringan, registrasi, dan panggilan: klien tanpa alamat IP menandakan masalah DHCP atau sambungan VM; klien yang "
   "memperoleh IP tetapi gagal terdaftar menandakan masalah kredensial atau alamat server (balasan 401/403 atau "
   "timeout); klien terdaftar yang gagal menelepon menunjuk ke dial plan atau context (balasan 404 Not Found).")
rw("Request Timed Out (RTO): Berkorelasi",
   "• Kualitas suara: setelah panggilan tersambung, kualitas ditentukan oleh latency (anjuran ≤ 150 ms satu arah; "
   "International Telecommunication Union [ITU], 2003), jitter, packet loss, dan pilihan codec (G.711 ±64 kbps, G.729 "
   "±8 kbps). Siswa mengukur jalur dengan WinMTR untuk membedakan gangguan jalur dari gangguan konfigurasi.")

# 2.8 methods
rw("Frontend: Framework reaktif Vue.js / React",
   "• Frontend: Halaman web ringan berbasis HTML dan JavaScript dengan Tailwind CSS, tata letak responsif mobile-first.")
rw("Basis Data: PostgreSQL untuk data relasional",
   "• Basis Data: SQLite berkas lokal di laptop peneliti dengan mode WAL (Write-Ahead Logging) dan migrasi aditif; tabel log interaksi, respons tes, SUS, dan angket bersifat append-only.")
rw("Arsitektur Model Bahasa (Hybrid Multi-Provider dengan Zero-PII Defense-in-Depth)",
   "• Arsitektur Model Bahasa (Pipeline RAG di Muka dengan DeepSeek dan Mode Pregenerated): Backend LogiTrace memakai "
   "penyedia DeepSeek (deepseek-chat) pada pipeline RAG yang dijalankan di muka sebelum intervensi (basis pengetahuan "
   "96 potongan → retrieval BM25 → pembangkitan DeepSeek → pemeriksa kebocoran jawaban → telaah guru). Setiap petunjuk "
   "menyimpan daftar sumber retrieval, nama model, waktu, dan hash prompt agar dapat ditelusuri. Saat pembelajaran "
   "berlangsung, aplikasi berjalan pada mode pregenerated (< 50 ms) tanpa koneksi internet; mode live tetap tersedia "
   "secara teknis tetapi tidak dipakai di kelas. Opsi jawaban, kunci jawaban, dan data siswa tidak pernah dikirim ke "
   "DeepSeek; hanya teks butir, KC, indikator, dan potongan basis pengetahuan yang diproses di server DeepSeek (di luar "
   "Indonesia), sedangkan seluruh data siswa tersimpan secara eksklusif di SQLite pada laptop peneliti.")
edit("Penentuan subjek penelitian menggunakan teknik Purposive Sampling",
     [("dan tingkat kesulitan belajar materi jaringan nirkabel tertinggi", "dan rekomendasi guru"), ("dengan 34 siswa", "dengan 39 siswa")])
edit("Pengukuran konstruk Logical Thinking menggunakan instrumen tes objektif",
     [("berbasis TOLT (Tobin & Capie, 1981)", "berbasis lima fase troubleshooting Jonassen dan Hung (2006)"),
      ("pada tes 10 butir", "pada tes 20 butir")])
rw("Melalui penskoran bergradasi ini, skor maksimal instrumen 10 butir",
   "Melalui penskoran bergradasi ini, skor maksimal 20 butir target adalah 40 poin, dan skor per fase troubleshooting "
   "(4 butir) berada pada rentang 0 hingga 8 poin. Karena keterbatasan waktu sebelum intervensi, tidak dilakukan uji "
   "coba butir terpisah di kelas non-sampel (KM-02). Bukti validitas sebelum intervensi diperoleh melalui validitas "
   "isi (Aiken's V ≥ 0,70 dari 2–3 penelaah; Aiken, 1985) dan telaah kesetaraan bentuk A–B, sedangkan karakteristik "
   "psikometrik empiris dianalisis pada data pre-test Bentuk A (n = 39) menggunakan pendekatan Teori Tes Klasik "
   "(Crocker & Algina, 1986; Azwar, 2012) dengan aturan gugur butir yang dibekukan sebelum post-test:")
rw("Validitas Empiris Butir:",
   "1. Validitas Empiris Butir (Aturan Beku Pre-Test): Dihitung menggunakan korelasi skor butir terhadap skor total "
   "terkoreksi (corrected item-total correlation) pada data pre-test Bentuk A (20 butir target, n = 39). Butir "
   "digugurkan bila korelasi negatif, atau < 0,10 dan penghapusannya menaikkan Cronbach's α (prosedur satu putaran, "
   "pasangan bentuk B ikut gugur, maksimum 4 butir gugur dengan minimal 3 butir per fase tersisa; rincian pada §3.4.3).")
edit("Uji Prasyarat: Uji Normalitas menggunakan uji Shapiro-Wilk", [("N = 34", "N = 39")])
edit("Uji Keseimbangan Antar-Dimensi (Repeated Measures ANOVA",
     [("kelima dimensi penalaran TOLT", "kelima fase troubleshooting Jonassen"), ("n = 34", "n = 39")])
edit("KONDISI AWAL",
     [("12 Dokumen KC, DAG Prasyarat, 5 Fase Jonassen, 24 Contoh",
       "9 Dokumen KC, 27 Indikator, DAG Prasyarat, 5 Fase Jonassen"),
      ("Pelabelan Ganda Otomatis LLM Lokal (Frozen)",
       "Pipeline RAG di Muka (BM25 + DeepSeek Frozen)")])

# ===================== BAB III
edit("Analysis: Mendiagnosis kesenjangan evaluasi kejuruan",
     [("mendekomposisi silabus kurikulum jaringan nirkabel ke dalam 12 Knowledge Components (KC)",
       "mendekomposisi TP 2.3 layanan VoIP ke dalam 9 Knowledge Components (KC), 27 indikator kompetensi,")])
edit("Development: Mengembangkan kode perangkat lunak",
     [("(FastAPI, Vue/React, PostgreSQL, Redis,", "(FastAPI, antarmuka web mobile-first, SQLite,"),
      ("bank butir 180 soal", "bank butir 108 soal")])
edit("4. Implementation:",
     [("4 sesi tatap muka", "4–5 pertemuan tatap muka pada Januari 2027")])
edit("Evaluation: Melaksanakan evaluasi formatif dan sumatif komprehensif",
     [("antar-dimensi TOLT", "antar-fase troubleshooting Jonassen")])
d.append(d.one("Tahap ini mencakup telaah kritis hasil Tinjauan Sistematis"),
         " Studi pendahuluan dilengkapi observasi kelas pada 18 November 2026 (pola pencarian bantuan siswa) serta telaah "
         "jobsheet VoIP yang dipakai sekolah untuk menentukan cakupan materi intervensi.")
edit("Analisis Kebutuhan Instruksional: Mengonfirmasi kendala rasio lab 1:2",
     [("infrastruktur Wi-Fi sekolah, serta tingginya tingkat remedial formatif siswa kelas XI TKJ 1 pada materi jaringan nirkabel",
       "kebutuhan jaringan lokal terisolasi (AP khusus tanpa internet agar terpisah dari jaringan praktik VoIP), serta kesulitan belajar praktik jaringan kelas XI TKJ 1 yang dilaporkan guru")])
rw("Analisis Kurikulum & Dekomposisi Pengetahuan: Mendekomposisi materi",
   "2. Analisis Kurikulum & Dekomposisi Pengetahuan: Mendekomposisi TP 2.3 layanan VoIP ke dalam 9 KC, 27 indikator "
   "kompetensi, dan graf dependensi prasyarat (DAG), dengan merujuk Capaian Pembelajaran, ATP guru, dan jobsheet praktik.")
rw("Analisis Karakteristik Kognitif: Mengidentifikasi defisit penalaran formal",
   "3. Analisis Karakteristik Kognitif dan Perilaku Belajar: Mengidentifikasi kesulitan penalaran diagnosis siswa, "
   "khususnya pada fase konstruksi ruang masalah dan pengujian hipotesis (memisahkan gangguan jaringan, registrasi, dan "
   "panggilan), serta pola pencarian bantuan yang langsung bergantung pada guru.")
rw("Perancangan Arsitektur L1 (Basis Pengetahuan): Menulis 12 dokumen KC",
   "1. Perancangan Arsitektur L1 (Basis Pengetahuan): Menulis 9 dokumen KC, 1 graf dependensi DAG, kisi-kisi 27 "
   "indikator dengan level kognitif Bloom revisi dan fase Jonassen, serta korpus basis pengetahuan (96 potongan) "
   "dan bank petunjuk terkurasi, mengadopsi struktur pakar Nkambou et al. (2023).")
rw("Perancangan Arsitektur L2 (Indeks Butir Semantik)",
   "2. Perancangan Arsitektur L2 (Indeks Butir & Pipeline RAG di Muka): Merancang pengindeksan basis pengetahuan "
   "menggunakan BM25, format JSON pelabelan dan 324 petunjuk Sokratik hasil DeepSeek, pemeriksa kebocoran jawaban "
   "(leakage guard), serta lembar telaah guru, mengadopsi pemisahan kesulitan semantik Yang et al. (2025).")
p = d.one("Merancang protokol 6 butir kalibrasi cold-start")
d.insert_after(p,
    "▪ Merancang penjagaan kualitas data respons: penanda tebakan cepat berbasis response-time effort (Wise & Kong, "
    "2005) dan pencatatan keluar aplikasi, keduanya tidak mengubah estimasi penguasaan tetapi ditampilkan pada dasbor guru.")
rw("Perancangan Desain Instruksional: Menyusun RPP / Modul Ajar",
   "4. Perancangan Desain Instruksional: Menyusun Modul Ajar VoIP (TP 2.3) model Station Rotation dua zona yang "
   "menerapkan strategi Device-Purpose Split, dilengkapi tangga bantuan, titik cek praktik, kartu gejala → cek, dan "
   "slip bantuan.")
rw("Rekayasa Perangkat Lunak: Mengembangkan antarmuka web responsif",
   "1. Rekayasa Perangkat Lunak: Mengembangkan antarmuka web responsif, API backend (FastAPI), basis data SQLite "
   "(mode WAL), pipeline RAG di muka berbasis BM25 dan DeepSeek (deepseek-chat) dengan mode penyajian pregenerated "
   "(< 50 ms tanpa internet), pemeriksa kebocoran jawaban, sensor data pribadi pra-kirim (PIIScrubber), mode tes "
   "pre/post, halaman persetujuan partisipasi, kuesioner SUS, dan 39 akun siswa beserta kartu login.")
rw("Konstruksi Bank Butir Soal (Pembangkitan Berbantuan AI",
   "2. Konstruksi Bank Butir Soal (Pembangkitan Berbantuan AI & Kurasi Human-in-the-Loop): Menyusun bank butir soal "
   "adaptif sebanyak 108 butir kontekstual (4 butir per indikator; 12 butir per KC dengan 4 mudah, 4 sedang, dan 4 sulit) "
   "mengadopsi paradigma Automated Item Generation (AIG) berbantuan model bahasa besar berbasis dokumen basis pengetahuan "
   "L1 (Liang et al., 2023; Zhang et al., 2025). Butir menyajikan situasi praktik (pesan galat, potongan konfigurasi, "
   "status klien), bukan definisi lepas. Seluruh draf diperiksa otomatis (keseimbangan kunci jawaban, isyarat panjang "
   "opsi, kebocoran petunjuk) lalu ditelaah dan disunting peneliti sebelum diajukan ke panel ahli. Di samping itu, "
   "disusun tes troubleshooting VoIP 20 butir dua tingkat (Bentuk A dan B paralel) dengan penskoran bergradasi (0, 1, 2) "
   "serta 4 butir kontrol NEDV, yang tidak tumpang tindih dengan bank butir formatif.")
edit("Validasi Ahli (Expert Judgment): Melakukan validasi kelayakan",
     [("ahli materi jaringan nirkabel", "ahli materi layanan VoIP")])
edit("Sesi Orientasi & Pre-Test", [("(TOLT-Jaringan Bentuk A)", "(tes troubleshooting VoIP Bentuk A untuk seluruh siswa, tidak bersilang, diikuti angket singkat 3 butir)")])
edit("Pelaksanaan Sesi Intervensi: Melaksanakan 4 sesi",
     [("4 sesi pembelajaran tatap muka (@ 90 menit) materi teknologi jaringan nirkabel",
       "4–5 pertemuan tatap muka (@ 3 JP) materi layanan VoIP mulai ±12 Januari 2027"),
      ("tanpa akses internet komersial luar untuk menjamin kecepatan respons intranet < 50 ms dan mencegah distraksi digital siswa",
       "port WAN tidak tersambung, laptop server terhubung kabel LAN dengan IP tetap dan terpisah dari switch jaringan praktik VoIP, sehingga menjamin respons intranet < 50 ms tanpa konflik DHCP VM dan mencegah distraksi digital siswa")])
edit("Sesi Post-Test & Pengisian SUS", [("(TOLT-Jaringan Bentuk B paralel)", "(tes troubleshooting VoIP Bentuk B paralel untuk seluruh siswa, dilanjutkan pengisian angket SUS di aplikasi)")])
rw("Untuk memitigasi ancaman terhadap validitas internal (internal validity)",
   "Untuk memitigasi ancaman terhadap validitas internal (internal validity) dan bias perancu (confounding bias) karena "
   "ketiadaan kelompok kontrol luar, penelitian ini menerapkan enam mekanisme kontrol:")
rw("Instrumen pre-test dan post-test menggunakan butir soal yang paralel",
   "Instrumen pre-test dan post-test menggunakan dua bentuk tes paralel (Bentuk A pada pre-test dan Bentuk B pada "
   "post-test untuk seluruh 39 siswa, tidak bersilang; KM-01) dengan kisi-kisi, KC, indikator, level kognitif, dan "
   "tingkat kesukaran setara namun berbeda konteks kasus. Pembagian tidak bersilang dipilih agar analisis butir "
   "pre-test memiliki ukuran sampel penuh n = 39; kesetaraan antarbentuk dikendalikan melalui kisi-kisi paralel dan "
   "telaah kesetaraan oleh penelaah (Crocker & Algina, 1986).")
rw("Instrumen tes menyisipkan 6 butir soal kontrol NEDV",
   "Instrumen tes menyisipkan 4 butir soal kontrol NEDV yang diambil secara sah dari elemen CP resmi yang sama "
   "(Teknologi Jaringan Kabel dan Nirkabel) namun mencakup Tujuan Pembelajaran yang tidak diajarkan selama intervensi "
   "VoIP, yaitu TP 2.4 dan TP 2.5 (Instalasi dan Perbaikan Jaringan Fiber Optik). Butir kontrol VoIP yang semula "
   "direncanakan dihapus karena VoIP kini menjadi materi target. Apabila peningkatan skor murni diakibatkan oleh "
   "intervensi pada materi target (TP 2.3), skor butir NEDV seharusnya tidak meningkat secara signifikan (p > 0,05). "
   "Sebaliknya, jika skor NEDV ikut meningkat signifikan, sebagian peningkatan pada butir target patut diduga merupakan "
   "efek latihan tes (testing effect) atau kematangan (maturation). Kepastian bahwa TP 2.4–2.5 belum diajarkan hingga "
   "post-test dikonfirmasi dengan guru.")
edit("Untuk membedakan kontribusi spesifik interaksi digital Web LogiTrace", [("seluruh 34 siswa", "seluruh 39 siswa")])
rw("4. Penegasan Konstruk Pengukuran Kognitif TOLT:", "4. Penegasan Konstruk Pengukuran Penalaran Troubleshooting:")
rw("Instrumen tes TOLT-Jaringan secara spesifik mengukur",
   "Instrumen tes troubleshooting VoIP secara spesifik mengukur penalaran diagnosis pada lima fase Jonassen "
   "(mengenali gejala, membatasi ruang masalah, merumuskan dan menguji dugaan, serta memverifikasi perbaikan) melalui "
   "skenario tertulis, bukan keterampilan psikomotorik operasional (seperti memasang kabel atau mengetik perintah). Hal "
   "ini memastikan bahwa peningkatan skor mencerminkan perkembangan kemampuan berpikir logis, bukan sekadar keterampilan "
   "motorik di laboratorium.")
p = d.one("Analisis data dilakukan pada kode anonim siswa")
x = d.insert_after(p, "6. Indikator Kualitas Data Respons:", like=d.one("5. Pemberian Kode Anonim Siswa"))
d.insert_after(x,
    "Proporsi respons yang menunjukkan usaha (response-time effort; Wise & Kong, 2005) dan frekuensi keluar aplikasi "
    "dilaporkan per sesi. Respons tebakan cepat dikecualikan dari evaluasi akurasi prediksi (E3), dan penurunan "
    "keterlibatan antarpertemuan dibahas sebagai indikasi efek kebaruan (novelty effect).", like=p)
edit("Subjek Penelitian (Sensus Kelas): Seluruh siswa kelas XI TKJ 1", [("34 orang siswa", "39 orang siswa")])
rw("Berdasarkan kalkulasi kekuatan uji (power analysis) menggunakan perangkat lunak GPower",
   "Berdasarkan kalkulasi kekuatan uji (power analysis) untuk uji beda rata-rata berpasangan (paired t-test, dua arah) "
   "dengan ukuran sampel n = 39, taraf signifikansi α = 0,05, dan kekuatan statistik yang ditargetkan sebesar "
   "1 − β = 0,80, ukuran efek minimal yang dapat dideteksi secara andal oleh penelitian ini adalah d_z ≈ 0,46. Peneliti "
   "mencantumkan batas sensitivitas statistik ini agar pembaca mengetahui batas resolusi pengujian dan tidak mengklaim "
   "efek-efek kecil yang tidak terdeteksi.")
rw("Lembar Validasi Ahli Materi dan Butir Soal: Dinilai oleh dosen ahli kurikulum",
   "2. Lembar Validasi Ahli Materi dan Butir Soal: Dinilai oleh dosen ahli kurikulum pendidikan ilmu komputer/jaringan dan "
   "guru kejuruan senior untuk mengevaluasi kebenaran substansi konsep layanan VoIP, dekomposisi 9 KC dan 27 indikator, "
   "ketepatan level kognitif dan fase troubleshooting, serta kesahihan pedagogis bank 108 butir soal kuis adaptif dan "
   "tes troubleshooting VoIP (Lampiran 2).")
edit("Kuesioner System Usability Scale (SUS): Instrumen baku 10 butir", [("34 siswa", "39 siswa")])
rw("1. Bank Butir Soal Adaptif LogiTrace (180 Butir):", "1. Bank Butir Soal Adaptif LogiTrace (108 Butir):")
rw("Disusun mencakup 12 KC, di mana setiap KC memiliki minimal 5 butir",
   "Disusun mencakup 9 KC dan 27 indikator dengan 4 butir per indikator, sehingga setiap KC memiliki 12 butir (4 mudah, "
   "4 sedang, dan 4 sulit). Jumlah ini dihitung dari kebutuhan siswa (±10 butir per kunjungan Zona B dalam 4–5 "
   "pertemuan) ditambah cadangan untuk butir yang perlu direvisi atau diganti berdasarkan hasil telaah pakar (Aiken's V). "
   "Draf butir dibangkitkan dengan teknik Automated Item Generation (AIG) berbantuan model bahasa besar yang dikendalikan "
   "dokumen spesifikasi KC Lapisan 1 (Liang et al., 2023; Zhang et al., 2025), kemudian melalui pemeriksaan otomatis dan "
   "kurasi peneliti (Human-in-the-Loop Curation) sebelum diajukan ke panel ahli. Dilengkapi 6 butir kalibrasi terstandar "
   "(2 mudah, 2 sedang, 2 sulit dari 4 KC) yang diberi tanda is_calibration = true.")
rw("Terdiri atas paket instrumen paralel (Bentuk A untuk Pre-Test dan Bentuk B untuk Post-Test)",
   "Terdiri atas paket instrumen paralel Bentuk A (disajikan pada pre-test) dan Bentuk B (disajikan pada post-test) "
   "untuk seluruh 39 siswa secara tidak bersilang (KM-01). Setiap bentuk memuat 20 butir target pilihan ganda dua tingkat "
   "(two-tier multiple choice) yang mencakup 5 fase penalaran troubleshooting Jonassen (2006), masing-masing 4 butir, "
   "dalam konteks TP 2.3 layanan VoIP (Lampiran 4). Setiap pasangan butir A–B setara dalam fase, KC, indikator, level "
   "kognitif, dan tingkat kesulitan, tetapi berbeda konteks kasus; kesetaraannya ditelaah oleh penelaah pada lembar "
   "khusus Kesetaraan A–B. Penskoran menggunakan sistem bergradasi polikotomis tiga tingkat (polytomous graded scoring) "
   "mengadopsi kerangka kerja Treagust (1988) dan Azwar (2012):")
rw("Penerapan penskoran bergradasi ini menghasilkan rentang skor total 0 hingga 60 poin",
   "Penerapan penskoran bergradasi ini menghasilkan rentang skor total 0 hingga 40 poin (skor per fase 0 hingga 8 poin), "
   "sehingga memperluas varians data dan memperkuat fungsi diagnostik. Instrumen ini dilengkapi 4 butir kontrol NEDV "
   "(TP 2.4 dan TP 2.5 Jaringan Fiber Optik; versi A pada pre-test dan versi B pada post-test) dengan format dua tingkat "
   "dan penskoran setara (skor 0–2), sehingga total 24 butir per paket tes. Skor NEDV dianalisis terpisah sebagai "
   "variabel kontrol validitas internal dan tidak diakumulasikan ke skor penalaran troubleshooting. Durasi pengerjaan "
   "pre-test dan post-test (30–40 menit, usul 40 menit) disepakati bersama guru mitra.")
rw("Mengacu pada Shofiah et al. (2023) dan Azwar (2012), butir tes diuji coba secara empiris:",
   "Karena keterbatasan waktu sebelum intervensi (±12 Januari 2027), tidak dilakukan uji coba butir terpisah di kelas "
   "non-sampel (KM-02). Bukti validitas sebelum intervensi diperoleh melalui validitas isi oleh 2–3 penelaah (Aiken's V "
   "≥ 0,70; KM-03) dan telaah kesetaraan Bentuk A–B. Analisis butir empiris dijalankan hanya pada data pre-test Bentuk A "
   "(20 butir target, n = 39, skor polikotomis 0/1/2) menggunakan skrip analisis_butir_prepost.py yang dibekukan "
   "(di-commit dengan hash SHA-256 tercatat sebelum pre-test berlangsung; KM-07) agar keputusan gugur butir tidak "
   "dipengaruhi hasil post-test:")
rw("Validitas Butir: Rumus korelasi Pearson Product Moment",
   "• Validitas Butir & Aturan Gugur Beku (KM-02, KM-07): Dihitung korelasi butir-total terkoreksi (corrected item-total "
   "correlation) pada 20 butir target pre-test (4 butir NEDV dilaporkan deskriptif dan tidak pernah digugurkan). Butir "
   "target digugurkan dalam satu putaran bila korelasi butir-total terkoreksi negatif, atau < 0,10 dan penghapusannya "
   "menaikkan Cronbach's α (pembagi varians n − 1). Jawaban kosong karena waktu habis atau tes ditutup diberi skor 0; "
   "butir tanpa variasi ditandai tetapi tidak digugurkan; kesukaran rendah saja bukan alasan gugur karena pre-test "
   "dikerjakan sebelum materi diajarkan. Bila butir A-k gugur, pasangannya B-k ikut gugur dari skor pre-test maupun "
   "post-test. Batas maksimum 4 butir target gugur dengan minimal 3 butir tersisa pada setiap fase Jonassen; bila "
   "kandidat melampaui batas tersebut, seluruh butir dipertahankan dan dilaporkan sebagai keterbatasan. Statistik "
   "post-test tetap dihitung dan dilaporkan, tetapi tidak dipakai untuk menggugurkan butir.")
rw("• Reliabilitas Tes: Mengingat data respon bersifat polikotomis bergradasi",
   "• Reliabilitas Tes: Estimasi reliabilitas dihitung pada data pre-test (dan dilaporkan pula pada post-test) "
   "menggunakan Cronbach's Alpha (α) dengan target α ≥ 0,70 (batas penerimaan minimal 0,60 untuk tes penalaran dua "
   "tingkat; Azwar, 2012; Crocker & Algina, 1986). Bank 108 butir formatif dianalisis terpisah dari log interaksi "
   "LogiTrace setelah intervensi.")
rw("Tingkat Kesukaran & Daya Pembeda:",
   "• Tingkat Kesukaran & Daya Pembeda (Pelengkap): Dilaporkan indeks kesukaran p (rerata skor ÷ 2) dan daya pembeda D "
   "(selisih proporsi skor kelompok atas–bawah 27%; Ebel & Frisbie, 1991) sebagai informasi diagnostik pelengkap, tidak "
   "dipakai secara berdiri sendiri untuk menggugurkan butir.")
rw("Efektivitas Distraktor:",
   "• Efektivitas Distraktor (Pelengkap): Dilaporkan sebaran proporsi pemilih setiap opsi tingkat 1 dan alasan tingkat 2 "
   "pada pre-test; pengecoh yang dipilih kurang dari 5% siswa ditandai untuk evaluasi.")
rw("Sistem LogiTrace mencatat interaksi siswa ke dalam basis data PostgreSQL",
   "Sistem LogiTrace mencatat interaksi siswa ke dalam basis data SQLite (mode WAL dengan busy_timeout 30 detik agar "
   "tahan akses serentak 39 siswa) dengan aturan integritas append-only (tabel log tidak boleh diubah atau dihapus) "
   "untuk menjamin transparansi audit. Tabel inti meliputi: students (termasuk kolom consent_at dan consent_version), "
   "kc, items, interactions, mastery_snapshot, hint_events, focus_events, agent_logs, quiz_sessions, student_attempts, "
   "test_sessions, test_attempts, test_responses, sus_responses, dan angket_responses. Setiap baris interaksi juga "
   "menyimpan penanda tebakan cepat (is_rapid_guess), ambang waktunya, waktu respons yang diukur server, serta jumlah "
   "dan lama keluar aplikasi selama butir ditampilkan.")
rw("• Tujuan: Menguji akurasi pelabelan otomatis LLM pada Lapisan 2",
   "• Tujuan: Menguji validitas isi bank butir dan tes oleh panel ahli serta akurasi pelabelan otomatis pipeline RAG di muka (Lapisan 2) tanpa memerlukan data respons siswa.")
rw("Prosedur: Seluruh 180 butir soal dinilai secara independen",
   "• Prosedur: Panel terdiri atas 2–3 penelaah (guru TKJ mitra, satu dosen ahli, dan bila memungkinkan satu guru TKJ "
   "lain; KM-03) yang menilai kesesuaian indikator pada skala 1–4 serta memberi komentar kejelasan dan pengecoh untuk "
   "108 butir bank formatif, 40 butir target tes (Bentuk A dan B), dan 8 butir NEDV, ditambah penilaian kesetaraan "
   "pasangan A–B. Label konsensus pakar sekaligus menjadi rujukan pembanding untuk label hasil pipeline RAG di muka "
   "(labels_rag_voip.json).")
rw("• Metrik & Target: Kesepakatan antar-penilai antara label LLM dan label konsensus pakar",
   "• Metrik & Target: Validitas isi dihitung menggunakan Aiken's V = Σ(r − 1)/[n(c − 1)] (c = 4; Aiken, 1985) dengan "
   "target V ≥ 0,70 per butir (butir V < 0,70 direvisi sebelum 12 Januari; bila hanya 2 penelaah, V dilaporkan secara "
   "deskriptif). Kesepakatan antara label pipeline RAG dan label konsensus pakar dihitung menggunakan Cohen's Kappa (κ) "
   "dengan target κ ≥ 0,60; matriks konfusi disajikan untuk menganalisis misklasifikasi konsep.")
rw("Prosedur: Mengambil sampel acak berstrata sebanyak 30 petunjuk",
   "• Prosedur: Seluruh 324 petunjuk Sokratik (108 butir × 3 tingkat) yang dibangkitkan pipeline RAG di muka ditelaah "
   "oleh guru mitra (keputusan Setuju/Revisi/Tolak serta skor 1–4 pada empat dimensi: relevansi konsep, kesesuaian "
   "tingkat bantuan, ketiadaan kebocoran jawaban terutama kebocoran makna pada L2, dan kejelasan instruksi; petunjuk "
   "yang ditolak dibangkitkan ulang dan ditelaah kembali). Selain itu, subsampel berstrata dinilai oleh 2–3 penilai "
   "independen untuk mengukur konsistensi antar-penilai.")
rw("Prosedur: Pada setiap siswa, butir 1–6 dialokasikan khusus",
   "• Prosedur: Pada setiap siswa, butir 1–6 dialokasikan khusus sebagai fase kalibrasi cold-start. Evaluasi akurasi "
   "prediksi dilakukan pada butir ke-7 hingga butir ke-20 saja (paling banyak 14 × 39 = 546 prediksi); respons yang "
   "ditandai sebagai tebakan cepat dikecualikan.")
rw("3.5.4 Jalur E4", "3.5.4 Jalur E4 — Pengujian Reproduktifitas Pipeline RAG dan Efektivitas Pengaman (DeepSeek)", n=2)
rw("Tujuan: Menguji ketahanan, reproduktifitas, dan stabilitas inferensi model bahasa",
   "• Tujuan: Menguji reproduktifitas pipeline RAG di muka berbasis DeepSeek (deepseek-chat) dan efektivitas lapis "
   "pengaman (leakage guard serta PIIScrubber), menggantikan pengujian multi-penyedia real-time (KM-04).")
rw("Prosedur: Menjalankan inferensi pelabelan sebanyak 3 kali pengulangan",
   "• Prosedur: Menjalankan ulang pipeline RAG pada subsampel butir sebanyak 3 kali pengulangan pada temperature = 0 "
   "(target konsistensi ≥ 95% identik), menguji ketahanan terhadap dua variasi redaksi prompt, melaporkan tingkat "
   "penangkapan kebocoran harfiah oleh leakage guard (uji awal 24 November 2026: 3 dari 324 petunjuk ditolak guard) "
   "serta efektivitas penyensoran PIIScrubber.")
rw("Pengukuran Teknis: Latensi waktu pemrosesan diukur",
   "• Pengukuran Teknis: Karena intervensi berjalan pada mode pregenerated tanpa internet, latensi panggilan LLM "
   "real-time tidak lagi menjadi kriteria utama (latensi pembangkitan di muka DeepSeek tetap dilaporkan: uji 24 "
   "November 2026 p50 = 1,5 detik, p95 = 2,2 detik). Pengukuran teknis difokuskan pada latensi mesin deterministik L3 "
   "(< 10 ms), waktu saji dan ketersediaan petunjuk pregenerated (< 50 ms), serta kestabilan server lokal SQLite mode "
   "WAL pada beban serentak 39 siswa melalui AP khusus tanpa internet (uji beban awal: 0 galat, p95 kirim jawaban tes "
   "0,07 detik). Biaya pemakaian API DeepSeek untuk pembangkitan di muka dicatat secara transparan.")
edit("Pengukuran Usability: Dihitung rata-rata skor SUS dari 34 siswa", [("34 siswa", "39 siswa")])
for old, new in [("Dimensi 1: Controlling Variables", "Fase 1: Symptom Recognition"),
                 ("Dimensi 2: Proportional Reasoning", "Fase 2: Problem Space Construction"),
                 ("Dimensi 3: Combinatorial Reasoning", "Fase 3: Fault Hypothesis Generation"),
                 ("Dimensi 4: Probabilistic Reasoning", "Fase 4: Hypothesis Testing & Evaluation"),
                 ("Dimensi 5: Correlational Reasoning", "Fase 5: Corrective Action & Verification")]:
    rw(old, "▪ " + new)
edit("Mengingat kelima dimensi diukur pada 34 siswa yang sama",
     [("kelima dimensi diukur pada 34 siswa", "kelima fase diukur pada 39 siswa")])
edit("Guna menguji kontribusi spesifik komponen digital Web LogiTrace",
     [("seluruh 34 siswa", "seluruh 39 siswa"), ("N\\text-Gain TOLT siswa", "N-Gain siswa")])
p = d.one("Volume Latihan Mandiri: Jumlah total butir soal adaptif")
d.insert_after(p,
    "4. Keterlibatan yang Sah: Proporsi jawaban yang bukan tebakan cepat (response-time effort), dipakai sebagai kovariat "
    "agar volume latihan tidak terdistorsi oleh jawaban asal.")
rw("Verifikasi Kontrol NEDV: Menguji selisih skor pre-test dan post-test pada 6 butir",
   "• Verifikasi Kontrol NEDV: Menguji selisih skor pre-test dan post-test pada 4 butir kontrol NEDV (TP 2.4–2.5 Jaringan "
   "Fiber Optik) menggunakan uji beda berpasangan (paired t-test / Wilcoxon). Jika p > 0,05 (skor NEDV tidak meningkat "
   "signifikan), diperoleh bukti pendukung bahwa peningkatan skor pada materi target (TP 2.3 layanan VoIP) dipicu oleh "
   "ekosistem intervensi pembelajaran, bukan oleh efek pengujian berulang (testing effect) atau kematangan (maturation).")
edit("Untuk membuktikan bahwa sistem benar-benar beroperasi secara adaptif selama 4 sesi",
     [("selama 4 sesi implementasi", "selama 4–5 pertemuan implementasi")])
p = d.one("Verifikasi bahwa tepat 6 butir kalibrasi disajikan")
d.insert_after(p, "6. Proporsi respons yang menunjukkan usaha (RTE) dan frekuensi keluar aplikasi per pertemuan.")
rw("Informed Consent & Perizinan: Memperoleh izin resmi",
   "1. Perizinan & Persetujuan Partisipasi Elektronik (KM-06): Memperoleh izin resmi dari pihak manajemen SMKN 4 "
   "Bandung serta persetujuan partisipasi (assent) secara elektronik melalui halaman syarat dan ketentuan yang wajib "
   "dicentang siswa saat pertama kali masuk ke aplikasi LogiTrace. Halaman tersebut menjelaskan tujuan penelitian, data "
   "yang dicatat (kode anonim, jawaban, waktu respons, petunjuk, dan keluar aplikasi), pemrosesan teks butir oleh "
   "layanan DeepSeek tanpa data siswa, hak menolak atau mundur kapan saja tanpa konsekuensi nilai, serta kontak peneliti. "
   "Waktu dan versi persetujuan dicatat per siswa; siswa yang tidak menyetujui tetap mengikuti pembelajaran reguler "
   "dengan LKPD tanpa pencatatan data penelitian.")
rw("Kedaulatan dan Privasi Data (Protokol Pre-Flight Zero-PII Sanitization)",
   "2. Kedaulatan dan Privasi Data (Protokol Pre-Flight Zero-PII Sanitization): Seluruh data siswa (kode anonim, "
   "riwayat jawaban, waktu respons, dan persetujuan) disimpan secara eksklusif di basis data SQLite pada laptop peneliti "
   "dan tidak pernah dikirim ke layanan model bahasa. Pemrosesan oleh penyedia DeepSeek (deepseek-chat) hanya dilakukan "
   "di muka pada teks butir soal, KC, indikator, dan potongan basis pengetahuan (tanpa opsi jawaban, kunci, maupun data "
   "siswa) di server DeepSeek di luar Indonesia, dilengkapi modul PIIScrubber sebagai pengaman berlapis. Saat kelas "
   "berlangsung, aplikasi beroperasi sepenuhnya luring (< 50 ms) pada mode pregenerated melalui AP khusus tanpa internet.")
d.append(d.one("Etika Dasbor Guru: Dasbor guru hanya menampilkan visualisasi"),
         " Daftar \"menjawab terlalu cepat\" dan \"keluar dari LogiTrace\" bersifat deskriptif (jumlah dan lama), hanya "
         "mencatat fakta keluar-masuk aplikasi tanpa isi aktivitas siswa, dan diberitahukan kepada siswa sejak pertemuan pertama.")
rw("Peneliti menyatakan tujuh keterbatasan metodologis secara transparan:",
   "Peneliti menyatakan dua belas keterbatasan metodologis secara transparan:")
edit("Ukuran Bank Butir Soal: Bank butir terdiri atas 180 soal",
     [("terdiri atas 180 soal", "terdiri atas 108 soal (4 butir per indikator)")])
p = d.one("Retensi Memori Jangka Panjang: Pengukuran dampak belajar")
x = d.insert_after(p,
    "8. Keterbatasan Penanda Kualitas Data: Ambang tebakan cepat masih berbasis perkiraan kecepatan baca (bukan norma "
    "empiris), dan pencatatan keluar aplikasi tidak dapat membedakan layar yang terkunci dari perpindahan aplikasi, "
    "serta tidak mendeteksi perangkat kedua atau tampilan layar terbagi.")
x = d.insert_after(x,
    "9. Efek Kebaruan: Antusiasme siswa saat memegang alat baru, yang teramati pada observasi pendahuluan, dapat menurun "
    "antarpertemuan; perubahan keterlibatan dari pertemuan pertama ke terakhir dilaporkan dan dibahas.", like=x)
x = d.insert_after(x,
    "10. Perbedaan Kesukaran Antarbentuk Tes (Tidak Bersilang): Karena seluruh 39 siswa mengerjakan Bentuk A pada "
    "pre-test dan Bentuk B pada post-test (KM-01), perbedaan kesukaran antarbentuk berpotensi tercampur dengan perubahan "
    "skor; hal ini dikendalikan melalui pasangan butir paralel dan telaah kesetaraan oleh penelaah.", like=x)
x = d.insert_after(x,
    "11. Analisis Butir Tanpa Uji Coba Terpisah: Karena keterbatasan waktu sebelum intervensi 12 Januari 2027, analisis "
    "butir empiris dilakukan pada data pre-test (n = 39) tanpa uji coba awal di kelas non-sampel (KM-02); risiko bias "
    "analisis dikendalikan dengan membekukan skrip aturan gugur butir sebelum post-test.", like=x)
d.insert_after(x,
    "12. Persetujuan Partisipasi Elektronik pada Siswa di Bawah 18 Tahun: Persetujuan dikumpulkan secara elektronik dari "
    "siswa (usia ±17 tahun) tanpa formulir tertulis orang tua/wali (KM-06), sedangkan UU No. 27 Tahun 2022 tentang "
    "Pelindungan Data Pribadi memperlakukan orang di bawah 18 tahun sebagai anak yang memerlukan persetujuan orang "
    "tua/wali; risiko ini dicatat secara terbuka dan pemberitahuan orang tua (opt-out) melalui sekolah dapat ditambahkan "
    "bila dipersyaratkan.", like=x)

# Roadmap table (Tabel 3.1)
rw("Penulisan tuntas 12 dokumen KC",
   "Penulisan 9 dokumen KC, 1 graf dependensi DAG, kisi-kisi 27 indikator (level kognitif dan fase Jonassen), serta "
   "korpus basis pengetahuan 96 potongan dan bank petunjuk terkurasi.")
rw("Pembangkitan draf 180 butir kuis adaptif",
   "Pembangkitan draf 108 butir kuis adaptif kontekstual berbantuan AI berbasis dokumen L1, pemeriksaan otomatis dan "
   "kurasi peneliti (human-in-the-loop), serta penyusunan tes troubleshooting VoIP 20 butir dua tingkat (Bentuk A/B) "
   "dan 4 butir kontrol NEDV.")
rw("Pelabelan otomatis L2 via LLM lokal",
   "Pipeline RAG di muka (BM25 + DeepSeek) untuk 108 label dan 324 petunjuk; telaah 2–3 penelaah untuk Aiken's V "
   "(≥ 0,70), kesetaraan A–B, Cohen's κ (Jalur E1), serta telaah 324 petunjuk oleh guru (Jalur E2).")
rw("Uji Coba Terbatas (Kelompok Kecil)", "Gladi Teknis Laboratorium & Pembekuan Aturan Analisis")
rw("Uji coba pada 9–12 siswa (2 sesi)",
   "Gladi teknis jaringan AP khusus tanpa internet untuk 39 ponsel, uji beban basis data SQLite WAL, pencetakan 39 "
   "kartu login, serta pembekuan skrip analisis butir pre-test sebelum 12 Januari 2027 (tanpa uji coba butir terpisah).")
rw("Pelaksanaan 4 sesi pembelajaran tatap muka model Station Rotation pada 34 siswa",
   "Pelaksanaan 4–5 pertemuan tatap muka model Station Rotation pada 39 siswa kelas XI TKJ 1 SMKN 4 Bandung mulai "
   "±12 Januari 2027 (perkiraan ±1.500–2.300 interaksi log).")

# Diagram + LORI + materi rubric + lampiran 4/5
edit("RENCANA EVALUASI EMPIRIS (E1 HINGGA E6)",
     [("E1: Validitas Isi & Akurasi Pemetaan (180 butir, Cohen's κ ≥ 0,60, Aiken's V)",
       "E1: Validitas Isi & Pemetaan (108+48 butir, Aiken's V ≥ 0,70, Cohen's κ ≥ 0,60)"),
      ("E2: Mutu Petunjuk Sokratik RAG (30 sampel, 3 pakar, 4 dimensi, ICC ≥ 0,70)",
       "E2: Mutu Petunjuk RAG (324 petunjuk telaah guru + subsampel ICC ≥ 0,70)    "),
      ("E3: Akurasi Prediksi Pasca-Kalibrasi (476 prediksi vs 3 baseline tanpa-latih)",
       "E3: Akurasi Prediksi Pasca-Kalibrasi (maks. 546 prediksi vs 3 baseline)      "),
      ("E4: Reliabilitas Sistem LLM Lokal (Run consistency ≥ 95% pada T=0, 3B vs 7B)",
       "E4: Reproduktifitas Pipeline RAG DeepSeek (T=0, variasi prompt, guard)      "),
      ("E5: Kelayakan Teknis & Usability Pengguna (Latensi < 3s, Biaya 0, SUS ≥ 68)",
       "E5: Kelayakan Teknis & Usability (L3 < 10 ms, pregenerated < 50 ms, SUS ≥ 68)"),
      ("RM-ANOVA 5 Dimensi, NEDV",
       "RM-ANOVA 5 Fase, NEDV   ")])
edit("Kesesuaian butir kuis dengan Capaian Pembelajaran (CP) Fase F",
     [("indikator 5 dimensi Logical Thinking (TOLT)", "indikator kompetensi TP 2.3.1–2.3.6 serta ringkasan per KC di dasbor guru")])
edit("Kualitas estetika tata letak, keterbacaan tipografi teks",
     [("diagram topologi jaringan nirkabel", "potongan konfigurasi/pesan galat dan diagram layanan VoIP di layar ponsel")])
d.insert_row_after(d.one("Aksesibilitas (Accessibility)"), [
    "Ketergunaan Ulang (Reusability)",
    "Bank butir, KC, dan petunjuk dapat diganti untuk materi lain tanpa mengubah kode program; aplikasi dapat dipakai "
    "pada rombongan belajar lain dengan pengaturan sederhana."
])
rw("Substansi Materi Jaringan Nirkabel", "Substansi Materi Layanan VoIP")
rw("Akurasi konsep topologi Ad-Hoc vs Infrastruktur",
   "Akurasi konsep komponen dan protokol VoIP (SIP vs SCCP); kebenaran konfigurasi server softswitch (IP statis, DHCP, "
   "option 150, sip.conf, extensions.conf); kebenaran prosedur registrasi klien dan troubleshooting berlapis.")
d.insert_row_after(d.one("Substansi Materi Layanan VoIP"), [
    "Kesesuaian dengan CP/ATP Fase F",
    "Sembilan KC dan 27 indikator mencakup TP 2.3.1–2.3.6 serta sebaran level kognitif butir (C1–C5) sesuai rumusan TP."
])
rw("Keselarasan butir kuis dan butir tes dengan 5 fase kognitif",
   "Keselarasan butir tes dengan 5 fase kognitif penalaran troubleshooting Jonassen & Hung (2006) serta ketepatan "
   "4 butir kontrol NEDV (fiber optik) sebagai materi yang tidak diajarkan selama intervensi.")
rw("Ketepatan dekomposisi materi teknologi jaringan nirkabel ke dalam 12 KC",
   "Ketepatan dekomposisi materi layanan VoIP ke dalam 9 KC yang atomik dan 27 indikator serta kesahihan 13 relasi "
   "ketergantungan pada graf dependensi prasyarat (DAG).")
d.insert_row_after(d.one("Kualitas Soal & Rubrik Penskoran"), [
    "Petunjuk Bertahap",
    "Gradasi petunjuk tingkat 1–3 dari arahan umum ke langkah lebih rinci, ketiadaan kebocoran jawaban, dan kesesuaian "
    "bahasa bagi siswa SMK."
])
rw("Paket instrumen paralel (Bentuk A dan Bentuk B) masing-masing memuat 36 butir",
   "Paket instrumen paralel Bentuk A (pre-test) dan Bentuk B (post-test) disajikan secara tidak bersilang untuk seluruh "
   "39 siswa (KM-01). Masing-masing bentuk memuat 24 butir soal pilihan ganda beralasan dua tingkat (two-tier multiple "
   "choice), terdiri atas 20 butir materi target (5 fase Jonassen × 4 butir) dan 4 butir kontrol NEDV:")
rw("Skor Maksimal Total Tes Target (Butir 1–30)",
   "Skor Maksimal Total Tes Target (Butir 1–20) = 40 Poin (Skor per fase = 0 s.d. 8 poin).")
rw("Skor Butir NEDV (Butir 31–36", "Skor Butir NEDV (Butir 21–24, skor 0–2 per butir) dianalisis terpisah murni sebagai "
   "variabel kontrol validitas internal.")
T12 = [
 ("Mengidentifikasi indikator LED adapter/switch",
  "Membedakan klien tanpa IP, gagal terdaftar, dan terdaftar tetapi gagal menelepon; membaca kode balasan SIP dan gejala kualitas suara.",
  "1–6", "1–4", "A01–A06", "A01–A04", "B01–B06", "B01–B04"),
 ("Mengisolasi batas masalah (klien vs AP)",
  "Memetakan komponen yang menyimpan akun dan dial plan; membedakan SIP dan SCCP; menelusuri dampak perubahan alamat atau nama interface server.",
  "7–12", "5–8", "A07–A12", "A05–A08", "B07–B12", "B05–B08"),
 ("Merumuskan dugaan kausalitas penurunan RSSI",
  "Merumuskan dugaan penyebab: alamat SIP server lama, context tidak ada di dial plan, konfigurasi belum dimuat ulang, jalur penuh lalu lintas.",
  "13–18", "9–12", "A13–A18", "A09–A12", "B13–B18", "B09–B12"),
 ("Menguji ambang batas roaming pemancar",
  "Memilih pengamatan pembeda (sip show peers, dialplan show, syslog, sip set debug) dan menilai hasil WinMTR.",
  "19–24", "13–16", "A19–A24", "A13–A16", "B19–B24", "B13–B16"),
 ("Merancang alokasi kanal non-overlapping (1, 6, 11)",
  "Menentukan urutan verifikasi berlapis, urutan langkah penerapan konfigurasi, dan menilai mutu perbaikan.",
  "25–30", "17–20", "A25–A30", "A17–A20", "B25–B30", "B17–B20"),
]
for sub, new, n_old, n_new, a_old, a_new, b_old, b_new in T12:
    rw(sub, new)
for cell_old, cell_new in [("TP 2.2 (Perawatan & Perbaikan)", "TP 2.3.6 (Troubleshooting VoIP)"),
                           ("TP 2.1 (Instalasi Nirkabel)", "TP 2.3.3–2.3.5 (Server & Klien)"),
                           ("TP 2.1 & 2.2", "TP 2.3.2–2.3.6")]:
    for p in [p for p in d.paras() if d.text(p) == cell_old]:
        d.rewrite(p, cell_new)
for old, new in [("A01–A06", "A01–A04"), ("B01–B06", "B01–B04"), ("A07–A12", "A05–A08"), ("B07–B12", "B05–B08"),
                 ("A13–A18", "A09–A12"), ("B13–B18", "B09–B12"), ("A19–A24", "A13–A16"), ("B19–B24", "B13–B16"),
                 ("A25–A30", "A17–A20"), ("B25–B30", "B17–B20"), ("1–6", "1–4"), ("7–12", "5–8"), ("13–18", "9–12"),
                 ("19–24", "13–16"), ("25–30", "17–20")]:
    for p in [p for p in d.paras() if d.text(p) == old]:
        d.rewrite(p, new)
for p in [p for p in d.paras() if d.text(p) == "12"]:
    d.rewrite(p, "8")
d.delete_row(d.one("Layanan Voice over IP (VoIP): Menganalisis parameter codec audio"))
rw("Jaringan dan Perbaikan Fiber Optik: Menganalisis redaman sambungan fusion splicer",
   "Jaringan dan Perbaikan Fiber Optik: jenis kabel untuk jarak jauh, prinsip pemantulan internal total, persiapan fusion "
   "splicing, dan pembacaan OTDR (4 butir kontrol efek tes; materi tidak diajarkan selama intervensi VoIP).")
for old, new in [("C03–C06", "C01–C04"), ("33–36", "21–24")]:
    for p in [p for p in d.paras() if d.text(p) == old]:
        d.rewrite(p, new)

KC_JSON = """{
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
  "fase_jonassen_dominan": ["FAULT_HYPOTHESIS_GENERATION", "CORRECTIVE_ACTION_VERIFICATION"]
}"""
rw('"kc_id": "WLAN_ROAMING_PROB"', KC_JSON)

# ===================== DAFTAR PUSTAKA (alphabetical insertion)
start = d.find("DAFTAR PUSTAKA", 2)[1]
paras = d.paras()
i0 = paras.index(start)
lamp = [p for p in paras[i0:] if d.text(p).strip() == "LAMPIRAN"][0]
refs = [p for p in paras[i0 + 1:paras.index(lamp)] if d.text(p).strip()]
NEW_REFS = [
 "Anderson, L. W., & Krathwohl, D. R. (Eds.). (2001). A taxonomy for learning, teaching, and assessing: A revision of Bloom's taxonomy of educational objectives. Longman.",
 "Crocker, L., & Algina, J. (1986). Introduction to classical and modern test theory. Holt, Rinehart and Winston.",
 "Ebel, R. L., & Frisbie, D. A. (1991). Essentials of educational measurement (5th ed.). Prentice Hall.",
 "International Telecommunication Union. (2003). ITU-T Recommendation G.114: One-way transmission time. ITU.",
 "Jonassen, D. H., & Hung, W. (2006). Learning to troubleshoot: A new theory-based design architecture. Educational Psychology Review, 18(1), 77–114.",
 "Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W., Rocktäschel, T., Riedel, S., & Kiela, D. (2020). Retrieval-augmented generation for knowledge-intensive NLP tasks. Advances in Neural Information Processing Systems, 33, 9459–9474.",
 "Nelson-Le Gall, S. (1981). Help-seeking: An understudied problem-solving skill in children. Developmental Review, 1(3), 224–246.",
 "Republik Indonesia. (2022). Undang-Undang Republik Indonesia Nomor 27 Tahun 2022 tentang Pelindungan Data Pribadi. Lembaran Negara RI Tahun 2022, No. 196. Sekretariat Negara.",
 "Robertson, S., & Zaragoza, H. (2009). The probabilistic relevance framework: BM25 and beyond. Foundations and Trends in Information Retrieval, 3(4), 333–389.",
 "Rosenberg, J., Schulzrinne, H., Camarillo, G., Johnston, A., Peterson, J., Sparks, R., Handley, M., & Schooler, E. (2002). SIP: Session Initiation Protocol (RFC 3261). Internet Engineering Task Force.",
 "Treagust, D. F. (1988). Development and use of diagnostic tests to evaluate students' misconceptions in science. International Journal of Science Education, 10(2), 159–169.",
 "Van Meggelen, J., Madsen, L., & Smith, J. (2007). Asterisk: The future of telephony (2nd ed.). O'Reilly Media.",
 "Wise, S. L., & Kong, X. (2005). Response time effort: A new measure of examinee motivation in computer-based tests. Applied Measurement in Education, 18(2), 163–183.",
]
for ref in NEW_REFS:
    key = ref.lower()
    nxt = next((p for p in refs if d.text(p).strip().lower() > key), None)
    if nxt is not None:
        d.insert_before(nxt, ref)
    else:
        d.insert_after(refs[-1], ref)

d.save()
print("ops:", len(d.log), "| paragraph fallbacks (formatting inside these paragraphs flattened):", len(fallbacks))
for f in fallbacks:
    print("  -", f)
