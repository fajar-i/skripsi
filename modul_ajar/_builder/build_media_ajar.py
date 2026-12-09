"""
Generator Media Ajar Presentasi Pendahuluan (P1-P4) - Tema Midnight Navy & Teal
Materi: Layanan VoIP (TP 2.3) - XI TKJ 1 SMKN 4 Bandung (TA 2026/2027)
Output: modul_ajar/media_ajar/*.pptx
"""

import os
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(HERE)
OUT_DIR = os.path.join(BASE_DIR, "media_ajar")
ASSETS_DIR = os.path.join(HERE, "assets")
LOGO_SMKN4 = os.path.join(ASSETS_DIR, "logo_smkn4.png")
LOGO_UPI = os.path.join(ASSETS_DIR, "logo_upi_white.png")

# Palette (Midnight Navy & Teal Trust)
C_DARK_BG = RGBColor(0x0B, 0x16, 0x2C)
C_DARK_SLICE = RGBColor(0x13, 0x29, 0x4B)
C_DARK_SLICE2 = RGBColor(0x0F, 0x3A, 0x52)
C_NAVY = RGBColor(0x1B, 0x36, 0x5D)
C_TEAL = RGBColor(0x0F, 0x76, 0x6E)
C_CYAN = RGBColor(0x22, 0xD3, 0xEE)
C_TEAL_LIGHT = RGBColor(0x99, 0xF6, 0xE4)
C_LIGHT_BG = RGBColor(0xF8, 0xFA, 0xFC)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_CARD_BORDER = RGBColor(0xCB, 0xD5, 0xE1)
C_TEXT = RGBColor(0x1E, 0x29, 0x3B)
C_MUTED = RGBColor(0x64, 0x74, 0x8B)
C_ICE = RGBColor(0xF0, 0xF5, 0xFA)
C_TEAL_SOFT = RGBColor(0xEC, 0xFD, 0xF5)
C_AMBER_BG = RGBColor(0xFF, 0xFB, 0xEB)
C_AMBER = RGBColor(0xD9, 0x77, 0x06)
C_AMBER_DARK = RGBColor(0x92, 0x40, 0x0E)
C_CODE_BG = RGBColor(0x0F, 0x17, 0x2A)
C_CODE_TEXT = RGBColor(0xE2, 0xE8, 0xF0)
C_BLUE_SOFT = RGBColor(0xDB, 0xEA, 0xFE)
C_BLUE_DARK = RGBColor(0x1E, 0x40, 0xAF)

FONT_MAIN = "Calibri"
FONT_CODE = "Consolas"


def new_prs():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs


def set_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill=None, line=None, line_pt=1.0, rounded=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded and len(sh.adjustments) > 0:
        sh.adjustments[0] = 0.04
    if fill is not None:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    else:
        sh.fill.background()
    if line is not None:
        sh.line.color.rgb = line
        sh.line.width = Pt(line_pt)
    else:
        sh.line.fill.background()
    return sh


def add_text(
    slide, x, y, w, h, text, size=14, bold=False, italic=False,
    color=C_TEXT, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, font=FONT_MAIN
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = font
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return tb


def add_bullets(slide, x, y, w, h, items, size=13.5, color=C_TEXT, lead_color=C_TEAL, space_after=6):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.15
        if isinstance(item, tuple):
            lead, body = item
            rb = p.add_run()
            rb.text = "▸ "
            rb.font.name = FONT_MAIN
            rb.font.size = Pt(size)
            rb.font.bold = True
            rb.font.color.rgb = lead_color
            rl = p.add_run()
            rl.text = lead + " "
            rl.font.name = FONT_MAIN
            rl.font.size = Pt(size)
            rl.font.bold = True
            rl.font.color.rgb = C_NAVY
            rt = p.add_run()
            rt.text = body
            rt.font.name = FONT_MAIN
            rt.font.size = Pt(size)
            rt.font.color.rgb = color
        else:
            rb = p.add_run()
            rb.text = "▸ " + item
            rb.font.name = FONT_MAIN
            rb.font.size = Pt(size)
            rb.font.color.rgb = color
    return tb


def add_header(slide, section_tag, title, footer_label, page_no):
    set_bg(slide, C_LIGHT_BG)
    # Small teal square badge + uppercase section tag (no underline!)
    add_rect(slide, 0.65, 0.45, 0.16, 0.16, fill=C_TEAL)
    add_text(slide, 0.90, 0.40, 9.5, 0.28, section_tag.upper(), size=10.5, bold=True, color=C_TEAL)
    add_text(slide, 0.65, 0.70, 11.8, 0.58, title, size=26, bold=True, color=C_DARK_BG)
    # Footer
    add_text(slide, 0.65, 7.05, 10.5, 0.28, f"{footer_label}  ·  SMKN 4 Bandung (XI TKJ 1)", size=9.5, color=C_MUTED)
    add_text(slide, 11.8, 7.05, 0.9, 0.28, str(page_no), size=9.5, bold=True, color=C_MUTED, align=PP_ALIGN.RIGHT)


def add_cover(prs, tag, title_top, title_accent, subtitle, meta_cards, meeting_label):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, C_DARK_BG)
    # Geometric accent panels on right (shifted right so long titles never crowd)
    p1 = slide.shapes.add_shape(MSO_SHAPE.PARALLELOGRAM, Inches(9.55), Inches(0), Inches(4.2), Inches(7.5))
    p1.fill.solid()
    p1.fill.fore_color.rgb = C_DARK_SLICE
    p1.line.fill.background()
    p2 = slide.shapes.add_shape(MSO_SHAPE.PARALLELOGRAM, Inches(10.85), Inches(0), Inches(3.0), Inches(7.5))
    p2.fill.solid()
    p2.fill.fore_color.rgb = C_DARK_SLICE2
    p2.line.fill.background()

    # Logos top right
    if os.path.exists(LOGO_SMKN4):
        slide.shapes.add_picture(LOGO_SMKN4, Inches(9.35), Inches(0.42), height=Inches(0.70))
    if os.path.exists(LOGO_UPI):
        slide.shapes.add_picture(LOGO_UPI, Inches(10.22), Inches(0.44), height=Inches(0.66))

    # Eyebrow tag + teal pill bar
    add_text(slide, 0.85, 1.35, 8.4, 0.35, tag.upper(), size=11.5, bold=True, color=C_CYAN)
    add_rect(slide, 0.85, 1.80, 0.70, 0.10, fill=C_CYAN)

    # Big 2-line title
    add_text(slide, 0.85, 2.05, 8.8, 0.72, title_top, size=33, bold=True, color=C_WHITE)
    add_text(slide, 0.85, 2.72, 9.0, 0.80, title_accent, size=33, bold=True, color=C_CYAN)
    add_text(slide, 0.85, 3.65, 8.6, 0.70, subtitle, size=16, color=C_CODE_TEXT)

    # 3 metadata cards at bottom left
    card_w = 2.65
    gap = 0.25
    for i, (k, v) in enumerate(meta_cards):
        cx = 0.85 + i * (card_w + gap)
        add_rect(slide, cx, 5.45, card_w, 1.15, fill=C_DARK_SLICE, line=C_TEAL, line_pt=1.0)
        add_text(slide, cx + 0.16, 5.60, card_w - 0.32, 0.28, k.upper(), size=9.5, bold=True, color=C_CYAN)
        add_text(slide, cx + 0.16, 5.92, card_w - 0.32, 0.55, v, size=14.5, bold=True, color=C_WHITE)

    add_text(slide, 0.85, 6.95, 8.5, 0.3, f"SMKN 4 Bandung · XI TKJ 1 (TA 2026/2027) · {meeting_label}", size=10, color=C_TEAL_LIGHT)
    return slide


def add_closing(prs, eyebrow, headline_white, headline_cyan, message, footer_note):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, C_DARK_BG)
    add_rect(slide, 0, 5.65, 13.333, 1.85, fill=C_DARK_SLICE2)

    add_text(slide, 0.90, 1.55, 9.0, 0.35, eyebrow.upper(), size=11.5, bold=True, color=C_CYAN)
    add_text(slide, 0.90, 2.05, 11.4, 0.85, headline_white, size=36, bold=True, color=C_WHITE)
    add_text(slide, 0.90, 2.82, 11.4, 0.85, headline_cyan, size=36, bold=True, color=C_CYAN)
    add_text(slide, 0.90, 3.85, 10.6, 1.1, message, size=16, italic=True, color=C_CODE_TEXT)

    if os.path.exists(LOGO_SMKN4):
        slide.shapes.add_picture(LOGO_SMKN4, Inches(9.35), Inches(6.05), height=Inches(0.65))
    if os.path.exists(LOGO_UPI):
        slide.shapes.add_picture(LOGO_UPI, Inches(10.18), Inches(6.08), height=Inches(0.62))
    add_text(slide, 0.90, 6.20, 8.0, 0.4, footer_note, size=11.5, color=C_TEAL_LIGHT)
    return slide


def add_code_card(slide, x, y, w, h, title, code_text, code_size=11.0):
    add_rect(slide, x, y, w, h, fill=C_CODE_BG, line=C_TEAL, line_pt=1.0, rounded=True)
    add_text(slide, x + 0.18, y + 0.12, w - 0.36, 0.30, title.upper(), size=9.5, bold=True, color=C_CYAN, font=FONT_MAIN)
    add_text(slide, x + 0.18, y + 0.44, w - 0.36, h - 0.56, code_text.strip("\n"), size=code_size, color=C_CODE_TEXT, font=FONT_CODE)


def add_card(slide, x, y, w, h, accent=C_TEAL, fill=C_WHITE, border=C_CARD_BORDER):
    add_rect(slide, x, y, w, h, fill=fill, line=border, line_pt=0.9)
    add_rect(slide, x, y, 0.09, h, fill=accent)


# ===========================================================================
# DECK 1 — Pertemuan 1: Konsep VoIP & Simulasi Packet Tracer
# ===========================================================================
def build_p1():
    prs = new_prs()
    footer = "Pertemuan 1 · Konsep & Simulasi VoIP (TP 2.3.1–2.3.2)"

    add_cover(
        prs,
        "Layanan VoIP · TP 2.3.1 & 2.3.2 · Station Rotation",
        "KONSEP VoIP &",
        "SIMULASI TELEPON IP",
        "Mengenal komponen softswitch, protokol pensinyalan SIP vs SCCP, aturan main kelas, dan simulasi Cisco Packet Tracer.",
        [("Pertemuan", "1 dari 4–5 (135')"), ("Asesmen Awal", "Pre-test Bentuk A"), ("Rotasi Awal", "K1 Zona A · K2 Zona B")],
        "Pertemuan 1",
    )

    # Slide 2: Tujuan & Alur P1
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s2, "Bagian 01 · Tujuan & Agenda", "Tujuan Belajar & Alur Pertemuan 1", footer, 2)
    add_card(s2, 0.65, 1.45, 5.9, 5.25, accent=C_TEAL)
    add_text(s2, 0.95, 1.65, 5.3, 0.4, "Target Kompetensi Hari Ini", size=17, bold=True, color=C_NAVY)
    add_bullets(s2, 0.95, 2.20, 5.3, 4.2, [
        ("TP 2.3.1:", "Menjelaskan fungsi komponen VoIP (softswitch, IP phone, softphone, ATA) dan membedakan protokol SIP vs SCCP."),
        ("TP 2.3.2:", "Mengonfigurasi telepon IP simulasi di Cisco Packet Tracer (IP router, DHCP pool + option 150, telephony-service, voice VLAN)."),
        ("Kebiasaan Kerja:", "Menggunakan Tangga Bantuan 4 langkah secara mandiri sebelum memanggil guru."),
    ], size=14, space_after=12)

    add_rect(s2, 6.85, 1.45, 5.83, 5.25, fill=C_DARK_BG)
    add_text(s2, 7.15, 1.65, 5.2, 0.4, "Susunan Waktu Pertemuan 1 (±135 Menit)", size=16, bold=True, color=C_CYAN)
    timeline = [
        ("10'", "Pendahuluan & Demo Tangga Bantuan"),
        ("40'", "Pre-test Bentuk A (LogiTrace, Mandiri)"),
        ("35'", "Rotasi 1: K1 di Zona A (PC) · K2 di Zona B (HP)"),
        ("5'",  "Transisi Zona (Simpan pekerjaan)"),
        ("35'", "Rotasi 2: Bertukar Zona"),
        ("10'", "Penutup: Bahas Miskonsepsi & Refleksi"),
    ]
    for i, (t, desc) in enumerate(timeline):
        yy = 2.22 + i * 0.68
        add_rect(s2, 7.15, yy, 0.80, 0.46, fill=C_TEAL)
        add_text(s2, 7.15, yy, 0.80, 0.46, t, size=13, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_text(slide=s2, x=8.10, y=yy, w=4.35, h=0.46, text=desc, size=13, color=C_CODE_TEXT, valign=MSO_ANCHOR.MIDDLE)

    # Slide 3: Station Rotation & Tangga Bantuan
    s3 = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s3, "Bagian 02 · Aturan Kelas", "Station Rotation & Tangga Bantuan 4 Langkah", footer, 3)
    steps = [
        ("01", "Kartu Gejala → Cek", "Baca pesan galat persisnya, lalu cocokkan dengan kartu di meja dari atas ke bawah."),
        ("02", "Petunjuk LogiTrace", "Buka petunjuk bertahap di LogiTrace atau telusuri pesan galat di sumber rujukan."),
        ("03", "Tanya Teman", "Diskusikan dengan teman satu meja atau satu kelompok sebelum menyentuh konfigurasi acak."),
        ("04", "Slip Bantuan → Guru", "Isi Slip Bantuan lebih dulu! Guru menanyakan langkah 1–3 yang sudah dicoba."),
    ]
    for i, (no, t, d) in enumerate(steps):
        cx = 0.65 + i * 3.07
        add_rect(s3, cx, 1.48, 2.88, 2.85, fill=C_WHITE, line=C_CARD_BORDER)
        add_rect(s3, cx, 1.48, 2.88, 0.72, fill=C_DARK_BG if i % 2 == 0 else C_TEAL)
        add_text(s3, cx + 0.16, 1.56, 2.5, 0.56, f"LANGKAH {no}", size=13, bold=True, color=C_CYAN if i % 2 == 0 else C_WHITE, valign=MSO_ANCHOR.MIDDLE)
        add_text(s3, cx + 0.16, 2.32, 2.56, 0.45, t, size=14.5, bold=True, color=C_NAVY)
        add_text(s3, cx + 0.16, 2.82, 2.56, 1.35, d, size=12.5, color=C_TEXT)

    # Two Zones bar
    add_card(s3, 0.65, 4.65, 5.9, 2.05, accent=C_NAVY, fill=C_ICE)
    add_text(s3, 0.92, 4.82, 5.4, 0.35, "ZONA A — Praktik Mandiri di PC (1 PC : 1 Siswa)", size=14.5, bold=True, color=C_NAVY)
    add_text(s3, 0.92, 5.22, 5.4, 1.25, "Kerjakan LKPD 1–4 bertahap sesuai Titik Cek. Siapkan bukti nyata agar guru bisa memeriksa dalam ≤ 10 detik.", size=13, color=C_TEXT)

    add_card(s3, 6.80, 4.65, 5.88, 2.05, accent=C_TEAL, fill=C_TEAL_SOFT)
    add_text(s3, 7.07, 4.82, 5.4, 0.35, "ZONA B — Asesmen Adaptif LogiTrace di Ponsel", size=14.5, bold=True, color=C_TEAL)
    add_text(s3, 7.07, 5.22, 5.4, 1.25, "Kerjakan 8–12 butir adaptif (±20'), baca ulang kesalahan, anotasi konfigurasi salah, dan susun rencana praktik Zona A.", size=13, color=C_TEXT)

    # Slide 4: Pemantik & Komponen VoIP
    s4 = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s4, "Bagian 03 · Konsep Dasar", "Komponen Utama Layanan VoIP", footer, 4)
    add_card(s4, 0.65, 1.45, 12.03, 1.05, accent=C_AMBER, fill=C_AMBER_BG, border=C_AMBER)
    add_text(s4, 0.95, 1.56, 11.4, 0.30, "PERTANYAAN PEMANTIK", size=10.5, bold=True, color=C_AMBER_DARK)
    add_text(s4, 0.95, 1.88, 11.4, 0.50, "“Mengapa dua IP phone yang sudah menyala dan tersambung kabel belum tentu bisa saling menelepon?”", size=15, bold=True, italic=True, color=C_TEXT)

    comps = [
        ("Softswitch / IP-PBX", "Server pengatur akun, registrasi klien, dan penyambungan panggilan (Asterisk / Cisco Router telephony-service)."),
        ("IP Phone", "Telepon fisik berbasis Ethernet yang memiliki alamat IP dan protokol SIP/SCCP (Yealink T19 E2, Cisco 7960)."),
        ("Softphone", "Aplikasi telepon di PC atau smartphone yang memanfaatkan headset/mikrofon (contoh: Zoiper5)."),
        ("ATA (Analog Adapter)", "Konverter yang menghubungkan pesawat telepon analog biasa ke jaringan IP VoIP (Grandstream ATA)."),
    ]
    for i, (ct, cd) in enumerate(comps):
        col = i % 2
        row = i // 2
        cx = 0.65 + col * 6.15
        cy = 2.80 + row * 1.98
        add_card(s4, cx, cy, 5.88, 1.75, accent=C_NAVY if col == 0 else C_TEAL)
        add_text(s4, cx + 0.25, cy + 0.20, 5.4, 0.38, ct, size=16, bold=True, color=C_NAVY)
        add_text(s4, cx + 0.25, cy + 0.66, 5.4, 0.95, cd, size=13.5, color=C_TEXT)

    # Slide 5: SIP vs SCCP & 3 Lapisan
    s5 = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s5, "Bagian 03 · Protokol Pensinyalan", "Perbedaan SIP vs SCCP dan Tiga Lapisan VoIP", footer, 5)
    add_rect(s5, 0.65, 1.48, 5.85, 3.25, fill=C_WHITE, line=C_CARD_BORDER)
    add_rect(s5, 0.65, 1.48, 5.85, 0.68, fill=C_NAVY)
    add_text(s5, 0.90, 1.56, 5.4, 0.52, "SIP (Session Initiation Protocol) · Port 5060", size=15.5, bold=True, color=C_WHITE, valign=MSO_ANCHOR.MIDDLE)
    add_bullets(s5, 0.90, 2.32, 5.35, 2.25, [
        ("Standar Terbuka:", "Dipakai Asterisk, Zoiper5, dan Yealink (Pertemuan 2–4)."),
        ("Pesan Utama:", "REGISTER, INVITE, ACK, BYE serta kode balasan 1xx–6xx."),
        ("Berkas Kunci:", "sip.conf (akun) & extensions.conf (dial plan)."),
    ], size=13)

    add_rect(s5, 6.83, 1.48, 5.85, 3.25, fill=C_WHITE, line=C_CARD_BORDER)
    add_rect(s5, 6.83, 1.48, 5.85, 0.68, fill=C_TEAL)
    add_text(s5, 7.08, 1.56, 5.4, 0.52, "SCCP (Cisco Skinny) · Port 2000", size=15.5, bold=True, color=C_WHITE, valign=MSO_ANCHOR.MIDDLE)
    add_bullets(s5, 7.08, 2.32, 5.35, 2.25, [
        ("Protokol Cisco:", "Dipakai Router 2811 & IP Phone 7960 di Packet Tracer (P1)."),
        ("Perintah Kunci:", "telephony-service, max-dn, ephone-dn, option 150."),
        ("Kenapa Dibedakan:", "Agar tidak tertukar dengan Asterisk SIP di pertemuan berikutnya."),
    ], size=13)

    add_rect(s5, 0.65, 5.02, 12.03, 1.72, fill=C_DARK_BG)
    add_text(s5, 0.95, 5.18, 11.4, 0.32, "URUTAN WAJIB LAYANAN VOIP (DARI BAWAH KE ATAS)", size=10.5, bold=True, color=C_CYAN)
    for i, (lt, ld) in enumerate([
        ("1. JARINGAN", "Perangkat dapat IP & bisa ping server"),
        ("2. REGISTRASI", "Akun dikenali oleh server softswitch"),
        ("3. PANGGILAN", "Dial plan mengarahkan nomor ke tujuan"),
    ]):
        lx = 0.95 + i * 3.90
        add_rect(s5, lx, 5.62, 3.55, 0.92, fill=C_DARK_SLICE, line=C_TEAL)
        add_text(s5, lx + 0.14, 5.70, 3.25, 0.30, lt, size=12, bold=True, color=C_CYAN)
        add_text(s5, lx + 0.14, 6.02, 3.25, 0.44, ld, size=11.5, color=C_WHITE)

    # Slide 6: Topologi & Koreksi Miskonsepsi
    s6 = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s6, "Bagian 04 · Praktik LKPD 1", "Topologi Simulasi & Koreksi Miskonsepsi Jobsheet", footer, 6)
    add_code_card(
        s6, 0.65, 1.48, 5.9, 5.20,
        "Topologi Packet Tracer (Subnet 10.11.12.0/24)",
        """[Router Cisco 2811]
  |-- Fa0/0 : 10.11.12.1/24 (Gateway + TFTP)
  |-- DHCP  : pool voice (option 150)
  |-- VoIP  : telephony-service (SCCP :2000)
          |
          v  (Kabel Straight)
[Switch 2960-24TT] -> Fa0/1-24: voice vlan 1
  |       |       |       |       |
 IP0     IP1     IP2     IP3     IP4
11111   22222   33333   44444   55555

Checklist Fisik di Packet Tracer:
[1] Pasang power adapter tiap IP Phone 7960!
[2] Pastikan link Router <-> Switch hijau.""",
        code_size=11.0,
    )
    fixes = [
        ("option 150 ip 10.11.12.1", "Alamat server TFTP untuk mengambil file konfigurasi IP Phone — BUKAN jumlah maksimal IP!"),
        ("max-dn 5", "Batas jumlah saluran/nomor telepon (directory number) — BUKAN panjang digit nomor."),
        ("switchport voice vlan 1", "Menetapkan VLAN khusus lalu lintas suara pada port switch."),
        ("Port 2000", "Port protokol Cisco SCCP (Skinny), bukan SIP UDP 5060."),
    ]
    for i, (ft, fd) in enumerate(fixes):
        yy = 1.48 + i * 1.32
        add_card(s6, 6.80, yy, 5.88, 1.15, accent=C_AMBER, fill=C_AMBER_BG, border=C_AMBER)
        add_text(s6, 7.05, yy + 0.12, 5.4, 0.32, ft, size=13, bold=True, color=C_AMBER_DARK, font=FONT_CODE)
        add_text(s6, 7.05, yy + 0.46, 5.4, 0.60, fd, size=12, color=C_TEXT)

    # Slide 7: CLI & Titik Cek 1.1–1.4
    s7 = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s7, "Bagian 05 · Panduan Ringkas", "Perintah Inti & Target Titik Cek 1.1–1.4", footer, 7)
    add_code_card(
        s7, 0.65, 1.48, 6.3, 5.20,
        "Ringkasan CLI Router 2811 & Switch 2960",
        """! 1. Interface & DHCP (Router 2811)
interface fa0/0
 ip address 10.11.12.1 255.255.255.0
 no shutdown
ip dhcp excluded-address 10.11.12.1
ip dhcp pool voice
 network 10.11.12.0 255.255.255.0
 default-router 10.11.12.1
 option 150 ip 10.11.12.1

! 2. Telephony & Switch
telephony-service
 ip source-address 10.11.12.1 port 2000
 max-dn 5 / max-ephones 5 / auto assign 1 to 5
 ephone-dn 1 -> number 11111 (s.d. 5 -> 55555)

Switch(config)# interface range fa0/1-24
Switch(config-if-range)# switchport voice vlan 1
Router# show ip interface brief   ! cek up/up""",
        code_size=10.5,
    )
    cks = [
        ("1.1", "Fa0/0 Up/Up", "show ip interface brief menampilkan 10.11.12.1 status up/up."),
        ("1.2", "DHCP Option 150", "IP Phone memperoleh IP 10.11.12.x dari pool voice."),
        ("1.3", "Nomor Extension", "Layar tiap IP Phone menampilkan nomor 11111–55555."),
        ("1.4", "Uji Panggilan", "Panggilan antar dua IP Phone berstatus Connected."),
    ]
    for i, (code, t, d) in enumerate(cks):
        yy = 1.48 + i * 1.32
        add_card(s7, 7.20, yy, 5.48, 1.15, accent=C_TEAL)
        add_rect(s7, 7.40, yy + 0.28, 0.62, 0.58, fill=C_NAVY)
        add_text(s7, 7.40, yy + 0.28, 0.62, 0.58, code, size=14, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_text(s7, 8.15, yy + 0.14, 4.35, 0.34, t, size=14, bold=True, color=C_NAVY)
        add_text(s7, 8.15, yy + 0.50, 4.35, 0.55, d, size=12, color=C_TEXT)

    add_closing(
        prs,
        "Pertemuan 1 · Selamat Berpraktik",
        "Pahami perintahnya,",
        "jangan sekadar menyalin.",
        "Gunakan Tangga Bantuan 4 langkah jika macet. Sebelum pulang, refleksikan: langkah bantuan mana yang paling menolongmu hari ini?",
        "TP 2.3.1–2.3.2 · Simulasi Telepon IP (Packet Tracer)",
    )
    out = os.path.join(OUT_DIR, "Media_Ajar_P1_Konsep_dan_Simulasi_VoIP.pptx")
    prs.save(out)
    return out


# ===========================================================================
# DECK 2 — Pertemuan 2: Server Softswitch & DHCP (Debian 9)
# ===========================================================================
def build_p2():
    prs = new_prs()
    footer = "Pertemuan 2 · Server Softswitch & DHCP (TP 2.3.3)"

    add_cover(
        prs,
        "Layanan VoIP · TP 2.3.3 · Station Rotation",
        "SERVER SOFTSWITCH:",
        "IP STATIS & DHCP (DEBIAN 9)",
        "Menyiapkan VM Debian pribadi sebagai penyedia alamat IP otomatis untuk perangkat IP Phone fisik di jaringan lab.",
        [("Pertemuan", "2 dari 4–5 (135')"), ("Rotasi", "2 × 50 Menit"), ("Rotasi Awal", "K2 Zona A · K1 Zona B")],
        "Pertemuan 2",
    )

    # Slide 2: Apersepsi & Tujuan
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s2, "Bagian 01 · Apersepsi & Tujuan", "Dari Router Simulasi ke Server Linux Nyata", footer, 2)
    add_card(s2, 0.65, 1.45, 12.03, 1.10, accent=C_AMBER, fill=C_AMBER_BG, border=C_AMBER)
    add_text(s2, 0.95, 1.56, 11.4, 0.28, "PERTANYAAN PEMANTIK", size=10.5, bold=True, color=C_AMBER_DARK)
    add_text(s2, 0.95, 1.88, 11.4, 0.52, "“Apa yang membedakan IP Phone 'tidak dapat IP', 'gagal registrasi', dan 'panggilan tidak tersambung'? Bagaimana membuktikannya?”", size=14.5, bold=True, italic=True, color=C_TEXT)

    add_card(s2, 0.65, 2.85, 5.85, 3.85, accent=C_NAVY)
    add_text(s2, 0.95, 3.05, 5.3, 0.38, "Jembatan Materi P1 → P2", size=16.5, bold=True, color=C_NAVY)
    add_bullets(s2, 0.95, 3.55, 5.3, 2.95, [
        ("Pertemuan 1:", "Router Cisco 2811 di Packet Tracer bertindak sebagai DHCP Server."),
        ("Pertemuan 2:", "Sekarang VM Debian 9 pribadi milikmu yang menjadi server jaringan & isc-dhcp-server untuk IP Phone Yealink fisik!"),
        ("Prinsip 1:1:", "1 siswa mengoperasikan 1 VM atas nama/absen sendiri (ada snapshot awal jika perlu reset)."),
    ], size=14, space_after=14)

    add_card(s2, 6.83, 2.85, 5.85, 3.85, accent=C_TEAL)
    add_text(s2, 7.13, 3.05, 5.3, 0.38, "Target Praktik Hari Ini (TP 2.3.3)", size=16.5, bold=True, color=C_TEAL)
    add_bullets(s2, 7.13, 3.55, 5.3, 2.95, [
        ("Cek 2.1:", "Mengatur adapter VMware ke Bridged & memverifikasi IP statis Debian (11.12.13.1/24)."),
        ("Cek 2.2:", "Memasang isc-dhcp-server & membackup dhcpd.conf dengan jalur lengkap."),
        ("Cek 2.3–2.4:", "Mengisi INTERFACESv4=\"ens33\", menyalakan service, dan memastikan IP Phone Yealink mendapat IP."),
    ], size=14, space_after=14)

    # Slide 3: Fokus Lapisan 1 + Topologi
    s3 = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s3, "Bagian 02 · Topologi & Lapisan", "Topologi Praktik Server DHCP (Fokus Lapisan Jaringan)", footer, 3)
    add_code_card(
        s3, 0.65, 1.48, 6.45, 3.40,
        "Topologi Fisik & Virtual (Adapter VMware: Bridged)",
        """[PC Host Lab]                [VM Debian 9: ServerVoIP]
 11.12.13.2/24                ens33 (Bridged): 11.12.13.1/24
      |                              |  (isc-dhcp-server)
      +------> [Switch VoIP] <-------+
                     |
         [IP Phone Yealink T19 E2]
         Port INTERNET -> DHCP .10–.100

Cek cepat: ping 11.12.13.1 dari PC Host harus Reply.""",
        code_size=10.5,
    )
    add_card(s3, 0.65, 5.10, 6.45, 1.60, accent=C_TEAL, fill=C_TEAL_SOFT)
    add_text(s3, 0.92, 5.25, 5.9, 0.32, "Mengapa HARUS Mode Bridged (Bukan NAT)?", size=14, bold=True, color=C_TEAL)
    add_text(s3, 0.92, 5.62, 5.9, 0.95, "Mode NAT mengisolasi VM di belakang IP host, sehingga broadcast DHCP Discover dari IP Phone Yealink di switch tidak pernah sampai ke VM Debian.", size=12.8, color=C_TEXT)

    add_rect(s3, 7.35, 1.48, 5.33, 5.22, fill=C_DARK_BG)
    add_text(s3, 7.65, 1.68, 4.75, 0.35, "TABEL PENGALAMATAN IP PRAKTIK", size=11, bold=True, color=C_CYAN)
    ip_rows = [
        ("VM Debian (ens33)", "11.12.13.1/24* (Statis & DHCP)"),
        ("PC Host (LAN)", "11.12.13.2/24 (Gateway .1)"),
        ("IP Phone Yealink", "11.12.13.10 – .100 (DHCP)"),
        ("Interface Wajib", "INTERFACESv4=\"ens33\""),
    ]
    for i, (k, v) in enumerate(ip_rows):
        yy = 2.25 + i * 0.96
        add_rect(s3, 7.65, yy, 4.73, 0.78, fill=C_DARK_SLICE, line=C_TEAL)
        add_text(s3, 7.82, yy + 0.08, 4.4, 0.28, k, size=11, bold=True, color=C_CYAN)
        add_text(s3, 7.82, yy + 0.36, 4.4, 0.34, v, size=12.5, color=C_WHITE, font=FONT_CODE)
    add_text(s3, 7.65, 6.20, 4.73, 0.35, "*atau subnet per meja sesuai arahan guru.", size=10.5, italic=True, color=C_TEAL_LIGHT)

    # Slide 4: 3 Jebakan Fatal
    s4 = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s4, "Bagian 03 · Pencegahan Kesalahan", "Tiga Jebakan Paling Sering di Pertemuan 2", footer, 4)
    traps = [
        ("01", "Adapter VMware Masih NAT", "IP Phone hanya mendapat 169.254.x.x atau kosong karena tidak satu segmen L2.", "VM Settings → Network Adapter → pilih Bridged (Connected)."),
        ("02", "Backup Tanpa Path Lengkap", "Mengetik cp -a /etc/dhcp/dhcpd.conf dhcpd.conf.asli dari / menyimpan backup di /, bukan /etc/dhcp/!", "Selalu tulis path penuh: cp -a /etc/dhcp/dhcpd.conf /etc/dhcp/dhcpd.conf.asli"),
        ("03", "INTERFACESv4 Dikosongkan", "isc-dhcp-server langsung gagal start setelah konfigurasi dhcpd.conf diubah.", "Buka /etc/default/isc-dhcp-server dan isi INTERFACESv4=\"ens33\" (sesuai ip a)."),
    ]
    for i, (no, t, prob, fix) in enumerate(traps):
        cx = 0.65 + i * 4.10
        add_rect(s4, cx, 1.48, 3.83, 5.20, fill=C_WHITE, line=C_CARD_BORDER)
        add_rect(s4, cx, 1.48, 3.83, 0.90, fill=C_NAVY)
        add_text(s4, cx + 0.20, 1.56, 3.4, 0.30, f"JEBAKAN {no}", size=10, bold=True, color=C_CYAN)
        add_text(s4, cx + 0.20, 1.86, 3.4, 0.42, t, size=14.5, bold=True, color=C_WHITE)
        add_text(s4, cx + 0.20, 2.58, 3.4, 0.28, "DAMPAK:", size=10, bold=True, color=C_AMBER_DARK)
        add_text(s4, cx + 0.20, 2.88, 3.4, 1.35, prob, size=13, color=C_TEXT)
        add_rect(s4, cx + 0.16, 4.45, 3.51, 2.00, fill=C_TEAL_SOFT, line=C_TEAL)
        add_text(s4, cx + 0.30, 4.58, 3.25, 0.28, "SOLUSI BENAR:", size=10, bold=True, color=C_TEAL)
        add_text(s4, cx + 0.30, 4.90, 3.25, 1.40, fix, size=12, bold=True, color=C_DARK_BG)

    # Slide 5: Ringkasan CLI & Titik Cek 2.1–2.4
    s5 = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s5, "Bagian 04 · Panduan Ringkas", "Perintah Konfigurasi & Target Titik Cek 2.1–2.4", footer, 5)
    add_code_card(
        s5, 0.65, 1.48, 6.35, 5.20,
        "Perintah Inti Debian 9 (LKPD 2)",
        """ip a                          # cek nama interface (ens33)
apt-cdrom add                 # pasang ISO DVD 2 bila diminta
apt-get install isc-dhcp-server -y
cp -a /etc/dhcp/dhcpd.conf /etc/dhcp/dhcpd.conf.asli

# /etc/dhcp/dhcpd.conf
subnet 11.12.13.0 netmask 255.255.255.0 {
  range 11.12.13.10 11.12.13.100;
  option routers 11.12.13.1;
  option domain-name-servers 11.12.13.1;
}

# /etc/default/isc-dhcp-server -> INTERFACESv4="ens33"
/etc/init.d/isc-dhcp-server restart
systemctl status isc-dhcp-server""",
        code_size=10.2,
    )
    cks = [
        ("2.1", "VM Bridged & IP Statis", "ip a menunjukkan 11.12.13.1/24 di ens33."),
        ("2.2", "Paket & Backup Aman", "/etc/dhcp/dhcpd.conf.asli tersimpan rapi."),
        ("2.3", "DHCP Service Running", "systemctl status bernilai active (running)."),
        ("2.4", "IP Phone Dapat IP", "Yealink Menu → Status mendapat IP .10–.100 (kabel di port INTERNET)."),
    ]
    for i, (code, t, d) in enumerate(cks):
        yy = 1.48 + i * 1.32
        add_card(s5, 7.25, yy, 5.43, 1.15, accent=C_TEAL)
        add_rect(s5, 7.45, yy + 0.28, 0.62, 0.58, fill=C_NAVY)
        add_text(s5, 7.45, yy + 0.28, 0.62, 0.58, code, size=14, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_text(s5, 8.20, yy + 0.14, 4.30, 0.34, t, size=14, bold=True, color=C_NAVY)
        add_text(s5, 8.20, yy + 0.50, 4.30, 0.55, d, size=12, color=C_TEXT)

    # Slide 6: Fokus Zona B & Pengingat Rotasi
    s6 = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s6, "Bagian 05 · Manajemen Zona", "Fokus Zona B & Persiapan Menuju Pertemuan 3", footer, 6)
    add_card(s6, 0.65, 1.55, 5.85, 4.95, accent=C_TEAL, fill=C_TEAL_SOFT)
    add_text(s6, 0.95, 1.75, 5.2, 0.4, "Aktivitas Zona B (Ponsel + LogiTrace)", size=16.5, bold=True, color=C_TEAL)
    add_bullets(s6, 0.95, 2.30, 5.2, 3.8, [
        ("Menit 0–20:", "Kerjakan 8–12 butir adaptif di LogiTrace tentang IP statis, mode Bridged vs NAT, dan konfigurasi dhcpd.conf."),
        ("Menit 20–40:", "Anotasi potongan dhcpd.conf / isc-dhcp-server yang salah & cocokkan dengan Kartu Gejala → Cek."),
        ("Menit 40–50:", "Tulis rencana Titik Cek 2.1–2.4 yang akan dikejar di Zona A."),
    ], size=13.5, space_after=12)

    add_card(s6, 6.83, 1.55, 5.85, 4.95, accent=C_NAVY)
    add_text(s6, 7.13, 1.75, 5.2, 0.4, "Target Penutup Pertemuan 2", size=16.5, bold=True, color=C_NAVY)
    add_bullets(s6, 7.13, 2.30, 5.2, 3.8, [
        ("Wajib Tercatat:", "Tuliskan alamat IP yang diperoleh IP Phone Yealink di kolom Hasil Aktual LKPD 2."),
        ("Cek Awal Masalah:", "Jika DHCP gagal, baca tail /var/log/syslog sebelum memanggil guru."),
        ("Penutup (20'):", "Pembahasan miskonsepsi terbanyak dari dasbor guru & tutor sebaya bagi yang belum mencapai Titik Cek 2.4."),
    ], size=13.5, space_after=12)

    add_closing(
        prs,
        "Pertemuan 2 · Selamat Berpraktik",
        "Jaringan yang rapi dimulai",
        "dari lapisan paling bawah.",
        "Pastikan IP statis, mode Bridged, dan DHCP berjalan mulus hari ini—minggu depan kita mengaktifkan server telepon Asterisk!",
        "TP 2.3.3 · Penyiapan Server Softswitch & DHCP (Debian 9)",
    )
    out = os.path.join(OUT_DIR, "Media_Ajar_P2_Server_Softswitch_DHCP.pptx")
    prs.save(out)
    return out


# ===========================================================================
# DECK 3 — Pertemuan 3: Asterisk, Dial Plan & Registrasi Klien
# ===========================================================================
def build_p3():
    prs = new_prs()
    footer = "Pertemuan 3 · Extension, Dial Plan & Registrasi (TP 2.3.4–2.3.5)"

    add_cover(
        prs,
        "Layanan VoIP · TP 2.3.4 & 2.3.5 · Station Rotation",
        "ASTERISK: EXTENSION,",
        "DIAL PLAN & REGISTRASI KLIEN",
        "Mengonfigurasi sip.conf dan extensions.conf, mendaftarkan Yealink, Zoiper5, serta ATA, dan menguji panggilan dua arah.",
        [("Pertemuan", "3 dari 4–5 (135')"), ("Rotasi", "2 × 50 Menit"), ("Rotasi Awal", "K1 Zona A · K2 Zona B")],
        "Pertemuan 3",
    )

    # Slide 2: Apersepsi & Tujuan
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s2, "Bagian 01 · Apersepsi & Pemantik", "Menghidupkan Registrasi & Panggilan pada Asterisk", footer, 2)
    add_card(s2, 0.65, 1.45, 12.03, 1.10, accent=C_AMBER, fill=C_AMBER_BG, border=C_AMBER)
    add_text(s2, 0.95, 1.56, 11.4, 0.28, "PERTANYAAN PEMANTIK", size=10.5, bold=True, color=C_AMBER_DARK)
    add_text(s2, 0.95, 1.88, 11.4, 0.52, "“Telepon kantor di sekolah masih memakai pesawat telepon analog biasa. Bagaimana telepon analog itu bisa ikut tersambung ke jaringan VoIP?”", size=14.5, bold=True, italic=True, color=C_TEXT)

    add_card(s2, 0.65, 2.85, 5.85, 3.85, accent=C_NAVY)
    add_text(s2, 0.95, 3.05, 5.3, 0.38, "Peta Tiga Lapisan Hari Ini", size=16.5, bold=True, color=C_NAVY)
    add_bullets(s2, 0.95, 3.55, 5.3, 2.95, [
        ("Lapisan 1 (P2):", "Sudah selesai — VM Debian punya IP statis & IP Phone dapat DHCP."),
        ("Lapisan 2 (TP 2.3.4):", "Registrasi akun di /etc/asterisk/sip.conf (User Name, secret, context)."),
        ("Lapisan 3 (TP 2.3.5):", "Aturan panggilan di /etc/asterisk/extensions.conf lalu uji Yealink ↔ Zoiper5 & ATA."),
    ], size=13.5, space_after=10)

    add_card(s2, 6.83, 2.85, 5.85, 3.85, accent=C_TEAL)
    add_text(s2, 7.13, 3.05, 5.3, 0.38, "Keterkaitan Dua Berkas Penting", size=16.5, bold=True, color=C_TEAL)
    add_bullets(s2, 7.13, 3.55, 5.3, 2.95, [
        ("sip.conf:", "Menentukan SIAPA yang boleh mendaftar dan ke CONTEXT mana ia masuk."),
        ("extensions.conf:", "Menentukan KE MANA panggilan diarahkan ketika tombol nomor ditekan."),
        ("Aturan Kritis:", "Status Registered TIDAK otomatis bisa menelepon jika context tidak cocok atau dial plan belum ada!"),
    ], size=13.5, space_after=10)

    # Slide 3: Diagram sip.conf -> extensions.conf
    s3 = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s3, "Bagian 02 · Arsitektur Asterisk", "Hubungan sip.conf dan extensions.conf", footer, 3)
    add_code_card(
        s3, 0.65, 1.50, 5.75, 4.15,
        "/etc/asterisk/sip.conf  (Lapisan Registrasi)",
        """[101]
context = voice        <-- HARUS sama persis!
type = friend
username = 101
secret = SandiVoip101! <-- JANGAN sama dgn 101
host = dynamic
videosupport = yes

[102]
context = voice
type = friend
username = 102
secret = SandiVoip102!
host = dynamic""",
        code_size=10.8,
    )
    add_code_card(
        s3, 6.93, 1.50, 5.75, 4.15,
        "/etc/asterisk/extensions.conf  (Lapisan Panggilan)",
        """[voice]                <-- Cocok dgn context!
exten => 101,1,Dial(SIP/101)
exten => 101,n,Hangup()

exten => 102,1,Dial(SIP/102)
exten => 102,n,Hangup()

# Setelah ubah file, WAJIB jalankan:
/etc/init.d/asterisk restart
asterisk -rx "sip show peers"
asterisk -rx "dialplan show voice" """,
        code_size=10.8,
    )
    add_rect(s3, 0.65, 5.92, 12.03, 0.85, fill=C_DARK_BG)
    add_text(s3, 0.90, 6.02, 11.5, 0.65, "Ingat: Nomor telepon di VoIP bukanlah sifat bawaan perangkat fisik—ia adalah konfigurasi akun & dial plan di server Asterisk!", size=14, bold=True, color=C_CYAN, valign=MSO_ANCHOR.MIDDLE)

    # Slide 4: Topologi Klien SIP & ATA
    s4 = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s4, "Bagian 03 · Klien VoIP", "Topologi Registrasi Yealink, Zoiper5 & ATA Analog", footer, 4)
    add_code_card(
        s4, 0.65, 1.48, 12.03, 2.35,
        "Arsitektur Panggilan SIP UDP (Port 5060)",
        """[IP Phone Yealink T19 E2 : Ext 101]  <=== SIP UDP 5060 ===>  [Server Asterisk Debian 9 : 11.12.13.1]
[Softphone Zoiper5 (PC)  : Ext 102]  <=== SIP UDP 5060 ===>    |- Terdaftar? Cek: asterisk -rx "sip show peers"
[ATA Grandstream + Analog: Ext 103]  <=== (Bergiliran) ====>    |- Gagal call? Cek: asterisk -rvvv""",
        code_size=11.2,
    )
    clients = [
        ("Yealink T19 E2 (Ext 101)", "Menu / Web UI → Account: Register Name = 101, User Name = 101, Password = SandiVoip101!, SIP Server1 = 11.12.13.1 → Save."),
        ("Zoiper5 PC (Ext 102)", "Login dengan 102@11.12.13.1 dan password-nya → pilih transport SIP UDP → pastikan centang hijau Registered."),
        ("ATA + Telepon Analog (Ext 103)", "Dikerjakan bergiliran di meja demonstrasi sesuai panduan guru untuk membuktikan perangkat analog bisa terhubung ke IP-PBX."),
    ]
    for i, (ct, cd) in enumerate(clients):
        cx = 0.65 + i * 4.10
        add_card(s4, cx, 4.10, 3.83, 2.60, accent=C_NAVY if i != 1 else C_TEAL)
        add_text(s4, cx + 0.22, 4.28, 3.4, 0.42, ct, size=14.5, bold=True, color=C_NAVY)
        add_text(s4, cx + 0.22, 4.82, 3.4, 1.68, cd, size=12.5, color=C_TEXT)

    # Slide 5: Aturan Keamanan & Versi Modern
    s5 = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s5, "Bagian 04 · Keamanan & Standar", "Keamanan Kredensial SIP & Catatan Versi Asterisk", footer, 5)
    add_card(s5, 0.65, 1.50, 5.85, 5.15, accent=C_AMBER, fill=C_AMBER_BG, border=C_AMBER)
    add_text(s5, 0.95, 1.70, 5.25, 0.42, "Jangan Samakan Secret dengan Extension!", size=16.5, bold=True, color=C_AMBER_DARK)
    add_bullets(s5, 0.95, 2.25, 5.25, 4.1, [
        ("Kebiasaan Lama Berisiko:", "Jobsheet rujukan menulis username = 11111 dan secret = 11111."),
        ("Bahayanya:", "Penyerang dapat menebak nomor & kata sandi sekaligus, lalu memakai akun untuk panggilan ilegal (toll fraud)."),
        ("Aturan Praktikum Kita:", "Gunakan sandi yang berbeda dari nomor extension (mis. SandiVoip101!)."),
    ], size=13.5, lead_color=C_AMBER_DARK, space_after=12)

    add_card(s5, 6.83, 1.50, 5.85, 5.15, accent=C_TEAL)
    add_text(s5, 7.13, 1.70, 5.25, 0.42, "Catatan Versi & Wajib Restart", size=16.5, bold=True, color=C_TEAL)
    add_bullets(s5, 7.13, 2.25, 5.25, 4.1, [
        ("Wajib Restart/Reload:", "Perubahan pada sip.conf dan extensions.conf hanya disimpan di disk sebelum Asterisk di-restart."),
        ("Backup Jalur Penuh:", "Simpan cadangan ke /etc/asterisk/sip.conf.asli dan extensions.conf.asli."),
        ("Perkembangan Modern:", "Debian 9 memakai chan_sip (sip.conf); Asterisk modern kini memakai modul PJSIP (pjsip.conf)."),
    ], size=13.5, space_after=12)

    # Slide 6: Titik Cek 3.1–3.5
    s6 = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s6, "Bagian 05 · Target Zona A", "Lima Titik Cek Praktik Pertemuan 3", footer, 6)
    cks = [
        ("3.1", "Instalasi & Backup Asterisk", "Paket asterisk terpasang; sip.conf.asli & extensions.conf.asli ada di /etc/asterisk/."),
        ("3.2", "Extension & Dial Plan", "Dua akun di sip.conf (secret ≠ ext), konteks [voice] di extensions.conf, dan sip show peers tampil."),
        ("3.3", "Registrasi Klien SIP", "Zoiper5 (SIP UDP) dan Yealink T19 E2 sama-sama berstatus Registered."),
        ("3.4", "Panggilan Dua Arah", "Panggilan 101 ↔ 102 berdering dan suara terdengar jelas di kedua sisi."),
        ("3.5", "ATA + Telepon Analog", "(Bergiliran) Telepon analog melalui ATA berhasil memanggil extension lain."),
    ]
    for i, (code, t, d) in enumerate(cks):
        yy = 1.45 + i * 1.07
        add_card(s6, 0.65, yy, 12.03, 0.93, accent=C_TEAL if i % 2 == 0 else C_NAVY)
        add_rect(s6, 0.85, yy + 0.18, 0.65, 0.56, fill=C_NAVY)
        add_text(s6, 0.85, yy + 0.18, 0.65, 0.56, code, size=14, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_text(s6, 1.68, yy + 0.10, 10.7, 0.32, t, size=14.5, bold=True, color=C_NAVY)
        add_text(s6, 1.68, yy + 0.45, 10.7, 0.40, d, size=12.5, color=C_TEXT)

    add_closing(
        prs,
        "Pertemuan 3 · Selamat Berpraktik",
        "Status Registered hanyalah pintu gerbang—",
        "dial plan yang membawa panggilan ke tujuan.",
        "Pastikan seluruh backup rapi dan uji panggilan 101 ↔ 102 berhasil sebelum rotasi berakhir.",
        "TP 2.3.4–2.3.5 · Extension, Dial Plan & Registrasi Klien",
    )
    out = os.path.join(OUT_DIR, "Media_Ajar_P3_Asterisk_DialPlan_Registrasi.pptx")
    prs.save(out)
    return out


# ===========================================================================
# DECK 4 — Pertemuan 4: Troubleshooting VoIP & Kualitas Suara
# ===========================================================================
def build_p4():
    prs = new_prs()
    footer = "Pertemuan 4 · Troubleshooting VoIP & Kualitas Suara (TP 2.3.6)"

    add_cover(
        prs,
        "Layanan VoIP · TP 2.3.6 · Station Rotation",
        "TROUBLESHOOTING BERLAPIS",
        "& KUALITAS LAYANAN VoIP",
        "Mendiagnosis gangguan secara runtut memakai 5 fase penalaran Jonassen & Hung serta mengukur mutu jalur suara dengan WinMTR.",
        [("Pertemuan", "4 dari 4–5 (135')"), ("Evaluasi Akhir", "Post-test B + SUS"), ("Rotasi Awal", "K2 Zona A · K1 Zona B")],
        "Pertemuan 4",
    )

    # Slide 2: Susunan Pertemuan 4 & Aturan Berpasangan
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s2, "Bagian 01 · Agenda & Aturan Main", "Alur Pertemuan 4 & Kerja Berpasangan di Zona A", footer, 2)
    add_rect(s2, 0.65, 1.48, 6.2, 5.20, fill=C_DARK_BG)
    add_text(s2, 0.95, 1.68, 5.6, 0.38, "Agenda Pertemuan 4 (Opsi 4 Pertemuan)", size=16, bold=True, color=C_CYAN)
    tl4 = [
        ("10'", "Pendahuluan: 5 Fase Diagnosis + Kartu Gejala"),
        ("35'", "Rotasi 1: K2 Troubleshooting (Zona A) · K1 LogiTrace (B)"),
        ("5'",  "Guru Memulihkan Snapshot Gangguan Berbeda"),
        ("35'", "Rotasi 2: Bertukar Zona"),
        ("40'", "Post-test Bentuk B (LogiTrace Mode Tes, Mandiri)"),
        ("10'", "Isi Kuesioner SUS (±5') & Refleksi Akhir"),
    ]
    for i, (t, desc) in enumerate(tl4):
        yy = 2.25 + i * 0.66
        add_rect(s2, 0.95, yy, 0.80, 0.45, fill=C_TEAL)
        add_text(s2, 0.95, yy, 0.80, 0.45, t, size=12.5, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_text(s2, 1.90, yy, 4.70, 0.45, desc, size=12.5, color=C_CODE_TEXT, valign=MSO_ANCHOR.MIDDLE)

    add_card(s2, 7.10, 1.48, 5.58, 5.20, accent=C_TEAL)
    add_text(s2, 7.38, 1.68, 5.05, 0.40, "Aturan Troubleshooting Berpasangan", size=16.5, bold=True, color=C_NAVY)
    add_bullets(s2, 7.38, 2.22, 5.05, 4.2, [
        ("Pembagian Peran:", "1 siswa memegang Server (VM Asterisk), 1 siswa memegang Klien (Zoiper5 / IP Phone)."),
        ("Dilarang Tebak-Tebakan:", "Jangan langsung mengubah file atau mereset snapshot sebelum mengisi LKPD 4 langkah 1–4."),
        ("Batas Slip Bantuan:", "Maksimal 2 Slip Bantuan per pasangan untuk 1 skenario gangguan."),
        ("Opsi 5 Pertemuan:", "Jika disepakati 5 pertemuan, Post-test & SUS pindah ke P5 dan rotasi P4 tetap 50 menit penuh."),
    ], size=13.5, space_after=10)

    # Slide 3: 5 Fase Jonassen & Hung
    s3 = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s3, "Bagian 02 · Metode Penalaran", "Lima Fase Troubleshooting (Jonassen & Hung, 2006)", footer, 3)
    phases = [
        ("01", "Symptom Recognition", "Baca gejala & pesan galat persisnya (tanpa IP, 403, 404, timeout).", "Contoh: Registered, tapi saat dial muncul 404 Not Found."),
        ("02", "Problem Space", "Batasi lapisan: Jaringan, Registrasi, atau Panggilan? Mana yang normal?", "Jaringan & Registrasi normal → fokus Lapisan Panggilan."),
        ("03", "Fault Hypothesis", "Rumuskan dugaan paling logis berdasar keterkaitan konfigurasi.", "Dugaan: context di sip.conf beda dgn extensions.conf."),
        ("04", "Hypothesis Testing", "Pilih satu pengamatan/perintah pembeda untuk membuktikan dugaan.", "Cek asterisk -rx \"dialplan show\" & isi sip.conf."),
        ("05", "Corrective & Verify", "Perbaiki penyebab, reload layanan, lalu uji panggilan dua arah.", "Samakan [voice], restart Asterisk, uji call 101 ↔ 102."),
    ]
    for i, (no, pt, pd, ex) in enumerate(phases):
        cx = 0.55 + i * 2.48
        add_rect(s3, cx, 1.55, 2.32, 3.65, fill=C_WHITE, line=C_CARD_BORDER)
        add_rect(s3, cx, 1.55, 2.32, 0.92, fill=C_NAVY if i % 2 == 0 else C_TEAL)
        add_text(s3, cx + 0.14, 1.63, 2.04, 0.30, f"FASE {no}", size=10, bold=True, color=C_CYAN if i % 2 == 0 else C_TEAL_LIGHT)
        add_text(s3, cx + 0.14, 1.94, 2.04, 0.45, pt, size=13, bold=True, color=C_WHITE)
        add_text(s3, cx + 0.14, 2.60, 2.04, 1.30, pd, size=12, color=C_TEXT)
        add_rect(s3, cx + 0.12, 3.98, 2.08, 1.08, fill=C_ICE, line=C_CARD_BORDER)
        add_text(s3, cx + 0.20, 4.06, 1.92, 0.94, ex, size=10.5, italic=True, color=C_NAVY)

    add_card(s3, 0.55, 5.48, 12.23, 1.25, accent=C_TEAL, fill=C_TEAL_SOFT)
    add_text(s3, 0.85, 5.62, 11.6, 0.32, "PRINSIP PENGUJIAN PEMBEDA (FASE 4)", size=11, bold=True, color=C_TEAL)
    add_text(s3, 0.85, 5.98, 11.6, 0.62, "Pengamatan yang baik adalah yang hasilnya BERBEDA jika dugaanmu benar dibanding jika dugaanmu salah—bukan sekadar melihat lampu menyala.", size=13.5, color=C_DARK_BG)

    # Slide 4: Peta 3 Lapisan Diagnosis
    s4 = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s4, "Bagian 03 · Peta Diagnosis", "Isolasi Lapisan: Jaringan → Registrasi → Panggilan", footer, 4)
    layers = [
        ("LAPISAN 1 · JARINGAN", C_BLUE_SOFT, C_BLUE_DARK, [
            ("Gejala:", "IP Phone 169.254.x.x / kosong; Zoiper gagal ping server."),
            ("Cek:", "Adapter VMware (Bridged vs NAT), INTERFACESv4=\"ens33\", status isc-dhcp-server."),
        ], "Perintah Uji:\nip a\nsystemctl status isc-dhcp-server\nping 11.12.13.1"),
        ("LAPISAN 2 · REGISTRASI", C_AMBER_BG, C_AMBER_DARK, [
            ("Gejala:", "Dapat IP, tapi Registration failed / 401 / 403 atau Request Timeout."),
            ("Cek:", "User Name & secret di sip.conf, IP server di klien, apakah Asterisk sudah di-restart?"),
        ], "Perintah Uji:\nasterisk -rx \"sip show peers\"\nsystemctl status asterisk\n/etc/init.d/asterisk restart"),
        ("LAPISAN 3 · PANGGILAN", C_TEAL_SOFT, C_TEAL, [
            ("Gejala:", "Sudah Registered, tapi panggilan gagal / 404 Not Found."),
            ("Cek:", "context akun di sip.conf = [konteks] di extensions.conf? Extension tujuan ada di dial plan?"),
        ], "Perintah Uji:\nasterisk -rx \"dialplan show voice\"\nasterisk -rvvv   (lalu coba dial)\ncat /etc/asterisk/extensions.conf"),
    ]
    for i, (lt, bg, fg, items, cmd_ex) in enumerate(layers):
        cx = 0.65 + i * 4.10
        add_rect(s4, cx, 1.50, 3.83, 5.15, fill=C_WHITE, line=C_CARD_BORDER)
        add_rect(s4, cx, 1.50, 3.83, 0.72, fill=bg)
        add_text(s4, cx + 0.20, 1.58, 3.43, 0.56, lt, size=14, bold=True, color=fg, valign=MSO_ANCHOR.MIDDLE)
        add_bullets(s4, cx + 0.20, 2.38, 3.43, 2.45, items, size=13, lead_color=fg, space_after=10)
        add_rect(s4, cx + 0.18, 4.95, 3.47, 1.48, fill=C_CODE_BG)
        add_text(s4, cx + 0.30, 5.05, 3.23, 1.30, cmd_ex, size=10.5, color=C_CYAN, font=FONT_CODE)

    # Slide 5: Perintah Diagnostik Pembeda
    s5 = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s5, "Bagian 04 · Perangkat CLI", "Empat Perintah Diagnostik yang Wajib Dikuasai", footer, 5)
    cmds = [
        ("Cek Jaringan & DHCP", "ip a\nsystemctl status isc-dhcp-server\ntail -n 20 /var/log/syslog", "Memastikan interface up, IP sesuai, dan alasan daemon DHCP gagal start."),
        ("Cek Peer Terdaftar", "asterisk -rx \"sip show peers\"\n# Target: 101/101  11.12.13.x  OK (ms)", "Melihat apakah extension 101/102 sudah terdaftar (OK) dan dari IP mana."),
        ("Cek Dial Plan Aktif", "asterisk -rx \"dialplan show voice\"\n# Target: '101' => 1. Dial(SIP/101)", "Memastikan konteks [voice] dan baris Dial(SIP/...) sudah dimuat Asterisk."),
        ("Lacak Panggilan Real-time", "asterisk -rvvv\n# Amati log saat tombol Dial ditekan", "Menampilkan pesan error panggilan secara langsung (mis. 404 / No matching exten)."),
    ]
    for i, (ct, cc, cd) in enumerate(cmds):
        col = i % 2
        row = i // 2
        cx = 0.65 + col * 6.15
        cy = 1.48 + row * 2.68
        add_rect(s5, cx, cy, 5.88, 2.45, fill=C_WHITE, line=C_CARD_BORDER)
        add_text(s5, cx + 0.20, cy + 0.14, 5.45, 0.34, ct, size=15, bold=True, color=C_NAVY)
        add_rect(s5, cx + 0.20, cy + 0.54, 5.48, 0.98, fill=C_CODE_BG)
        add_text(s5, cx + 0.32, cy + 0.62, 5.24, 0.84, cc, size=11.5, color=C_CYAN, font=FONT_CODE)
        add_text(s5, cx + 0.20, cy + 1.64, 5.48, 0.72, cd, size=12.5, color=C_TEXT)

    # Slide 6: Kualitas Suara WinMTR & ITU-T G.114
    s6 = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s6, "Bagian 05 · Mutu Layanan", "Mengukur Kualitas Suara: WinMTR & Standar ITU-T G.114", footer, 6)
    stats = [
        ("≤ 150 ms", "Latency Satu Arah", "Batas anjuran ITU-T G.114 agar percakapan tetap terasa seketika tanpa jeda canggung."),
        ("0 %", "Packet Loss Ideal", "Paket suara yang hilang membuat audio patah-patah atau kata terpotong."),
        ("64 vs 8 kbps", "Codec G.711 vs G.729", "G.711 sangat jernih (±64 kbps); G.729 menghemat bandwidth (±8 kbps) lewat kompresi."),
    ]
    for i, (big, lbl, desc) in enumerate(stats):
        cx = 0.65 + i * 4.10
        add_rect(s6, cx, 1.50, 3.83, 3.25, fill=C_DARK_BG)
        add_text(s6, cx + 0.24, 1.72, 3.35, 0.72, big, size=34, bold=True, color=C_CYAN)
        add_text(s6, cx + 0.24, 2.48, 3.35, 0.38, lbl, size=15, bold=True, color=C_WHITE)
        add_text(s6, cx + 0.24, 2.95, 3.35, 1.55, desc, size=12.5, color=C_CODE_TEXT)

    add_card(s6, 0.65, 5.02, 12.03, 1.65, accent=C_TEAL, fill=C_TEAL_SOFT)
    add_text(s6, 0.95, 5.18, 11.4, 0.32, "TUGAS WINMTR DI LKPD 4", size=11, bold=True, color=C_TEAL)
    add_text(s6, 0.95, 5.54, 11.4, 0.95, "Setelah panggilan dua arah berhasil, jalankan WinMTR dari PC Host menuju IP Server Asterisk selama ±30 detik. Catat Sent/Recv, Loss (%), Avg, dan Worst Latency lalu simpulkan kelayakan jalurnya!", size=13.5, color=C_DARK_BG)

    add_closing(
        prs,
        "Pertemuan 4 · Penutup Rangkaian VoIP",
        "Teknisi yang andal tidak menebak-nebak—",
        "ia membaca gejala dan membuktikan perbaikan.",
        "Setelah Zona A/B selesai, kerjakan Post-test Bentuk B secara mandiri di LogiTrace lalu lengkapi angket SUS (±5 menit).",
        "TP 2.3.6 · Troubleshooting VoIP & Evaluasi Akhir",
    )
    out = os.path.join(OUT_DIR, "Media_Ajar_P4_Troubleshooting_VoIP.pptx")
    prs.save(out)
    return out


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for fn in (build_p1, build_p2, build_p3, build_p4):
        print("CREATED:", fn())


if __name__ == "__main__":
    main()
