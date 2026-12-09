"""
Generator Perangkat Pembelajaran Siswa Siap Pakai (v2 - Peningkatan dari Perangkat Ajar Smt 6)
Materi: Layanan VoIP (TP 2.3) - XI TKJ 1 SMKN 4 Bandung (TP 2026/2027)
Output: modul_ajar/perangkat_siswa/*.docx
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
OUT_DIR = os.path.join(BASE_DIR, "perangkat_siswa")
ASSETS_DIR = os.path.join(HERE, "assets")
LOGO_SMKN4 = os.path.join(ASSETS_DIR, "logo_smkn4.png")
LOGO_UPI = os.path.join(ASSETS_DIR, "logo_upi_white.png")

# --- Tema Warna: Tech Navy & Teal ---
NAVY = "1B365D"
TEAL = "0F766E"
SLATE_DARK = "1E293B"
SLATE_MUTED = "64748B"
ICE_BG = "F0F5FA"
TEAL_BG = "ECFDF5"
AMBER_BG = "FFFBEB"
AMBER_BORDER = "D97706"
CODE_BG = "F1F5F9"
CODE_BORDER = "CBD5E1"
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


# --- XML Helpers (OOXML ISO-IEC 29500-4 compliant) ---
def set_cell_shading(cell, fill_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=75, bottom=75, left=120, right=120):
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
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def set_row_header(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))


def add_page_number_field(run):
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def init_doc(landscape=False, margin_tb=1.5, margin_lr=1.8, doc_label="LKPD"):
    doc = Document()
    sec = doc.sections[0]
    if landscape:
        sec.orientation = WD_ORIENT.LANDSCAPE
        sec.page_width = Cm(29.7)
        sec.page_height = Cm(21.0)
    else:
        sec.orientation = WD_ORIENT.PORTRAIT
        sec.page_width = Cm(21.0)
        sec.page_height = Cm(29.7)
    sec.top_margin = Cm(margin_tb)
    sec.bottom_margin = Cm(margin_tb)
    sec.left_margin = Cm(margin_lr)
    sec.right_margin = Cm(margin_lr)
    sec.different_first_page_header_footer = True

    zoom = doc.settings.element.find(qn("w:zoom"))
    if zoom is not None and not zoom.get(qn("w:percent")):
        zoom.set(qn("w:percent"), "100")

    style = doc.styles["Normal"]
    style.font.name = FONT_BODY
    style.font.size = Pt(10.0)
    style.font.color.rgb = RGB_DARK
    style.paragraph_format.space_after = Pt(3.5)
    style.paragraph_format.line_spacing = 1.13

    hdr = sec.header.paragraphs[0]
    hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r_h = hdr.add_run(f"SMKN 4 Bandung · XI TKJ 1 (TA 2026/2027) | Layanan VoIP TP 2.3 — {doc_label}")
    r_h.font.name = FONT_BODY
    r_h.font.size = Pt(8.5)
    r_h.font.color.rgb = RGB_MUTED

    ftr = sec.footer.paragraphs[0]
    ftr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r_f1 = ftr.add_run("Perangkat Pembelajaran LogiTrace · Station Rotation | Halaman ")
    r_f1.font.name = FONT_BODY
    r_f1.font.size = Pt(8.5)
    r_f1.font.color.rgb = RGB_MUTED
    r_pg = ftr.add_run()
    r_pg.font.name = FONT_BODY
    r_pg.font.size = Pt(8.5)
    r_pg.font.color.rgb = RGB_MUTED
    add_page_number_field(r_pg)

    return doc


def add_banner(doc, tag, title, subtitle, width_cm=17.4, show_logos=True):
    """Banner resmi berwarna Navy dengan logo SMKN 4 Bandung & UPI di sisi kanan."""
    cols = 2 if show_logos else 1
    tbl = doc.add_table(rows=1, cols=cols)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color=NAVY, sz="4", val="none")
    tbl.autofit = False

    row = tbl.rows[0]
    set_row_cant_split(row)
    logo_col_w = 4.6 if show_logos else 0.0
    text_col_w = width_cm - logo_col_w

    c0 = row.cells[0]
    c0.width = Cm(text_col_w)
    set_cell_borders(c0, bottom=("single", 18, TEAL))
    set_cell_shading(c0, NAVY)
    set_cell_margins(c0, top=120, bottom=120, left=160, right=100)
    c0.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    p0 = c0.paragraphs[0]
    p0.paragraph_format.space_before = Pt(0)
    p0.paragraph_format.space_after = Pt(2)
    r_tag = p0.add_run(tag.upper())
    r_tag.font.name = FONT_BODY
    r_tag.font.size = Pt(8.2)
    r_tag.font.bold = True
    r_tag.font.color.rgb = RGB_TEAL_LIGHT

    p1 = c0.add_paragraph()
    p1.paragraph_format.space_before = Pt(0)
    p1.paragraph_format.space_after = Pt(2)
    r_title = p1.add_run(title)
    r_title.font.name = FONT_BODY
    r_title.font.size = Pt(14.0)
    r_title.font.bold = True
    r_title.font.color.rgb = RGB_WHITE

    p2 = c0.add_paragraph()
    p2.paragraph_format.space_before = Pt(0)
    p2.paragraph_format.space_after = Pt(0)
    r_sub = p2.add_run(subtitle)
    r_sub.font.name = FONT_BODY
    r_sub.font.size = Pt(9.0)
    r_sub.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)

    if show_logos:
        c1 = row.cells[1]
        c1.width = Cm(logo_col_w)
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

        p_org = c1.add_paragraph()
        p_org.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_org.paragraph_format.space_after = Pt(0)
        ro = p_org.add_run("SMKN 4 Bandung · UPI | TA 2026/2027")
        ro.font.size = Pt(7.6)
        ro.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(3)


def add_identity_box(doc, extra_label="No. PC / Nama VM", extra_val="PC ____  |  VM: ________"):
    tbl = doc.add_table(rows=2, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color=BORDER_GRAY, sz="4")
    tbl.autofit = False
    items = [
        ("Nama / No. Absen", "___________________________________"),
        ("Kelompok", "☐ K1 (Absen 1–20)    ☐ K2 (Absen 21–39)"),
        ("Kelas / Tanggal", "XI TKJ 1   |   ____ / ____ / 2027"),
        (extra_label, extra_val),
    ]
    for idx, (lbl, val) in enumerate(items):
        r, c = divmod(idx, 2)
        cell = tbl.cell(r, c)
        cell.width = Cm(8.7)
        set_cell_shading(cell, ICE_BG)
        set_cell_margins(cell, top=55, bottom=55, left=105, right=105)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        rl = p.add_run(f"{lbl}: ")
        rl.font.bold = True
        rl.font.size = Pt(9.2)
        rl.font.color.rgb = RGB_NAVY
        rv = p.add_run(val)
        rv.font.size = Pt(9.2)
        rv.font.color.rgb = RGB_DARK

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(3)


def add_tangga_bantuan_strip(doc):
    tbl = doc.add_table(rows=1, cols=4)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color="99F6E4", sz="4")
    tbl.autofit = False
    steps = [
        ("1. Kartu Gejala", "Baca galat, cek tabel gejala di meja"),
        ("2. Petunjuk", "Buka petunjuk LogiTrace / cari galat"),
        ("3. Tanya Teman", "Diskusikan dengan teman satu kelompok"),
        ("4. Slip Bantuan", "Isi slip dulu sebelum panggil guru"),
    ]
    row = tbl.rows[0]
    set_row_cant_split(row)
    for i, (t, desc) in enumerate(steps):
        cell = row.cells[i]
        cell.width = Cm(4.35)
        set_cell_shading(cell, TEAL_BG)
        set_cell_margins(cell, top=50, bottom=50, left=75, right=75)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(1)
        rt = p.add_run(t)
        rt.font.bold = True
        rt.font.size = Pt(8.5)
        rt.font.color.rgb = RGB_TEAL
        p2 = cell.add_paragraph()
        p2.paragraph_format.space_after = Pt(0)
        rd = p2.add_run(desc)
        rd.font.size = Pt(7.9)
        rd.font.color.rgb = RGB_DARK

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(3)


def add_section_heading(doc, text):
    p = doc.add_paragraph()
    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="2" w:color="{TEAL}"/></w:pBdr>'
    )
    pPr.append(pBdr)
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = FONT_BODY
    r.font.size = Pt(11.2)
    r.font.bold = True
    r.font.color.rgb = RGB_NAVY
    return p


def add_sub_heading(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = FONT_BODY
    r.font.size = Pt(10.0)
    r.font.bold = True
    r.font.color.rgb = RGB_TEAL
    return p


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
    set_cell_margins(cell, top=65, bottom=65, left=120, right=110)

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


def add_topology_box(doc, title, ascii_diagram):
    """Diagram topologi dalam kotak cantSplit agar tidak terbelah di ganti halaman."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color=TEAL, sz="6")
    tbl.autofit = False
    row = tbl.rows[0]
    set_row_cant_split(row)
    cell = row.cells[0]
    cell.width = Cm(17.4)
    set_cell_shading(cell, ICE_BG)
    set_cell_margins(cell, top=65, bottom=65, left=120, right=120)

    pt = cell.paragraphs[0]
    pt.paragraph_format.space_after = Pt(3)
    rt = pt.add_run(title)
    rt.font.bold = True
    rt.font.size = Pt(9.0)
    rt.font.color.rgb = RGB_NAVY

    pd = cell.add_paragraph()
    pd.paragraph_format.space_after = Pt(0)
    pd.paragraph_format.line_spacing = 1.06
    rd = pd.add_run(ascii_diagram.strip("\n"))
    rd.font.name = FONT_CODE
    rd.font.size = Pt(8.5)
    rd.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(3)


def add_code_block(doc, code_text, caption=None):
    if caption:
        pc = doc.add_paragraph()
        pc.paragraph_format.space_before = Pt(2)
        pc.paragraph_format.space_after = Pt(1)
        pc.paragraph_format.keep_with_next = True
        rc = pc.add_run(caption)
        rc.font.size = Pt(8.8)
        rc.font.bold = True
        rc.font.color.rgb = RGB_MUTED

    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    row = tbl.rows[0]
    set_row_cant_split(row)
    cell = row.cells[0]
    cell.width = Cm(17.4)
    set_cell_borders(
        cell,
        top=("single", 4, CODE_BORDER),
        bottom=("single", 4, CODE_BORDER),
        left=("single", 12, NAVY),
        right=("single", 4, CODE_BORDER),
    )
    set_cell_shading(cell, CODE_BG)
    set_cell_margins(cell, top=65, bottom=65, left=110, right=110)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.06
    r = p.add_run(code_text.strip("\n"))
    r.font.name = FONT_CODE
    r.font.size = Pt(8.5)
    r.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(3)


def add_styled_table(doc, headers, rows, col_widths, center_cols=(), code_cols=()):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color=BORDER_GRAY, sz="4")
    tbl.autofit = False

    hdr_row = tbl.rows[0]
    set_row_header(hdr_row)
    set_row_cant_split(hdr_row)
    for j, h in enumerate(headers):
        c = hdr_row.cells[j]
        c.width = Cm(col_widths[j])
        set_cell_shading(c, NAVY)
        set_cell_margins(c, top=65, bottom=65, left=80, right=80)
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        if j in center_cols:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.font.bold = True
        r.font.size = Pt(8.9)
        r.font.color.rgb = RGB_WHITE

    for i, row_data in enumerate(rows):
        row = tbl.rows[i + 1]
        set_row_cant_split(row)
        bg = ICE_BG if i % 2 == 1 else WHITE
        for j, val in enumerate(row_data):
            c = row.cells[j]
            c.width = Cm(col_widths[j])
            set_cell_shading(c, bg)
            set_cell_margins(c, top=55, bottom=55, left=80, right=80)
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            if j in center_cols:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(val)
            if j in code_cols:
                r.font.name = FONT_CODE
                r.font.size = Pt(8.4)
            else:
                r.font.size = Pt(8.9)
            r.font.color.rgb = RGB_DARK

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(3)
    return tbl


def add_titik_cek_table(doc, items):
    """Tabel pengamatan aktual oleh siswa + verifikasi titik cek oleh guru."""
    rows = [[code, target, actual_prompt, "☐ Ya", ""] for code, target, actual_prompt in items]
    return add_styled_table(
        doc,
        ["Cek", "Bukti Target yang Diperiksa", "Hasil Aktual (Diisi Siswa)", "Status", "Paraf"],
        rows,
        [1.3, 6.9, 5.4, 1.9, 1.9],
        center_cols=(0, 3, 4),
    )


def add_analisis_box(doc, section_title, questions):
    add_section_heading(doc, section_title)
    rows = [[f"{i+1}. {q}", "\n"] for i, q in enumerate(questions)]
    add_styled_table(
        doc,
        ["Pertanyaan Analisis & Pemahaman Konsep", "Jawaban Siswa"],
        rows,
        [8.2, 9.2],
    )


def add_rubrik_dan_nilai(doc, section_title, quote_text):
    add_section_heading(doc, section_title)
    rows = [
        ["Persiapan Kerja", "10%", "Perangkat/VM siap & backup konfigurasi dibuat dengan jalur lengkap"],
        ["Proses & Tangga Bantuan", "40%", "Langkah runtut, cek bukti tiap titik cek, memakai tangga bantuan sebelum guru"],
        ["Hasil Kerja (Titik Cek)", "30%", "Seluruh titik cek tercapai dan hasil pengujian aktual tercatat benar"],
        ["Sikap & Ketepatan Waktu", "20%", "Mandiri, menjaga perangkat, tidak mengganggu, selesai tepat waktu (10% + 10%)"],
    ]
    add_styled_table(
        doc,
        ["Aspek Penilaian", "Bobot", "Kriteria Sangat Baik (Skor 4)"],
        rows,
        [4.4, 1.6, 11.4],
        center_cols=(1,),
    )
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("Rumus: Nilai Akhir = Σ (Skor ÷ 4 × Bobot) × 100   |   Nilai Akhir: _________   |   Paraf Guru: ______________")
    r.font.bold = True
    r.font.size = Pt(9.0)
    r.font.color.rgb = RGB_NAVY

    pq = doc.add_paragraph()
    pq.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pq.paragraph_format.space_before = Pt(3)
    pq.paragraph_format.space_after = Pt(0)
    rq = pq.add_run(f"“{quote_text}”")
    rq.font.italic = True
    rq.font.size = Pt(8.8)
    rq.font.color.rgb = RGB_TEAL


def add_bullet(doc, lead, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.45)
    p.paragraph_format.first_line_indent = Cm(-0.28)
    p.paragraph_format.space_after = Pt(2)
    r_b = p.add_run("▪  ")
    r_b.font.bold = True
    r_b.font.color.rgb = RGB_TEAL
    if lead:
        r_l = p.add_run(lead)
        r_l.font.bold = True
    p.add_run(text)


# ===========================================================================
# 0. Bahan Ajar Ringkas VoIP (Pendamping Zona B & Rujukan Siswa)
# ===========================================================================
def build_bahan_ajar():
    doc = init_doc(doc_label="Bahan Ajar VoIP")
    add_banner(
        doc,
        "Bahan Ajar Ringkas · Elemen Teknologi Jaringan Kabel & Nirkabel (TP 2.3)",
        "Layanan Voice over Internet Protocol (VoIP)",
        "Rujukan Konsep, Komponen, Protokol Pensinyalan, & Tiga Lapisan Diagnosis untuk Siswa XI TKJ 1",
    )

    add_section_heading(doc, "A. Apa Itu VoIP dan Bagaimana Cara Kerjanya?")
    doc.add_paragraph(
        "Voice over IP (VoIP) adalah teknologi yang mengubah suara manusia (sinyal analog) menjadi paket data digital, "
        "lalu mengirimkannya melalui jaringan berbasis protokol IP (LAN atau internet), bukan lewat kabel telepon PSTN konvensional. "
        "Analogi sederhananya: jika telepon biasa memakai jalan khusus satu jalur penuh untuk satu percakapan, VoIP memotong suara "
        "menjadi paket-paket kecil berlabel alamat IP tujuan agar bisa berjalan di jaringan komputer bersama data lain."
    )

    add_section_heading(doc, "B. Lima Komponen Utama Layanan VoIP di Lab TKJ")
    add_styled_table(
        doc,
        ["Komponen", "Fungsi Utama", "Contoh di Lab / Praktikum"],
        [
            ["Server Softswitch / IP-PBX", "Mendaftarkan akun klien (registrasi) & mengarahkan panggilan sesuai aturan dial plan", "Asterisk di Debian 9 (atau Router Cisco telephony-service pada simulasi)"],
            ["IP Phone (Perangkat Keras)", "Telepon fisik yang langsung tersambung ke jaringan Ethernet & mendukung PoE/adaptor", "Yealink T19 E2 (fisik), Cisco IP Phone 7960 (simulasi Packet Tracer)"],
            ["Softphone (Perangkat Lunak)", "Aplikasi telepon berbasis komputer atau ponsel yang memakai mikrofon & speaker", "Zoiper5 di PC/laptop klien"],
            ["ATA (Analog Telephone Adapter)", "Perangkat konverter yang menyambungkan pesawat telepon analog lama ke jaringan VoIP IP", "ATA Grandstream + 1 unit telepon analog"],
            ["Codec & RTP", "Codec mengodekan suara menjadi data digital; RTP mengangkut aliran suara setelah tersambung", "G.711 (±64 kbps, jernih) · G.729 (±8 kbps, hemat bandwidth)"],
        ],
        [4.2, 7.6, 5.6],
    )

    add_section_heading(doc, "C. Protokol Pensinyalan: SIP vs SCCP serta Kode Balasan")
    doc.add_paragraph(
        "Sebelum suara dikirimkan lewat RTP, kedua perangkat harus saling berkenalan dan membuka sesi panggilan melalui "
        "protokol pensinyalan (signaling). Dua protokol yang kamu temui selama 4 pertemuan VoIP:"
    )
    add_styled_table(
        doc,
        ["Aspek", "SIP (Session Initiation Protocol)", "SCCP (Skinny Client Control Protocol)"],
        [
            ["Pengguna & Port Baku", "Standar terbuka (Asterisk, Zoiper, Yealink) · Port UDP/TCP 5060", "Milik Cisco (telephony-service pada simulasi Packet Tracer) · Port 2000"],
            ["Pesan Utama", "REGISTER (daftar akun), INVITE (panggil), ACK (setuju), BYE (tutup)", "Pesan biner ringan antara Router Cisco CallManager Express & IP Phone 7960"],
            ["Konfigurasi Kunci", "sip.conf (akun) & extensions.conf (dial plan) di server Asterisk", "telephony-service, ephone-dn, serta DHCP option 150 (alamat TFTP server)"],
        ],
        [3.4, 7.2, 6.8],
    )

    add_sub_heading(doc, "Kode Balasan SIP yang Sering Muncul Saat Praktik & Troubleshooting:")
    add_styled_table(
        doc,
        ["Kode / Status", "Arti Teknis", "Petunjuk Lapisan & Kemungkinan Penyebab"],
        [
            ["200 OK / Registered", "Permintaan berhasil diterima server", "Registrasi atau panggilan disetujui; periksa dial plan bila tetap gagal menelepon"],
            ["401 / 403 Forbidden", "Autentikasi gagal / akses ditolak", "Lapisan Registrasi: User Name atau secret di klien ≠ sip.conf"],
            ["404 Not Found", "Nomor extension tujuan tidak ditemukan", "Lapisan Panggilan: context akun tidak cocok atau extension belum ada di extensions.conf"],
            ["486 Busy Here", "Nomor tujuan sedang dipakai / sibuk", "Lapisan Panggilan: akun tujuan aktif dan menolak/sibuk menerima panggilan"],
            ["Request Timeout", "Tidak ada jawaban dari server SIP", "Lapisan Jaringan/Server: IP server salah, VM belum Bridge, atau Asterisk mati"],
        ],
        [3.5, 5.4, 8.5],
        code_cols=(0,),
    )

    add_section_heading(doc, "D. Tiga Lapisan VoIP: Kunci Diagnosis Runtut (Jangan Menebak!)")
    add_callout(
        doc,
        "Aturan Emas: Jaringan → Registrasi → Panggilan",
        [
            "1. Lapisan Jaringan: Perangkat harus memperoleh alamat IP (DHCP/statis) dan dapat melakukan ping ke server. Jika gagal di sini, registrasi pasti timeout.",
            "2. Lapisan Registrasi: Klien mendaftarkan akun (username, secret, alamat server) ke sip.conf. Status Registered hanya berarti akun dikenali server, BELUM menjamin bisa menelepon!",
            "3. Lapisan Panggilan: Server mencocokkan context akun dan nomor tujuan di extensions.conf (dial plan), lalu membuka aliran suara RTP.",
        ],
        bg=TEAL_BG,
        border=TEAL,
        title_rgb=RGB_TEAL,
    )

    add_section_heading(doc, "E. Mutu Suara (ITU-T G.114) & Catatan Modern")
    add_bullet(doc, "Parameter Kualitas Jalur (WinMTR): ", "Rekomendasi ITU-T G.114 menganjurkan latency satu arah ≤ 150 ms. Jitter (variasi kedatangan paket) dan packet loss menyebabkan suara patah-patah atau robotik.")
    add_bullet(doc, "Catatan Versi Asterisk: ", "Lab memakai Debian 9 dan chan_sip (sip.conf) agar sesuai perangkat sekolah. Pada Asterisk versi modern, modul tersebut digantikan oleh PJSIP (pjsip.conf).")

    out = os.path.join(OUT_DIR, "00_Bahan_Ajar_Ringkas_VoIP.docx")
    doc.save(out)
    return out


# ===========================================================================
# 1. LKPD 1 — Simulasi Telepon IP (Packet Tracer)
# ===========================================================================
def build_lkpd_1():
    doc = init_doc(doc_label="LKPD 1")
    add_banner(
        doc,
        "Lembar Kerja Peserta Didik · Pertemuan 1 (TP 2.3.1 & 2.3.2)",
        "LKPD 1: Simulasi Layanan Telepon IP (Cisco Packet Tracer)",
        "Zona A — Praktik Mandiri (1 PC : 1 Siswa) | Alokasi: 35 Menit (Rotasi) | Titik Cek: 1.1 – 1.4",
    )
    add_identity_box(doc, "Perangkat", "PC Lab ____  |  Cisco Packet Tracer 8.x")
    add_tangga_bantuan_strip(doc)

    add_section_heading(doc, "A. Tujuan & Alat/Bahan")
    doc.add_paragraph(
        "Peserta didik mampu membangun topologi simulasi VoIP menggunakan Router Cisco 2811 sebagai "
        "server DHCP dan telephony-service (SCCP), Switch 2960-24TT dengan voice VLAN, serta 5 IP Phone 7960 "
        "hingga seluruh telepon memperoleh nomor extension dan panggilan dua arah berstatus Connected."
    )
    add_bullet(doc, "Alat & Bahan: ", "1 PC Lab dengan Cisco Packet Tracer 8.x · 1 Router 2811 · 1 Switch 2960-24TT · 5 IP Phone 7960 (+ adaptor daya) · Kabel Straight-Through.")

    add_section_heading(doc, "B. Topologi Simulasi & Tabel Pengalamatan IP")
    add_topology_box(
        doc,
        "Topologi Jaringan Simulasi Packet Tracer (Subnet 10.11.12.0/24)",
        """[Router 2811 (Fa0/0: 10.11.12.1/24)]  <-- DHCP + TFTP (option 150) + SCCP (port 2000)
                 |  (Fa0/1, Trunk/Voice VLAN 1)
      [Switch 2960-24TT]
       |    |    |    |    |   (Fa0/2 s.d. Fa0/6 -> switchport voice vlan 1)
     IP0  IP1  IP2  IP3  IP4   (5x IP Phone 7960: nomor 11111 s.d. 55555)""",
    )
    add_styled_table(
        doc,
        ["Perangkat / Interface", "IP Address / Rentang", "Subnet Mask", "Peran dalam Simulasi"],
        [
            ["Router 2811 (Fa0/0)", "10.11.12.1", "255.255.255.0", "Default Gateway, DHCP Server, TFTP (option 150), Telephony Server"],
            ["Switch 2960 (Fa0/1–24)", "Layer 2 (Voice VLAN 1)", "—", "Meneruskan lalu lintas suara ke seluruh IP Phone"],
            ["IP Phone 7960 (5 unit)", "10.11.12.2 – .254 (DHCP)", "255.255.255.0", "Klien SCCP (11111, 22222, 33333, 44444, 55555)"],
        ],
        [4.2, 4.0, 3.0, 6.2],
        code_cols=(1, 2),
    )
    add_callout(
        doc,
        "Koreksi Miskonsepsi Jobsheet Lama (Wajib Dipahami!)",
        [
            "• option 150 ip 10.11.12.1 memberi tahu IP Phone alamat server TFTP untuk mengunduh konfigurasi — BUKAN jumlah maksimal IP.",
            "• max-dn 5 menentukan batas jumlah directory number (saluran nomor), BUKAN panjang digit nomor telepon.",
            "• switchport voice vlan 1 menandai port agar memisahkan trafik suara ke VLAN 1.",
            "• Port 2000 pada telephony-service memakai protokol Cisco SCCP (Skinny), berbeda dengan SIP (port 5060) di pertemuan berikutnya.",
        ],
        bg=TEAL_BG,
        border=TEAL,
        title_rgb=RGB_TEAL,
    )

    add_section_heading(doc, "C. Langkah Kerja Konfigurasi")
    add_sub_heading(doc, "1. Susun Topologi & Pasang Adaptor Daya IP Phone")
    add_bullet(doc, "Kabel & Daya: ", "Hubungkan Router (Fa0/0) → Switch (Fa0/1) → 5 IP Phone (Fa0/2–Fa0/6) memakai kabel Straight. Buka tab Physical tiap IP Phone lalu pasang adaptor dayanya.")

    add_sub_heading(doc, "2. Konfigurasi IP Router, DHCP Pool, & Telephony Service (Router 2811)")
    add_code_block(
        doc,
        """Router> enable
Router# configure terminal
Router(config)# interface fa0/0
Router(config-if)# ip address 10.11.12.1 255.255.255.0
Router(config-if)# no shutdown
Router(config-if)# exit

Router(config)# ip dhcp excluded-address 10.11.12.1
Router(config)# ip dhcp pool voice
Router(dhcp-config)# network 10.11.12.0 255.255.255.0
Router(dhcp-config)# default-router 10.11.12.1
Router(dhcp-config)# option 150 ip 10.11.12.1
Router(dhcp-config)# exit

Router(config)# telephony-service
Router(config-telephony)# ip source-address 10.11.12.1 port 2000
Router(config-telephony)# max-dn 5
Router(config-telephony)# max-ephones 5
Router(config-telephony)# auto assign 1 to 5
Router(config-telephony)# ephone-dn 1
Router(config-ephone-dn)# number 11111
Router(config-ephone-dn)# ephone-dn 2
Router(config-ephone-dn)# number 22222
Router(config-ephone-dn)# ephone-dn 3
Router(config-ephone-dn)# number 33333
Router(config-ephone-dn)# ephone-dn 4
Router(config-ephone-dn)# number 44444
Router(config-ephone-dn)# ephone-dn 5
Router(config-ephone-dn)# number 55555
Router(config-ephone-dn)# end""",
        "CLI Router 2811 — Interface, DHCP Option 150, & Telephony Service (Titik Cek 1.1 – 1.3)",
    )

    add_sub_heading(doc, "3. Konfigurasi Voice VLAN pada Switch & Uji Panggilan (Titik Cek 1.4)")
    add_code_block(
        doc,
        """Switch> enable
Switch# configure terminal
Switch(config)# interface range fa0/1-24
Switch(config-if-range)# switchport voice vlan 1
Switch(config-if-range)# end""",
        "CLI Switch 2960 — Voice VLAN",
    )
    add_bullet(doc, "Uji Panggilan: ", "Buka GUI IP Phone 0 (11111) dan IP Phone 1 (22222), tekan 22222 lalu angkat gagang di IP Phone 1. Pastikan status menjadi Connected.")

    add_section_heading(doc, "D. Hasil Pengamatan Siswa & Verifikasi Titik Cek")
    add_titik_cek_table(
        doc,
        [
            ("1.1", "show ip interface brief: Fa0/0 ber-IP 10.11.12.1 status up/up.", "Status Fa0/0: _____________"),
            ("1.2", "IP Phone memperoleh alamat IP dari DHCP pool voice.", "IP Phone 0: _______________"),
            ("1.3", "Layar tiap IP Phone menampilkan nomor 11111–55555.", "Nomor tampil: _____________"),
            ("1.4", "Panggilan antar-IP Phone tersambung (Connected).", "11111 ↔ 22222: ____________"),
        ],
    )

    add_analisis_box(
        doc,
        "E. Pertanyaan Analisis & Refleksi",
        [
            "Apa yang terjadi jika perintah option 150 ip 10.11.12.1 tidak dimasukkan ke dalam DHCP pool voice?",
            "Mengapa Cisco Packet Tracer memakai port 2000 pada telephony-service, dan apa bedanya dengan protokol SIP?",
            "Langkah tangga bantuan mana yang paling membantu kamu menyelesaikan kendala hari ini?",
        ],
    )

    add_rubrik_dan_nilai(
        doc,
        "F. Rubrik Penilaian Praktikum (Untuk Guru)",
        "Pahami perintahnya, jangan sekadar menyalin—satu opsi DHCP yang keliru dapat menghentikan seluruh telepon.",
    )

    out = os.path.join(OUT_DIR, "01_LKPD_1_Simulasi_Telepon_IP_Packet_Tracer.docx")
    doc.save(out)
    return out


# ===========================================================================
# 2. LKPD 2 — Server Softswitch: Jaringan & DHCP (Debian 9)
# ===========================================================================
def build_lkpd_2():
    doc = init_doc(doc_label="LKPD 2")
    add_banner(
        doc,
        "Lembar Kerja Peserta Didik · Pertemuan 2 (TP 2.3.3)",
        "LKPD 2: Penyiapan Server Softswitch — IP Statis & DHCP (Debian 9)",
        "Zona A — Praktik Mandiri (1 PC : 1 VM Pribadi) | Alokasi: 50 Menit | Titik Cek: 2.1 – 2.4",
    )
    add_identity_box(doc, "No. PC / Nama VM", "PC ____  |  VM Debian: Absen ____")
    add_tangga_bantuan_strip(doc)

    add_section_heading(doc, "A. Tujuan & Alat/Bahan")
    doc.add_paragraph(
        "Peserta didik mampu mengonfigurasi VM Debian 9 sebagai server jaringan dengan alamat IP statis "
        "dan layanan isc-dhcp-server pada interface yang tepat, sehingga IP Phone fisik (Yealink) memperoleh "
        "alamat IP otomatis dalam segmen praktik."
    )
    add_bullet(doc, "Alat & Bahan: ", "1 PC Lab dengan VMware Workstation · 1 VM Debian 9 pribadi (nama sesuai nomor absen) + ISO DVD 2 Debian · 1 IP Phone Yealink T19 E2 · Switch praktik & kabel UTP.")

    add_section_heading(doc, "B. Topologi Praktik & Tabel Pengalamatan IP")
    add_topology_box(
        doc,
        "Topologi Jaringan Praktik Server VoIP (Adapter VMware: Bridged)",
        """[PC Host Lab] ---> [VM Debian 9 "ServerVoIP"] (ens33 Bridged: 11.12.13.1/24, DHCP Server)
       |                                                          |
       +-----------------> [Switch Praktik VoIP] <----------------+
                                   |
                         [IP Phone Yealink T19 E2] (Port INTERNET -> DHCP 11.12.13.10–.100)""",
    )
    add_styled_table(
        doc,
        ["Perangkat / Interface", "IP Address", "Subnet Mask", "Gateway / Keterangan"],
        [
            ["VM Debian (ens33 / Bridged)", "11.12.13.1*", "255.255.255.0", "IP Statis Server VoIP & DHCP Server (*atau subnet meja dari guru)"],
            ["PC Host (LAN Praktik)", "11.12.13.2", "255.255.255.0", "Gateway 11.12.13.1 (untuk akses Zoiper/uji ping ke VM)"],
            ["IP Phone Yealink (Port INTERNET)", "Otomatis (DHCP)", "255.255.255.0", "Rentang pool 11.12.13.10 – 11.12.13.100 dari isc-dhcp-server"],
        ],
        [4.5, 3.6, 3.0, 6.3],
        code_cols=(1, 2),
    )
    add_callout(
        doc,
        "Aturan Wajib Sebelum Mulai (Hindari 3 Kesalahan Paling Sering!)",
        [
            "• Adapter jaringan VMware HARUS diset ke mode Bridged ke kartu LAN praktik (bukan NAT!) agar IP Phone dapat menjangkau server DHCP.",
            "• Saat membuat backup file konfigurasi, selalu tulis jalur tujuan lengkap (/etc/dhcp/dhcpd.conf.asli). Jika ditulis cp -a /etc/dhcp/dhcpd.conf dhcpd.conf.asli dari folder /, file akan tersimpan di / dan sulit ditemukan!",
            "• Pastikan INTERFACESv4=\"ens33\" (sesuai nama interface dari ip a) terisi sebelum me-restart layanan DHCP.",
        ],
    )

    add_section_heading(doc, "C. Langkah Kerja Konfigurasi")
    add_sub_heading(doc, "1. Cek Adapter VMware & Verifikasi IP Statis Server (Titik Cek 2.1)")
    add_bullet(doc, "VMware: ", "Pastikan Network Adapter VM Debian = Bridged (Connected). Nyalakan VM lalu login sebagai root.")
    add_code_block(
        doc,
        """# Cek nama interface jaringan (mis. ens33) dan IP saat ini:
ip a

# Pastikan /etc/network/interfaces berisi IP statis yang sesuai:
auto lo
iface lo inet loopback

allow-hotplug ens33
iface ens33 inet static
    address 11.12.13.1/24
    gateway 11.12.13.1
    dns-nameservers 11.12.13.1
    dns-search voip.com""",
        "Verifikasi & Konfigurasi /etc/network/interfaces",
    )

    add_sub_heading(doc, "2. Pasang isc-dhcp-server & Backup Konfigurasi Aman (Titik Cek 2.2)")
    add_code_block(
        doc,
        """# Jika apt meminta DVD, hubungkan ISO DVD 2 di VMware lalu jalankan:
apt-cdrom add
apt-get install isc-dhcp-server -y

# Backup dengan jalur lengkap:
cp -a /etc/dhcp/dhcpd.conf /etc/dhcp/dhcpd.conf.asli
ls -l /etc/dhcp/dhcpd.conf.asli""",
        "Instalasi & Backup /etc/dhcp/dhcpd.conf.asli",
    )

    add_sub_heading(doc, "3. Atur Rentang DHCP & Interface Layanan (Titik Cek 2.3)")
    add_code_block(
        doc,
        """# 1) Edit /etc/dhcp/dhcpd.conf (hapus # pada blok internal subnet lalu sesuaikan):
subnet 11.12.13.0 netmask 255.255.255.0 {
  range 11.12.13.10 11.12.13.100;
  option domain-name-servers 11.12.13.1;
  option domain-name "voip.com";
  option routers 11.12.13.1;
  option broadcast-address 11.12.13.255;
  default-lease-time 600;
  max-lease-time 7200;
}

# 2) Edit /etc/default/isc-dhcp-server dan isi interface yang aktif:
INTERFACESv4="ens33"
INTERFACESv6=""

# 3) Restart layanan dan cek statusnya:
/etc/init.d/isc-dhcp-server restart
systemctl status isc-dhcp-server""",
        "Konfigurasi DHCP Pool & Service Status",
    )

    add_sub_heading(doc, "4. Uji Pemberian IP pada IP Phone Yealink (Titik Cek 2.4)")
    add_bullet(doc, "Pengujian Fisik: ", "Pastikan kabel LAN masuk ke port INTERNET (bukan port PC) pada IP Phone Yealink. Tunggu 10–15 detik, lalu tekan tombol Menu → Status pada layar IP Phone.")

    add_section_heading(doc, "D. Hasil Pengamatan Siswa & Verifikasi Titik Cek")
    add_titik_cek_table(
        doc,
        [
            ("2.1", "VM Bridged; ip a menampilkan 11.12.13.1/24 (subnet meja).", "Nama & IP interface: __________"),
            ("2.2", "isc-dhcp-server terpasang & backup /etc/dhcp/dhcpd.conf.asli ada.", "Ukuran file backup: ___________"),
            ("2.3", "INTERFACESv4 terisi; systemctl status bernilai active (running).", "Status service: _______________"),
            ("2.4", "IP Phone (Menu → Status) memperoleh IP di rentang .10–.100.", "IP didapat Yealink: ___________"),
        ],
    )

    add_analisis_box(
        doc,
        "E. Pertanyaan Analisis & Pemecahan Masalah",
        [
            "Mengapa IP Phone fisik gagal mendapat IP jika adapter VMware dibiarkan pada mode NAT?",
            "Apa yang terjadi ketika layanan isc-dhcp-server di-restart bila baris INTERFACESv4 di /etc/default/isc-dhcp-server dikosongkan?",
            "Mengapa kita wajib menuliskan path lengkap /etc/dhcp/dhcpd.conf.asli saat membackup file konfigurasi dari direktori /?",
        ],
    )

    add_rubrik_dan_nilai(
        doc,
        "F. Rubrik Penilaian Praktikum (Untuk Guru)",
        "Jaringan yang rapi dimulai dari lapisan paling bawah: pastikan IP dan Bridge benar sebelum menyalahkan Asterisk.",
    )

    out = os.path.join(OUT_DIR, "02_LKPD_2_Server_Softswitch_DHCP_Debian9.docx")
    doc.save(out)
    return out


# ===========================================================================
# 3. LKPD 3 — Asterisk, Dial Plan & Registrasi Klien
# ===========================================================================
def build_lkpd_3():
    doc = init_doc(doc_label="LKPD 3")
    add_banner(
        doc,
        "Lembar Kerja Peserta Didik · Pertemuan 3 (TP 2.3.4 & 2.3.5)",
        "LKPD 3: Konfigurasi Extension, Dial Plan Asterisk & Registrasi Klien",
        "Zona A — Praktik Mandiri (1 PC : 1 VM) | Alokasi: 50 Menit | Titik Cek: 3.1 – 3.5",
    )
    add_identity_box(doc, "No. PC / Nama VM", "PC ____  |  VM Debian: Absen ____")
    add_tangga_bantuan_strip(doc)

    add_section_heading(doc, "A. Tujuan & Alat/Bahan")
    doc.add_paragraph(
        "Peserta didik mampu memasang layanan Asterisk, mendefinisikan akun extension pada sip.conf, "
        "menyusun aturan dial plan pada extensions.conf dengan konteks yang serasi, mendaftarkan klien "
        "Zoiper5, IP Phone Yealink, serta ATA + telepon analog hingga panggilan dua arah berhasil."
    )
    add_bullet(doc, "Alat & Bahan: ", "VM Debian 9 dari P2 (IP statis & DHCP aktif) · Zoiper5 pada PC Host · IP Phone Yealink T19 E2 · 1 set ATA Grandstream + telepon analog (bergiliran).")

    add_section_heading(doc, "B. Topologi Akun & Tabel Parameter Klien SIP")
    add_topology_box(
        doc,
        "Arsitektur Registrasi & Panggilan SIP (Port UDP 5060)",
        """[Yealink T19 E2: Ext 101] <---- SIP UDP 5060 ----> [Asterisk Server: 11.12.13.1]
[Zoiper5 PC Host: Ext 102] <---- SIP UDP 5060 ---->   |- sip.conf       (Akun & context)
[ATA + Analog:    Ext 103] <---- (bergiliran) ----->   |- extensions.conf (Dial plan [voice])""",
    )
    add_styled_table(
        doc,
        ["Perangkat Klien", "Extension / User", "Password (Secret)", "Context", "SIP Server & Transport"],
        [
            ["IP Phone Yealink T19 E2", "101", "SandiVoip101! (≠ 101)", "voice", "11.12.13.1 (SIP UDP 5060)"],
            ["Softphone Zoiper5 (PC)", "102", "SandiVoip102! (≠ 102)", "voice", "102@11.12.13.1 (SIP UDP 5060)"],
            ["ATA Grandstream + Analog", "103 (bergiliran)", "Sesuai sip.conf", "voice", "11.12.13.1 (sesuai panduan guru)"],
        ],
        [4.0, 2.7, 3.6, 2.0, 5.1],
        center_cols=(1, 3),
        code_cols=(1, 2, 3),
    )
    add_callout(
        doc,
        "Aturan Keamanan, Sinkronisasi Konteks, & Versi Modern",
        [
            "• Dilarang menyamakan secret dengan nomor extension (mis. 11111/11111 di jobsheet lama) karena rawan dibajak!",
            "• Nama context= di sip.conf harus sama persis dengan [nama_konteks] di extensions.conf, dan Asterisk WAJIB di-restart setelah diedit.",
            "• Catatan versi: lab luring memakai Debian 9 & chan_sip (sip.conf); Asterisk versi modern menggunakan PJSIP (pjsip.conf).",
        ],
    )

    add_section_heading(doc, "C. Langkah Kerja Konfigurasi")
    add_sub_heading(doc, "1. Instalasi Asterisk & Backup Berkas Konfigurasi (Titik Cek 3.1)")
    add_code_block(
        doc,
        """apt-get install asterisk -y
cp -a /etc/asterisk/sip.conf /etc/asterisk/sip.conf.asli
cp -a /etc/asterisk/extensions.conf /etc/asterisk/extensions.conf.asli
ls -l /etc/asterisk/*.asli""",
        "Instalasi Asterisk & Backup Aman",
    )

    add_sub_heading(doc, "2. Konfigurasi Akun (sip.conf) & Dial Plan (extensions.conf) (Titik Cek 3.2)")
    add_code_block(
        doc,
        """# Tambahkan di bagian paling bawah /etc/asterisk/sip.conf:
[101]
context = voice
type = friend
username = 101
secret = SandiVoip101!
host = dynamic
videosupport = yes

[102]
context = voice
type = friend
username = 102
secret = SandiVoip102!
host = dynamic
videosupport = yes""",
        "Konfigurasi /etc/asterisk/sip.conf",
    )
    add_code_block(
        doc,
        """# Tambahkan di bagian paling bawah /etc/asterisk/extensions.conf:
[voice]
exten => 101,1,Dial(SIP/101)
exten => 101,n,Hangup()
exten => 102,1,Dial(SIP/102)
exten => 102,n,Hangup()

# Restart Asterisk dan periksa status peers:
/etc/init.d/asterisk restart
asterisk -rx "sip show peers" """,
        "Konfigurasi /etc/asterisk/extensions.conf & Restart",
    )

    add_sub_heading(doc, "3. Registrasi Klien & Uji Panggilan Dua Arah (Titik Cek 3.3 – 3.5)")
    add_bullet(doc, "Yealink T19 E2 (101): ", "Buka Menu/Web UI → Account → Register Name & User Name = 101, Password = SandiVoip101!, SIP Server1 = 11.12.13.1 → Save. Cek status: Registered.")
    add_bullet(doc, "Zoiper5 PC (102): ", "Login dengan 102@11.12.13.1 dan secret-nya → pilih SIP UDP → pastikan status tercentang hijau Registered.")
    add_bullet(doc, "Uji Panggilan & ATA: ", "Hubungi 102 dari 101 dan sebaliknya (cek suara dua arah). Secara bergiliran, uji panggilan dengan ATA Grandstream + telepon analog di meja demonstrasi.")

    add_section_heading(doc, "D. Hasil Pengamatan Siswa & Verifikasi Titik Cek")
    add_titik_cek_table(
        doc,
        [
            ("3.1", "Asterisk terpasang; backup sip.conf.asli & extensions.conf.asli ada.", "Output ls *.asli: _____________"),
            ("3.2", "Akun di sip.conf (secret ≠ ext), [voice] di extensions.conf, & restart.", "Status sip show peers: ________"),
            ("3.3", "Zoiper5 (SIP UDP) dan Yealink berstatus Registered.", "Host/IP peer 101 & 102: _______"),
            ("3.4", "Panggilan dua arah 101 ↔ 102 berdering & suara jelas kedua sisi.", "Hasil uji 101 ↔ 102: __________"),
            ("3.5", "(Bergiliran) ATA + telepon analog berhasil memanggil extension lain.", "Hasil uji ATA: ________________"),
        ],
    )

    add_analisis_box(
        doc,
        "E. Pertanyaan Analisis & Pemahaman Konsep",
        [
            "Mengapa sebuah IP Phone yang statusnya sudah Registered tetap bisa mendapat balasan 404 Not Found saat menelepon nomor lain?",
            "Apa fungsi prioritas kedua exten => 101,n,Hangup() di extensions.conf, dan apa akibatnya bila Asterisk tidak di-restart setelah mengedit sip.conf?",
            "Mengapa menyamakan nilai secret dengan nomor extension (mis. 101/101) berbahaya dalam layanan VoIP?",
        ],
    )

    add_rubrik_dan_nilai(
        doc,
        "F. Rubrik Penilaian Praktikum (Untuk Guru)",
        "Status Registered hanyalah pintu gerbang—dial plan yang menentukan panggilan sampai ke tujuan.",
    )

    out = os.path.join(OUT_DIR, "03_LKPD_3_Asterisk_DialPlan_dan_Registrasi_Klien.docx")
    doc.save(out)
    return out


# ===========================================================================
# 4. LKPD 4 — Troubleshooting Layanan VoIP & Kualitas Suara
# ===========================================================================
def build_lkpd_4():
    doc = init_doc(doc_label="LKPD 4")
    add_banner(
        doc,
        "Lembar Kerja Peserta Didik · Pertemuan 4 (TP 2.3.6)",
        "LKPD 4: Diagnosis & Perbaikan Gangguan Layanan VoIP (Berpasangan)",
        "Zona A — Praktik Troubleshooting | Alokasi: 35–50 Menit | 5 Fase Jonassen & Hung + WinMTR",
    )
    add_identity_box(doc, "Pasangan & Skenario", "Server: __________ | Klien: __________ | Skenario #___")
    add_tangga_bantuan_strip(doc)

    add_section_heading(doc, "A. Tujuan, Alat/Bahan & Aturan Main Troubleshooting")
    doc.add_paragraph(
        "Peserta didik mampu mendiagnosis gangguan layanan VoIP secara runtut dari lapisan jaringan, registrasi, "
        "hingga panggilan menggunakan penalaran 5 fase Jonassen & Hung (2006), memperbaiki akar masalahnya, "
        "membuktikan panggilan dua arah, serta mengevaluasi kualitas jalur suara dengan WinMTR."
    )
    add_callout(
        doc,
        "Aturan Main Zona A (Jangan Ubah Konfigurasi Secara Acak!)",
        [
            "• Kerja Berpasangan: Satu siswa mengoperasikan VM Server Asterisk, satu siswa memegang Klien (Zoiper5 / IP Phone).",
            "• Alur Diagnosis Berlapis: Pastikan Lapisan Jaringan (IP + ping) normal sebelum memeriksa Registrasi (sip.conf), dan pastikan Registrasi normal sebelum memeriksa Panggilan (extensions.conf).",
            "• Batas Bantuan: Gunakan Kartu Gejala → Cek di meja! Jatah Slip Bantuan maksimal 2 kali per pasangan per skenario.",
        ],
    )

    add_section_heading(doc, "B. Lembar Kerja 5 Fase Troubleshooting (Jonassen & Hung, 2006)")
    diag_rows = [
        ("1. Identifikasi Gejala\n(Symptom Recognition)",
         "Tuliskan gejala/pesan galat persis di layar IP Phone, Zoiper, atau terminal (mis. tanpa IP, 403 Forbidden, 404 Not Found, Request Timeout):",
         "\n\n"),
        ("2. Konstruksi Ruang Masalah\n(Problem Space Construction)",
         "Tentukan lapisan yang dicurigai (☐ Jaringan   ☐ Registrasi   ☐ Panggilan) dan lapisan apa yang sudah terbukti normal:",
         "\n\n"),
        ("3. Perumusan Hipotesis\n(Fault Hypothesis Generation)",
         "Tuliskan dugaan paling logis tentang akar penyebab gangguan beserta alasan kausalnya:",
         "\n\n"),
        ("4. Pengujian Hipotesis\n(Hypothesis Testing)",
         "Perintah/pengamatan pembeda apa yang dijalankan (mis. ip a, systemctl status isc-dhcp-server, sip show peers, asterisk -rvvv) dan apa hasilnya?",
         "\n\n"),
        ("5. Perbaikan & Verifikasi\n(Corrective Action & Verification)",
         "Perbaikan apa yang dilakukan, perintah reload/restart apa yang dijalankan, dan bagaimana bukti panggilan dua arah berhasil kembali?",
         "\n\n"),
    ]
    tbl = doc.add_table(rows=1 + len(diag_rows), cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color=BORDER_GRAY, sz="4")
    tbl.autofit = False
    hdr = tbl.rows[0]
    set_row_header(hdr)
    set_row_cant_split(hdr)
    for j, (h, w) in enumerate([("Fase Penalaran Diagnosis", 5.2), ("Catatan Pengamatan, Bukti Perintah, & Analisis Pasangan", 12.2)]):
        c = hdr.cells[j]
        c.width = Cm(w)
        set_cell_shading(c, NAVY)
        set_cell_margins(c, top=65, bottom=65, left=90, right=90)
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.font.bold = True
        r.font.size = Pt(9.2)
        r.font.color.rgb = RGB_WHITE

    for i, (fase, prompt, space) in enumerate(diag_rows):
        row = tbl.rows[i + 1]
        set_row_cant_split(row)
        c0, c1 = row.cells[0], row.cells[1]
        c0.width, c1.width = Cm(5.2), Cm(12.2)
        set_cell_shading(c0, ICE_BG)
        set_cell_shading(c1, WHITE)
        set_cell_margins(c0, top=65, bottom=65, left=90, right=90)
        set_cell_margins(c1, top=65, bottom=65, left=90, right=90)
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_after = Pt(0)
        r0 = p0.add_run(fase)
        r0.font.bold = True
        r0.font.size = Pt(9.0)
        r0.font.color.rgb = RGB_NAVY

        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(2)
        r1 = p1.add_run(prompt)
        r1.font.size = Pt(8.5)
        r1.font.italic = True
        r1.font.color.rgb = RGB_MUTED
        p2 = c1.add_paragraph(space)
        p2.paragraph_format.space_after = Pt(0)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(3)

    add_section_heading(doc, "C. Pengukuran Kualitas Jalur Suara (WinMTR vs Standar ITU-T G.114)")
    doc.add_paragraph(
        "Setelah panggilan pulih, jalankan WinMTR dari PC Host menuju IP server Asterisk selama ±30 detik. "
        "Bandingkan dengan standar ITU-T G.114 (latency satu arah ≤ 150 ms, packet loss ideal 0%)."
    )
    add_styled_table(
        doc,
        ["IP Server Tujuan", "Sent / Recv", "Loss (%)", "Avg (ms)", "Worst (ms)", "Simpulan Mutu Jalur"],
        [["", "", "", "", "", "☐ Baik (layak VoIP)   ☐ Perlu perbaikan"]],
        [3.3, 2.4, 2.0, 2.1, 2.3, 5.3],
        center_cols=(1, 2, 3, 4),
    )

    add_analisis_box(
        doc,
        "D. Pertanyaan Analisis Pasca-Diagnosis",
        [
            "Mengapa menguji layanan dengan satu perintah pembeda (mis. sip show peers atau ping) jauh lebih efektif daripada langsung mereset ulang VM dari snapshot?",
            "Jika hasil WinMTR menunjukkan Avg Latency 12 ms tetapi Packet Loss 18%, gangguan apa yang akan dirasakan pengguna saat menelepon?",
        ],
    )

    add_section_heading(doc, "E. Verifikasi Titik Cek & Penilaian Guru")
    add_titik_cek_table(
        doc,
        [
            ("4.1", "Diagnosis terdokumentasi runtut (fase 1–5 logis, tanpa ubah acak).", "Akar masalah: _________________"),
            ("4.2", "Gangguan pulih (panggilan dua arah OK) & hasil WinMTR tercatat.", "Loss / Avg: ___________________"),
        ],
    )
    add_rubrik_dan_nilai(
        doc,
        "F. Rubrik Penilaian Troubleshooting (Untuk Guru)",
        "Teknisi yang andal tidak menebak-nebak—ia membaca gejala, mengisolasi lapisan, menguji dugaan, dan membuktikan perbaikannya.",
    )

    out = os.path.join(OUT_DIR, "04_LKPD_4_Troubleshooting_Layanan_VoIP.docx")
    doc.save(out)
    return out


# ===========================================================================
# 5. Kartu Gejala → Cek (1 Halaman Lanskap, Siap Laminating di Meja)
# ===========================================================================
def build_kartu_gejala():
    doc = init_doc(landscape=True, margin_tb=1.0, margin_lr=1.1, doc_label="Kartu Gejala")
    add_banner(
        doc,
        "Alat Bantu Meja Lab · Tangga Bantuan Langkah 1",
        "KARTU GEJALA → CEK: DIAGNOSIS LAYANAN VoIP",
        "Periksa berurutan dari ATAS ke BAWAH (Jaringan → Registrasi → Panggilan). Berhenti di baris pertama yang cocok!",
        width_cm=27.5,
        show_logos=True,
    )

    rows = [
        ("JARINGAN", "IP phone / Zoiper tidak dapat IP (169.254.x.x atau kosong)",
         "Adapter VM sudah Bridged? Layanan DHCP berjalan?",
         "VMware → Network Adapter; systemctl status isc-dhcp-server"),
        ("JARINGAN", "Layanan isc-dhcp-server gagal start",
         "INTERFACESv4 sudah diisi? Ada salah ketik di dhcpd.conf?",
         "/etc/default/isc-dhcp-server; tail /var/log/syslog"),
        ("JARINGAN", "Klien tidak bisa ping ke server VoIP",
         "Kabel terpasang? IP satu subnet? VM menyala?",
         "ping 11.12.13.1; ip a"),
        ("INSTALASI", "Perintah apt-get meminta memasukkan disk",
         "ISO DVD 2 Debian belum ditambahkan ke repositori?",
         "Pasang ISO DVD 2 di VMware lalu jalankan: apt-cdrom add"),
        ("REGISTRASI", "Status Registration failed / 401 / 403",
         "User Name & Password klien sama persis dengan [akun] dan secret?",
         "/etc/asterisk/sip.conf"),
        ("REGISTRASI", "Request timeout saat klien melakukan registrasi",
         "Alamat SIP Server di klien benar? Layanan Asterisk berjalan?",
         "Pengaturan akun klien; systemctl status asterisk"),
        ("REGISTRASI", "Akun baru di sip.conf tidak dikenali klien",
         "Asterisk belum di-restart/reload setelah file diubah?",
         "/etc/init.d/asterisk restart; asterisk -rx \"sip show peers\""),
        ("PANGGILAN", "Status sudah Registered, tetapi panggilan gagal (404/ditolak)",
         "context di sip.conf sama dengan konteks di extensions.conf? Nomor ada di dial plan?",
         "/etc/asterisk/extensions.conf; asterisk -rvvv lalu coba telepon"),
        ("PANGGILAN", "Panggilan tersambung, tetapi suara putus-putus / patah",
         "Apakah terdapat packet loss atau latency tinggi di jalur?",
         "Jalankan WinMTR menuju IP server (target ≤ 150 ms)"),
        ("SIMULASI", "Packet Tracer: IP phone 7960 tidak mendapat nomor",
         "Adaptor daya terpasang? telephony-service, ephone-dn, option 150, voice vlan?",
         "show running-config pada Router & Switch"),
    ]

    tbl = doc.add_table(rows=1 + len(rows), cols=4)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color=BORDER_GRAY, sz="4")
    tbl.autofit = False

    widths = [2.6, 8.2, 8.6, 8.1]
    headers = ["Lapisan", "Gejala / Pesan Galat yang Terlihat", "Apa yang Harus Dicek Pertama", "Perintah / Lokasi Pemeriksaan"]
    hdr = tbl.rows[0]
    set_row_header(hdr)
    set_row_cant_split(hdr)
    for j, h in enumerate(headers):
        c = hdr.cells[j]
        c.width = Cm(widths[j])
        set_cell_shading(c, NAVY)
        set_cell_margins(c, top=55, bottom=55, left=75, right=75)
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        if j == 0:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.font.bold = True
        r.font.size = Pt(9.0)
        r.font.color.rgb = RGB_WHITE

    layer_colors = {
        "JARINGAN": ("DBEAFE", RGBColor(0x1E, 0x40, 0xAF)),
        "INSTALASI": ("F3E8FF", RGBColor(0x6B, 0x21, 0xA8)),
        "REGISTRASI": ("FEF3C7", RGBColor(0x92, 0x40, 0x0E)),
        "PANGGILAN": ("DCFCE7", RGBColor(0x16, 0x65, 0x34)),
        "SIMULASI": ("E2E8F0", RGBColor(0x33, 0x41, 0x55)),
    }

    for i, (lay, gej, cek, cmd) in enumerate(rows):
        row = tbl.rows[i + 1]
        set_row_cant_split(row)
        bg = ICE_BG if i % 2 == 1 else WHITE
        lbg, lrgb = layer_colors[lay]
        for j, val in enumerate([lay, gej, cek, cmd]):
            c = row.cells[j]
            c.width = Cm(widths[j])
            set_cell_shading(c, lbg if j == 0 else bg)
            set_cell_margins(c, top=44, bottom=44, left=70, right=70)
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.07
            r = p.add_run(val)
            if j == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                r.font.bold = True
                r.font.size = Pt(8.1)
                r.font.color.rgb = lrgb
            elif j == 3:
                r.font.name = FONT_CODE
                r.font.size = Pt(8.0)
                r.font.color.rgb = RGB_DARK
            else:
                r.font.size = Pt(8.6)
                r.font.color.rgb = RGB_DARK

    pf = doc.add_paragraph()
    pf.paragraph_format.space_before = Pt(4)
    pf.paragraph_format.space_after = Pt(0)
    rf = pf.add_run(
        "Alur Tangga Bantuan: (1) Kartu Gejala → Cek  ➜  (2) Petunjuk di LogiTrace / AI  ➜  (3) Tanya Teman Kelompok  ➜  (4) Isi Slip Bantuan Sebelum Memanggil Guru."
    )
    rf.font.size = Pt(8.6)
    rf.font.bold = True
    rf.font.color.rgb = RGB_TEAL

    out = os.path.join(OUT_DIR, "05_Kartu_Gejala_Cek_VoIP.docx")
    doc.save(out)
    return out


# ===========================================================================
# 6. Slip Bantuan Siswa (2 Slip Siap Gunting per Halaman A4)
# ===========================================================================
def add_one_slip(doc, slip_no):
    tbl = doc.add_table(rows=6, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color=NAVY, sz="6")
    tbl.autofit = False

    hdr = tbl.rows[0]
    set_row_cant_split(hdr)
    c0, c1 = hdr.cells[0], hdr.cells[1]
    c0.width, c1.width = Cm(12.8), Cm(4.6)
    set_cell_shading(c0, NAVY)
    set_cell_shading(c1, NAVY)
    set_cell_margins(c0, top=65, bottom=65, left=110, right=60)
    set_cell_margins(c1, top=45, bottom=45, left=40, right=100)
    c0.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    ph = c0.paragraphs[0]
    ph.paragraph_format.space_after = Pt(0)
    rh = ph.add_run(f"SLIP BANTUAN PRAKTIK VoIP · TANGGA BANTUAN LANGKAH 4 (#{slip_no})")
    rh.font.bold = True
    rh.font.size = Pt(9.6)
    rh.font.color.rgb = RGB_WHITE

    pr = c1.paragraphs[0]
    pr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    pr.paragraph_format.space_after = Pt(0)
    rr = pr.add_run("SMKN 4 Bandung · XI TKJ 1  ")
    rr.font.size = Pt(7.8)
    rr.font.color.rgb = RGB_TEAL_LIGHT
    if os.path.exists(LOGO_SMKN4):
        pr.add_run().add_picture(LOGO_SMKN4, height=Cm(0.55))

    fields = [
        ("Nama / No. Absen", "________________________________________   Kelompok: ☐ K1  ☐ K2"),
        ("LKPD & Titik Cek", "LKPD ____   Titik Cek: ____   |   No. PC / VM: ________"),
        ("Gejala / Pesan Galat Persis", "\n"),
        ("Sudah Dicoba (Wajib)", "☐ 1. Kartu gejala → cek     ☐ 2. Petunjuk LogiTrace / AI     ☐ 3. Tanya teman"),
        ("Dugaanku Penyebabnya", "\n"),
    ]
    for i, (lbl, val) in enumerate(fields):
        row = tbl.rows[i + 1]
        set_row_cant_split(row)
        ca, cb = row.cells[0], row.cells[1]
        ca.width, cb.width = Cm(4.9), Cm(12.5)
        set_cell_shading(ca, ICE_BG)
        set_cell_shading(cb, WHITE)
        set_cell_margins(ca, top=60, bottom=60, left=100, right=85)
        set_cell_margins(cb, top=60, bottom=60, left=95, right=95)

        pa = ca.paragraphs[0]
        pa.paragraph_format.space_after = Pt(0)
        ra = pa.add_run(lbl)
        ra.font.bold = True
        ra.font.size = Pt(9.0)
        ra.font.color.rgb = RGB_NAVY

        pb = cb.paragraphs[0]
        pb.paragraph_format.space_after = Pt(0)
        rb = pb.add_run(val)
        rb.font.size = Pt(9.0)
        rb.font.color.rgb = RGB_DARK


def build_slip_bantuan():
    doc = init_doc(margin_tb=1.4, margin_lr=1.8, doc_label="Slip Bantuan")
    add_one_slip(doc, 1)

    p_cut = doc.add_paragraph()
    p_cut.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cut.paragraph_format.space_before = Pt(12)
    p_cut.paragraph_format.space_after = Pt(12)
    rc = p_cut.add_run("✂  - - - - - - - - - - - - - - - - - - - -  potong di sini  - - - - - - - - - - - - - - - - - - - -  ✂")
    rc.font.size = Pt(8.5)
    rc.font.color.rgb = RGB_MUTED

    add_one_slip(doc, 2)

    p_note = doc.add_paragraph()
    p_note.paragraph_format.space_before = Pt(6)
    p_note.paragraph_format.space_after = Pt(0)
    rn = p_note.add_run("Catatan: Serahkan slip yang sudah terisi saat memanggil guru. Guru akan membantu menelusuri langkah yang terlewat.")
    rn.font.size = Pt(8.5)
    rn.font.italic = True
    rn.font.color.rgb = RGB_MUTED

    out = os.path.join(OUT_DIR, "06_Slip_Bantuan_Siswa.docx")
    doc.save(out)
    return out


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    outputs = [
        build_bahan_ajar(),
        build_lkpd_1(),
        build_lkpd_2(),
        build_lkpd_3(),
        build_lkpd_4(),
        build_kartu_gejala(),
        build_slip_bantuan(),
    ]
    for path in outputs:
        print("CREATED:", path)


if __name__ == "__main__":
    main()
