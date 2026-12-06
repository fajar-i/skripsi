"""
LogiTrace: non-test research instruments (WP10).

Builds, in docs/instrumen_nontes/:
  lembar_validasi_ahli_media_lori.xlsx   LORI 2.0 (9 dimensions) + logical-reasoning support, scale 1-4
  lembar_validasi_ahli_materi_voip.xlsx  subject-matter validation, VoIP version of proposal Lampiran 2
  lembar_observasi_keterlaksanaan.docx   implementation checklist + observer tally (modul ajar Lampiran 7)
  pedoman_wawancara_guru.docx            semi-structured teacher interview guide

tools/rekap_validasi_ahli.py reads the filled validation sheets back (mean, percentage, category, Aiken's V).

Usage (from apps/logitrace):
    python tools/build_instrumen_nontes.py [--penelaah V1 V2]
"""

import argparse
import json
import os

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
VOIP = os.path.join(ROOT, "data", "voip")
OUT = os.path.join(ROOT, "docs", "instrumen_nontes")
VERSION = "v1-2026-12"

SCORE_COL = "Skor (1-4)"
SHEET = "Penilaian"
VERDICTS = ["Layak digunakan tanpa revisi", "Layak digunakan dengan revisi", "Tidak layak digunakan"]
SCALE = [
    (4, "Sangat baik", "Indikator terpenuhi sepenuhnya; tidak perlu perbaikan."),
    (3, "Baik", "Indikator terpenuhi; ada perbaikan kecil."),
    (2, "Kurang", "Indikator baru terpenuhi sebagian; perlu perbaikan berarti."),
    (1, "Tidak baik", "Indikator tidak terpenuhi."),
]

# --------------------------------------------------------------------------- content ------
MEDIA = [  # (aspect, [indicators]) — LORI 2.0 (Leacock & Nesbit, 2007) adapted to LogiTrace
    ("Kualitas Konten (Content Quality)", [
        "Materi VoIP pada butir dan petunjuk benar dan bebas miskonsepsi teknis.",
        "Butir disajikan secara kontekstual (pesan galat, potongan konfigurasi, status perangkat), bukan definisi lepas.",
        "Petunjuk bertahap (tingkat 1-3) membantu berpikir tanpa membocorkan kunci jawaban.",
    ]),
    ("Keselarasan Tujuan (Learning Goal Alignment)", [
        "Butir latihan dan tes sesuai dengan TP 2.3.1-2.3.6 dan indikator yang dituju.",
        "Ringkasan di dasbor guru (per KC/topik) sesuai dengan tujuan pembelajaran.",
    ]),
    ("Umpan Balik dan Adaptasi (Feedback & Adaptation)", [
        "Umpan balik setelah menjawab jelas dan membantu siswa memahami kesalahannya.",
        "Tingkat kesulitan butir berikutnya terasa menyesuaikan kemampuan siswa (tidak terlalu mudah atau terlalu sulit).",
        "Jawaban yang terlalu cepat untuk dibaca ditandai dan dilaporkan kepada guru.",
    ]),
    ("Motivasi (Motivation)", [
        "Tampilan dan alur latihan mendorong siswa mencoba sendiri sebelum meminta petunjuk.",
        "Informasi kemajuan (progres, ringkasan akhir sesi) mendorong siswa menyelesaikan latihan.",
    ]),
    ("Desain Presentasi (Presentation Design)", [
        "Tata letak dan ukuran huruf terbaca dengan nyaman di layar ponsel.",
        "Warna, ikon, dan istilah konsisten di seluruh halaman siswa dan guru.",
        "Teks soal yang memuat potongan konfigurasi atau pesan galat tampil jelas.",
    ]),
    ("Kemudahan Interaksi (Interaction Usability)", [
        "Alur masuk, persetujuan, latihan, tes, dan angket mudah diikuti tanpa penjelasan panjang.",
        "Tombol dan pilihan jawaban mudah ditekan dan segera merespons.",
        "Pesan galat dan petunjuk penggunaan jelas (mis. kode kelas salah, waktu tes habis).",
    ]),
    ("Aksesibilitas (Accessibility)", [
        "Berjalan di peramban ponsel umum (Android/iOS) tanpa memasang aplikasi.",
        "Halaman dimuat cepat di jaringan kelas tanpa internet dan tidak memakai kuota data siswa.",
    ]),
    ("Ketergunaan Ulang (Reusability)", [
        "Bank butir, KC, dan petunjuk dapat diganti untuk materi lain tanpa mengubah program.",
        "Aplikasi dapat dipakai pada kelas atau rombel lain dengan pengaturan sederhana.",
    ]),
    ("Kepatuhan Standar (Standards Compliance)", [
        "Antarmuka web berjalan konsisten di peramban modern dan mengikuti standar HTML/CSS.",
        "Data siswa anonim, ada persetujuan partisipasi, dan data siswa tidak dikirim ke layanan AI.",
        "Aplikasi tetap stabil ketika seluruh kelas mengakses bersamaan.",
    ]),
    ("Dukungan Penalaran Logis (dasbor guru)", [
        "Dasbor menunjukkan secara langsung siswa yang perlu dibantu dan topik yang belum dikuasai.",
        "Daftar tebakan cepat dan keluar aplikasi membantu guru menilai kesungguhan siswa.",
        "Ringkasan kelas membantu guru menentukan tindak lanjut (pembahasan ulang, tutor sebaya).",
    ]),
]

MATERI = [  # VoIP version of proposal Lampiran 2
    ("Substansi Materi Layanan VoIP", [
        "Konsep dan komponen (server softswitch/IP-PBX, IP phone, softphone, ATA) serta perbedaan SIP dan SCCP disajikan dengan benar.",
        "Materi penyiapan server (IP statis, DHCP, option 150), extension, dial plan, dan registrasi klien Asterisk benar.",
        "Prosedur troubleshooting berlapis (jaringan → registrasi → panggilan) dan kualitas layanan suara disajikan dengan benar.",
    ]),
    ("Kesesuaian dengan CP/ATP Fase F", [
        "Sembilan KC dan 27 indikator mencakup TP 2.3.1-2.3.6.",
        "Sebaran level kognitif butir (C1-C5) sesuai dengan rumusan TP.",
    ]),
    ("Taksonomi Knowledge Component (KC) dan Prasyarat", [
        "Sembilan KC bersifat atomik dan tidak saling tumpang tindih (lihat lembar Daftar KC).",
        "Relasi prasyarat antar-KC (13 sisi) masuk akal sebagai urutan belajar.",
        "Indikator pada setiap KC mewakili kemampuan yang diharapkan pada KC tersebut.",
    ]),
    ("Konstruksi Fase Troubleshooting (Jonassen & Hung, 2006)", [
        "Butir tes mewakili lima fase: pengenalan gejala, konstruksi ruang masalah, perumusan hipotesis, pengujian hipotesis, serta tindakan korektif dan verifikasi.",
        "Butir kontrol NEDV (fiber optik) tepat sebagai materi yang tidak diajarkan selama intervensi.",
    ]),
    ("Kualitas Soal dan Rubrik Penskoran", [
        "Rumusan butir dua tingkat (jawaban dan alasan) jelas dan tidak bermakna ganda.",
        "Kunci jawaban tepat dan pengecoh masuk akal.",
        "Rubrik skor 2/1/0 objektif dan mudah diterapkan.",
    ]),
    ("Petunjuk Bertahap", [
        "Petunjuk tingkat 1-3 bergradasi dari arahan umum ke langkah yang lebih rinci.",
        "Petunjuk tidak membocorkan jawaban dan memakai bahasa yang sesuai untuk siswa SMK.",
    ]),
    ("Integrasi Model Station Rotation", [
        "Pembagian Zona A (praktik mandiri di PC) dan Zona B (asesmen adaptif di ponsel) logis untuk satu ruang lab.",
        "Kegiatan Zona B menyiapkan atau memperkuat praktik di Zona A pada pertemuan yang sama.",
    ]),
]

OBSERVASI = [  # (tahap, aspek, berlaku_untuk)
    ("Pendahuluan", "Guru membuka pelajaran, presensi, menyampaikan tujuan dan titik cek hari ini.", "semua"),
    ("Pendahuluan", "Guru memberi apersepsi atau pertanyaan pemantik.", "semua"),
    ("Pendahuluan", "Guru mencontohkan atau mengingatkan tangga bantuan (kartu gejala → petunjuk → teman → slip).", "semua"),
    ("Tes", "Guru membuka tes dari dasbor dan membagikan kode tes.", "P1, P4/P5"),
    ("Tes", "Tes dikerjakan mandiri tanpa bantuan; data seluler ponsel dimatikan.", "P1, P4/P5"),
    ("Rotasi", "Kelas dibagi dua kelompok sesuai daftar K1/K2 dan menempati zona masing-masing.", "semua"),
    ("Rotasi", "Zona A: siswa mengerjakan LKPD praktik secara mandiri di PC (1 siswa 1 PC).", "semua"),
    ("Rotasi", "Zona B: siswa mengerjakan butir adaptif LogiTrace di ponsel masing-masing.", "semua"),
    ("Rotasi", "Zona B: siswa mengerjakan anotasi konfigurasi/kartu gejala dan rencana titik cek.", "semua"),
    ("Rotasi", "Guru memantau dasbor dan mendatangi siswa yang muncul di panel \"Bantu sekarang\".", "semua"),
    ("Rotasi", "Guru menanggapi slip bantuan siswa di Zona A.", "semua"),
    ("Rotasi", "Timer rotasi dipakai; pergantian zona selesai dalam ± 5 menit.", "semua"),
    ("Rotasi", "Kedua kelompok sempat bekerja di kedua zona.", "semua"),
    ("Penutup", "Guru merangkum dari dasbor (topik yang perlu dibahas ulang) dan meluruskan miskonsepsi.", "semua"),
    ("Penutup", "Refleksi dan/atau penetapan pasangan tutor sebaya.", "semua"),
    ("Penutup", "Siswa mengisi angket SUS di LogiTrace setelah tes akhir.", "pertemuan tes akhir"),
]

WAWANCARA = [  # (topik, pertanyaan, [penggalian])
    ("Kepraktisan dasbor", "Bagaimana pengalaman Bapak/Ibu memakai dasbor LogiTrace selama rotasi berlangsung?",
     ["Bagian mana yang paling sering dilihat: \"Bantu sekarang\", topik yang perlu dibahas ulang, atau detail per siswa?",
      "Kapan dasbor dilihat: terus-menerus, saat pergantian zona, atau di akhir pelajaran?"]),
    ("Ketepatan informasi", "Menurut pengamatan Bapak/Ibu, apakah siswa yang ditampilkan perlu dibantu memang sesuai dengan keadaan di kelas?",
     ["Adakah contoh siswa yang ditampilkan tetapi ternyata tidak kesulitan, atau sebaliknya?",
      "Apakah topik yang ditandai perlu dibahas ulang cocok dengan kesalahan yang terlihat di Zona A?"]),
    ("Beban kerja", "Dibandingkan pembelajaran praktik biasa, bagaimana beban Bapak/Ibu mengelola dua zona sekaligus memantau dasbor?",
     ["Bagian mana yang menambah beban dan bagian mana yang meringankan?",
      "Apakah panggilan siswa ke guru berubah dibandingkan sebelumnya?"]),
    ("Tebakan cepat dan keluar aplikasi", "Apakah daftar \"menjawab terlalu cepat\" dan \"keluar aplikasi\" berguna bagi Bapak/Ibu?",
     ["Tindakan apa yang Bapak/Ibu ambil ketika nama siswa muncul di daftar itu?",
      "Apakah ada siswa yang menurut Bapak/Ibu ditandai secara tidak adil?"]),
    ("Petunjuk bertahap", "Bagaimana kualitas petunjuk yang diterima siswa, menurut pengamatan atau cerita siswa?",
     ["Adakah petunjuk yang terlalu umum, menyesatkan, atau membocorkan jawaban?",
      "Apakah siswa memakai petunjuk sebelum bertanya kepada guru atau teman?"]),
    ("Pelaksanaan rotasi", "Bagaimana jalannya pembagian Zona A dan Zona B, termasuk durasi tiap rotasi?",
     ["Apakah kegiatan di Zona B membantu siswa ketika berpraktik di Zona A?",
      "Apa yang perlu diubah dari pembagian waktu atau kegiatan di tiap zona?"]),
    ("Kemandirian siswa", "Apakah Bapak/Ibu melihat perubahan cara siswa mencari bantuan selama empat/lima pertemuan?",
     ["Apakah tangga bantuan dan slip dipakai siswa?",
      "Siswa seperti apa yang paling terbantu dan yang paling tidak terbantu?"]),
    ("Tes dan kendala teknis", "Kendala apa yang muncul saat tes awal/akhir dan saat memakai jaringan kelas?",
     ["Bagaimana siswa menanggapi tes di ponsel tanpa umpan balik?",
      "Kendala perangkat, jaringan, atau login apa yang paling mengganggu?"]),
    ("Keberlanjutan", "Apakah Bapak/Ibu akan memakai LogiTrace atau pola rotasi ini lagi pada materi lain? Apa yang perlu diubah lebih dulu?",
     ["Dukungan apa yang dibutuhkan agar dapat dipakai tanpa peneliti?"]),
]

# ------------------------------------------------------------------------------ xlsx ------
HEAD_FILL = PatternFill("solid", fgColor="1F4E78")
HEAD_FONT = Font(bold=True, color="FFFFFF")
FILL_IN = PatternFill("solid", fgColor="FFF2CC")
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(horizontal="center", vertical="top", wrap_text=True)


def _petunjuk(wb, title, subject, reviewer_code, extra):
    ws = wb.active
    ws.title = "Petunjuk"
    for col, w in zip("ABC", (28, 24, 100)):
        ws.column_dimensions[col].width = w
    rows = [
        [title], [f"Versi lembar: {VERSION}. Objek: {subject}."], [],
        ["Identitas validator"], ["Kode validator", reviewer_code], ["Nama dan gelar", ""],
        ["Bidang keahlian / jabatan", ""], ["Instansi", ""], ["Tanggal", ""], [],
        ["Cara mengisi"],
        ["", f"Isi sel berwarna kuning. Beri satu skor 1-4 untuk setiap indikator pada lembar \"{SHEET}\", "
             "tuliskan catatan atau saran bila skor 1-2, lalu isi lembar \"Kesimpulan\"."],
        *[["", e] for e in extra], [],
        ["Skala", "Kategori", "Keterangan"], *[[s, k, d] for s, k, d in SCALE], [],
        ["Pengolahan", "", "Rerata skor per aspek dan keseluruhan dikonversi ke persentase (rerata ÷ 4 × 100 %) dan "
                           "dikategorikan dengan interval sama lebar: 81,25-100 % sangat layak; 62,5-81,25 % layak; "
                           "43,75-62,5 % kurang layak; 25-43,75 % tidak layak. Kesepakatan antarvalidator dilaporkan "
                           "dengan Aiken's V."],
        ["Kerahasiaan", "", "Nama validator hanya dipakai untuk lampiran skripsi dan tidak dipublikasikan bersama data."],
    ]
    for r in rows:
        ws.append(r)
    for row in ws.iter_rows():
        for cell in row:
            cell.alignment = WRAP
    ws["A1"].font = Font(bold=True, size=14)
    for r in range(5, 10):
        ws.cell(row=r, column=1).font = Font(bold=True)
        ws.cell(row=r, column=2).fill = FILL_IN
        ws.cell(row=r, column=2).border = BORDER
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
    for r in (4, 11):
        ws.cell(row=r, column=1).font = Font(bold=True, size=12)
    head = 13 + len(extra)
    for c in range(1, 4):
        cell = ws.cell(row=head, column=c)
        cell.font, cell.fill = HEAD_FONT, HEAD_FILL


def _penilaian(wb, aspects):
    ws = wb.create_sheet(SHEET)
    headers = ["No", "Aspek", "Indikator", SCORE_COL, "Catatan / saran"]
    ws.append(headers)
    for c in ws[1]:
        c.font, c.fill, c.alignment, c.border = HEAD_FONT, HEAD_FILL, CENTER, BORDER
    n = 0
    for aspect, indicators in aspects:
        for ind in indicators:
            n += 1
            ws.append([n, aspect, ind, None, None])
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for cell in row:
            cell.border = BORDER
            cell.alignment = CENTER if cell.column in (1, 4) else WRAP
            if cell.column in (4, 5):
                cell.fill = FILL_IN
    for i, w in enumerate((5, 32, 70, 11, 40), start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    dv = DataValidation(type="whole", operator="between", formula1="1", formula2="4", allow_blank=True,
                        showErrorMessage=True, errorTitle="Skor 1-4", error="Isi dengan angka 1, 2, 3, atau 4.")
    dv.add(f"D2:D{ws.max_row}")
    ws.add_data_validation(dv)
    ws.freeze_panes = "C2"

    ks = wb.create_sheet("Kesimpulan")
    ks.column_dimensions["A"].width = 30
    ks.column_dimensions["B"].width = 90
    ks.append(["Kesimpulan validator", None])
    ks.append(["Saran perbaikan umum", None])
    for r in (1, 2):
        ks.cell(row=r, column=1).font = Font(bold=True)
        ks.cell(row=r, column=2).fill = FILL_IN
        ks.cell(row=r, column=2).border = BORDER
        ks.cell(row=r, column=2).alignment = WRAP
    ks.row_dimensions[2].height = 120
    dv = DataValidation(type="list", formula1='"' + ",".join(VERDICTS) + '"', allow_blank=True)
    dv.add("B1")
    ks.add_data_validation(dv)
    ks.append([])
    ks.append(["Pilihan kesimpulan:", "; ".join(VERDICTS)])


def build_xlsx(path, title, subject, aspects, reviewer_code="", extra=(), extra_sheet=None):
    wb = Workbook()
    _petunjuk(wb, title, subject, reviewer_code, list(extra))
    _penilaian(wb, aspects)
    if extra_sheet:
        extra_sheet(wb)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    wb.save(path)
    return path


def daftar_kc_sheet(wb):
    kcs = json.load(open(os.path.join(VOIP, "kcs_voip.json"), encoding="utf-8"))
    dag = json.load(open(os.path.join(VOIP, "dag_voip.json"), encoding="utf-8"))["edges"]
    ind = json.load(open(os.path.join(VOIP, "indikator_voip.json"), encoding="utf-8"))
    name = {k["id"]: f'{k["kode"]} {k["name"]}' for k in kcs}
    ws = wb.create_sheet("Daftar KC")
    ws.append(["Kode", "Knowledge Component", "Cakupan", "TP", "Prasyarat", "Indikator"])
    for c in ws[1]:
        c.font, c.fill = HEAD_FONT, HEAD_FILL
    for k in kcs:
        pre = [name[e["from"]] for e in dag if e["to"] == k["id"]]
        inds = [f'{i["id"]}: {i["rumusan"]}' for i in ind["indikator"] if i["kc_id"] == k["id"]]
        ws.append([k["kode"], k["name"], k.get("description", ""), k["tujuan_pembelajaran"],
                   "; ".join(pre) or "—", "\n".join(inds)])
    for i, w in enumerate((7, 30, 50, 10, 34, 80), start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = WRAP
    ws.append([])
    ws.append(["TP", "Rumusan"])
    for tp, text in ind["tujuan_pembelajaran"].items():
        ws.append([tp, text])


# ------------------------------------------------------------------------------ docx ------
def _doc(landscape=False):
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(12)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    sec = doc.sections[0]
    if landscape:
        sec.orientation = WD_ORIENT.LANDSCAPE
        sec.page_width, sec.page_height = sec.page_height, sec.page_width
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Cm(2.0))
    return doc


def _lines(doc, n, height_cm=0.9):
    """Ruled writing space: a one-column table whose rows are the lines."""
    t = doc.add_table(rows=n, cols=1)
    t.style = "Table Grid"
    for row in t.rows:
        row.height = Cm(height_cm)
        _no_split(row)
    return t


def _no_split(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:cantSplit")
    el.set(qn("w:val"), "true")
    trPr.append(el)


def _para(doc, text, bold=False, size=None, align=WD_ALIGN_PARAGRAPH.JUSTIFY, italic=False, after=6):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold, run.italic = bold, italic
    if size:
        run.font.size = Pt(size)
    p.alignment = align
    p.paragraph_format.space_after = Pt(after)
    return p


def _heading(doc, text, size=12):
    return _para(doc, text, bold=True, size=size, align=WD_ALIGN_PARAGRAPH.LEFT, after=4)


def _table(doc, headers, rows, widths, font=10, header_fill="D9E2F3"):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = ""
        r = cell.paragraphs[0].add_run(h)
        r.bold, r.font.size = True, Pt(font)
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:fill"), header_fill)
        cell._tc.get_or_add_tcPr().append(shd)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            cells[i].paragraphs[0].add_run(str(v)).font.size = Pt(font)
    for row in t.rows:
        _no_split(row)
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)
    return t


def build_observasi(path):
    doc = _doc(landscape=True)
    _para(doc, "LEMBAR OBSERVASI KETERLAKSANAAN PEMBELAJARAN STATION ROTATION BERBANTUAN LOGITRACE",
          bold=True, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
    _para(doc, f"Materi Layanan VoIP (TP 2.3) · XI TKJ 1 SMKN 4 Bandung · versi {VERSION}",
          align=WD_ALIGN_PARAGRAPH.CENTER, size=11)
    _table(doc, ["Pertemuan ke-", "Tanggal", "Observer", "Guru", "Siswa hadir", "Kelompok mulai di Zona A"],
           [["", "", "", "", "", "K1 / K2"]], [3.5, 3.5, 5, 5, 3, 5.7], font=10)
    _heading(doc, "A. Keterlaksanaan sintaks")
    _para(doc, "Beri tanda pada kolom Ya (terlaksana penuh), Sebagian, atau Tidak. Tulis TB pada kolom Catatan bila aspek "
               "tidak berlaku untuk pertemuan ini. Skor: Ya = 2, Sebagian = 1, Tidak = 0. Persentase keterlaksanaan = "
               "jumlah skor ÷ (2 × jumlah aspek yang berlaku) × 100 %.", size=11)
    _table(doc, ["No", "Tahap", "Aspek yang diamati", "Berlaku", "Ya", "Sebagian", "Tidak", "Catatan"],
           [[i, t, a, b, "", "", "", ""] for i, (t, a, b) in enumerate(OBSERVASI, start=1)],
           [0.9, 2.3, 12.8, 2.4, 1.1, 1.7, 1.3, 3.2])
    _para(doc, "")
    _para(doc, "Jumlah skor: ………   Aspek berlaku: ………   Keterlaksanaan: ……… %", size=11)

    doc.add_page_break()
    _heading(doc, "B. Tally observer (modul ajar Lampiran 7)")
    _para(doc, "Isi dengan turus (||||). Definisi: (1) panggilan ke guru = siswa memanggil atau mendatangi guru untuk "
               "meminta bantuan; (2) dengan slip = panggilan disertai slip bantuan; (3) jawaban ada di LKPD/kartu = "
               "menurut observer, jawaban atas pertanyaan itu sudah tersedia di LKPD atau kartu gejala; (4) tidak bekerja "
               "> 5 menit = siswa tidak melakukan kegiatan belajar lebih dari 5 menit berturut-turut (hitung per siswa, "
               "sekali per rotasi).", size=11)
    _table(doc, ["Rotasi", "Zona", "Panggilan ke guru", "…dengan slip", "…jawaban ada di LKPD/kartu",
                 "Siswa tidak bekerja > 5 menit", "Catatan"],
           [[r, z, "", "", "", "", ""] for r in (1, 2) for z in ("A", "B")],
           [1.6, 1.4, 4.2, 3.2, 4.2, 4.2, 6.2], font=11)
    _para(doc, "")
    _heading(doc, "C. Kendala teknis")
    _para(doc, "Jaringan/AP, server, ponsel, login, PC lab, VM, atau perangkat VoIP (tulis waktu kejadian dan dampaknya):",
          size=11)
    _lines(doc, 4)

    doc.add_page_break()
    _heading(doc, "D. Catatan refleksivitas observer")
    _para(doc, "Ditulis terpisah dari data pengamatan dan tidak diolah sebagai data. Catat ekspektasi, reaksi pribadi, "
               "atau penilaian yang muncul selama mengamati, agar bias pengamat dapat dibahas secara terbuka.", size=11,
          italic=True)
    _lines(doc, 9)
    _para(doc, "")
    _para(doc, "Observer,\n\n\n(…………………………………)", align=WD_ALIGN_PARAGRAPH.RIGHT, size=11)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    doc.save(path)
    return path


def build_wawancara(path):
    doc = _doc()
    _para(doc, "PEDOMAN WAWANCARA SEMI-TERSTRUKTUR GURU", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER)
    _para(doc, f"Kepraktisan LogiTrace dan Pembelajaran Station Rotation · Layanan VoIP · versi {VERSION}",
          align=WD_ALIGN_PARAGRAPH.CENTER, size=11)
    _table(doc, ["Narasumber (kode)", "Tanggal", "Waktu", "Pewawancara"], [["G…", "", "", ""]], [4, 4, 4, 4], font=11)
    _para(doc, "")
    _heading(doc, "A. Pelaksanaan")
    for line in [
        "Wawancara dilakukan setelah pertemuan terakhir, ± 20-30 menit, di luar jam mengajar.",
        "Sebelum mulai, pewawancara menjelaskan tujuan (memperoleh pandangan guru tentang kepraktisan LogiTrace dan "
        "pembelajaran rotasi), meminta izin merekam suara, dan menyampaikan bahwa narasumber dapat menolak menjawab atau "
        "menghentikan wawancara kapan saja.",
        "Identitas narasumber disamarkan dengan kode (G1, G2, …) dalam transkrip dan laporan.",
        "Pertanyaan inti diajukan berurutan; pertanyaan penggalian dipakai bila jawaban masih umum. Pewawancara tidak "
        "menilai atau mengarahkan jawaban.",
    ]:
        p = _para(doc, line)
        p.style = doc.styles["List Bullet"]
    _heading(doc, "B. Pertanyaan")
    for n, (topic, q, probes) in enumerate(WAWANCARA, start=1):
        _para(doc, f"{n}. {topic}", bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, after=2)
        _para(doc, q, after=2)
        for pr in probes:
            p = _para(doc, f"Penggalian: {pr}", italic=True, size=11, after=2)
            p.paragraph_format.left_indent = Cm(0.8)
        _para(doc, "Catatan jawaban:", size=11, after=2)
        _lines(doc, 2, 0.8)
        _para(doc, "", after=2)
    _heading(doc, "C. Penutup")
    _para(doc, "Pewawancara merangkum poin utama, menanyakan apakah ada hal lain yang ingin disampaikan, lalu berterima "
               "kasih. Rekaman ditranskripsikan dan diberi kode tema (kepraktisan dasbor, beban kerja, mutu petunjuk, "
               "pelaksanaan rotasi, kemandirian siswa, kendala teknis, keberlanjutan).")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    doc.save(path)
    return path


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--penelaah", nargs="*", default=[], help="validator codes, e.g. V1 V2")
    ap.add_argument("--out-dir", default=OUT)
    args = ap.parse_args(argv)
    media_extra = ["Ahli media mencoba aplikasi sebagai siswa (ponsel) dan sebagai guru (dasbor) sebelum menilai. "
                   "Akun uji dan alamat diberikan peneliti.",
                   "Aspek diadaptasi dari Learning Object Review Instrument (LORI) 2.0 (Leacock & Nesbit, 2007) "
                   "ditambah aspek dukungan penalaran logis pada dasbor guru."]
    materi_extra = ["Bahan yang ditelaah: modul ajar VoIP, daftar KC dan prasyarat (lembar \"Daftar KC\"), contoh butir "
                    "latihan dan tes, serta contoh petunjuk bertahap. Penilaian per butir soal dilakukan terpisah pada "
                    "lembar validasi isi (Aiken's V)."]
    outs = []
    for code in [""] + args.penelaah:
        suffix = f"_{code}" if code else ""
        sub = "" if not code else "validasi"
        outs.append(build_xlsx(os.path.join(args.out_dir, sub, f"lembar_validasi_ahli_media_lori{suffix}.xlsx"),
                               "Lembar Validasi Ahli Media — LogiTrace", "aplikasi LogiTrace (halaman siswa dan dasbor guru)",
                               MEDIA, code, media_extra))
        outs.append(build_xlsx(os.path.join(args.out_dir, sub, f"lembar_validasi_ahli_materi_voip{suffix}.xlsx"),
                               "Lembar Validasi Ahli Materi — Layanan VoIP", "materi, KC, butir, dan petunjuk LogiTrace",
                               MATERI, code, materi_extra, extra_sheet=daftar_kc_sheet))
    outs.append(build_observasi(os.path.join(args.out_dir, "lembar_observasi_keterlaksanaan.docx")))
    outs.append(build_wawancara(os.path.join(args.out_dir, "pedoman_wawancara_guru.docx")))
    for p in outs:
        print("Saved", p)


if __name__ == "__main__":
    main()
