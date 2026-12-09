"""
Generator Modul Ajar VoIP v2 (.docx) beridentitas resmi SMKN 4 Bandung & UPI
Mengaitkan TP 2.3.1-2.3.6, 9 KC (V01-V09), 27 Indikator, Bloom (C1-C5),
dan 5 Fase Penalaran Troubleshooting Jonassen & Hung (2006) sesuai Skripsi.
Output: modul_ajar/Modul_Ajar_VoIP_TP2.3_v2.docx
"""

import os
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(HERE)
OUT_DOCX = os.path.join(BASE_DIR, "Modul_Ajar_VoIP_TP2.3_v2.docx")
ASSETS_DIR = os.path.join(HERE, "assets")
LOGO_SMKN4 = os.path.join(ASSETS_DIR, "logo_smkn4.png")
LOGO_UPI = os.path.join(ASSETS_DIR, "logo_upi_white.png")

NAVY = "1B365D"
TEAL = "0F766E"
ICE_BG = "F0F5FA"
TEAL_BG = "ECFDF5"
AMBER_BG = "FFFBEB"
AMBER_BORDER = "D97706"
BORDER_GRAY = "CBD5E1"
WHITE = "FFFFFF"

RGB_NAVY = RGBColor(0x1B, 0x36, 0x5D)
RGB_TEAL = RGBColor(0x0F, 0x76, 0x6E)
RGB_DARK = RGBColor(0x1E, 0x29, 0x3B)
RGB_MUTED = RGBColor(0x64, 0x74, 0x8B)
RGB_AMBER = RGBColor(0x92, 0x40, 0x0E)
RGB_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RGB_TEAL_LIGHT = RGBColor(0x99, 0xF6, 0xE4)

FONT_BODY = "Calibri"
FONT_CODE = "Consolas"


def set_cell_shading(cell, fill_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=65, bottom=65, left=105, right=105):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("start", left), ("bottom", bottom), ("end", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color=BORDER_GRAY, sz="4", val="single"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:start w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:end w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tbl_look = tblPr.find(qn("w:tblLook"))
    if tbl_look is not None:
        tbl_look.addprevious(borders)
    else:
        tblPr.append(borders)


def set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for edge, spec in [("top", top), ("start", left), ("bottom", bottom), ("end", right)]:
        el = OxmlElement(f"w:{edge}")
        if spec:
            val, sz, color = spec
            el.set(qn("w:val"), val)
            el.set(qn("w:sz"), str(sz))
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), color)
        else:
            el.set(qn("w:val"), "none")
        tcBorders.append(el)
    tcPr.append(tcBorders)


def set_row_cant_split(row):
    row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))


def set_row_header(row):
    row._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))


def add_page_number_field(run):
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def init_doc():
    doc = Document()
    sec = doc.sections[0]
    sec.orientation = WD_ORIENT.PORTRAIT
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(1.6)
    sec.bottom_margin = Cm(1.6)
    sec.left_margin = Cm(1.8)
    sec.right_margin = Cm(1.8)
    sec.different_first_page_header_footer = True

    zoom = doc.settings.element.find(qn("w:zoom"))
    if zoom is not None and not zoom.get(qn("w:percent")):
        zoom.set(qn("w:percent"), "100")

    style = doc.styles["Normal"]
    style.font.name = FONT_BODY
    style.font.size = Pt(10.0)
    style.font.color.rgb = RGB_DARK
    style.paragraph_format.space_after = Pt(3.5)
    style.paragraph_format.line_spacing = 1.15

    hdr = sec.header.paragraphs[0]
    hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    rh = hdr.add_run("SMKN 4 Bandung · XI TKJ 1 (TA 2026/2027) | Modul Ajar v2 — Layanan VoIP (TP 2.3)")
    rh.font.size = Pt(8.5)
    rh.font.color.rgb = RGB_MUTED

    ftr = sec.footer.paragraphs[0]
    ftr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    rf = ftr.add_run("Perangkat Pembelajaran Skripsi LogiTrace · Halaman ")
    rf.font.size = Pt(8.5)
    rf.font.color.rgb = RGB_MUTED
    rp = ftr.add_run()
    rp.font.size = Pt(8.5)
    rp.font.color.rgb = RGB_MUTED
    add_page_number_field(rp)
    return doc


def add_banner(doc):
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color=NAVY, sz="4", val="none")
    tbl.autofit = False
    row = tbl.rows[0]
    set_row_cant_split(row)

    c0, c1 = row.cells[0], row.cells[1]
    c0.width, c1.width = Cm(12.8), Cm(4.6)
    set_cell_borders(c0, bottom=("single", 18, TEAL))
    set_cell_shading(c0, NAVY)
    set_cell_margins(c0, top=125, bottom=125, left=160, right=90)
    c0.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    p0 = c0.paragraphs[0]
    p0.paragraph_format.space_after = Pt(2)
    r0 = p0.add_run("MODUL AJAR KURIKULUM MERDEKA (DRAF v2) · ELEMEN 1 FASE F")
    r0.font.size = Pt(8.2)
    r0.font.bold = True
    r0.font.color.rgb = RGB_TEAL_LIGHT

    p1 = c0.add_paragraph()
    p1.paragraph_format.space_after = Pt(2)
    r1 = p1.add_run("Layanan Voice over Internet Protocol (VoIP) — TP 2.3")
    r1.font.size = Pt(14.5)
    r1.font.bold = True
    r1.font.color.rgb = RGB_WHITE

    p2 = c0.add_paragraph()
    p2.paragraph_format.space_after = Pt(0)
    r2 = p2.add_run("Station Rotation (Device-Purpose Split) · Penalaran Troubleshooting Jonassen & Hung (2006) + LogiTrace")
    r2.font.size = Pt(8.8)
    r2.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)

    set_cell_borders(c1, bottom=("single", 18, TEAL))
    set_cell_shading(c1, NAVY)
    set_cell_margins(c1, top=90, bottom=90, left=60, right=130)
    c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    pl = c1.paragraphs[0]
    pl.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    pl.paragraph_format.space_after = Pt(2)
    if os.path.exists(LOGO_SMKN4):
        pl.add_run().add_picture(LOGO_SMKN4, height=Cm(0.92))
    pl.add_run("  ")
    if os.path.exists(LOGO_UPI):
        pl.add_run().add_picture(LOGO_UPI, height=Cm(0.88))
    po = c1.add_paragraph()
    po.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    po.paragraph_format.space_after = Pt(0)
    ro = po.add_run("SMKN 4 Bandung · UPI | TA 2026/2027")
    ro.font.size = Pt(7.6)
    ro.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(3)


def h1(doc, text):
    p = doc.add_paragraph()
    pPr = p._p.get_or_add_pPr()
    pPr.append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="10" w:space="2" w:color="{NAVY}"/></w:pBdr>'))
    p.paragraph_format.space_before = Pt(9)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.size = Pt(12.2)
    r.font.bold = True
    r.font.color.rgb = RGB_NAVY


def h2(doc, text):
    p = doc.add_paragraph()
    pPr = p._p.get_or_add_pPr()
    pPr.append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="2" w:color="{TEAL}"/></w:pBdr>'))
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.size = Pt(10.8)
    r.font.bold = True
    r.font.color.rgb = RGB_TEAL


def h3(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.size = Pt(10.0)
    r.font.bold = True
    r.font.color.rgb = RGB_NAVY


def add_callout(doc, title, lines, bg=AMBER_BG, border=AMBER_BORDER, title_rgb=RGB_AMBER):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    row = tbl.rows[0]
    set_row_cant_split(row)
    cell = row.cells[0]
    cell.width = Cm(17.4)
    set_cell_borders(cell, left=("single", 18, border))
    set_cell_shading(cell, bg)
    set_cell_margins(cell, top=65, bottom=65, left=115, right=110)

    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    rt = p.add_run(title)
    rt.font.bold = True
    rt.font.size = Pt(9.2)
    rt.font.color.rgb = title_rgb

    for idx, line in enumerate(lines):
        pl = cell.add_paragraph()
        pl.paragraph_format.space_after = Pt(1 if idx < len(lines) - 1 else 0)
        rl = pl.add_run(line)
        rl.font.size = Pt(8.9)
        rl.font.color.rgb = RGB_DARK

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(3)


def add_table(doc, headers, rows, widths, center_cols=(), bold_cols=(), code_cols=(), font_sz=8.6):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color=BORDER_GRAY, sz="4")
    tbl.autofit = False

    hdr = tbl.rows[0]
    set_row_header(hdr)
    set_row_cant_split(hdr)
    for j, h in enumerate(headers):
        c = hdr.cells[j]
        c.width = Cm(widths[j])
        set_cell_shading(c, NAVY)
        set_cell_margins(c, top=60, bottom=60, left=75, right=75)
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        if j in center_cols:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.font.bold = True
        r.font.size = Pt(font_sz)
        r.font.color.rgb = RGB_WHITE

    for i, rdata in enumerate(rows):
        row = tbl.rows[i + 1]
        set_row_cant_split(row)
        bg = ICE_BG if i % 2 == 1 else WHITE
        for j, val in enumerate(rdata):
            c = row.cells[j]
            c.width = Cm(widths[j])
            set_cell_shading(c, bg)
            set_cell_margins(c, top=55, bottom=55, left=75, right=75)
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.1
            if j in center_cols:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(val)
            if j in code_cols:
                r.font.name = FONT_CODE
                r.font.size = Pt(font_sz - 0.4)
            else:
                r.font.size = Pt(font_sz)
            if j in bold_cols:
                r.font.bold = True
                r.font.color.rgb = RGB_NAVY
            else:
                r.font.color.rgb = RGB_DARK

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(3)


def add_bullet(doc, lead, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.45)
    p.paragraph_format.first_line_indent = Cm(-0.28)
    p.paragraph_format.space_after = Pt(2)
    rb = p.add_run("▪  ")
    rb.font.bold = True
    rb.font.color.rgb = RGB_TEAL
    if lead:
        rl = p.add_run(lead)
        rl.font.bold = True
    p.add_run(text)


def build_doc():
    doc = init_doc()
    add_banner(doc)
    add_callout(
        doc,
        "Status Dokumen: Draf v2 (Siap Telaah Guru Mitra & Pembimbing)",
        [
            "• Pengembangan dari v1: menyelaraskan struktur administratif Kurikulum Merdeka SMKN 4 Bandung (rubrik sikap/K3, rubrik LKPD, format IPK & TP ABCD, serta refleksi terstruktur).",
            "• Keterkaitan Skripsi: memetakan langsung 9 KC (V01–V09), 27 indikator (IND-V01.1–V09.3), Bloom (C1–C5), dan 5 fase penalaran troubleshooting Jonassen & Hung (2006) dari Bab II & Bab III Proposal.",
            "• Tanda ⟦…⟧ menandai isian teknis yang masih menunggu konfirmasi Bapak Yofi Fikri Islami Anshary, S.Pd. pada WP11.",
        ],
    )

    # ---------------- A. INFORMASI UMUM ----------------
    h1(doc, "A. INFORMASI UMUM")
    h2(doc, "1. Identitas Modul")
    add_table(
        doc,
        ["Komponen", "Rincian"],
        [
            ["Penyusun", "Fajari Arkan Fadhlurrahman (peneliti) bersama Bapak Yofi Fikri Islami Anshary, S.Pd. (guru mitra)"],
            ["Satuan Pendidikan / Konsentrasi", "SMK Negeri 4 Bandung · Teknik Komputer dan Jaringan (TKJ)"],
            ["Elemen / Fase / Kelas", "Elemen 1: Teknologi Jaringan Kabel dan Nirkabel · Fase F / XI TKJ 1 (39 siswa)"],
            ["Tujuan Pembelajaran Utama", "TP 2.3 Menerapkan instalasi dan konfigurasi layanan Voice over IP (VoIP)"],
            ["Tahun Pelajaran / Jadwal", "2026/2027 Semester Genap — mulai ±12 Januari 2027 ⟦Tanggal pasti pertemuan pertama⟧"],
            ["Alokasi Waktu", "4–5 pertemuan × 3 JP × ⟦45⟧ menit (±135 menit/pertemuan; P5 opsional untuk post-test, pengayaan, & remedial)"],
            ["Model & Pendekatan", "Station Rotation dua zona (Device-Purpose Split) · Pendekatan Penalaran Troubleshooting Berlapis (Jonassen & Hung, 2006)"],
        ],
        [4.8, 12.6],
        bold_cols=(0,),
    )

    h2(doc, "2. Kompetensi Awal, Profil Pelajar, Sarana & Target Peserta Didik")
    add_bullet(doc, "Kompetensi Awal (TP 2.1–2.2): ", "IPv4 statis, subnet, gateway, DHCP dasar, uji ping (DHU/RTO), dasar Packet Tracer & VMware ⟦konfirmasi⟧, serta perintah dasar Linux (nano, cp, cat, apt-get, systemctl) ⟦konfirmasi⟧.")
    add_table(
        doc,
        ["Dimensi Profil Pelajar", "Manifestasi Terukur dalam Pembelajaran Layanan VoIP"],
        [
            ["Beriman & Bertakwa", "Berdoa sebelum/sesudah KBM dan menjaga etika komunikasi saat uji panggilan."],
            ["Disiplin & K3", "Menjaga keselamatan listrik/perangkat IP Phone & ATA, tertib rotasi, dan jujur saat tes mandiri."],
            ["Bernalar Kritis (Troubleshooting)", "Mendiagnosis gangguan secara runtut lewat 5 fase Jonassen & Hung (gejala → lapisan → hipotesis → uji pembeda → perbaikan & verifikasi)."],
            ["Mandiri", "Menempuh Tangga Bantuan 4 langkah sebelum memanggil guru dan bertanggung jawab atas 1 VM pribadi."],
            ["Gotong Royong", "Menjadi teman diskusi langkah ke-3, berkolaborasi Server–Klien pada LKPD 4, serta tutor sebaya."],
            ["Kreatif", "Merancang penomoran extension dan dial plan Asterisk yang tertata dengan sandi SIP aman."],
        ],
        [4.4, 13.0],
        bold_cols=(0,),
    )
    add_table(
        doc,
        ["Kategori Sarana & Media", "Spesifikasi Lapangan"],
        [
            ["Perangkat Keras", "20 PC lab (Zona A 1:1); 14 IP phone Yealink ⟦konfirmasi model: T19 E2⟧; 1 ATA Grandstream + telepon analog; switch praktik; 39 ponsel siswa (Zona B); AP Wi-Fi khusus tanpa internet (192.168.50.0/24, terpisah dari switch VoIP); cadangan daya."],
            ["Perangkat Lunak", "Cisco Packet Tracer 8.x; VMware Workstation + 2 VM Debian 9 per PC (nama nomor absen, ⟦subnet per meja⟧) + ISO DVD 2; isc-dhcp-server; asterisk; Zoiper5; WinMTR."],
            ["Media Digital & Cetak", "Aplikasi LogiTrace (108 butir VoIP, 324 petunjuk RAG, tes A/B, consent, SUS, dasbor guru); Media Ajar PPTX P1–P4; Bahan Ajar Ringkas; LKPD 1–4; Kartu Gejala → Cek; Slip Bantuan."],
        ],
        [4.2, 13.2],
        bold_cols=(0,),
    )
    add_bullet(doc, "Target Peserta Didik (Observasi 18 Nov 2026): ", "39 siswa XI TKJ 1 (L 35 / P 4). Kendala rasio lab 20 PC untuk 39 siswa (1:2) dan kebiasaan siswa langsung memanggil guru saat praktik terhenti diatasi melalui Station Rotation (K1 absen 1–20; K2 absen 21–39), demonstrasi Tangga Bantuan, titik cek 10 detik, serta snapshot VM.")

    # ---------------- B. KOMPONEN INTI ----------------
    h1(doc, "B. KOMPONEN INTI")
    h2(doc, "1. Capaian Pembelajaran & Kedudukan TP 2.3 (Keputusan BSKAP No. 033/H/KR/2022)")
    add_table(
        doc,
        ["TP", "Rumusan Resmi Elemen 1 (Teknologi Jaringan Kabel & Nirkabel)", "Kedudukan dalam Pembelajaran & Penelitian"],
        [
            ["TP 2.1 – 2.2", "Instalasi serta perawatan dan perbaikan jaringan kabel & nirkabel", "Kompetensi prasyarat (selesai di semester ganjil)."],
            ["TP 2.3", "Menerapkan instalasi dan konfigurasi layanan Voice over IP (VoIP)", "Materi target utama modul ajar ini (P1–P4/P5)."],
            ["TP 2.4 – 2.5", "Menerapkan instalasi & memahami perbaikan jaringan fiber optik", "Belum diajarkan hingga post-test selesai (4 butir kontrol NEDV)."],
        ],
        [2.2, 7.6, 7.6],
        center_cols=(0,),
        bold_cols=(0,),
    )

    h2(doc, "2. Operasionalisasi Kompetensi Troubleshooting Skripsi (Tabel 2.5 Proposal)")
    doc.add_paragraph(
        "Kemampuan berpikir logis siswa SMK TKJ pada domain layanan VoIP diukur dan dilatih melalui lima fase "
        "penalaran kausal troubleshooting Jonassen & Hung (2006) berikut:"
    )
    add_table(
        doc,
        ["Fase Jonassen & Hung (2006)", "Definisi Kognitif Baku", "Manifestasi Keterampilan VoIP", "Indikator Perilaku Terukur"],
        [
            ["1. Symptom Recognition", "Mengamati dan membedakan anomali sistem dari kondisi normal.", "Membedakan klien tanpa IP, gagal daftar (401/403, timeout), & terdaftar namun gagal panggil (404, 486).", "Mengidentifikasi gejala presisi & menentukan lapisan yang sudah terbukti berfungsi."],
            ["2. Problem Space Construction", "Mengisolasi batas subsistem masalah & mengendalikan variabel uji.", "Memastikan keterjangkauan server (ping, VM Bridged) sebelum cek kredensial, lalu dial plan.", "Memeriksa lapisan secara berurutan (Jaringan → Registrasi → Panggilan) tanpa ubah acak."],
            ["3. Fault Hypothesis Generation", "Merumuskan dugaan kausal akar penyebab berbasis model mental.", "Menghubungkan gejala ke INTERFACESv4 kosong, NAT, secret salah, context beda, atau lupa restart.", "Merumuskan dugaan logis berdasar keterkaitan dhcpd.conf, sip.conf, extensions.conf, & klien."],
            ["4. Hypothesis Testing & Evaluation", "Menguji dugaan dengan pengamatan pembeda.", "Memilih uji pembeda: sip show peers, dialplan show, tail syslog, asterisk -rvvv, & WinMTR.", "Memilih uji yang hasilnya berbeda bila dugaan benar vs salah & menilai mutu jalur."],
            ["5. Corrective Action & Verification", "Memilih perbaikan optimal & memverifikasi pemulihan.", "Memperbaiki konfigurasi, restart/reload layanan, lalu membuktikan panggilan dua arah.", "Menghilangkan penyebab (bukan reset snapshot) & memverifikasi dari sisi pengguna."],
        ],
        [3.6, 3.8, 5.2, 4.8],
        bold_cols=(0,),
        font_sz=8.2,
    )

    h2(doc, "3. Pemetaan Sub-TP (ABCD), KC (V01–V09), Indikator, IPK, & Fase Jonassen")
    add_table(
        doc,
        ["Pert.", "Sub-TP (Format ABCD)", "KC & Prasyarat", "Indikator LogiTrace", "IPK (Kognitif, Psikomotor, Afektif)", "Bloom & Fase Jonassen"],
        [
            ["P1", "2.3.1: Memahami konsep, komponen & SIP vs SCCP.\n2.3.2: Mengonfigurasi telepon IP simulasi Packet Tracer.", "V01 (Akar)\nV02 (←V01)\nV04 (←V02,V03)", "IND-V01.1–.3\nIND-V02.1–.3\nIND-V04.1–.3", "Kog: beda analog/VoIP & SIP/SCCP.\nPsi: LKPD 1 Titik Cek 1.1–1.4.\nAf: praktik Tangga Bantuan.", "C1–C4\nFase 1 & 2"],
            ["P2", "2.3.3: Menyiapkan server Debian (IP statis & isc-dhcp-server) hingga Yealink mendapat IP.", "V03 (←V01)\nV05 (←V03)", "IND-V03.1–.3\nIND-V05.1–.3", "Kog: Bridged vs NAT & INTERFACESv4.\nPsi: LKPD 2 Titik Cek 2.1–2.4 + backup.\nAf: teliti path backup & K3.", "C2–C4\nFase 2 & 3"],
            ["P3", "2.3.4: Menyusun sip.conf & extensions.conf aman.\n2.3.5: Meregistrasi Yealink, Zoiper5, & ATA + uji panggil.", "V06 (←V05,V02)\nV07 (←V06,V03)", "IND-V06.1–.3\nIND-V07.1–.3", "Kog: kaitan context & keamanan secret.\nPsi: LKPD 3 Titik Cek 3.1–3.5.\nAf: disiplin restart & jujur cek peers.", "C2–C5\nFase 3 & 5"],
            ["P4\n(+P5)", "2.3.6: Mendiagnosis gangguan runtut (5 fase), memperbaiki, uji panggilan, & ukur WinMTR.", "V08 (←V07)\nV09 (←V04,V07,V08)", "IND-V08.1–.3\nIND-V09.1–.3", "Kog: tafsir latency ≤150 ms & uji pembeda.\nPsi: LKPD 4 fase 1–5 + WinMTR.\nAf: kolaborasi Server–Klien.", "C3–C5\nFase 1–5"],
        ],
        [1.1, 3.9, 2.3, 2.3, 5.4, 2.4],
        center_cols=(0, 5),
        bold_cols=(0, 2),
        code_cols=(3,),
        font_sz=8.0,
    )

    h2(doc, "4. Pemahaman Bermakna, Pertanyaan Pemantik, & Sistematika Pertemuan")
    add_bullet(doc, "Pemahaman Bermakna: ", "Panggilan VoIP bergantung pada tiga lapisan berurutan: Jaringan → Registrasi → Panggilan. Status Registered tidak otomatis menjamin panggilan tersambung.")
    add_bullet(doc, "Pemantik P1–P4: ", "(1) Mengapa IP phone menyala belum tentu bisa menelepon? (2) Apa beda tanpa IP, gagal registrasi, & gagal panggil? (3) Bagaimana telepon analog kantor tersambung ke VoIP? (4) Mengapa 1 perintah uji pembeda lebih efektif daripada mengubah semua file?")
    add_bullet(doc, "Sistematika Pertemuan (4–5 × 3 JP = ±135'): ", "P1: Pre-test Bentuk A (40') + Simulasi Packet Tracer (35'/rotasi); P2: Debian 9 + isc-dhcp-server (50'/rotasi); P3: Asterisk sip.conf/extensions.conf + Yealink/Zoiper5/ATA (50'/rotasi); P4: Troubleshooting 5 fase LKPD 4 + WinMTR + Post-test Bentuk B (40') & SUS (±5'). Bila disepakati 5 pertemuan, Post-test & SUS pindah ke P5 bersama pengayaan/remedial.")

    h2(doc, "5. Rangkuman Alur Kegiatan Pembelajaran (Station Rotation)")
    add_table(
        doc,
        ["Pertemuan", "Pendahuluan (10')", "Zona A (Praktik 1:1)", "Zona B (LogiTrace HP)", "Penutup & Asesmen"],
        [
            ["P1\n(K1 dulu)", "Doa, K3, pemantik 1, demo Tangga Bantuan, slide P1", "LKPD 1 Packet Tracer (35'/rotasi, Cek 1.1–1.4)", "Pre-test A (40') + angket; lalu 8–12 butir V01/V02/V04", "Ulas miskonsepsi option 150, refleksi, K3 & doa (10')"],
            ["P2\n(K2 dulu)", "Doa, K3, jembatan P1→P2, 3 jebakan fatal, slide P2", "LKPD 2 VM Bridged + DHCP (50'/rotasi, Cek 2.1–2.4)", "Butir adaptif V03/V05 + anotasi dhcpd.conf salah", "Catat IP Yealink, tutor sebaya, K3 & doa (20')"],
            ["P3\n(K1 dulu)", "Doa, K3, kaitan context & sandi aman, slide P3", "LKPD 3 Asterisk + ATA (50'/rotasi, Cek 3.1–3.5)", "Butir adaptif V06/V07 + anotasi sip.conf salah", "Diskusi Registered ≠ call & sandi aman, doa (20')"],
            ["P4 (+P5)\n(K2 dulu)", "Doa, K3, 5 fase Jonassen + aturan pasangan, slide P4", "LKPD 4 Diagnosis 5 fase + WinMTR (35'/rotasi, Cek 4.1–4.2)", "Butir adaptif V08/V09 kasus troubleshooting", "Post-test B (40') + SUS (5') + refleksi akhir, doa"],
        ],
        [1.8, 3.6, 4.2, 4.1, 3.7],
        bold_cols=(0,),
        font_sz=8.2,
    )

    h2(doc, "6. Asesmen, KKTP (Batas Tuntas: 78), Pengayaan, Remedial, & Refleksi")
    add_bullet(doc, "Asesmen Diagnostik, Formatif, & Sumatif: ", "Diagnostik = Pre-test Bentuk A (20 target 5 fase Jonassen + 4 NEDV fiber optik, skor 0/1/2) & angket 3 butir; Formatif = 108 butir adaptif LogiTrace (bukan nilai rapor ⟦konfirmasi guru⟧) + LKPD 1–4 + observasi praktik & sikap/K3; Sumatif = Post-test Bentuk B (paralel A, tidak bersilang, KM-01) + produk LKPD 4 + SUS (target ≥ 68). KKTP = 78 ⟦konfirmasi bentuk KKTP⟧.")
    add_bullet(doc, "Pengayaan & Remedial: ", "Pengayaan = pengenalan pjsip.conf, Hangup()/pesan suara, hitung bandwidth G.711 vs G.729, gangguan ganda. Remedial = pulihkan snapshot VM, pendampingan tutor sebaya dari saran dasbor LogiTrace, lalu asesmen ulang KC terkait.")
    add_table(
        doc,
        ["Refleksi Guru & Peneliti", "Refleksi Peserta Didik"],
        [
            ["1. Apakah waktu rotasi Zona A cukup mencapai titik cek?\n2. Di titik cek mana Slip Bantuan paling sering muncul?\n3. KC apa yang paling banyak muncul di panel 'Perlu dibahas ulang'?",
             "1. Titik cek mana yang paling sulit dan perintah apa yang menuntaskannya?\n2. Langkah Tangga Bantuan mana yang paling sering kamu pakai?\n3. Jika muncul kode 404, lapisan & berkas apa yang diperiksa pertama?"],
        ],
        [8.7, 8.7],
        font_sz=8.5,
    )

    # ---------------- C. LAMPIRAN ----------------
    h1(doc, "C. LAMPIRAN")
    h2(doc, "Lampiran 1. Daftar Perangkat Ajar Siap Pakai (perangkat_siswa/ & media_ajar/)")
    add_bullet(doc, "Bahan Ajar & LKPD Siap Cetak: ", "00_Bahan_Ajar_Ringkas_VoIP.docx (2 hal), 01_LKPD_1 (3 hal), 02_LKPD_2 (3 hal), 03_LKPD_3 (3 hal), 04_LKPD_4 (2 hal, 5 fase Jonassen + WinMTR), 05_Kartu_Gejala_Cek_VoIP.docx (1 hal lanskap), 06_Slip_Bantuan_Siswa.docx (2 slip/hal).")
    add_bullet(doc, "Media Presentasi Pendahuluan: ", "Media_Ajar_P1_Konsep_dan_Simulasi_VoIP.pptx s.d. Media_Ajar_P4_Troubleshooting_VoIP.pptx.")

    h2(doc, "Lampiran 2a. Rubrik Penilaian Sikap & K3 (Profil Pelajar)")
    add_table(
        doc,
        ["Aspek Sikap", "Skor 4 (Selalu)", "Skor 3 (Sering)", "Skor 2 (Kadang)", "Skor 1 (Belum)"],
        [
            ["Beriman & Etika", "Selalu berdoa & sopan uji call", "Sering berdoa & tertib", "Perlu diingatkan", "Mengganggu/tidak ikut"],
            ["Disiplin & K3", "Patuh waktu & K3 listrik/alat", "Tepat waktu dgn sedikit arahan", "Sesekali lalai kabel/waktu", "Mengabaikan K3 & waktu"],
            ["Mandiri (Tangga Bantuan)", "Selalu tempuh langkah 1–3 dulu", "Sebagian besar mandiri", "Sering langsung panggil guru", "Bergantung penuh"],
            ["Bernalar Kritis", "Diagnosis urut 3 lapisan + bukti", "Analisis dgn sedikit arahan", "Cenderung coba-coba acak", "Tidak menganalisis"],
            ["Gotong Royong", "Aktif bantu teman/pasangan", "Membantu saat diminta", "Terlibat terbatas", "Tidak bekerja sama"],
        ],
        [3.4, 3.5, 3.5, 3.5, 3.5],
        bold_cols=(0,),
        font_sz=8.2,
    )

    h2(doc, "Lampiran 2b. Rubrik Observasi Praktik Zona A (Bobot Jobsheet ⟦konfirmasi guru⟧)")
    add_table(
        doc,
        ["Aspek", "Bobot", "Skor 4 — Sangat Baik", "Skor 3 — Baik", "Skor 2 — Cukup"],
        [
            ["Persiapan Kerja", "10%", "VM siap & backup jalur lengkap (/etc/.../*.asli)", "Siap, backup ada", "Backup salah lokasi"],
            ["Proses & Tangga Bantuan", "40%", "Runtut, cek bukti, pakai Tangga Bantuan", "Runtut dgn sedikit koreksi", "Sering coba-coba"],
            ["Hasil (Titik Cek)", "30%", "Semua titik cek tercapai & terverifikasi", "Tercapai, verifikasi kurang", "Sebagian tercapai"],
            ["Sikap Kerja & K3", "10%", "Mandiri, jaga perangkat, bantu teman", "Mandiri & jaga perangkat", "Perlu diingatkan"],
            ["Ketepatan Waktu", "10%", "Selesai sebelum batas rotasi", "Tepat waktu rotasi", "Lewat sedikit"],
        ],
        [3.3, 1.4, 4.9, 4.2, 3.6],
        center_cols=(1,),
        bold_cols=(0,),
        font_sz=8.2,
    )

    h2(doc, "Lampiran 2c. Rubrik Penilaian LKPD & Penalaran Troubleshooting (LKPD 1–4)")
    add_table(
        doc,
        ["Komponen LKPD", "Bobot", "Skor 4 — Sangat Baik", "Skor 3 — Baik", "Skor 2 — Cukup"],
        [
            ["Hasil Aktual (LKPD 1–3) / Fase 1–2 (LKPD 4)", "30%", "Bukti aktual akurat; gejala presisi & isolasi lapisan tepat", "Lengkap, 1 kekeliruan kecil", "Sebagian / isolasi meleset"],
            ["Langkah CLI / Fase 3–4 Uji Pembeda", "30%", "Hipotesis kausal logis; perintah uji pembeda tepat & dicatat", "Logis, uji kurang spesifik", "Menebak / uji tidak pembeda"],
            ["Fase 5 Perbaikan & WinMTR (LKPD 4)", "20%", "Akar masalah tuntas, call 2 arah OK, WinMTR vs G.114 tepat", "Pulih, WinMTR kurang lengkap", "Belum pulih / tabel kosong"],
            ["Pertanyaan Analisis HOTS & Refleksi", "20%", "Jawaban argumentatif & tepat konsep seluruh butir", "Benar namun singkat", "Sebagian / masih miskonsepsi"],
        ],
        [4.2, 1.3, 4.9, 3.8, 3.2],
        center_cols=(1,),
        bold_cols=(0,),
        font_sz=8.2,
    )

    h2(doc, "Lampiran 3–9. Ringkasan Alat Bantu, Skenario Gangguan P4, Angket & Rujukan")
    add_table(
        doc,
        ["No", "Skenario Gangguan P4 (Lampiran 5)", "Lapisan", "Gejala", "Perbaikan Tepat"],
        [
            ["1", "Adapter VM diubah ke NAT", "Jaringan", "IP Phone tanpa IP", "Kembalikan ke Bridged"],
            ["2", "INTERFACESv4 dikosongkan", "Jaringan", "isc-dhcp-server gagal start", "Isi \"ens33\", restart"],
            ["3", "Password IP phone ≠ secret", "Registrasi", "Dapat IP, 401/403 gagal register", "Samakan kredensial"],
            ["4", "Alamat SIP Server di klien salah", "Registrasi", "Request timeout", "Perbaiki IP server .1"],
            ["5", "context ≠ nama konteks dial plan", "Panggilan", "Registered, panggilan gagal (404)", "Samakan, restart Asterisk"],
            ["6", "Extension tujuan tidak ada di dial plan", "Panggilan", "Panggilan ke nomor itu gagal", "Tambah baris exten, restart"],
            ["7", "sip.conf diubah tanpa restart", "Registrasi", "Akun baru tidak dikenali", "Restart / reload Asterisk"],
            ["8", "(Simulasi) ephone-dn / voice vlan dihapus", "Simulasi", "IP Phone 7960 tanpa nomor", "Tambahkan kembali"],
        ],
        [0.9, 5.2, 2.2, 4.8, 4.3],
        center_cols=(0,),
        font_sz=8.2,
    )
    add_bullet(doc, "Lampiran 3, 4, 6, 7, 8, & 9: ", "Kartu Gejala → Cek (05_Kartu_Gejala_Cek_VoIP.docx), Slip Bantuan (06_Slip_Bantuan_Siswa.docx), Angket 3 butir di aplikasi LogiTrace, Tally Observer per pertemuan (lembar_observasi_keterlaksanaan.docx), Glosarium, serta Daftar Rujukan (Jonassen & Hung, 2006; BSKAP 033/H/KR/2022; Mulyana, 2022; Wise & Kong, 2005; Yusuf, 2020).")

    doc.save(OUT_DOCX)
    print("CREATED:", OUT_DOCX)


if __name__ == "__main__":
    build_doc()
