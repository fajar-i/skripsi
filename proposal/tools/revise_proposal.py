"""Tracked-change revision of proposal Bab 1-3: intervention material wireless -> VoIP (TP 2.3)."""
import sys
sys.path.insert(0, sys.argv[2])
from tracked import Doc

d = Doc(sys.argv[1], "Claude (revisi VoIP)", "2026-11-19T00:00:00Z")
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
     [("lokal yang dibekukan (frozen)", "yang dibekukan (frozen) dan diakses melalui gateway 9router"),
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
     [("LLM lokal membaca", "LLM membaca"), ("dimensi_tolt", "indikator_id, level_bloom, fase_jonassen")])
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
   "Dokumen 9 KC, 27 indikator dengan level kognitif, dan 5 butir soal termirip (embedding).")
rw("Menghasilkan struktur JSON usulan KC, TOLT, dan kesulitan",
   "Menghasilkan struktur JSON usulan KC, indikator, level kognitif, dan kesulitan untuk antrean tinjauan guru.")
edit("Matriks agregat penguasaan 12 KC", [("12 KC", "9 KC")])

# Station Rotation
edit("Alokasi waktu per sesi pembelajaran (standar 90 menit)",
     [("(standar 90 menit)", "(3 JP atau ±135 menit, mengikuti modul ajar VoIP)")])
rw("Fase Pembuka & Diagnostik Awal (10 Menit)",
   "1. Fase Pembuka (10 Menit): Apersepsi, tujuan, dan titik cek praktik hari itu. Pada pertemuan pertama, guru "
   "mencontohkan tangga bantuan dan siswa mengerjakan pre-test (30 menit); pada pertemuan terakhir, pertemuan ditutup "
   "dengan post-test.")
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
   "• Basis Data: SQLite berkas lokal di laptop peneliti dengan migrasi aditif; tabel log interaksi bersifat append-only.")
rw("Arsitektur Model Bahasa (Hybrid Multi-Provider dengan Zero-PII Defense-in-Depth)",
   "• Arsitektur Model Bahasa (Gateway 9router dengan Zero-PII Defense-in-Depth): Backend LogiTrace memakai modul klien "
   "aman (SecureLLMClient) yang memanggil model bahasa melalui gateway 9router yang kompatibel dengan API OpenAI "
   "(model yang diuji: ag/gemini-3.8-flash-low) dengan tenggat keras 3,0 detik. Uji awal menunjukkan median latensi "
   "sekitar 4,6 detik, sehingga petunjuk terkurasi (per indikator dan per butir) disiapkan sebagai jalur cadangan yang "
   "selalu tersedia (< 50 ms). Untuk mematuhi UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi (UU PDP), modul "
   "pembersih data pribadi pra-kirim (Pre-Flight Zero-PII Sanitizer) menyensor identitas siswa (nama, NISN, NIK, nomor "
   "kontak, dan ID siswa) secara deterministik di laptop peneliti sebelum kueri dikirim. Payload yang keluar hanya berisi "
   "teks materi kejuruan; basis data, riwayat respons, dan identitas siswa tersimpan di laptop peneliti.")
edit("Penentuan subjek penelitian menggunakan teknik Purposive Sampling",
     [("dan tingkat kesulitan belajar materi jaringan nirkabel tertinggi", "dan rekomendasi guru"), ("dengan 34 siswa", "dengan 39 siswa")])
edit("Pengukuran konstruk Logical Thinking menggunakan instrumen tes objektif",
     [("berbasis TOLT (Tobin & Capie, 1981)", "berbasis lima fase troubleshooting Jonassen dan Hung (2006)"),
      ("pada tes 10 butir", "pada tes 20 butir")])
rw("Melalui penskoran bergradasi ini, skor maksimal instrumen 10 butir",
   "Melalui penskoran bergradasi ini, skor maksimal 20 butir target adalah 40 poin, dan skor per fase troubleshooting "
   "(4 butir) berada pada rentang 0 hingga 8 poin. Validitas isi instrumen diverifikasi oleh panel ahli (expert "
   "judgment, Sari et al., 2021). Karakteristik psikometrik butir tes diuji coba secara empiris menggunakan pendekatan "
   "Teori Tes Klasik (Classical Test Theory / CTT) merujuk pada Shofiah et al. (2023) dan Azwar (2012):")
edit("Uji Prasyarat: Uji Normalitas menggunakan uji Shapiro-Wilk", [("N = 34", "N = 39")])
edit("Uji Keseimbangan Antar-Dimensi (Repeated Measures ANOVA",
     [("kelima dimensi penalaran TOLT", "kelima fase troubleshooting Jonassen"), ("n = 34", "n = 39")])

# ===================== BAB III
edit("Analysis: Mendiagnosis kesenjangan evaluasi kejuruan",
     [("mendekomposisi silabus kurikulum jaringan nirkabel ke dalam 12 Knowledge Components (KC)",
       "mendekomposisi TP 2.3 layanan VoIP ke dalam 9 Knowledge Components (KC), 27 indikator kompetensi,")])
edit("Development: Mengembangkan kode perangkat lunak",
     [("(FastAPI, Vue/React, PostgreSQL, Redis,", "(FastAPI, antarmuka web mobile-first, SQLite,"),
      ("bank butir 180 soal", "bank butir 108 soal")])
edit("Evaluation: Melaksanakan evaluasi formatif dan sumatif komprehensif",
     [("antar-dimensi TOLT", "antar-fase troubleshooting Jonassen")])
d.append(d.one("Tahap ini mencakup telaah kritis hasil Tinjauan Sistematis"),
         " Studi pendahuluan dilengkapi observasi kelas pada 18 November 2026 (pola pencarian bantuan siswa) serta telaah "
         "jobsheet VoIP yang dipakai sekolah untuk menentukan cakupan materi intervensi.")
edit("Analisis Kebutuhan Instruksional: Mengonfirmasi kendala rasio lab 1:2",
     [("serta tingginya tingkat remedial formatif siswa kelas XI TKJ 1 pada materi jaringan nirkabel",
       "serta kesulitan belajar praktik jaringan kelas XI TKJ 1 yang dilaporkan guru")])
rw("Analisis Kurikulum & Dekomposisi Pengetahuan: Mendekomposisi materi",
   "2. Analisis Kurikulum & Dekomposisi Pengetahuan: Mendekomposisi TP 2.3 layanan VoIP ke dalam 9 KC, 27 indikator "
   "kompetensi, dan graf dependensi prasyarat (DAG), dengan merujuk Capaian Pembelajaran, ATP guru, dan jobsheet praktik.")
rw("Analisis Karakteristik Kognitif: Mengidentifikasi defisit penalaran formal",
   "3. Analisis Karakteristik Kognitif dan Perilaku Belajar: Mengidentifikasi kesulitan penalaran diagnosis siswa, "
   "khususnya pada fase konstruksi ruang masalah dan pengujian hipotesis (memisahkan gangguan jaringan, registrasi, dan "
   "panggilan), serta pola pencarian bantuan yang langsung bergantung pada guru.")
rw("Perancangan Arsitektur L1 (Basis Pengetahuan): Menulis 12 dokumen KC",
   "1. Perancangan Arsitektur L1 (Basis Pengetahuan): Menulis 9 dokumen KC, 1 graf dependensi DAG, kisi-kisi 27 "
   "indikator dengan level kognitif Bloom revisi dan fase Jonassen, serta bank petunjuk terkurasi per indikator dan per "
   "butir, mengadopsi struktur pakar Nkambou et al. (2023).")
p = d.one("Merancang protokol 6 butir kalibrasi cold-start")
d.insert_after(p,
    "▪ Merancang penjagaan kualitas data respons: penanda tebakan cepat berbasis response-time effort (Wise & Kong, "
    "2005) dan pencatatan keluar aplikasi, keduanya tidak mengubah estimasi penguasaan tetapi ditampilkan pada dasbor guru.")
rw("Perancangan Desain Instruksional: Menyusun RPP / Modul Ajar",
   "4. Perancangan Desain Instruksional: Menyusun Modul Ajar VoIP (TP 2.3) model Station Rotation dua zona yang "
   "menerapkan strategi Device-Purpose Split, dilengkapi tangga bantuan, titik cek praktik, kartu gejala → cek, dan "
   "slip bantuan.")
rw("Rekayasa Perangkat Lunak: Mengembangkan antarmuka web responsif",
   "1. Rekayasa Perangkat Lunak: Mengembangkan antarmuka web responsif, API backend (FastAPI), basis data SQLite, serta "
   "modul klien model bahasa aman (SecureLLMClient) melalui gateway 9router dengan tenggat 3 detik, sensor data pribadi "
   "pra-kirim (PIIScrubber), dan cadangan bank petunjuk terkurasi (< 50 ms).")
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
edit("Sesi Orientasi & Pre-Test", [("(TOLT-Jaringan Bentuk A)", "(tes troubleshooting VoIP Bentuk A atau B secara bersilang)")])
edit("Pelaksanaan Sesi Intervensi: Melaksanakan 4 sesi",
     [("4 sesi pembelajaran tatap muka (@ 90 menit) materi teknologi jaringan nirkabel",
       "4–5 pertemuan tatap muka (@ 3 JP) materi layanan VoIP pada Januari 2027")])
edit("Sesi Post-Test & Pengisian SUS", [("(TOLT-Jaringan Bentuk B paralel)", "(bentuk paralel yang belum dikerjakan siswa)")])
rw("Untuk memitigasi ancaman terhadap validitas internal (internal validity)",
   "Untuk memitigasi ancaman terhadap validitas internal (internal validity) dan bias perancu (confounding bias) karena "
   "ketiadaan kelompok kontrol luar, penelitian ini menerapkan enam mekanisme kontrol:")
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
   "pertemuan) ditambah cadangan untuk butir yang gugur setelah uji coba. Draf butir dibangkitkan dengan teknik "
   "Automated Item Generation (AIG) berbantuan model bahasa besar yang dikendalikan dokumen spesifikasi KC Lapisan 1 "
   "(Liang et al., 2023; Zhang et al., 2025), kemudian melalui pemeriksaan otomatis dan kurasi peneliti "
   "(Human-in-the-Loop Curation) sebelum diajukan ke panel ahli. Dilengkapi 6 butir kalibrasi terstandar (2 mudah, 2 "
   "sedang, 2 sulit dari 4 KC) yang diberi tanda is_calibration = true.")
rw("Terdiri atas paket instrumen paralel (Bentuk A untuk Pre-Test dan Bentuk B untuk Post-Test)",
   "Terdiri atas paket instrumen paralel Bentuk A dan Bentuk B yang dibagikan bersilang (separuh kelas mengerjakan A "
   "sebagai pre-test dan B sebagai post-test, separuh lainnya sebaliknya). Setiap bentuk memuat 20 butir target pilihan "
   "ganda dua tingkat (two-tier multiple choice) yang mencakup 5 fase penalaran troubleshooting Jonassen (2006), "
   "masing-masing 4 butir, dalam konteks TP 2.3 layanan VoIP (Lampiran 4). Setiap pasangan butir A–B setara dalam fase, "
   "KC, indikator, level kognitif, dan tingkat kesulitan, tetapi berbeda konteks kasus. Penskoran menggunakan sistem "
   "bergradasi polikotomis tiga tingkat (polytomous graded scoring) mengadopsi kerangka kerja Treagust (1988) dan Azwar (2012):")
rw("Penerapan penskoran bergradasi ini menghasilkan rentang skor total 0 hingga 60 poin",
   "Penerapan penskoran bergradasi ini menghasilkan rentang skor total 0 hingga 40 poin (skor per fase 0 hingga 8 poin), "
   "sehingga memperluas varians data dan memperkuat fungsi diagnostik. Instrumen ini dilengkapi 4 butir kontrol NEDV "
   "(TP 2.4 dan TP 2.5 Jaringan Fiber Optik) dengan format dua tingkat dan penskoran setara (skor 0–2), sehingga total "
   "24 butir per paket tes. Skor NEDV dianalisis terpisah sebagai variabel kontrol validitas internal dan tidak "
   "diakumulasikan ke skor penalaran troubleshooting. Dengan 24 butir dua tingkat, alokasi waktu pre-test dan post-test "
   "perlu ditinjau (30–40 menit).")
rw("Sistem LogiTrace mencatat interaksi siswa ke dalam basis data PostgreSQL",
   "Sistem LogiTrace mencatat interaksi siswa ke dalam basis data SQLite dengan aturan integritas append-only (tabel "
   "interaksi tidak boleh diubah atau dihapus) untuk menjamin transparansi data audit. Tabel inti meliputi: students, kc, "
   "items, interactions, mastery_snapshot, hint_events, focus_events, agent_logs, quiz_sessions, dan student_attempts. "
   "Setiap baris interaksi juga menyimpan penanda tebakan cepat (is_rapid_guess), ambang waktunya, waktu respons yang "
   "diukur server, serta jumlah dan lama keluar aplikasi selama butir ditampilkan.")
rw("Prosedur: Seluruh 180 butir soal dinilai secara independen",
   "• Prosedur: Seluruh 108 butir soal dinilai secara independen oleh panel ahli yang melibatkan dosen ahli pendidikan "
   "ilmu komputer dan guru TKJ senior untuk menentukan label konsensus KC, indikator, level kognitif, dan fase Jonassen.")
rw("Prosedur: Pada setiap siswa, butir 1–6 dialokasikan khusus",
   "• Prosedur: Pada setiap siswa, butir 1–6 dialokasikan khusus sebagai fase kalibrasi cold-start. Evaluasi akurasi "
   "prediksi dilakukan pada butir ke-7 hingga butir ke-20 saja (paling banyak 14 × 39 = 546 prediksi); respons yang "
   "ditandai sebagai tebakan cepat dikecualikan.")
rw("3.5.4 Jalur E4", "3.5.4 Jalur E4 — Pengujian Reliabilitas dan Stabilitas Model Bahasa (Gateway 9router)", n=2)
rw("Tujuan: Menguji ketahanan, reproduktifitas, dan stabilitas inferensi model bahasa",
   "• Tujuan: Menguji ketahanan, reproduktifitas, dan stabilitas inferensi model bahasa melalui modul klien aman "
   "(SecureLLMClient) dan gateway 9router.")
rw("Prosedur: Menjalankan inferensi pelabelan sebanyak 3 kali pengulangan",
   "• Prosedur: Menjalankan inferensi pelabelan sebanyak 3 kali pengulangan pada temperature = 0 (target konsistensi "
   "≥ 95% identik), menguji ketahanan terhadap dua variasi redaksi prompt, menguji efektivitas penyensoran PIIScrubber, "
   "serta mengukur latensi dan kepatuhan tenggat 3 detik pada beban konkuren 1–17 permintaan.")
rw("Pengukuran Teknis: Latensi waktu pemrosesan diukur",
   "• Pengukuran Teknis: Latensi diukur pada persentil ke-50 (p50) dan ke-95 (p95) untuk inferensi aturan (< 10 ms) dan "
   "pemanggilan agen RAG (tenggat 3,0 detik). Uji awal pada gateway 9router menunjukkan median sekitar 4,6 detik, "
   "sehingga sistem menguji ketahanan arsitektur cadangan (graceful fallback): bila terjadi gangguan jaringan, batas "
   "kuota, atau tenggat terlampaui, respons dialihkan dalam < 50 ms ke bank petunjuk terkurasi agar alur rotasi kelas "
   "tidak terputus. Biaya dan pemakaian kuota model dicatat secara transparan.")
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
edit("Informed Consent & Perizinan: Memperoleh izin resmi", [("seluruh 34 siswa", "seluruh 39 siswa")])
rw("Kedaulatan dan Privasi Data (Protokol Pre-Flight Zero-PII Sanitization)",
   "2. Kedaulatan dan Privasi Data (Protokol Pre-Flight Zero-PII Sanitization): Seluruh data sensitif siswa (nama asli, "
   "NISN, NIK, nomor telepon, dan identitas rombel) disimpan secara eksklusif di basis data SQLite pada laptop peneliti. "
   "Ketika sistem memanggil model bahasa melalui gateway 9router, modul PIIScrubber menyensor entitas identitas pribadi "
   "secara lokal (pre-flight redaction) sebelum transmisi HTTPS terenkripsi dilakukan, sehingga data yang dikirim hanya "
   "berupa teks materi kejuruan tanpa metadata personal. Cadangan bank petunjuk terkurasi berjalan sepenuhnya luring "
   "(< 50 ms). Dengan demikian, kepatuhan terhadap UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi (UU PDP) tetap terjaga.")
d.append(d.one("Etika Dasbor Guru: Dasbor guru hanya menampilkan visualisasi"),
         " Daftar \"menjawab terlalu cepat\" dan \"keluar dari LogiTrace\" bersifat deskriptif (jumlah dan lama), hanya "
         "mencatat fakta keluar-masuk aplikasi tanpa isi aktivitas siswa, dan diberitahukan kepada siswa sejak pertemuan pertama.")
rw("Peneliti menyatakan tujuh keterbatasan metodologis secara transparan:",
   "Peneliti menyatakan sembilan keterbatasan metodologis secara transparan:")
edit("Ukuran Bank Butir Soal: Bank butir terdiri atas 180 soal",
     [("terdiri atas 180 soal", "terdiri atas 108 soal (4 butir per indikator)")])
p = d.one("Retensi Memori Jangka Panjang: Pengukuran dampak belajar")
x = d.insert_after(p,
    "8. Keterbatasan Penanda Kualitas Data: Ambang tebakan cepat masih berbasis panjang teks (belum normatif dari data "
    "uji coba), dan pencatatan keluar aplikasi tidak dapat membedakan layar yang terkunci dari perpindahan aplikasi, "
    "serta tidak mendeteksi perangkat kedua atau tampilan layar terbagi.")
d.insert_after(x,
    "9. Efek Kebaruan: Antusiasme siswa saat memegang alat baru, yang teramati pada observasi pendahuluan, dapat menurun "
    "antarpertemuan; perubahan keterlibatan dari pertemuan pertama ke terakhir dilaporkan dan dibahas.", like=x)

# Roadmap table (Tabel 3.1)
rw("Penulisan tuntas 12 dokumen KC",
   "Penulisan 9 dokumen KC, 1 graf dependensi DAG, kisi-kisi 27 indikator (level kognitif dan fase Jonassen), serta bank "
   "petunjuk terkurasi per indikator dan per butir.")
rw("Pembangkitan draf 180 butir kuis adaptif",
   "Pembangkitan draf 108 butir kuis adaptif kontekstual berbantuan AI berbasis dokumen L1, pemeriksaan otomatis dan "
   "kurasi peneliti (human-in-the-loop), serta penyusunan tes troubleshooting VoIP 20 butir dua tingkat (Bentuk A/B) "
   "dan 4 butir kontrol NEDV.")
edit("Pelabelan otomatis L2 via LLM lokal", [("via LLM lokal", "via LLM")])
rw("Pelaksanaan 4 sesi pembelajaran tatap muka model Station Rotation pada 34 siswa",
   "Pelaksanaan 4–5 pertemuan tatap muka model Station Rotation pada 39 siswa kelas XI TKJ 1 SMKN 4 Bandung pada "
   "Januari 2027 (perkiraan ±1.500–2.300 interaksi log).")

# Diagram + LORI + materi rubric + lampiran 4/5
edit("RENCANA EVALUASI EMPIRIS (E1 HINGGA E6)", [("(180 butir,", "(108 butir,")])
edit("Kesesuaian butir kuis dengan Capaian Pembelajaran (CP) Fase F",
     [("indikator 5 dimensi Logical Thinking (TOLT)", "indikator kompetensi TP 2.3 serta level kognitif")])
edit("Kualitas estetika tata letak, keterbacaan tipografi teks",
     [("diagram topologi jaringan nirkabel", "diagram topologi layanan VoIP")])
rw("Substansi Materi Jaringan Nirkabel", "Substansi Materi Layanan VoIP")
rw("Akurasi konsep topologi Ad-Hoc vs Infrastruktur",
   "Akurasi konsep komponen dan protokol VoIP (SIP vs SCCP); kebenaran konfigurasi server softswitch (DHCP, sip.conf, "
   "extensions.conf); kebenaran prosedur registrasi klien dan uji panggilan.")
rw("Keselarasan butir kuis dan butir tes dengan 5 fase kognitif",
   "Keselarasan butir kuis dan butir tes dengan 5 fase kognitif penalaran troubleshooting Jonassen (2006) (Symptom "
   "Recognition, Problem Space Construction, Fault Hypothesis Generation, Hypothesis Testing & Evaluation, Corrective "
   "Action & Verification).")
rw("Ketepatan dekomposisi materi teknologi jaringan nirkabel ke dalam 12 KC",
   "Ketepatan dekomposisi materi layanan VoIP ke dalam 9 KC dan 27 indikator serta kesahihan relasi ketergantungan pada "
   "graf dependensi prasyarat (DAG).")
rw("Paket instrumen paralel (Bentuk A dan Bentuk B) masing-masing memuat 36 butir",
   "Paket instrumen paralel (Bentuk A dan Bentuk B) masing-masing memuat 24 butir soal pilihan ganda beralasan dua "
   "tingkat (two-tier multiple choice), terdiri atas 20 butir materi target (5 fase Jonassen × 4 butir) dan 4 butir "
   "kontrol NEDV:")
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
 "International Telecommunication Union. (2003). ITU-T Recommendation G.114: One-way transmission time. ITU.",
 "Jonassen, D. H., & Hung, W. (2006). Learning to troubleshoot: A new theory-based design architecture. Educational Psychology Review, 18(1), 77–114.",
 "Nelson-Le Gall, S. (1981). Help-seeking: An understudied problem-solving skill in children. Developmental Review, 1(3), 224–246.",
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
