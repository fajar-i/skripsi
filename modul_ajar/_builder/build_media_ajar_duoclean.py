"""
Generator Media Ajar Presentasi Pendahuluan (P1-P4) — Tema Duo-Clean UI (LogiTrace) V2
Perbaikan penuh hasil audit visual QA 30 slide + standar PPT pendidikan & presisi teknis VoIP.

Materi : Layanan VoIP (TP 2.3) - XI TKJ 1 SMKN 4 Bandung (TA 2026/2027)
Target : Paket_Siap_Sekolah_SMKN4 (4 berkas .pptx, nama berkas & substansi dipertahankan)
"""

import pathlib
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
HERE = pathlib.Path(__file__).resolve().parent
ASSETS_SCHOOL = HERE / "assets"
LOGO_SMKN4 = ASSETS_SCHOOL / "logo_smkn4.png"
LOGO_UPI_WHITE = ASSETS_SCHOOL / "logo_upi_white.png"

GEN_ASSETS = pathlib.Path(
    r"C:\Users\user\.gemini\antigravity\brain\afb2b0f9-596d-474b-a666-4e844db27808\scratch\assets"
)
MASKOT = GEN_ASSETS / "maskot_trimmed.png"

TARGET_ROOT = pathlib.Path(r"C:\kuliah\semester_7\skripsi\Paket_Siap_Sekolah_SMKN4")
OUT_PATHS = {
    1: TARGET_ROOT / "01_Pertemuan_1_Konsep_dan_Simulasi_VoIP" / "Media_Ajar_P1_Konsep_dan_Simulasi_VoIP.pptx",
    2: TARGET_ROOT / "02_Pertemuan_2_Server_Softswitch_DHCP" / "Media_Ajar_P2_Server_Softswitch_DHCP.pptx",
    3: TARGET_ROOT / "03_Pertemuan_3_Asterisk_DialPlan_Registrasi" / "Media_Ajar_P3_Asterisk_DialPlan_Registrasi.pptx",
    4: TARGET_ROOT / "04_Pertemuan_4_Troubleshooting_dan_QoS" / "Media_Ajar_P4_Troubleshooting_VoIP.pptx",
}

# ---------------------------------------------------------------------------
# Duo-Clean UI Semantic Color Tokens (WCAG projector-safe shades)
# ---------------------------------------------------------------------------
def rgb(hx: str) -> RGBColor:
    h = hx.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


C_SNOW = rgb("#F7F7F7")
C_WHITE = rgb("#FFFFFF")
C_SWAN = rgb("#E5E5E5")
C_SWAN_DARK = rgb("#CFCFCF")
C_CARD_BORDER = rgb("#DFDFDF")
C_DIVIDER = rgb("#E8E8E8")
C_EEL = rgb("#3C3C3C")
C_SLATE = rgb("#4B4B4B")
C_SLATE_SHADE = rgb("#303030")
C_WOLF = rgb("#5C5C5C")   # darkened for bright classroom projector
C_MUTED = rgb("#5A5A5A")  # darkened footer text

C_CODE_BG = rgb("#21272E")
C_CODE_TOP = rgb("#2E3740")
C_CODE_LIP = rgb("#13171C")
C_CODE_TEXT = rgb("#ECF2F8")
C_CODE_CYAN = rgb("#5AD1FF")
C_CODE_GREEN = rgb("#6CE016")
C_CODE_AMBER = rgb("#FFD633")
C_CODE_PURPLE = rgb("#D6B2FF")
C_CODE_MUTED = rgb("#BCC9D6")  # bright comment contrast for projector (~9:1)

# Semantic tokens (deepened hero tones for ≥4.0:1 white text contrast!)
C_GREEN = rgb("#58CC02")
C_GREEN_HERO = rgb("#3A8A02")
C_GREEN_SHADE = rgb("#265E00")
C_GREEN_DEEP = rgb("#265E00")
C_GREEN_SOFT = rgb("#EAFBD6")
C_GREEN_BORDER = rgb("#B4E987")
C_GREEN_LIP = rgb("#6DC229")

C_BLUE = rgb("#1CB0F6")
C_BLUE_HERO = rgb("#0E84C2")
C_BLUE_SHADE = rgb("#095B87")
C_BLUE_DEEP = rgb("#095B87")
C_BLUE_SOFT = rgb("#DFF4FF")
C_BLUE_BORDER = rgb("#9EE0FF")
C_BLUE_LIP = rgb("#56BCEC")

C_AMBER = rgb("#FFC800")
C_AMBER_SHADE = rgb("#D4A100")
C_AMBER_TEXT = rgb("#4A3500")
C_AMBER_SOFT = rgb("#FFF6D6")
C_AMBER_BORDER = rgb("#EED065")
C_AMBER_LIP = rgb("#D4AC2B")

C_PURPLE = rgb("#A560E8")
C_PURPLE_HERO = rgb("#823DC7")
C_PURPLE_SHADE = rgb("#5B288F")
C_PURPLE_DEEP = rgb("#5B288F")
C_PURPLE_SOFT = rgb("#F7F0FF")
C_PURPLE_BORDER = rgb("#D9B8FA")
C_PURPLE_LIP = rgb("#9252D1")

C_FOX = rgb("#FF9600")
C_FOX_HERO = rgb("#C46800")
C_FOX_SHADE = rgb("#8C4800")
C_FOX_DEEP = rgb("#8C4800")
C_FOX_SOFT = rgb("#FFF6E8")
C_FOX_BORDER = rgb("#FFD089")
C_FOX_LIP = rgb("#DB8100")

C_RED = rgb("#FF4B4B")
C_RED_SHADE = rgb("#C92C2C")
C_RED_DEEP = rgb("#9E1C1C")
C_RED_SOFT = rgb("#FFEAEA")
C_RED_BORDER = rgb("#F3B3B3")
C_RED_LIP = rgb("#DC7F7F")

THEMES = {
    1: dict(name="blue", primary=C_BLUE, hero=C_BLUE_HERO, shade=C_BLUE_SHADE,
            deep=C_BLUE_DEEP, soft=C_BLUE_SOFT, border=C_BLUE_BORDER, lip=C_BLUE_LIP,
            vec="network", pct=0.25),
    2: dict(name="green", primary=C_GREEN, hero=C_GREEN_HERO, shade=C_GREEN_SHADE,
            deep=C_GREEN_DEEP, soft=C_GREEN_SOFT, border=C_GREEN_BORDER, lip=C_GREEN_LIP,
            vec="signal", pct=0.50),
    3: dict(name="purple", primary=C_PURPLE, hero=C_PURPLE_HERO, shade=C_PURPLE_SHADE,
            deep=C_PURPLE_DEEP, soft=C_PURPLE_SOFT, border=C_PURPLE_BORDER, lip=C_PURPLE_LIP,
            vec="gear", pct=0.75),
    4: dict(name="fox", primary=C_FOX, hero=C_FOX_HERO, shade=C_FOX_SHADE,
            deep=C_FOX_DEEP, soft=C_FOX_SOFT, border=C_FOX_BORDER, lip=C_FOX_LIP,
            vec="shield", pct=1.00),
}

FONT_DISP = "Arial Rounded MT Bold"
FONT_BODY = "Segoe UI"
FONT_CODE = "Consolas"

# Chars missing OR optically skewed in Arial Rounded MT Bold -> use Segoe UI Bold
DISP_MISSING = set("→↔←↑↓·▸✓✕▶⚠★①②③④⑤≤≥≠")


def safe_font(text: str, requested: str) -> str:
    if requested == FONT_DISP and any(ch in DISP_MISSING for ch in text):
        return FONT_BODY
    return requested


# ---------------------------------------------------------------------------
# Core Slide / Shape / XML Helpers (Crisp ZERO-fuzzy-shadow Duo-Clean slabs!)
# ---------------------------------------------------------------------------
def new_prs(title: str) -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    prs.core_properties.title = title
    prs.core_properties.author = "LogiTrace · SMKN 4 Bandung"
    return prs


def set_bg(slide, color: RGBColor):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def disable_shadow(shape):
    """Strip PowerPoint theme's default blurry outer drop shadow (<a:effectRef idx='2'>)
    so Duo-Clean 3D slabs stay razor-sharp and flat!
    """
    try:
        shape.shadow.inherit = False
    except Exception:
        pass
    sp = shape._element
    spPr = sp.find(qn("p:spPr"))
    if spPr is not None:
        for old in spPr.findall(qn("a:effectLst")):
            spPr.remove(old)
        spPr.append(OxmlElement("a:effectLst"))
    style = sp.find(qn("p:style"))
    if style is not None:
        eff_ref = style.find(qn("a:effectRef"))
        if eff_ref is not None:
            eff_ref.set("idx", "0")


def add_fade_transition(slide):
    sld = slide._element
    for old in sld.findall(qn("p:transition")):
        sld.remove(old)
    tr = OxmlElement("p:transition")
    tr.set("spd", "fast")
    tr.set("advClick", "1")
    tr.append(OxmlElement("p:fade"))
    clr = sld.find(qn("p:clrMapOvr"))
    if clr is not None:
        clr.addnext(tr)
    else:
        sld.append(tr)


def add_notes(slide, text: str):
    slide.notes_slide.notes_text_frame.text = text.strip()


def add_picture_fit(slide, path: pathlib.Path, x, y, max_w=None, max_h=None, center_in=None):
    if not path.exists():
        print(f"WARN missing image: {path}")
        return None
    with Image.open(path) as im:
        iw, ih = im.size
    ratio = iw / ih
    if max_w is not None and max_h is not None:
        if max_w / max_h > ratio:
            h = max_h
            w = h * ratio
        else:
            w = max_w
            h = w / ratio
    elif max_w is not None:
        w = max_w
        h = w / ratio
    else:
        h = max_h
        w = h * ratio
    px, py = x, y
    if center_in:
        bw, bh = center_in
        px = x + (bw - w) / 2
        py = y + (bh - h) / 2
    return slide.shapes.add_picture(str(path), Inches(px), Inches(py), width=Inches(w), height=Inches(h))


def set_round_adj(shape, radius_in: float, w: float, h: float):
    adj = min(0.48, radius_in / max(0.01, min(w, h)))
    if len(shape.adjustments) > 0:
        shape.adjustments[0] = adj


def set_top_round_adj(shape, radius_in: float, w: float, h: float):
    adj = min(0.48, radius_in / max(0.01, min(w, h)))
    if len(shape.adjustments) >= 2:
        shape.adjustments[0] = adj
        shape.adjustments[1] = 0.0


def add_rect(slide, x, y, w, h, fill=None, line=None, line_pt=1.25):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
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
    disable_shadow(sh)
    return sh


def add_round_rect(slide, x, y, w, h, radius=0.16, fill=None, line=None, line_pt=1.5):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    set_round_adj(sh, radius, w, h)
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
    disable_shadow(sh)
    return sh


def add_slab(slide, x, y, w, h, fill=C_WHITE, border=C_CARD_BORDER, lip=C_SWAN_DARK,
             radius=0.18, lip_h=0.06, line_pt=1.6):
    """Crisp flat Duo-Clean 3D tactile slab with zero blurry shadow & zero corner artifacts."""
    add_round_rect(slide, x, y + lip_h, w, h, radius=radius, fill=lip, line=None)
    return add_round_rect(slide, x, y, w, h, radius=radius, fill=fill, line=border, line_pt=line_pt)


def add_banner_card(slide, x, y, w, h, banner_h, banner_fill, banner_shade,
                    body_fill=C_WHITE, border=C_CARD_BORDER, lip=C_SWAN_DARK,
                    radius=0.18, lip_h=0.065, line_pt=1.6, seamless_strip=False,
                    strip_color=C_DIVIDER):
    """Crisp Duo-Clean card with flush rounded-top banner + seamless white body."""
    add_round_rect(slide, x, y + lip_h, w, h, radius=radius, fill=lip, line=None)
    add_round_rect(slide, x, y, w, h, radius=radius, fill=body_fill, line=border, line_pt=line_pt)
    b = slide.shapes.add_shape(MSO_SHAPE.ROUND_2_SAME_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(banner_h))
    set_top_round_adj(b, radius, w, banner_h)
    b.fill.solid()
    b.fill.fore_color.rgb = banner_fill
    b.line.fill.background()
    disable_shadow(b)
    div_c = strip_color if seamless_strip else banner_shade
    div_h = 0.025 if seamless_strip else 0.042
    # Slightly inset divider horizontally so it never notches past rounded outer border
    add_rect(slide, x + 0.015, y + banner_h, w - 0.03, div_h, fill=div_c, line=None)
    return b


def add_pill(slide, x, y, w, h, text, fill, fg, size=10.5, bold=True, font=FONT_DISP,
             lip=None, lip_h=0.035, border=None, border_pt=1.25, align=PP_ALIGN.CENTER):
    if lip is not None:
        add_round_rect(slide, x, y + lip_h, w, h, radius=h / 2, fill=lip, line=None)
    sh = add_round_rect(slide, x, y, w, h, radius=h / 2, fill=fill, line=border, line_pt=border_pt)
    tf = sh.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = tf.margin_bottom = Inches(0)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = safe_font(text, font)
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = fg
    return sh


def add_text(slide, x, y, w, h, text, size=14, bold=False, italic=False,
             color=C_EEL, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP,
             font=FONT_BODY, line_spacing=1.18, margin_x=0.02, margin_y=0.01):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = tf.margin_right = Inches(margin_x)
    tf.margin_top = tf.margin_bottom = Inches(margin_y)
    lines = text.split("\n")
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run()
        r.text = line
        r.font.name = safe_font(line, font)
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
    return tb


def add_rich_runs(slide, x, y, w, h, paragraphs, size=13.5, line_spacing=1.22,
                  space_after=8, valign=MSO_ANCHOR.TOP):
    """Add multi-paragraph mixed-font runs: each para is list of (text, color, bold, italic, font)."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = tf.margin_right = Inches(0.02)
    tf.margin_top = tf.margin_bottom = Inches(0.01)
    for pi, runs in enumerate(paragraphs):
        p = tf.paragraphs[0] if pi == 0 else tf.add_paragraph()
        p.line_spacing = line_spacing
        p.space_after = Pt(space_after)
        for seg in runs:
            txt = seg[0]
            col = seg[1]
            bld = seg[2] if len(seg) > 2 else False
            itl = seg[3] if len(seg) > 3 else False
            fnt = seg[4] if len(seg) > 4 else FONT_BODY
            sz = seg[5] if len(seg) > 5 else size
            r = p.add_run()
            r.text = txt
            r.font.name = safe_font(txt, fnt)
            r.font.size = Pt(sz)
            r.font.bold = bld
            r.font.italic = itl
            r.font.color.rgb = col
    return tb


def add_rich_items(slide, x, y, w, h, items, size=14.5, lead_color=C_EEL,
                   body_color=C_EEL, dot_color=C_BLUE, space_after=14,
                   line_spacing=1.24):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.02)
    tf.margin_top = tf.margin_bottom = Inches(0.01)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing
        rd = p.add_run()
        rd.text = "●  "
        rd.font.name = FONT_BODY
        rd.font.size = Pt(max(10, size - 2.5))
        rd.font.color.rgb = dot_color
        if isinstance(item, tuple):
            lead, body = item
            rl = p.add_run()
            rl.text = lead + " "
            rl.font.name = FONT_BODY
            rl.font.size = Pt(size)
            rl.font.bold = True
            rl.font.color.rgb = lead_color
            rt = p.add_run()
            rt.text = body
            rt.font.name = FONT_BODY
            rt.font.size = Pt(size)
            rt.font.color.rgb = body_color
        else:
            rt = p.add_run()
            rt.text = item
            rt.font.name = FONT_BODY
            rt.font.size = Pt(size)
            rt.font.color.rgb = body_color
    return tb


def add_icon_chip(slide, x, y, size, icon_name, icon_color_key, bg_fill,
                  border=None, lip=None, radius=0.12, icon_ratio=0.58):
    if lip is not None:
        add_round_rect(slide, x, y + 0.03, size, size, radius=radius, fill=lip, line=None)
    add_round_rect(slide, x, y, size, size, radius=radius, fill=bg_fill, line=border, line_pt=1.5)
    ic_sz = size * icon_ratio
    add_picture_fit(slide, GEN_ASSETS / f"ic_{icon_name}_{icon_color_key}.png",
                    x, y, max_w=ic_sz, max_h=ic_sz, center_in=(size, size))


def add_kpi_tile(slide, x, y, w, h, val, label, val_color=C_EEL, lbl_color=C_WOLF,
                 val_size=17, lbl_size=9.5, radius=0.16, lip=C_SWAN_DARK, border=C_SWAN,
                 val_font=FONT_DISP):
    """Spacious borderless/outlined Duo-Clean .dc-kpi-tile with crisp offset lip."""
    add_slab(slide, x, y, w, h, fill=C_WHITE, border=border, lip=lip, radius=radius, lip_h=0.055, line_pt=1.4)
    add_text(slide, x + 0.12, y + 0.14, w - 0.24, 0.48, val,
             size=val_size, bold=True, color=val_color, align=PP_ALIGN.CENTER,
             valign=MSO_ANCHOR.MIDDLE, font=val_font, line_spacing=1.0)
    add_text(slide, x + 0.10, y + 0.68, w - 0.20, 0.28, label.upper(),
             size=lbl_size, bold=True, color=lbl_color, align=PP_ALIGN.CENTER,
             valign=MSO_ANCHOR.TOP, font=FONT_BODY, line_spacing=1.0)


def add_code_slab(slide, x, y, w, h, title, code_lines, code_size=11.0, tag_text="TERMINAL",
                  tag_color=C_BLUE_SHADE, line_spacing=1.24, comment_prefixes=("#", "!")):
    add_banner_card(slide, x, y, w, h, banner_h=0.46, banner_fill=C_CODE_TOP,
                    banner_shade=C_CODE_LIP, body_fill=C_CODE_BG, border=None,
                    lip=C_CODE_LIP, radius=0.17, lip_h=0.065)
    for i, dc in enumerate((C_RED, C_AMBER, C_GREEN)):
        dot = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + 0.20 + i * 0.20),
                                     Inches(y + 0.165), Inches(0.12), Inches(0.12))
        dot.fill.solid()
        dot.fill.fore_color.rgb = dc
        dot.line.fill.background()
        disable_shadow(dot)
    add_text(slide, x + 0.86, y + 0.08, w - 2.15, 0.30, title,
             size=11, bold=True, color=C_CODE_TEXT, valign=MSO_ANCHOR.MIDDLE, font=FONT_BODY)
    add_pill(slide, x + w - 1.24, y + 0.10, 1.06, 0.26, tag_text,
             fill=tag_color, fg=C_WHITE, size=8.5, font=FONT_BODY)

    tb = slide.shapes.add_textbox(Inches(x + 0.22), Inches(y + 0.60), Inches(w - 0.40), Inches(h - 0.78))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.02)
    tf.margin_top = tf.margin_bottom = Inches(0.01)
    for idx, line in enumerate(code_lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.line_spacing = line_spacing
        p.space_after = Pt(1.2)
        if isinstance(line, str):
            r = p.add_run()
            r.text = line
            r.font.name = FONT_CODE
            r.font.size = Pt(code_size)
            if line.lstrip().startswith(comment_prefixes):
                r.font.color.rgb = C_CODE_MUTED
                r.font.italic = True
            else:
                r.font.color.rgb = C_CODE_TEXT
        else:
            for seg in line:
                txt = seg[0]
                col = seg[1]
                bld = seg[2] if len(seg) > 2 else False
                itl = seg[3] if len(seg) > 3 else False
                r = p.add_run()
                r.text = txt
                r.font.name = FONT_CODE
                r.font.size = Pt(code_size)
                r.font.color.rgb = col
                r.font.bold = bld
                r.font.italic = itl


# ---------------------------------------------------------------------------
# App Shell Chrome (Top Breadcrumb Bar + Progress Dots + Quiet Bottom Tag)
# ---------------------------------------------------------------------------
def add_chrome(slide, meeting_no: int, section_label: str, title: str,
               footer_label: str, slide_no: int, total_slides: int, wm_code=None):
    th = THEMES[meeting_no]
    set_bg(slide, C_SNOW)

    # Top white Classroom-style sticky bar
    add_rect(slide, 0, 0, 13.333, 0.54, fill=C_WHITE, line=None)
    add_rect(slide, 0, 0.54, 13.333, 0.025, fill=C_SWAN, line=None)

    # Theme-matched mini mascot brand badge
    add_round_rect(slide, 0.56, 0.09, 0.36, 0.36, radius=0.09, fill=th["soft"],
                   line=th["primary"], line_pt=1.5)
    add_picture_fit(slide, MASKOT, 0.56, 0.09, max_w=0.27, max_h=0.27, center_in=(0.36, 0.36))

    # Breadcrumbs (darkened › separator for bright projector)
    tb = slide.shapes.add_textbox(Inches(1.04), Inches(0.08), Inches(7.8), Inches(0.38))
    tf = tb.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
    p = tf.paragraphs[0]
    for txt, col in [
        ("LogiTrace VoIP", C_WOLF),
        ("   ›   ", rgb("#777777")),
        (f"Pertemuan {meeting_no}", C_WOLF),
        ("   ›   ", rgb("#777777")),
        (section_label, th["deep"]),
    ]:
        r = p.add_run()
        r.text = txt
        r.font.name = FONT_BODY
        r.font.size = Pt(11)
        r.font.bold = True
        r.font.color.rgb = col

    # Segmented progress pills (crisp, zero shadow!)
    dot_gap = 0.07
    cur_w = 0.34
    other_w = 0.14
    total_bar_w = (total_slides - 1) * other_w + cur_w + (total_slides - 1) * dot_gap
    bx = 11.96 - total_bar_w
    for i in range(1, total_slides + 1):
        pw = cur_w if i == slide_no else other_w
        fc = th["primary"] if i == slide_no else (th["border"] if i < slide_no else C_SWAN)
        add_round_rect(slide, bx, 0.22, pw, 0.10, radius=0.05, fill=fc, line=None)
        bx += pw + dot_gap

    add_pill(slide, 12.08, 0.12, 0.68, 0.30, f"{slide_no}/{total_slides}",
             fill=th["soft"], fg=th["deep"], size=10, font=FONT_DISP, border=th["border"], border_pt=1.2)

    # Section watermark neatly INSIDE the title band (y=0.60..1.32 -> NEVER clipped by cards at y≥1.46!)
    if wm_code:
        wm_path = GEN_ASSETS / f"wm_lt_{wm_code}.png"
        if wm_path.exists():
            add_picture_fit(slide, wm_path, 11.52, 0.60, max_w=1.24, max_h=0.70)

    # Slide Title (NO accent underline!)
    add_text(slide, 0.56, 0.68, 10.90, 0.58, title,
             size=26.5, bold=True, color=C_EEL, font=FONT_DISP,
             valign=MSO_ANCHOR.MIDDLE, line_spacing=1.05)

    # Readable projector-safe footer (10pt darkened #5A5A5A)
    add_text(slide, 0.56, 7.04, 9.6, 0.30,
             f"{footer_label}  ·  XI TKJ 1 SMKN 4 Bandung",
             size=10, bold=False, color=C_MUTED, font=FONT_BODY, valign=MSO_ANCHOR.MIDDLE)
    add_text(slide, 10.5, 7.04, 2.26, 0.30,
             "LogiTrace · Station Rotation",
             size=10, bold=True, color=rgb("#6E6E6E"), font=FONT_BODY,
             align=PP_ALIGN.RIGHT, valign=MSO_ANCHOR.MIDDLE)

    add_fade_transition(slide)


# ---------------------------------------------------------------------------
# Hero Cover & Closing Slides (Zero collisions, consistent logo lockup!)
# ---------------------------------------------------------------------------
def add_logo_lockup(slide, right_edge_x, y, theme):
    """Consistent dual-logo lockup used identically across ALL 4 Covers & 4 Closings."""
    # SMKN 4 inside crisp white rounded pill
    add_round_rect(slide, right_edge_x - 2.94, y, 0.84, 0.74, radius=0.14,
                   fill=C_WHITE, line=C_SWAN, line_pt=1.2)
    add_picture_fit(slide, LOGO_SMKN4, right_edge_x - 2.94, y,
                    max_w=0.62, max_h=0.62, center_in=(0.84, 0.74))
    # UPI white wordmark inside solid deep-shade rounded pill (crisp on both colored & white surfaces!)
    add_round_rect(slide, right_edge_x - 1.98, y, 1.98, 0.74, radius=0.14,
                   fill=theme["shade"], line=None)
    add_picture_fit(slide, LOGO_UPI_WHITE, right_edge_x - 1.98, y,
                    max_w=1.74, max_h=0.58, center_in=(1.98, 0.74))


def add_cover(prs: Presentation, meeting_no: int, eyebrow: str,
              title_text: str, subtitle: str, meta_cards: list,
              notes_text: str, title_size=34, eyebrow_w=4.80):
    th = THEMES[meeting_no]
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, C_SNOW)

    cx, cy, cw, ch = 0.52, 0.48, 12.29, 6.54
    bh = 4.48
    add_banner_card(slide, cx, cy, cw, ch, banner_h=bh,
                    banner_fill=th["hero"], banner_shade=th["shade"],
                    body_fill=C_WHITE, border=th["border"], lip=th["lip"],
                    radius=0.28, lip_h=0.085, line_pt=2.0,
                    seamless_strip=True, strip_color=C_DIVIDER)

    # Subtle background SVG vector tucked cleanly bottom-right/left edge clear of subtitle!
    add_picture_fit(slide, GEN_ASSETS / f"vec_{th['vec']}_white.png",
                    cx + 0.34, cy + bh - 0.92, max_w=1.45, max_h=0.90)
    # Cropped watermark numeral positioned cleanly bottom-right clear of mascot box
    add_picture_fit(slide, GEN_ASSETS / f"wm_hero_{meeting_no}.png",
                    cx + cw - 1.88, cy + bh - 2.38, max_w=1.82, max_h=2.36)

    # Consistent dual-logo lockup top-right
    add_logo_lockup(slide, cx + cw - 0.52, cy + 0.36, th)

    # Tight white eyebrow pill (high contrast!)
    add_pill(slide, cx + 0.58, cy + 0.46, eyebrow_w, 0.38, eyebrow.upper(),
             fill=C_WHITE, fg=th["deep"], size=10.2, font=FONT_BODY, lip=th["shade"], lip_h=0.035)

    # Single text frame 2-line Hero Title -> ZERO overlap possible!
    add_text(slide, cx + 0.58, cy + 1.24, 8.20, 1.56, title_text,
             size=title_size, bold=True, color=C_WHITE, font=FONT_DISP,
             valign=MSO_ANCHOR.MIDDLE, line_spacing=1.10)

    # Clean subtitle with clear vertical breathing room below title
    add_text(slide, cx + 0.58, cy + 2.94, 7.80, 0.94, subtitle,
             size=16, bold=True, color=C_WHITE, font=FONT_BODY, line_spacing=1.28)

    # Mascot sticker card shifted left clear of cropped right watermark numeral
    sx, sy, ss = cx + cw - 3.38, cy + 1.72, 1.98
    add_slab(slide, sx, sy, ss, ss, fill=C_WHITE, border=None, lip=th["shade"], radius=0.28, lip_h=0.07)
    add_picture_fit(slide, MASKOT, sx, sy, max_w=1.48, max_h=1.48, center_in=(ss, ss))

    # Seamless Bottom White Strip: 3 roomy KPI tiles + 1-line right progress summary
    strip_y = cy + bh + 0.24
    tile_w = 2.58
    tile_h = 1.04
    gap = 0.22
    for i, (lbl, val) in enumerate(meta_cards):
        tx = cx + 0.58 + i * (tile_w + gap)
        vsz = 14.0 if i == 2 else 17.0
        vfnt = FONT_BODY if i == 2 else FONT_DISP
        add_kpi_tile(slide, tx, strip_y, tile_w, tile_h, val=val, label=lbl,
                     val_color=th["deep"] if i == 0 else C_EEL,
                     lbl_color=C_WOLF, val_size=vsz, lbl_size=9.5,
                     border=C_SWAN, lip=C_SWAN_DARK, val_font=vfnt)

    # Right summary column (cleanly 1-line eyebrow + 1-line percentage, zero overlap!)
    px = cx + 0.58 + 3 * (tile_w + gap) + 0.16
    pw = cw - 0.58 - (px - cx) - 0.36
    add_text(slide, px, strip_y + 0.16, pw, 0.28,
             f"PERTEMUAN {meeting_no} DARI 4", size=9.8, bold=True,
             color=th["deep"], font=FONT_BODY, valign=MSO_ANCHOR.MIDDLE)
    add_text(slide, px, strip_y + 0.48, pw, 0.40,
             f"{int(th['pct'] * 100)}% Modul VoIP", size=15.0, bold=True,
             color=C_EEL, font=FONT_DISP, valign=MSO_ANCHOR.MIDDLE)

    # Flat crisp Duo-Clean progress bar (no glossy highlight bevel!)
    track_x, track_y, track_w, track_h = cx + 0.58, cy + ch - 0.46, cw - 1.16, 0.24
    add_round_rect(slide, track_x, track_y, track_w, track_h, radius=0.12, fill=rgb("#ECECEC"))
    fill_w = track_w * th["pct"]
    add_round_rect(slide, track_x, track_y, fill_w, track_h, radius=0.12, fill=th["primary"])

    add_notes(slide, notes_text)
    add_fade_transition(slide)
    return slide


def add_closing(prs: Presentation, meeting_no: int, eyebrow: str,
                headline_text: str, message: str, footer_note: str,
                notes_text: str, headline_size=31):
    th = THEMES[meeting_no]
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, C_SNOW)

    cx, cy, cw, ch = 0.52, 0.48, 12.29, 6.54
    bh = 4.90
    add_banner_card(slide, cx, cy, cw, ch, banner_h=bh,
                    banner_fill=th["hero"], banner_shade=th["shade"],
                    body_fill=C_WHITE, border=th["border"], lip=th["lip"],
                    radius=0.28, lip_h=0.085, line_pt=2.0,
                    seamless_strip=True, strip_color=C_DIVIDER)

    # Clean watermark numeral far right edge clear of mascot card (NO checkmark behind headline!)
    add_picture_fit(slide, GEN_ASSETS / f"wm_hero_{meeting_no}.png",
                    cx + cw - 1.88, cy + bh - 2.38, max_w=1.82, max_h=2.36)

    # Eyebrow white pill
    add_pill(slide, cx + 0.60, cy + 0.48, 4.10, 0.38, eyebrow.upper(),
             fill=C_WHITE, fg=th["deep"], size=10.2, font=FONT_BODY, lip=th["shade"], lip_h=0.035)

    # Single text frame 2-line Headline -> ZERO overlap, generous gap above white card!
    add_text(slide, cx + 0.60, cy + 1.16, 8.10, 1.56, headline_text,
             size=headline_size, bold=True, color=C_WHITE, font=FONT_DISP,
             valign=MSO_ANCHOR.MIDDLE, line_spacing=1.14)

    # White takeaway prompt slab (clear 0.34" gap below headline!)
    add_slab(slide, cx + 0.60, cy + 3.08, 8.05, 1.24,
             fill=C_WHITE, border=None, lip=th["shade"], radius=0.20, lip_h=0.06)
    add_icon_chip(slide, cx + 0.86, cy + 3.37, 0.66, "bulb", "amber", C_AMBER_SOFT,
                  border=C_AMBER_BORDER, radius=0.14)
    add_text(slide, cx + 1.70, cy + 3.20, 6.68, 1.00, message,
             size=15, bold=True, color=C_EEL, font=FONT_BODY,
             valign=MSO_ANCHOR.MIDDLE, line_spacing=1.26)

    # Mascot badge shifted slightly left clear of cropped right watermark numeral
    sx, sy, ss = cx + cw - 3.38, cy + 1.62, 2.02
    add_slab(slide, sx, sy, ss, ss, fill=C_WHITE, border=None, lip=th["shade"], radius=0.28, lip_h=0.07)
    add_picture_fit(slide, MASKOT, sx, sy, max_w=1.52, max_h=1.52, center_in=(ss, ss))

    # Bottom white strip: footer note + consistent dual-logo lockup!
    strip_cy = cy + bh + 0.30
    add_pill(slide, cx + 0.60, strip_cy + 0.24, 0.56, 0.56, "✓",
             fill=C_GREEN_SOFT, fg=C_GREEN_DEEP, size=20, font=FONT_BODY, border=C_GREEN_BORDER)
    add_text(slide, cx + 1.32, strip_cy + 0.14, 7.1, 0.42, footer_note,
             size=14, bold=True, color=C_EEL, font=FONT_DISP, valign=MSO_ANCHOR.MIDDLE)
    add_text(slide, cx + 1.32, strip_cy + 0.56, 7.1, 0.30,
             "SMKN 4 Bandung · XI TKJ 1 (TA 2026/2027) · LogiTrace Station Rotation",
             size=11, color=C_WOLF, font=FONT_BODY, valign=MSO_ANCHOR.MIDDLE)

    add_logo_lockup(slide, cx + cw - 0.52, strip_cy + 0.14, th)

    add_notes(slide, notes_text)
    add_fade_transition(slide)
    return slide


# ---------------------------------------------------------------------------
# DECK 1 — Pertemuan 1: Konsep VoIP & Simulasi Packet Tracer (9 Slides)
# ---------------------------------------------------------------------------
def build_p1() -> pathlib.Path:
    prs = new_prs("Media Ajar Pertemuan 1 — Konsep VoIP & Simulasi Telepon IP")
    footer = "Pertemuan 1 · Konsep & Simulasi VoIP (TP 2.3.1–2.3.2)"
    total = 9

    add_cover(
        prs, 1,
        "Layanan VoIP · TP 2.3.1 & 2.3.2 · Station Rotation",
        "KONSEP VoIP &\nSIMULASI TELEPON IP",
        "Mengenal komponen softswitch, protokol pensinyalan SIP vs SCCP, aturan main kelas, dan simulasi Cisco Packet Tracer.",
        [("Pertemuan", "1 dari 4 (135')"), ("Asesmen Awal", "Pre-test Bentuk A"), ("Rotasi Awal", "K1 Zona A · K2 Zona B")],
        "Durasi pembuka ±1 menit.\n• Sambut siswa XI TKJ 1 dan sampaikan rangkaian Layanan VoIP terdiri dari 4 pertemuan (opsi +P5 bila diperlukan) dengan sistem Station Rotation.\n• Fokus hari ini: konsep dasar VoIP, Pre-test A di LogiTrace, lalu simulasi telepon IP di Packet Tracer.",
        title_size=36, eyebrow_w=4.48,
    )

    # Slide 2: Tujuan Belajar & Alur Waktu
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s2, 1, "Bagian 01 · Tujuan & Agenda", "Tujuan Belajar & Alur Pertemuan 1", footer, 2, total, "01")

    add_banner_card(s2, 0.56, 1.48, 5.95, 5.26, banner_h=0.72,
                    banner_fill=C_BLUE_HERO, banner_shade=C_BLUE_SHADE,
                    border=C_BLUE_BORDER, lip=C_BLUE_LIP, radius=0.20)
    add_icon_chip(s2, 0.80, 1.63, 0.42, "target", "blue", C_WHITE, radius=0.10, icon_ratio=0.62)
    add_text(s2, 1.34, 1.56, 4.9, 0.54, "Target Kompetensi Hari Ini",
             size=18, bold=True, color=C_WHITE, font=FONT_DISP, valign=MSO_ANCHOR.MIDDLE)

    targets = [
        ("TP 2.3.1", C_BLUE_SOFT, C_BLUE_BORDER, C_BLUE_DEEP,
         "Menjelaskan fungsi komponen VoIP (softswitch, IP phone, softphone, ATA) dan membedakan protokol SIP vs SCCP."),
        ("TP 2.3.2", C_GREEN_SOFT, C_GREEN_BORDER, C_GREEN_DEEP,
         "Mengonfigurasi telepon IP di Cisco Packet Tracer (IP router, DHCP pool + option 150, telephony-service, voice VLAN)."),
        ("Mandiri", C_PURPLE_SOFT, C_PURPLE_BORDER, C_PURPLE_DEEP,
         "Membiasakan Tangga Bantuan 4 langkah sebelum memanggil guru saat menemui kendala praktik."),
    ]
    for i, (badge, bg, brd, fg, body) in enumerate(targets):
        ty = 2.52 + i * 1.40
        add_pill(s2, 0.84, ty + 0.04, 1.18, 0.38, badge, fill=bg, fg=fg,
                 size=11, font=FONT_DISP, border=brd, border_pt=1.4)
        add_text(s2, 2.18, ty, 4.08, 1.20, body, size=14.8, color=C_EEL, line_spacing=1.24)

    add_banner_card(s2, 6.80, 1.48, 5.95, 5.26, banner_h=0.72,
                    banner_fill=C_SLATE, banner_shade=C_SLATE_SHADE,
                    border=C_CARD_BORDER, lip=C_SWAN_DARK, radius=0.20)
    add_icon_chip(s2, 7.04, 1.63, 0.42, "clock", "fox", C_WHITE, radius=0.10, icon_ratio=0.62)
    add_text(s2, 7.58, 1.56, 4.9, 0.54, "Susunan Waktu (±135 Menit)",
             size=18, bold=True, color=C_WHITE, font=FONT_DISP, valign=MSO_ANCHOR.MIDDLE)

    timeline = [
        ("10'", "Pendahuluan & Demo Tangga Bantuan", C_BLUE_HERO, C_BLUE_SHADE),
        ("40'", "Pre-test Bentuk A (LogiTrace, Mandiri)", C_PURPLE_HERO, C_PURPLE_SHADE),
        ("35'", "Rotasi 1: K1 Zona A (PC) · K2 Zona B (HP)", C_GREEN_HERO, C_GREEN_SHADE),
        ("5'",  "Transisi Zona (Simpan Pekerjaan)", C_AMBER, C_AMBER_SHADE),
        ("35'", "Rotasi 2: Bertukar Zona", C_GREEN_HERO, C_GREEN_SHADE),
        ("10'", "Penutup: Bahas Miskonsepsi & Refleksi", C_FOX_HERO, C_FOX_SHADE),
    ]
    add_rect(s2, 7.45, 2.66, 0.05, 3.60, fill=C_SWAN, line=None)
    for i, (t, desc, fc, lc) in enumerate(timeline):
        yy = 2.42 + i * 0.69
        txt_c = C_AMBER_TEXT if fc == C_AMBER else C_WHITE
        add_pill(s2, 7.06, yy + 0.06, 0.84, 0.44, t, fill=fc, fg=txt_c, size=13, font=FONT_DISP, lip=lc, lip_h=0.04)
        add_slab(s2, 8.06, yy, 4.44, 0.54, fill=C_SNOW, border=C_SWAN, lip=C_SWAN_DARK, radius=0.12, lip_h=0.03)
        add_text(s2, 8.22, yy + 0.04, 4.14, 0.46, desc, size=13, bold=True, color=C_EEL, valign=MSO_ANCHOR.MIDDLE)

    add_notes(s2, "Durasi ±1,5 menit.\n• Bacakan singkat 3 target hari ini.\n• Tunjukkan Pre-test Bentuk A dilakukan 40 menit di awal sebelum masuk ke rotasi.\n• Tegaskan K1 mulai di Zona A (PC), K2 mulai di Zona B (Ponsel).")

    # Slide 3: Station Rotation & Tangga Bantuan 4 Langkah
    s3 = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s3, 1, "Bagian 02 · Aturan Kelas", "Station Rotation & Tangga Bantuan 4 Langkah", footer, 3, total, "02")

    steps = [
        ("01", "Kartu Gejala → Cek", "Baca pesan galat persisnya, lalu cocokkan dengan kartu di meja dari atas ke bawah.",
         C_BLUE_HERO, C_BLUE_SHADE, C_BLUE_BORDER, C_BLUE_LIP, "search", "blue"),
        ("02", "Petunjuk LogiTrace", "Buka petunjuk bertahap di LogiTrace atau telusuri pesan galat di sumber rujukan.",
         C_GREEN_HERO, C_GREEN_SHADE, C_GREEN_BORDER, C_GREEN_LIP, "bulb", "amber"),
        ("03", "Tanya Teman", "Diskusikan dengan teman satu meja sebelum mengubah konfigurasi.",
         C_PURPLE_HERO, C_PURPLE_SHADE, C_PURPLE_BORDER, C_PURPLE_LIP, "users", "purple"),
        ("04", "Slip Bantuan → Guru", "Isi Slip Bantuan lebih dulu! Guru menanyakan langkah\u00A01–3 yang dicoba.",
         C_FOX_HERO, C_FOX_SHADE, C_FOX_BORDER, C_FOX_LIP, "slip", "red"),
    ]
    cw_s = 2.75
    gap_s = 0.397
    for i, (no, t, d, bf, bs, cb, cl, ic, ic_col) in enumerate(steps):
        cx = 0.56 + i * (cw_s + gap_s)
        add_banner_card(s3, cx, 1.48, cw_s, 2.98, banner_h=0.78,
                        banner_fill=bf, banner_shade=bs, border=cb, lip=cl, radius=0.18)
        add_picture_fit(s3, GEN_ASSETS / f"wm_sm_{no}.png", cx + cw_s - 1.12, 1.48, max_w=1.08, max_h=0.74)
        add_pill(s3, cx + 0.16, 1.68, 1.24, 0.36, f"LANGKAH {no}", fill=C_WHITE, fg=bs, size=9.5, font=FONT_BODY)
        add_icon_chip(s3, cx + 0.16, 2.48, 0.46, ic, ic_col, C_SNOW, border=C_SWAN, radius=0.11)
        # Smaller 12.8pt bold so ALL 4 titles sit on 1 crisp aligned line!
        add_text(s3, cx + 0.70, 2.48, cw_s - 0.80, 0.46, t, size=12.8, bold=True,
                 color=C_EEL, font=FONT_BODY, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.05)
        add_text(s3, cx + 0.16, 3.12, cw_s - 0.32, 1.18, d, size=13, color=C_SLATE, line_spacing=1.24)
        if i < 3:
            add_picture_fit(s3, GEN_ASSETS / "ic_arrow_r_slate.png",
                            cx + cw_s + 0.075, 2.74, max_w=0.25, max_h=0.25)

    # Bottom 2-Zone Cards (clarified LKPD scope + framed mascot!)
    add_banner_card(s3, 0.56, 4.82, 5.95, 1.94, banner_h=0.58,
                    banner_fill=C_BLUE_HERO, banner_shade=C_BLUE_SHADE,
                    body_fill=C_BLUE_SOFT, border=C_BLUE_BORDER, lip=C_BLUE_LIP, radius=0.18)
    add_icon_chip(s3, 0.78, 4.92, 0.38, "monitor", "blue", C_WHITE, radius=0.09)
    add_text(s3, 1.28, 4.90, 5.0, 0.42, "ZONA A — Praktik Mandiri di PC (1 PC : 1 Siswa)",
             size=14, bold=True, color=C_WHITE, font=FONT_BODY, valign=MSO_ANCHOR.MIDDLE)
    add_text(s3, 0.84, 5.56, 5.40, 1.06,
             "Kerjakan LKPD sesuai pertemuan (hari ini: LKPD 1) mengikuti Titik Cek. Siapkan bukti nyata agar guru dapat memeriksa dalam ≤ 10 detik.",
             size=14.5, color=C_EEL, line_spacing=1.28, valign=MSO_ANCHOR.MIDDLE)

    add_banner_card(s3, 6.80, 4.82, 5.95, 1.94, banner_h=0.58,
                    banner_fill=C_GREEN_HERO, banner_shade=C_GREEN_SHADE,
                    body_fill=C_GREEN_SOFT, border=C_GREEN_BORDER, lip=C_GREEN_LIP, radius=0.18)
    add_icon_chip(s3, 7.02, 4.92, 0.38, "smartphone", "green", C_WHITE, radius=0.09)
    add_text(s3, 7.52, 4.90, 4.90, 0.42, "ZONA B — LogiTrace Adaptif (Ponsel)",
             size=14, bold=True, color=C_WHITE, font=FONT_BODY, valign=MSO_ANCHOR.MIDDLE)
    add_text(s3, 7.08, 5.56, 4.30, 1.06,
             "Kerjakan 8–12 butir adaptif (±20'), baca ulang kesalahan, anotasi konfigurasi salah, dan susun rencana praktik Zona A.",
             size=14, color=C_EEL, line_spacing=1.28, valign=MSO_ANCHOR.MIDDLE)
    # Framed white rounded sticker container for mascot (zero jagged cutout halo!)
    add_slab(s3, 11.56, 5.62, 0.94, 0.94, fill=C_WHITE, border=C_GREEN_BORDER, lip=C_GREEN_LIP, radius=0.20, lip_h=0.04)
    add_picture_fit(s3, MASKOT, 11.56, 5.62, max_w=0.72, max_h=0.72, center_in=(0.94, 0.94))

    add_notes(s3, "Durasi ±1,5 menit.\n• Demo singkat: jika muncul kendala, JANGAN langsung angkat tangan. Urutkan Langkah 01 → 02 → 03 → 04.\n• Tunjukkan contoh Kartu Gejala & Slip Bantuan fisik di meja lab.")

    # Slide 4: Pemantik & 4 Komponen Utama VoIP
    s4 = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s4, 1, "Bagian 03 · Konsep Dasar", "Komponen Utama Layanan VoIP", footer, 4, total, "03")

    add_slab(s4, 0.56, 1.46, 12.19, 1.32, fill=C_AMBER, border=None, lip=C_AMBER_SHADE, radius=0.20, lip_h=0.065)
    add_picture_fit(s4, GEN_ASSETS / "vec_bulb_amber.png", 11.45, 1.60, max_w=1.08, max_h=1.00)
    add_icon_chip(s4, 0.84, 1.78, 0.68, "bulb", "amber", C_WHITE, radius=0.14)
    add_pill(s4, 1.70, 1.64, 2.25, 0.30, "PERTANYAAN PEMANTIK", fill=C_AMBER_TEXT, fg=C_WHITE, size=9.5, font=FONT_BODY)
    add_text(s4, 1.70, 2.02, 9.60, 0.58,
             "“Mengapa dua IP phone yang sudah menyala dan tersambung kabel belum tentu bisa saling menelepon?”",
             size=15.8, bold=True, italic=True, color=C_AMBER_TEXT, valign=MSO_ANCHOR.MIDDLE)

    comps = [
        ("Softswitch / IP-PBX", "Server pengatur akun, registrasi klien, dan penyambungan panggilan (Asterisk / Cisco telephony-service).",
         "server", "blue", C_BLUE_SOFT, C_BLUE_BORDER, C_BLUE_LIP, C_BLUE_DEEP),
        ("IP Phone", "Telepon fisik berbasis Ethernet dengan alamat IP dan protokol SIP/SCCP (Yealink T19 E2, Cisco 7960).",
         "phone", "green", C_GREEN_SOFT, C_GREEN_BORDER, C_GREEN_LIP, C_GREEN_DEEP),
        ("Softphone", "Aplikasi telepon di PC atau smartphone memakai headset/mikrofon (contoh: Zoiper5).",
         "headset", "purple", C_PURPLE_SOFT, C_PURPLE_BORDER, C_PURPLE_LIP, C_PURPLE_DEEP),
        ("ATA (Analog Telephone Adapter)", "Konverter penghubung pesawat telepon analog biasa ke jaringan IP VoIP (mis. Grandstream HT802).",
         "adapter", "fox", C_FOX_SOFT, C_FOX_BORDER, C_FOX_LIP, C_FOX_DEEP),
    ]
    for i, (ct, cd, ic, ic_col, bg, brd, lip, fg) in enumerate(comps):
        col = i % 2
        row = i // 2
        cx = 0.56 + col * 6.25
        cy = 3.08 + row * 1.92
        add_slab(s4, cx, cy, 5.94, 1.68, fill=C_WHITE, border=brd, lip=lip, radius=0.20, lip_h=0.06)
        add_icon_chip(s4, cx + 0.28, cy + 0.40, 0.86, ic, ic_col, bg, border=brd, radius=0.18, icon_ratio=0.56)
        add_text(s4, cx + 1.34, cy + 0.26, 4.34, 0.40, ct, size=16.5 if col == 0 else 16.0, bold=True, color=fg, font=FONT_DISP)
        add_text(s4, cx + 1.34, cy + 0.70, 4.34, 0.80, cd, size=13.5, color=C_EEL, line_spacing=1.24)

    add_notes(s4, "Durasi ±1,5 menit.\n• Beri jeda 20–30 detik untuk jawaban siswa (kunci: belum dapat IP, belum registrasi, atau belum ada dial plan!).\n• Kaitkan 4 komponen dengan perangkat fisik nyata di lab.")

    # Slide 5: SIP vs SCCP & Tiga Lapisan VoIP (wide gutter around VS!)
    s5 = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s5, 1, "Bagian 03 · Protokol Pensinyalan", "Perbedaan SIP vs SCCP & Tiga Lapisan VoIP", footer, 5, total, "03")

    add_banner_card(s5, 0.56, 1.48, 5.66, 3.22, banner_h=0.76,
                    banner_fill=C_PURPLE_HERO, banner_shade=C_PURPLE_SHADE,
                    border=C_PURPLE_BORDER, lip=C_PURPLE_LIP, radius=0.20)
    add_text(s5, 0.84, 1.58, 3.60, 0.56, "SIP · Session Initiation Protocol",
             size=15.5, bold=True, color=C_WHITE, font=FONT_BODY, valign=MSO_ANCHOR.MIDDLE)
    add_pill(s5, 4.62, 1.67, 1.36, 0.38, "UDP 5060", fill=C_WHITE, fg=C_PURPLE_DEEP, size=10, font=FONT_DISP)
    add_rich_items(s5, 0.84, 2.52, 5.14, 1.98, [
        ("Standar Terbuka:", "Dipakai Asterisk, Zoiper5, & Yealink (P2–P4)."),
        ("Pesan Utama:", "REGISTER, INVITE, ACK, BYE & kode 1xx–6xx."),
        ("Berkas Kunci:", "sip.conf (akun) & extensions.conf (dial plan)."),
    ], size=13.8, lead_color=C_PURPLE_DEEP, dot_color=C_PURPLE, space_after=14)

    # VS badge centered cleanly in 0.89" wide gutter!
    add_pill(s5, 6.38, 2.86, 0.56, 0.46, "VS", fill=C_SLATE, fg=C_WHITE,
             size=11.5, font=FONT_DISP, border=C_SNOW, border_pt=2.5)

    add_banner_card(s5, 7.11, 1.48, 5.64, 3.22, banner_h=0.76,
                    banner_fill=C_BLUE_HERO, banner_shade=C_BLUE_SHADE,
                    border=C_BLUE_BORDER, lip=C_BLUE_LIP, radius=0.20)
    add_text(s5, 7.38, 1.58, 3.60, 0.56, "SCCP · Cisco Skinny",
             size=15.5, bold=True, color=C_WHITE, font=FONT_BODY, valign=MSO_ANCHOR.MIDDLE)
    add_pill(s5, 11.15, 1.67, 1.36, 0.38, "TCP 2000", fill=C_WHITE, fg=C_BLUE_DEEP, size=10, font=FONT_DISP)
    add_rich_items(s5, 7.38, 2.52, 5.12, 1.98, [
        ("Protokol Cisco:", "Router 2811 & IP Phone 7960 di simulasi P1."),
        ("Perintah Kunci:", "telephony-service, max-dn, option 150."),
        ("Pembeda:", "Tidak tertukar dengan Asterisk SIP di P2–P4."),
    ], size=13.8, lead_color=C_BLUE_DEEP, dot_color=C_BLUE, space_after=14)

    add_slab(s5, 0.56, 4.98, 12.19, 1.78, fill=C_WHITE, border=C_CARD_BORDER, lip=C_SWAN_DARK, radius=0.20)
    add_text(s5, 0.86, 5.14, 10.5, 0.30, "URUTAN WAJIB LAYANAN VOIP (DARI BAWAH KE ATAS)",
             size=11, bold=True, color=C_WOLF, font=FONT_BODY)
    layers = [
        ("1", "JARINGAN", "Perangkat dapat IP & ping OK", C_BLUE_HERO, C_BLUE_SHADE, C_BLUE_SOFT, C_BLUE_BORDER),
        ("2", "REGISTRASI", "Akun dikenali server softswitch", C_AMBER, C_AMBER_SHADE, C_AMBER_SOFT, C_AMBER_BORDER),
        ("3", "PANGGILAN", "Dial plan arahkan ke tujuan", C_GREEN_HERO, C_GREEN_SHADE, C_GREEN_SOFT, C_GREEN_BORDER),
    ]
    lw = 3.56
    lgap = 0.45
    for i, (num, lt, ld, bf, bs, soft, brd) in enumerate(layers):
        lx = 0.86 + i * (lw + lgap)
        add_slab(s5, lx, 5.56, lw, 0.94, fill=soft, border=brd, lip=bs, radius=0.15, lip_h=0.05)
        fg_num = C_AMBER_TEXT if bf == C_AMBER else C_WHITE
        add_pill(s5, lx + 0.16, 5.78, 0.50, 0.50, num, fill=bf, fg=fg_num, size=16, font=FONT_DISP)
        add_text(s5, lx + 0.80, 5.66, 2.60, 0.32, lt, size=13.5, bold=True,
                 color=C_AMBER_TEXT if bf == C_AMBER else bs, font=FONT_DISP)
        add_text(s5, lx + 0.80, 6.00, 2.60, 0.38, ld, size=12.2, color=C_EEL, valign=MSO_ANCHOR.MIDDLE)
        if i < 2:
            add_picture_fit(s5, GEN_ASSETS / "ic_arrow_r_slate.png",
                            lx + lw + 0.10, 5.91, max_w=0.25, max_h=0.25)

    add_notes(s5, "Durasi ±1,5 menit.\n• Tekankan perbedaan kunci: hari ini di Packet Tracer memakai SCCP (TCP 2000), sedangkan P2–P4 di lab fisik memakai SIP (UDP 5060).\n• Ulangi mantra 3 lapisan: Jaringan → Registrasi → Panggilan.")

    # Slide 6: Topologi Packet Tracer
    s6 = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s6, 1, "Bagian 04 · Praktik LKPD 1", "Topologi Simulasi Cisco Packet Tracer", footer, 6, total, "04")

    add_picture_fit(s6, GEN_ASSETS / "diag_p1_topology.png", 0.56, 1.48, max_w=8.90, max_h=5.24)

    add_banner_card(s6, 9.72, 1.48, 3.03, 5.20, banner_h=0.68,
                    banner_fill=C_GREEN_HERO, banner_shade=C_GREEN_SHADE,
                    border=C_GREEN_BORDER, lip=C_GREEN_LIP, radius=0.20)
    add_icon_chip(s6, 9.94, 1.62, 0.40, "check", "green", C_WHITE, radius=0.09)
    add_text(s6, 10.44, 1.54, 2.18, 0.54, "Checklist Fisik",
             size=16.5, bold=True, color=C_WHITE, font=FONT_DISP, valign=MSO_ANCHOR.MIDDLE)

    checks = [
        ("1", "Power Adapter", "Pasang adaptor daya pada tiap IP Phone 7960 agar menyala!"),
        ("2", "Link Hijau", "Pastikan kabel Straight Router ↔ Switch berstatus hijau."),
        ("3", "Port Voice VLAN", "Hubungkan IP Phone ke port Fa0/1–24 (voice vlan 1)."),
    ]
    for i, (cn, ct, cd) in enumerate(checks):
        cy_c = 2.46 + i * 1.38
        add_pill(s6, 9.96, cy_c, 0.42, 0.42, cn, fill=C_GREEN_SOFT, fg=C_GREEN_DEEP,
                 size=14, font=FONT_DISP, border=C_GREEN_BORDER)
        add_text(s6, 10.48, cy_c + 0.03, 2.08, 0.36, ct, size=14, bold=True, color=C_EEL)
        add_text(s6, 9.96, cy_c + 0.48, 2.56, 0.78, cd, size=12.8, color=C_SLATE, line_spacing=1.22)

    add_notes(s6, "Durasi ±1 menit.\n• Kesalahan klasik: lupa memasang power adapter di tab Physical IP Phone 7960!\n• Catatan guru: switch Cisco fisik sebenarnya tidak memakai VLAN 1 sebagai voice VLAN terpisah, tetapi Packet Tracer dasar mengizinkan switchport voice vlan 1.")

    # Slide 7: Koreksi Miskonsepsi Jobsheet
    s7 = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s7, 1, "Bagian 04 · Koreksi Konsep", "Empat Koreksi Miskonsepsi pada Jobsheet Rujukan", footer, 7, total, "04")

    add_slab(s7, 0.56, 1.46, 12.19, 0.76, fill=C_AMBER_SOFT, border=C_AMBER_BORDER, lip=C_AMBER_LIP, radius=0.16, lip_h=0.045)
    add_icon_chip(s7, 0.80, 1.61, 0.46, "warning", "amber", C_AMBER, radius=0.10)
    add_text(s7, 1.42, 1.56, 11.1, 0.54,
             "Perhatikan makna perintah sebenarnya — jangan menghafal catatan keliru yang sering beredar di jobsheet lama.",
             size=14.5, bold=True, color=C_AMBER_TEXT, valign=MSO_ANCHOR.MIDDLE)

    fixes = [
        ("option 150 ip 10.11.12.1",
         "Alamat server TFTP untuk mengambil berkas konfigurasi IP Phone.",
         "Jumlah maksimal alamat IP di pool DHCP.",
         "01", C_RED_BORDER, C_RED_LIP, C_RED_DEEP, C_RED_SHADE),
        ("max-dn 5",
         "Batas jumlah saluran/nomor telepon (directory number).",
         "Panjang digit nomor telepon (mis. 5 digit).",
         "02", C_FOX_BORDER, C_FOX_LIP, C_FOX_DEEP, C_FOX_HERO),
        ("switchport voice vlan 1",
         "Menandai VLAN lalu lintas suara di port switch (latihan dasar PT).",
         "Membatasi jumlah perangkat suara maksimal 1 unit.",
         "03", C_BLUE_BORDER, C_BLUE_LIP, C_BLUE_DEEP, C_BLUE_HERO),
        ("port 2000 (TCP)",
         "Port protokol Cisco SCCP (Skinny) di simulasi Packet Tracer.",
         "Port SIP UDP 5060 yang dipakai Asterisk di P2–P4.",
         "04", C_PURPLE_BORDER, C_PURPLE_LIP, C_PURPLE_DEEP, C_PURPLE_HERO),
    ]
    for i, (cmd, right_txt, wrong_txt, no, brd, lip, fg, bf) in enumerate(fixes):
        col = i % 2
        row = i // 2
        fx = 0.56 + col * 6.25
        fy = 2.48 + row * 2.18
        add_banner_card(s7, fx, fy, 5.94, 1.94, banner_h=0.62,
                        banner_fill=bf, banner_shade=fg, border=brd, lip=lip, radius=0.18)
        add_picture_fit(s7, GEN_ASSETS / f"wm_sm_{no}.png", fx + 4.74, fy, max_w=1.10, max_h=0.60)
        add_text(s7, fx + 0.26, fy + 0.10, 4.9, 0.42, cmd,
                 size=14.8, bold=True, color=C_WHITE, font=FONT_CODE, valign=MSO_ANCHOR.MIDDLE)
        # BENAR vs BUKAN mini pills
        add_pill(s7, fx + 0.24, fy + 0.80, 0.90, 0.30, "✓ BENAR", fill=C_GREEN_SOFT, fg=C_GREEN_DEEP,
                 size=9, font=FONT_BODY, border=C_GREEN_BORDER)
        add_text(s7, fx + 1.26, fy + 0.76, 4.44, 0.46, right_txt, size=13, bold=True, color=C_EEL, valign=MSO_ANCHOR.MIDDLE)
        add_pill(s7, fx + 0.24, fy + 1.32, 0.90, 0.30, "✕ BUKAN", fill=C_RED_SOFT, fg=C_RED_DEEP,
                 size=9, font=FONT_BODY, border=C_RED_BORDER)
        add_text(s7, fx + 1.26, fy + 1.28, 4.44, 0.46, wrong_txt, size=12.8, color=C_WOLF, valign=MSO_ANCHOR.MIDDLE)

    add_notes(s7, "Durasi ±1 menit.\n• Soroti option 150 dan max-dn — dua miskonsepsi paling sering muncul di Pre-test.\n• Tanyakan: 'Jika nomor telepon 11111 terdiri dari 5 digit, apakah max-dn berarti 5 digit?' (Bukan!)")

    # Slide 8: Runnable Clean CLI & Titik Cek 1.1–1.4
    s8 = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s8, 1, "Bagian 05 · Panduan Ringkas", "Perintah Inti & Target Titik Cek 1.1–1.4", footer, 8, total, "05")

    p1_code = [
        "! Router 2811 — Interface & DHCP",
        [("interface fa0/0", C_CODE_CYAN, True)],
        [(" ip address ", C_CODE_TEXT), ("10.11.12.1 255.255.255.0", C_CODE_GREEN)],
        [(" no shutdown", C_CODE_AMBER)],
        [("exit", C_CODE_AMBER)],
        [("ip dhcp excluded-address ", C_CODE_TEXT), ("10.11.12.1", C_CODE_GREEN)],
        [("ip dhcp pool ", C_CODE_CYAN, True), ("voice", C_CODE_AMBER, True)],
        [(" network ", C_CODE_TEXT), ("10.11.12.0 255.255.255.0", C_CODE_GREEN)],
        [(" default-router ", C_CODE_TEXT), ("10.11.12.1", C_CODE_GREEN)],
        [(" option 150 ip ", C_CODE_PURPLE, True), ("10.11.12.1", C_CODE_GREEN, True)],
        [("exit", C_CODE_AMBER)],
        "! Router 2811 — Telephony (SCCP)",
        [("telephony-service", C_CODE_CYAN, True)],
        [(" ip source-address ", C_CODE_TEXT), ("10.11.12.1 ", C_CODE_GREEN), ("port 2000", C_CODE_AMBER)],
        [(" max-dn 5", C_CODE_TEXT)],
        [(" max-ephones 5", C_CODE_TEXT)],
        [(" auto assign 1 to 5", C_CODE_TEXT)],
        [("ephone-dn 1", C_CODE_CYAN, True)],
        [(" number ", C_CODE_TEXT), ("11111", C_CODE_GREEN, True), ("  ! ulangi s.d. ephone-dn 5 -> 55555", C_CODE_MUTED)],
    ]
    add_code_slab(s8, 0.56, 1.48, 6.62, 3.92, "Router Cisco 2811 (Global Config)", p1_code,
                  code_size=8.8, tag_text="ROUTER IOS", tag_color=C_BLUE_SHADE, line_spacing=1.08)

    sw_code = [
        [("Switch(config)# ", C_CODE_MUTED), ("interface range fa0/1-24", C_CODE_CYAN, True)],
        [("Switch(config-if-range)# ", C_CODE_MUTED), ("switchport voice vlan 1", C_CODE_GREEN, True)],
        [("! Cek Router: show ip interface brief (Fa0/0 up/up)", C_CODE_MUTED, False, True)],
    ]
    add_code_slab(s8, 0.56, 5.56, 6.62, 1.24, "Switch 2960 & Verifikasi", sw_code,
                  code_size=9.5, tag_text="SWITCH", tag_color=C_GREEN_SHADE, line_spacing=1.22)

    cks = [
        ("1.1", "Fa0/0 Up/Up", "show ip interface brief menampilkan 10.11.12.1 status up/up.", C_BLUE_HERO, C_BLUE_SHADE, C_BLUE_BORDER, C_BLUE_LIP),
        ("1.2", "DHCP Option 150", "IP Phone dapat IP 10.11.12.x + alamat TFTP 10.11.12.1.", C_GREEN_HERO, C_GREEN_SHADE, C_GREEN_BORDER, C_GREEN_LIP),
        ("1.3", "Nomor Extension", "Menampilkan nomor 11111–55555 di layar tiap IP Phone.", C_PURPLE_HERO, C_PURPLE_SHADE, C_PURPLE_BORDER, C_PURPLE_LIP),
        ("1.4", "Uji Panggilan", "Panggilan antar dua IP Phone berstatus Connected.", C_FOX_HERO, C_FOX_SHADE, C_FOX_BORDER, C_FOX_LIP),
    ]
    for i, (code, t, d, bf, bs, brd, lip) in enumerate(cks):
        yy = 1.48 + i * 1.35
        add_slab(s8, 7.46, yy, 5.29, 1.16, fill=C_WHITE, border=brd, lip=lip, radius=0.18, lip_h=0.055)
        add_pill(s8, 7.68, yy + 0.29, 0.78, 0.58, code, fill=bf, fg=C_WHITE, size=16, font=FONT_DISP, lip=bs, lip_h=0.04)
        add_text(s8, 8.64, yy + 0.16, 3.90, 0.34, t, size=15.5, bold=True, color=C_EEL, font=FONT_DISP)
        add_text(s8, 8.64, yy + 0.52, 3.90, 0.54, d, size=12.6, color=C_SLATE, line_spacing=1.18)

    add_notes(s8, "Durasi ±1 menit.\n• Slide ini bisa dibiarkan tampil di proyektor saat Zona A bekerja!\n• Router & Switch sengaja dipisah agar siswa tidak bingung mode CLI.")

    add_closing(
        prs, 1,
        "Pertemuan 1 · Selamat Berpraktik",
        "Pahami perintahnya,\njangan sekadar menyalin.",
        "Gunakan Tangga Bantuan 4 langkah jika macet. Sebelum pulang, refleksikan: langkah bantuan mana yang paling menolong hari ini?",
        "TP 2.3.1–2.3.2 · Simulasi Telepon IP (Packet Tracer)",
        "Durasi ±0,5 menit.\n• Arahkan siswa membuka LogiTrace untuk Pre-test Bentuk A (40 menit).\n• Siapkan kode sesi kelas dan proyektor timer.",
        headline_size=33,
    )

    out = OUT_PATHS[1]
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out))
    return out


# ---------------------------------------------------------------------------
# DECK 2 — Pertemuan 2: Server Softswitch & DHCP Debian 9 (7 Slides)
# ---------------------------------------------------------------------------
def build_p2() -> pathlib.Path:
    prs = new_prs("Media Ajar Pertemuan 2 — Server Softswitch & DHCP (Debian 9)")
    footer = "Pertemuan 2 · Server Softswitch & DHCP (TP 2.3.3)"
    total = 7

    add_cover(
        prs, 2,
        "Layanan VoIP · TP 2.3.3 · Station Rotation",
        "SERVER SOFTSWITCH:\nIP STATIS & DHCP (DEBIAN 9)",
        "Menyiapkan VM Debian pribadi sebagai penyedia alamat IP otomatis untuk perangkat IP Phone fisik di jaringan lab.",
        [("Pertemuan", "2 dari 4 (135')"), ("Rotasi Praktik", "2 × 50 Menit"), ("Rotasi Awal", "K2 Zona A · K1 Zona B")],
        "Durasi pembuka ±1 menit.\n• Rotasi terbalik hari ini: K2 Zona A (PC), K1 Zona B (Ponsel).\n• Catatan waktu: 135' = 15' pembuka/transisi + 2×50' rotasi + 20' penutup.\n• Catatan subnet: 11.12.13.0/24 mengikuti jobsheet lab terisolasi (bukan blok RFC 1918).",
        title_size=33, eyebrow_w=4.16,
    )

    # Slide 2: Apersepsi & Tujuan (4 balanced cek bullets!)
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s2, 2, "Bagian 01 · Apersepsi & Tujuan", "Dari Router Simulasi ke Server Linux Nyata", footer, 2, total, "01")

    add_slab(s2, 0.56, 1.46, 12.19, 1.32, fill=C_AMBER, border=None, lip=C_AMBER_SHADE, radius=0.20, lip_h=0.065)
    add_picture_fit(s2, GEN_ASSETS / "vec_bulb_amber.png", 11.45, 1.60, max_w=1.08, max_h=1.00)
    add_icon_chip(s2, 0.84, 1.78, 0.68, "bulb", "amber", C_WHITE, radius=0.14)
    add_pill(s2, 1.70, 1.64, 2.25, 0.30, "PERTANYAAN PEMANTIK", fill=C_AMBER_TEXT, fg=C_WHITE, size=9.5, font=FONT_BODY)
    add_text(s2, 1.70, 2.02, 9.60, 0.58,
             "“Apa bedanya IP Phone ‘tidak dapat IP’, ‘gagal registrasi’, dan ‘panggilan tidak tersambung’? Bagaimana membuktikannya?”",
             size=15.3, bold=True, italic=True, color=C_AMBER_TEXT, valign=MSO_ANCHOR.MIDDLE)

    add_banner_card(s2, 0.56, 3.06, 5.95, 3.66, banner_h=0.72,
                    banner_fill=C_BLUE_HERO, banner_shade=C_BLUE_SHADE,
                    border=C_BLUE_BORDER, lip=C_BLUE_LIP, radius=0.20)
    add_icon_chip(s2, 0.80, 3.21, 0.42, "layers", "blue", C_WHITE, radius=0.10)
    add_text(s2, 1.34, 3.14, 4.9, 0.54, "Jembatan Materi P1 → P2",
             size=17.5, bold=True, color=C_WHITE, font=FONT_BODY, valign=MSO_ANCHOR.MIDDLE)
    add_rich_items(s2, 0.86, 4.02, 5.36, 2.50, [
        ("Pertemuan 1:", "Router Cisco 2811 di Packet Tracer bertindak sebagai DHCP Server."),
        ("Pertemuan 2:", "VM Debian 9 pribadi menjadi server jaringan & DHCP untuk IP Phone Yealink!"),
        ("Prinsip 1:1:", "1 siswa mengoperasikan 1 VM milik sendiri (tersedia snapshot awal)."),
    ], size=14.8, lead_color=C_BLUE_DEEP, dot_color=C_BLUE, space_after=15)

    add_banner_card(s2, 6.80, 3.06, 5.95, 3.66, banner_h=0.72,
                    banner_fill=C_GREEN_HERO, banner_shade=C_GREEN_SHADE,
                    border=C_GREEN_BORDER, lip=C_GREEN_LIP, radius=0.20)
    add_icon_chip(s2, 7.04, 3.21, 0.42, "target", "green", C_WHITE, radius=0.10)
    add_text(s2, 7.58, 3.14, 4.9, 0.54, "Target Praktik Hari Ini (TP 2.3.3)",
             size=17.5, bold=True, color=C_WHITE, font=FONT_BODY, valign=MSO_ANCHOR.MIDDLE)
    add_rich_items(s2, 7.10, 3.92, 5.36, 2.58, [
        ("Cek 2.1:", "Atur adapter Bridged & cek IP statis Debian (11.12.13.1/24)."),
        ("Cek 2.2:", "Pasang isc-dhcp-server & backup dhcpd.conf jalur lengkap."),
        ("Cek 2.3:", 'Isi INTERFACESv4="ens33" & pastikan service running.'),
        ("Cek 2.4:", "Pastikan IP Phone Yealink dapat IP (.10–.100)."),
    ], size=13.5, lead_color=C_GREEN_DEEP, dot_color=C_GREEN, space_after=10, line_spacing=1.20)

    add_notes(s2, "Durasi ±1,5 menit.\n• Catatan untuk guru: alamat 11.12.13.0/24 dipakai mengikuti jobsheet lab terisolasi sekolah (bukan blok privat RFC 1918 seperti 10.x / 172.16–31.x / 192.168.x).")

    # Slide 3: Topologi Bridged & Tabel IP
    s3 = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s3, 2, "Bagian 02 · Topologi & Lapisan", "Topologi Server DHCP (Fokus Lapisan Jaringan)", footer, 3, total, "02")

    add_picture_fit(s3, GEN_ASSETS / "diag_p2_topology.png", 0.56, 1.48, max_w=6.78, max_h=3.84)

    add_slab(s3, 0.56, 5.44, 6.78, 1.30, fill=C_GREEN_SOFT, border=C_GREEN_BORDER, lip=C_GREEN_LIP, radius=0.18, lip_h=0.05)
    add_icon_chip(s3, 0.80, 5.74, 0.58, "shield", "green", C_WHITE, border=C_GREEN_BORDER, radius=0.13)
    add_text(s3, 1.54, 5.56, 5.56, 0.34, "Mengapa HARUS Mode Bridged (Bukan NAT)?",
             size=14.2, bold=True, color=C_GREEN_DEEP, font=FONT_DISP)
    add_text(s3, 1.54, 5.90, 5.56, 0.72,
             "Mode NAT mengisolasi VM di belakang IP host, sehingga broadcast DHCP Discover dari IP Phone Yealink tidak pernah sampai ke VM Debian.",
             size=12.6, color=C_EEL, line_spacing=1.20)

    add_banner_card(s3, 7.62, 1.48, 5.13, 5.26, banner_h=0.72,
                    banner_fill=C_SLATE, banner_shade=C_SLATE_SHADE,
                    border=C_CARD_BORDER, lip=C_SWAN_DARK, radius=0.20)
    add_icon_chip(s3, 7.86, 1.63, 0.42, "server", "blue", C_WHITE, radius=0.10)
    add_text(s3, 8.40, 1.56, 4.10, 0.54, "Tabel Pengalamatan IP",
             size=18, bold=True, color=C_WHITE, font=FONT_DISP, valign=MSO_ANCHOR.MIDDLE)

    ip_rows = [
        ("VM Debian (ens33)", "11.12.13.1/24* (Statis & DHCP)", C_GREEN_SOFT, C_GREEN_DEEP, C_GREEN_BORDER),
        ("PC Host (LAN)", "11.12.13.2/24 (Srv lokal .1)", C_BLUE_SOFT, C_BLUE_DEEP, C_BLUE_BORDER),
        ("IP Phone Yealink", "11.12.13.10–.100 (DHCP)", C_FOX_SOFT, C_FOX_DEEP, C_FOX_BORDER),
        ("Interface Wajib", 'INTERFACESv4="ens33"', C_PURPLE_SOFT, C_PURPLE_DEEP, C_PURPLE_BORDER),
    ]
    for i, (k, v, bg, fg, brd) in enumerate(ip_rows):
        yy = 2.46 + i * 0.94
        add_slab(s3, 7.88, yy, 4.61, 0.78, fill=bg, border=brd, lip=brd, radius=0.14, lip_h=0.03)
        add_text(s3, 8.08, yy + 0.09, 4.22, 0.26, k.upper(), size=10, bold=True, color=fg, font=FONT_BODY)
        add_text(s3, 8.08, yy + 0.36, 4.22, 0.34, v, size=12.8, bold=True, color=C_EEL, font=FONT_CODE)

    add_text(s3, 7.88, 6.26, 4.61, 0.34,
             "*atau subnet per meja sesuai arahan guru.",
             size=11.5, italic=True, color=C_MUTED, valign=MSO_ANCHOR.MIDDLE)

    add_notes(s3, "Durasi ±1,5 menit.\n• Tegaskan jalur hijau Bridged adalah konfigurasi benar; kotak merah putus-putus menjelaskan akibat jika salah memilih NAT.\n• Di P2, VM Debian berfungsi sebagai server DHCP lokal (belum melakukan routing internet).")

    # Slide 4: 3 Jebakan Paling Sering (clean monospace commands + bigger readable copy!)
    s4 = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s4, 2, "Bagian 03 · Pencegahan Kesalahan", "Tiga Jebakan Paling Sering di Pertemuan 2", footer, 4, total, "03")

    cw_t = 3.86
    gap_t = 0.305
    trap_cards = [
        ("01", "Adapter VMware\nMasih NAT",
         [[("IP Phone hanya mendapat ", C_EEL), ("169.254.x.x", C_RED_DEEP, True, False, FONT_CODE, 12.2),
           (" atau kosong karena tidak satu segmen jaringan L2.", C_EEL)]],
         [[("VM Settings → Network Adapter → pilih ", C_EEL, True), ("Bridged (Connected)", C_GREEN_DEEP, True), (".", C_EEL, True)]]),
        ("02", "Backup Tanpa\nPath Lengkap",
         [[("Jika perintah dijalankan dari direktori ", C_EEL), ("/", C_RED_DEEP, True, False, FONT_CODE, 12.5),
           (" tanpa path tujuan, cadangan tersimpan di ", C_EEL), ("/", C_RED_DEEP, True, False, FONT_CODE, 12.5),
           (" — bukan ", C_EEL), ("/etc/dhcp/", C_GREEN_DEEP, True, False, FONT_CODE, 12.0), ("!", C_EEL)]],
         [[("Tulis path penuh:", C_EEL, True)],
          [("cp -a /etc/dhcp/dhcpd.conf \\\n  /etc/dhcp/dhcpd.conf.asli", C_GREEN_DEEP, True, False, FONT_CODE, 10.2)]]),
        ("03", "INTERFACESv4\nDikosongkan",
         [[("isc-dhcp-server", C_RED_DEEP, True, False, FONT_CODE, 12.0),
           (" gagal start saat service di-restart karena tidak ada interface yang didengarkan.", C_EEL)]],
         [[("Edit ", C_EEL, True), ("/etc/default/isc-dhcp-server", C_GREEN_DEEP, True, False, FONT_CODE, 10.3)],
          [("isi ", C_EEL, True), ('INTERFACESv4="ens33"', C_GREEN_DEEP, True, False, FONT_CODE, 10.8), (" (cek ", C_EEL, True), ("ip a", C_GREEN_DEEP, True, False, FONT_CODE, 10.8), (").", C_EEL, True)]]),
    ]
    for i, (no, title, impact_paras, fix_paras) in enumerate(trap_cards):
        cx = 0.56 + i * (cw_t + gap_t)
        add_banner_card(s4, cx, 1.52, cw_t, 5.14, banner_h=1.18,
                        banner_fill=C_RED_SHADE, banner_shade=rgb("#9E1C1C"),
                        border=C_RED_BORDER, lip=C_RED_LIP, radius=0.20)
        add_picture_fit(s4, GEN_ASSETS / f"wm_sm_{no}.png", cx + cw_t - 1.38, 1.54, max_w=1.34, max_h=0.92)
        add_pill(s4, cx + 0.24, 1.66, 1.24, 0.32, f"JEBAKAN {no}", fill=C_WHITE, fg=C_RED_DEEP, size=9.5, font=FONT_BODY)
        add_text(s4, cx + 0.24, 2.02, cw_t - 0.48, 0.62, title, size=16.5, bold=True,
                 color=C_WHITE, font=FONT_DISP, line_spacing=1.08)

        add_pill(s4, cx + 0.24, 2.98, 1.18, 0.32, "DAMPAK", fill=C_AMBER_SOFT, fg=C_AMBER_TEXT,
                 size=9.5, font=FONT_BODY, border=C_AMBER_BORDER, border_pt=1.3)
        add_rich_runs(s4, cx + 0.24, 3.40, cw_t - 0.48, 1.18, impact_paras, size=13.5, line_spacing=1.28)

        add_slab(s4, cx + 0.20, 4.62, cw_t - 0.40, 1.80, fill=C_GREEN_SOFT, border=C_GREEN_BORDER,
                 lip=C_GREEN_LIP, radius=0.16, lip_h=0.045)
        add_icon_chip(s4, cx + 0.36, 4.80, 0.36, "check", "green", C_WHITE, border=C_GREEN_BORDER, radius=0.08)
        add_text(s4, cx + 0.82, 4.80, 2.55, 0.36, "SOLUSI BENAR", size=11, bold=True,
                 color=C_GREEN_DEEP, valign=MSO_ANCHOR.MIDDLE)
        add_rich_runs(s4, cx + 0.36, 5.28, cw_t - 0.72, 1.04, fix_paras, size=12.6, line_spacing=1.30, space_after=4)

    add_notes(s4, "Durasi ±2 menit.\n• Ini 3 kesalahan paling nyata dari uji lab. Ingatkan selalu cek nama interface dengan `ip a` (bisa ens33, enp0s3, atau eth0).")

    # Slide 5: Ringkasan CLI & Titik Cek 2.1–2.4 (bigger code font + bright comments!)
    s5 = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s5, 2, "Bagian 04 · Panduan Ringkas", "Perintah Konfigurasi & Target Titik Cek 2.1–2.4", footer, 5, total, "04")

    p2_code = [
        [("ip a", C_CODE_GREEN, True), ("                 # cek interface (ens33)", C_CODE_MUTED)],
        [("apt-cdrom add", C_CODE_CYAN), ("        # pasang ISO DVD 2 bila perlu", C_CODE_MUTED)],
        [("apt-get install ", C_CODE_TEXT), ("isc-dhcp-server", C_CODE_AMBER, True), (" -y", C_CODE_TEXT)],
        [("cp -a ", C_CODE_TEXT), ("/etc/dhcp/dhcpd.conf \\\n      /etc/dhcp/dhcpd.conf.asli", C_CODE_GREEN)],
        "",
        "# /etc/dhcp/dhcpd.conf",
        [("subnet ", C_CODE_PURPLE, True), ("11.12.13.0", C_CODE_CYAN), (" netmask ", C_CODE_PURPLE), ("255.255.255.0", C_CODE_CYAN), (" {", C_CODE_TEXT)],
        [("  range ", C_CODE_TEXT), ("11.12.13.10 11.12.13.100", C_CODE_GREEN), (";", C_CODE_TEXT)],
        [("  option routers ", C_CODE_TEXT), ("11.12.13.1", C_CODE_GREEN), (";", C_CODE_TEXT)],
        [("  option domain-name-servers ", C_CODE_TEXT), ("11.12.13.1", C_CODE_GREEN), (";", C_CODE_TEXT)],
        "}",
        "",
        [("# /etc/default/isc-dhcp-server:", C_CODE_MUTED)],
        [('INTERFACESv4="ens33"', C_CODE_AMBER, True)],
        [("systemctl restart ", C_CODE_CYAN, True), ("isc-dhcp-server", C_CODE_TEXT)],
        [("systemctl status ", C_CODE_TEXT), ("isc-dhcp-server", C_CODE_GREEN, True)],
    ]
    add_code_slab(s5, 0.56, 1.48, 6.72, 5.24, "Perintah Inti Debian 9 (LKPD 2)", p2_code,
                  code_size=11.0, tag_text="DEBIAN 9", tag_color=C_GREEN_SHADE, line_spacing=1.22)

    cks2 = [
        ("2.1", "VM Bridged & IP Statis", "ip a menunjukkan 11.12.13.1/24 di ens33.", C_BLUE_HERO, C_BLUE_SHADE, C_BLUE_BORDER, C_BLUE_LIP),
        ("2.2", "Paket & Backup Aman", "/etc/dhcp/dhcpd.conf.asli tersimpan rapi.", C_PURPLE_HERO, C_PURPLE_SHADE, C_PURPLE_BORDER, C_PURPLE_LIP),
        ("2.3", "DHCP Service Running", "systemctl status bernilai active (running).", C_GREEN_HERO, C_GREEN_SHADE, C_GREEN_BORDER, C_GREEN_LIP),
        ("2.4", "IP Phone Dapat IP", "Yealink Menu → Status: 11.12.13.10–.100 (port INTERNET).", C_FOX_HERO, C_FOX_SHADE, C_FOX_BORDER, C_FOX_LIP),
    ]
    for i, (code, t, d, bf, bs, brd, lip) in enumerate(cks2):
        yy = 1.48 + i * 1.33
        add_slab(s5, 7.56, yy, 5.19, 1.15, fill=C_WHITE, border=brd, lip=lip, radius=0.18, lip_h=0.055)
        add_pill(s5, 7.78, yy + 0.28, 0.78, 0.58, code, fill=bf, fg=C_WHITE, size=16, font=FONT_DISP, lip=bs, lip_h=0.04)
        add_text(s5, 8.74, yy + 0.16, 3.80, 0.34, t, size=15, bold=True, color=C_EEL, font=FONT_DISP)
        add_text(s5, 8.74, yy + 0.52, 3.80, 0.54, d, size=12.4, color=C_SLATE, line_spacing=1.18)

    add_notes(s5, "Durasi ±1,5 menit.\n• Slide acuan utama saat Zona A bekerja.\n• Ingatkan colok kabel LAN ke port INTERNET pada Yealink T19 E2, bukan port PC!\n• `systemctl restart` & `systemctl status` keduanya konsisten di Debian 9.")

    # Slide 6: Fokus Zona B & Persiapan P3
    s6 = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s6, 2, "Bagian 05 · Manajemen Zona", "Fokus Zona B & Persiapan Menuju Pertemuan 3", footer, 6, total, "05")

    add_banner_card(s6, 0.56, 1.54, 5.95, 5.10, banner_h=0.76,
                    banner_fill=C_GREEN_HERO, banner_shade=C_GREEN_SHADE,
                    body_fill=C_GREEN_SOFT, border=C_GREEN_BORDER, lip=C_GREEN_LIP, radius=0.22)
    add_icon_chip(s6, 0.80, 1.71, 0.42, "smartphone", "green", C_WHITE, radius=0.10)
    add_text(s6, 1.34, 1.62, 4.9, 0.58, "Aktivitas Zona B (Ponsel + LogiTrace)",
             size=16.5, bold=True, color=C_WHITE, font=FONT_BODY, valign=MSO_ANCHOR.MIDDLE)
    zb_steps = [
        ("0–20'", "Kerjakan 8–12 butir adaptif di LogiTrace tentang IP statis, mode Bridged vs NAT, dan dhcpd.conf."),
        ("20–40'", "Anotasi dhcpd.conf yang salah lalu cocokkan dengan Kartu Gejala → Cek di meja."),
        ("40–50'", "Tulis rencana Titik Cek 2.1–2.4 yang akan dikejar saat masuk Zona A."),
    ]
    for i, (t, d) in enumerate(zb_steps):
        yy = 2.58 + i * 1.24
        add_slab(s6, 0.82, yy, 5.42, 1.06, fill=C_WHITE, border=C_GREEN_BORDER, lip=C_GREEN_LIP, radius=0.16, lip_h=0.04)
        add_pill(s6, 1.00, yy + 0.32, 1.08, 0.42, t, fill=C_GREEN_HERO, fg=C_WHITE, size=11.8, font=FONT_DISP)
        add_text(s6, 2.22, yy + 0.12, 3.84, 0.82, d, size=13, color=C_EEL, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.22)

    add_banner_card(s6, 6.80, 1.54, 5.95, 5.10, banner_h=0.76,
                    banner_fill=C_BLUE_HERO, banner_shade=C_BLUE_SHADE,
                    body_fill=C_WHITE, border=C_BLUE_BORDER, lip=C_BLUE_LIP, radius=0.22)
    add_icon_chip(s6, 7.04, 1.71, 0.42, "check", "blue", C_WHITE, radius=0.10)
    add_text(s6, 7.58, 1.62, 4.9, 0.58, "Target Penutup Pertemuan 2",
             size=16.5, bold=True, color=C_WHITE, font=FONT_BODY, valign=MSO_ANCHOR.MIDDLE)
    add_rich_runs(s6, 7.12, 2.74, 5.32, 3.55, [
        [("●  ", C_BLUE, True), ("Wajib Tercatat: ", C_BLUE_DEEP, True),
         ("Tuliskan IP yang diperoleh Yealink pada kolom Hasil Aktual LKPD 2.", C_EEL)],
        [("●  ", C_BLUE, True), ("Cek Awal Masalah: ", C_BLUE_DEEP, True),
         ("Jika DHCP gagal, baca log di terminal:\n    ", C_EEL),
         ("tail -n 20 /var/log/syslog", C_GREEN_DEEP, True, False, FONT_CODE, 12.6)],
        [("●  ", C_BLUE, True), ("Penutup (20'): ", C_BLUE_DEEP, True),
         ("Bahas miskonsepsi terbanyak dari dasbor guru & tutor sebaya menuju Titik Cek 2.4.", C_EEL)],
    ], size=14.8, space_after=20, line_spacing=1.28)

    add_notes(s6, "Durasi ±1 menit.\n• Rencana cek di menit 40–50 membantu siswa Zona B langsung efektif begitu pindah ke Zona A.")

    add_closing(
        prs, 2,
        "Pertemuan 2 · Selamat Berpraktik",
        "Jaringan yang rapi dimulai\ndari lapisan paling bawah.",
        "Pastikan IP statis, mode Bridged, dan DHCP berjalan mulus hari ini. Minggu depan kita mengaktifkan server telepon Asterisk!",
        "TP 2.3.3 · Penyiapan Server Softswitch & DHCP (Debian 9)",
        "Durasi ±0,5 menit.\n• Mulai rotasi 1: K2 ke Zona A (PC), K1 buka LogiTrace di Zona B.",
        headline_size=33,
    )

    out = OUT_PATHS[2]
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out))
    return out


# ---------------------------------------------------------------------------
# DECK 3 — Pertemuan 3: Asterisk, Dial Plan & Registrasi Klien (7 Slides)
# ---------------------------------------------------------------------------
def build_p3() -> pathlib.Path:
    prs = new_prs("Media Ajar Pertemuan 3 — Asterisk, Dial Plan & Registrasi Klien")
    footer = "Pertemuan 3 · Extension, Dial Plan & Registrasi (TP 2.3.4–2.3.5)"
    total = 7

    add_cover(
        prs, 3,
        "Layanan VoIP · TP 2.3.4 & 2.3.5 · Station Rotation",
        "ASTERISK: EXTENSION,\nDIAL PLAN & REGISTRASI KLIEN",
        "Mengonfigurasi sip.conf dan extensions.conf, mendaftarkan Yealink, Zoiper5, serta ATA, dan menguji panggilan dua arah.",
        [("Pertemuan", "3 dari 4 (135')"), ("Rotasi Praktik", "2 × 50 Menit"), ("Rotasi Awal", "K1 Zona A · K2 Zona B")],
        "Durasi pembuka ±1 menit.\n• Rotasi awal kembali ke K1 di Zona A (PC), K2 di Zona B (Ponsel).\n• Puncak praktik: panggilan dua arah antara Yealink (101) dan Zoiper5 (102)!",
        title_size=32, eyebrow_w=4.48,
    )

    # Slide 2: Apersepsi & Peta 3 Lapisan
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s2, 3, "Bagian 01 · Apersepsi & Pemantik", "Menghidupkan Registrasi & Panggilan pada Asterisk", footer, 2, total, "01")

    add_slab(s2, 0.56, 1.46, 12.19, 1.32, fill=C_AMBER, border=None, lip=C_AMBER_SHADE, radius=0.20, lip_h=0.065)
    add_picture_fit(s2, GEN_ASSETS / "vec_bulb_amber.png", 11.45, 1.60, max_w=1.08, max_h=1.00)
    add_icon_chip(s2, 0.84, 1.78, 0.68, "bulb", "amber", C_WHITE, radius=0.14)
    add_pill(s2, 1.70, 1.64, 2.25, 0.30, "PERTANYAAN PEMANTIK", fill=C_AMBER_TEXT, fg=C_WHITE, size=9.5, font=FONT_BODY)
    add_text(s2, 1.70, 2.02, 9.60, 0.58,
             "“Telepon kantor di sekolah masih memakai pesawat analog biasa. Bagaimana telepon analog itu ikut tersambung ke jaringan VoIP?”",
             size=15.3, bold=True, italic=True, color=C_AMBER_TEXT, valign=MSO_ANCHOR.MIDDLE)

    add_banner_card(s2, 0.56, 3.06, 5.95, 3.66, banner_h=0.72,
                    banner_fill=C_PURPLE_HERO, banner_shade=C_PURPLE_SHADE,
                    border=C_PURPLE_BORDER, lip=C_PURPLE_LIP, radius=0.20)
    add_icon_chip(s2, 0.80, 3.21, 0.42, "layers", "purple", C_WHITE, radius=0.10)
    add_text(s2, 1.34, 3.14, 4.9, 0.54, "Peta Tiga Lapisan Hari Ini",
             size=17.5, bold=True, color=C_WHITE, font=FONT_DISP, valign=MSO_ANCHOR.MIDDLE)
    add_rich_items(s2, 0.86, 4.04, 5.36, 2.48, [
        ("Lapisan 1 (P2):", "Selesai — VM Debian punya IP statis & Yealink dapat DHCP."),
        ("Lapisan 2 (TP 2.3.4):", "Akun di /etc/asterisk/sip.conf (defaultuser/username, secret, context)."),
        ("Lapisan 3 (TP 2.3.5):", "Dial plan di extensions.conf lalu uji Yealink ↔ Zoiper5 & ATA."),
    ], size=15.0, lead_color=C_PURPLE_DEEP, dot_color=C_PURPLE, space_after=16)

    add_banner_card(s2, 6.80, 3.06, 5.95, 3.66, banner_h=0.72,
                    banner_fill=C_GREEN_HERO, banner_shade=C_GREEN_SHADE,
                    border=C_GREEN_BORDER, lip=C_GREEN_LIP, radius=0.20)
    add_icon_chip(s2, 7.04, 3.21, 0.42, "link", "purple", C_WHITE, radius=0.10)
    add_text(s2, 7.58, 3.14, 4.9, 0.54, "Keterkaitan Dua Berkas Penting",
             size=17.5, bold=True, color=C_WHITE, font=FONT_DISP, valign=MSO_ANCHOR.MIDDLE)
    add_rich_items(s2, 7.10, 4.04, 5.36, 2.48, [
        ("sip.conf:", "Menentukan SIAPA yang boleh mendaftar dan masuk ke CONTEXT mana."),
        ("extensions.conf:", "Menentukan KE MANA panggilan diarahkan saat nomor ditekan."),
        ("Aturan Kritis:", "Status Registered TIDAK otomatis bisa menelepon jika context beda!"),
    ], size=15.0, lead_color=C_GREEN_DEEP, dot_color=C_GREEN, space_after=16)

    add_notes(s2, "Durasi ±1,5 menit.\n• Arahkan jawaban pemantik ke perangkat ATA.\n• Catatan: pada Yealink Web UI tertulis 'User Name', di Asterisk chan_sip memakai `username` (Asterisk 13+ menganjurkan `defaultuser`).")

    # Slide 3: Hubungan sip.conf & extensions.conf (WIDE gutter + valid ';' comments + qualify=yes + separated Linux CLI bar!)
    s3 = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s3, 3, "Bagian 02 · Arsitektur Asterisk", "Hubungan sip.conf & extensions.conf", footer, 3, total, "02")

    sip_code = [
        [("[101]", C_CODE_CYAN, True)],
        [("context = ", C_CODE_TEXT), ("voice", C_CODE_AMBER, True), ("       ; HARUS sama!", C_CODE_MUTED)],
        [("type = ", C_CODE_TEXT), ("friend", C_CODE_GREEN)],
        [("defaultuser = ", C_CODE_TEXT), ("101", C_CODE_GREEN)],
        [("secret = ", C_CODE_TEXT), ("SandiVoip101!", C_CODE_PURPLE, True), (" ; ≠ 101", C_CODE_MUTED)],
        [("host = ", C_CODE_TEXT), ("dynamic", C_CODE_GREEN)],
        [("qualify = ", C_CODE_TEXT), ("yes", C_CODE_CYAN), ("        ; monitor OK(ms)", C_CODE_MUTED)],
        "",
        [("[102]", C_CODE_CYAN, True)],
        [("context = ", C_CODE_TEXT), ("voice", C_CODE_AMBER, True)],
        [("type = ", C_CODE_TEXT), ("friend", C_CODE_GREEN)],
        [("defaultuser = ", C_CODE_TEXT), ("102", C_CODE_GREEN)],
        [("secret = ", C_CODE_TEXT), ("SandiVoip102!", C_CODE_PURPLE, True)],
        [("host = ", C_CODE_TEXT), ("dynamic", C_CODE_GREEN)],
        [("qualify = ", C_CODE_TEXT), ("yes", C_CODE_CYAN)],
    ]
    ext_code = [
        [("[voice]", C_CODE_AMBER, True), ("             ; cocok dgn context!", C_CODE_MUTED)],
        [("exten => ", C_CODE_PURPLE), ("101,1,Dial(SIP/101)", C_CODE_GREEN)],
        [("exten => ", C_CODE_PURPLE), ("101,n,Hangup()", C_CODE_TEXT)],
        "",
        [("exten => ", C_CODE_PURPLE), ("102,1,Dial(SIP/102)", C_CODE_GREEN)],
        [("exten => ", C_CODE_PURPLE), ("102,n,Hangup()", C_CODE_TEXT)],
        "",
        "; Tambahkan [103] dengan pola sama",
        "; bila menguji ATA + telepon analog.",
    ]
    # Left & Right cards w=5.52, gutter = 1.15" centered around x=6.665!
    add_code_slab(s3, 0.56, 1.48, 5.52, 3.86, "/etc/asterisk/sip.conf (Akun SIP)", sip_code,
                  code_size=10.0, tag_text="LAPISAN 2", tag_color=C_PURPLE_SHADE,
                  line_spacing=1.16, comment_prefixes=(";",))
    add_code_slab(s3, 7.25, 1.48, 5.50, 3.86, "/etc/asterisk/extensions.conf (Dial Plan)", ext_code,
                  code_size=10.4, tag_text="LAPISAN 3", tag_color=C_GREEN_SHADE,
                  line_spacing=1.34, comment_prefixes=(";",))

    # Clean centered gutter badge (ZERO border overlap!)
    add_pill(s3, 6.26, 2.48, 0.80, 0.42, "==", fill=C_AMBER, fg=C_AMBER_TEXT,
             size=16, font=FONT_DISP, lip=C_AMBER_SHADE, lip_h=0.04)
    add_pill(s3, 6.22, 3.00, 0.88, 0.30, "COCOK", fill=C_WHITE, fg=C_AMBER_TEXT,
             size=8.8, font=FONT_BODY, border=C_AMBER_BORDER, border_pt=1.5)

    # Separated Linux Terminal mini-bar (valid place for bash commands; bullet separator != shell pipe!)
    shell_bar = [
        [("systemctl restart asterisk", C_CODE_CYAN, True), ("   •   ", C_CODE_MUTED),
         ('asterisk -rx "sip show peers"', C_CODE_GREEN, True), ("   •   ", C_CODE_MUTED),
         ('asterisk -rx "dialplan show voice"', C_CODE_AMBER, True)],
    ]
    add_code_slab(s3, 0.56, 5.46, 12.19, 0.84, "Terminal Linux (jalankan setelah menyimpan kedua berkas)", shell_bar,
                  code_size=10.4, tag_text="BASH CLI", tag_color=C_SLATE_SHADE, line_spacing=1.0)

    # Concise takeaway strip
    add_slab(s3, 0.56, 6.42, 12.19, 0.52, fill=C_PURPLE_SOFT, border=C_PURPLE_BORDER,
             lip=C_PURPLE_LIP, radius=0.14, lip_h=0.03)
    add_text(s3, 0.84, 6.46, 11.6, 0.44,
             "●  Ingat: Nomor telepon di VoIP bukanlah bawaan perangkat fisik — ia adalah konfigurasi akun & dial plan di server Asterisk!",
             size=12.6, bold=True, color=C_PURPLE_DEEP, valign=MSO_ANCHOR.MIDDLE)

    add_notes(s3, "Durasi ±2 menit.\n• Komentar di berkas Asterisk (.conf) memakai tanda titik koma (;), bukan #.\n• `qualify = yes` membuat status `OK (ms)` muncul pada `sip show peers` di P4.\n• `videosupport = yes` tidak diperlukan karena Yealink T19 E2 hanya mendukung audio.")

    # Slide 4: Topologi Klien SIP & ATA
    s4 = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s4, 3, "Bagian 03 · Klien VoIP", "Topologi Registrasi Yealink, Zoiper5 & ATA Analog", footer, 4, total, "03")

    add_picture_fit(s4, GEN_ASSETS / "diag_p3_topology.png", 0.56, 1.48, max_w=12.19, max_h=2.76)

    cw_c = 3.86
    gap_c = 0.305
    client_cards = [
        ("Yealink T19 E2 · Ext 101", "phone", "blue", C_BLUE_HERO, C_BLUE_SHADE, C_BLUE_BORDER, C_BLUE_LIP,
         [[("Menu / Web UI → Account:", C_EEL, True)],
          [("User / Register: ", C_WOLF), ("101", C_BLUE_DEEP, True, False, FONT_CODE, 12.2),
           ("  ·  Pass: ", C_WOLF), ("SandiVoip101!", C_BLUE_DEEP, True, False, FONT_CODE, 11.2)],
          [("SIP Server 1: ", C_WOLF), ("11.12.13.1", C_BLUE_DEEP, True, False, FONT_CODE, 12.0), (" → Save.", C_WOLF)]]),
        ("Zoiper5 PC · Ext 102", "monitor", "green", C_GREEN_HERO, C_GREEN_SHADE, C_GREEN_BORDER, C_GREEN_LIP,
         [[("Login dengan akun: ", C_WOLF), ("102@11.12.13.1", C_GREEN_DEEP, True, False, FONT_CODE, 11.6)],
          [("Masukkan kata sandi ", C_WOLF), ("SandiVoip102!", C_GREEN_DEEP, True, False, FONT_CODE, 11.2)],
          [("Pilih transport ", C_WOLF), ("SIP UDP", C_GREEN_DEEP, True), (" → centang hijau Registered.", C_WOLF)]]),
        ("ATA + Analog · Ext 103", "adapter", "fox", C_FOX_HERO, C_FOX_SHADE, C_FOX_BORDER, C_FOX_LIP,
         [[("Dikerjakan bergiliran di meja demo bersama guru (tambahkan ", C_WOLF),
           ("[103]", C_FOX_DEEP, True, False, FONT_CODE, 11.8), (" dgn pola sama).", C_WOLF)],
          [("Membuktikan pesawat telepon analog bisa tersambung ke IP-PBX Asterisk.", C_EEL)]]),
    ]
    for i, (ct, ic, ic_col, bf, bs, brd, lip, paras) in enumerate(client_cards):
        cx = 0.56 + i * (cw_c + gap_c)
        add_banner_card(s4, cx, 4.50, cw_c, 2.22, banner_h=0.64,
                        banner_fill=bf, banner_shade=bs, border=brd, lip=lip, radius=0.18)
        add_icon_chip(s4, cx + 0.18, 4.62, 0.38, ic, ic_col, C_WHITE, radius=0.09)
        add_text(s4, cx + 0.68, 4.58, cw_c - 0.84, 0.48, ct, size=14.2, bold=True,
                 color=C_WHITE, font=FONT_BODY, valign=MSO_ANCHOR.MIDDLE)
        add_rich_runs(s4, cx + 0.22, 5.30, cw_c - 0.44, 1.28, paras,
                      size=12.6, line_spacing=1.28, space_after=6, valign=MSO_ANCHOR.MIDDLE)

    add_notes(s4, "Durasi ±1,5 menit.\n• Ketiga klien memakai protokol yang sama: SIP UDP port 5060 (ditunjukkan pada batang utama menuju server).\n• ATA + telepon analog dilakukan bergiliran agar tidak antre.")

    # Slide 5: Keamanan Kredensial & Catatan Versi
    s5 = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s5, 3, "Bagian 04 · Keamanan & Standar", "Keamanan Kredensial SIP & Catatan Versi Asterisk", footer, 5, total, "04")

    add_banner_card(s5, 0.56, 1.54, 5.95, 5.06, banner_h=0.80,
                    banner_fill=C_RED_SHADE, banner_shade=rgb("#9E1C1C"),
                    body_fill=C_RED_SOFT, border=C_RED_BORDER, lip=C_RED_LIP, radius=0.22)
    add_icon_chip(s5, 0.82, 1.72, 0.44, "lock", "red", C_WHITE, radius=0.10)
    add_text(s5, 1.40, 1.64, 4.88, 0.60, "Jangan Samakan Secret dengan Extension!",
             size=16, bold=True, color=C_WHITE, font=FONT_BODY, valign=MSO_ANCHOR.MIDDLE)
    add_rich_items(s5, 0.88, 2.74, 5.32, 3.55, [
        ("Kebiasaan Lama Berisiko:", "Jobsheet rujukan menulis username = 11111 dan secret = 11111."),
        ("Bahayanya:", "Penyerang mudah menebak nomor & sandi, lalu menyalahgunakan akun (toll fraud)."),
        ("Aturan Praktikum:", "Gunakan sandi berbeda dari nomor extension (mis. SandiVoip101!)."),
    ], size=15.6, lead_color=C_RED_DEEP, dot_color=C_RED_SHADE, space_after=22, line_spacing=1.28)

    add_banner_card(s5, 6.80, 1.54, 5.95, 5.06, banner_h=0.80,
                    banner_fill=C_PURPLE_HERO, banner_shade=C_PURPLE_SHADE,
                    body_fill=C_WHITE, border=C_PURPLE_BORDER, lip=C_PURPLE_LIP, radius=0.22)
    add_icon_chip(s5, 7.06, 1.72, 0.44, "refresh", "green", C_WHITE, radius=0.10)
    add_text(s5, 7.64, 1.64, 4.88, 0.60, "Catatan Versi & Wajib Restart",
             size=16, bold=True, color=C_WHITE, font=FONT_BODY, valign=MSO_ANCHOR.MIDDLE)
    add_rich_items(s5, 7.12, 2.74, 5.32, 3.55, [
        ("Wajib Restart / Reload:", "Editan sip.conf & extensions.conf baru aktif sesudah Asterisk di-restart atau di-reload."),
        ("Cadangan Konfigurasi:", "Simpan salinan asli di /etc/asterisk/sip.conf.asli & extensions.conf.asli."),
        ("Perkembangan Modern:", "Debian 9 memakai chan_sip; Asterisk modern beralih ke modul PJSIP (pjsip.conf)."),
    ], size=15.4, lead_color=C_PURPLE_DEEP, dot_color=C_PURPLE, space_after=22, line_spacing=1.28)

    add_notes(s5, "Durasi ±1,5 menit.\n• Jelaskan istilah industri toll fraud secara sederhana.\n• Sebutkan perintah reload parsial: `asterisk -rx \"sip reload\"` dan `asterisk -rx \"dialplan reload\"`.")

    # Slide 6: 5 Titik Cek Praktik P3 (right status badges + checkbox squares!)
    s6 = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s6, 3, "Bagian 05 · Target Zona A", "Lima Titik Cek Praktik Pertemuan 3", footer, 6, total, "05")

    cks3 = [
        ("3.1", "Instalasi & Backup Asterisk", "Paket asterisk terpasang; sip.conf.asli & extensions.conf.asli ada di /etc/asterisk/.",
         C_BLUE_HERO, C_BLUE_SHADE, C_BLUE_BORDER, C_BLUE_LIP, "WAJIB", C_BLUE_SOFT, C_BLUE_DEEP),
        ("3.2", "Extension & Dial Plan", "Dua akun di sip.conf (secret ≠ ext), konteks [voice] di extensions.conf, sip show peers tampil.",
         C_PURPLE_HERO, C_PURPLE_SHADE, C_PURPLE_BORDER, C_PURPLE_LIP, "WAJIB", C_PURPLE_SOFT, C_PURPLE_DEEP),
        ("3.3", "Registrasi Klien SIP", "Zoiper5 (SIP UDP) dan Yealink T19 E2 sama-sama berstatus Registered.",
         C_GREEN_HERO, C_GREEN_SHADE, C_GREEN_BORDER, C_GREEN_LIP, "ZONA A", C_GREEN_SOFT, C_GREEN_DEEP),
        ("3.4", "Panggilan Dua Arah", "Panggilan 101 ↔ 102 berdering dan suara terdengar jelas di kedua sisi.",
         C_FOX_HERO, C_FOX_SHADE, C_FOX_BORDER, C_FOX_LIP, "UTAMA", C_FOX_SOFT, C_FOX_DEEP),
        ("3.5", "ATA + Telepon Analog", "(Bergiliran) Telepon analog melalui ATA berhasil memanggil extension lain.",
         C_SLATE, C_SLATE_SHADE, C_CARD_BORDER, C_SWAN_DARK, "DEMO GURU", C_SNOW, C_SLATE),
    ]
    for i, (code, t, d, bf, bs, brd, lip, tag, tbg, tfg) in enumerate(cks3):
        yy = 1.46 + i * 1.07
        add_slab(s6, 0.56, yy, 12.19, 0.91, fill=C_WHITE, border=brd, lip=lip, radius=0.17, lip_h=0.05)
        add_pill(s6, 0.80, yy + 0.19, 0.78, 0.53, code, fill=bf, fg=C_WHITE, size=15.5, font=FONT_DISP, lip=bs, lip_h=0.038)
        add_text(s6, 1.78, yy + 0.12, 8.60, 0.34, t, size=15.5, bold=True, color=C_EEL, font=FONT_DISP)
        add_text(s6, 1.78, yy + 0.46, 8.60, 0.38, d, size=13, color=C_SLATE)
        add_pill(s6, 10.60, yy + 0.28, 1.24, 0.34, tag, fill=tbg, fg=tfg, size=9.2, font=FONT_BODY, border=brd, border_pt=1.3)
        # Clean empty checklist square
        add_round_rect(s6, 12.06, yy + 0.26, 0.40, 0.40, radius=0.09, fill=C_SNOW, line=brd, line_pt=2.0)

    add_notes(s6, "Durasi ±1 menit.\n• Slide ini bisa ditampilkan di layar saat Zona A bekerja.\n• Cek 3.4 menjadi bukti utama panggilan dua arah.")

    add_closing(
        prs, 3,
        "Pertemuan 3 · Selamat Berpraktik",
        "Status Registered hanyalah pintu gerbang —\ndial plan yang membawa panggilan ke tujuan.",
        "Pastikan seluruh backup rapi dan uji panggilan 101 ↔ 102 berhasil sebelum rotasi berakhir.",
        "TP 2.3.4–2.3.5 · Extension, Dial Plan & Registrasi Klien",
        "Durasi ±0,5 menit.\n• Mulai rotasi 1: K1 Zona A (PC), K2 Zona B (Ponsel LogiTrace).",
        headline_size=24.0,
    )

    out = OUT_PATHS[3]
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out))
    return out


# ---------------------------------------------------------------------------
# DECK 4 — Pertemuan 4: Troubleshooting VoIP & Kualitas Suara (7 Slides)
# ---------------------------------------------------------------------------
def build_p4() -> pathlib.Path:
    prs = new_prs("Media Ajar Pertemuan 4 — Troubleshooting VoIP & Kualitas Suara")
    footer = "Pertemuan 4 · Troubleshooting VoIP & Kualitas Suara (TP 2.3.6)"
    total = 7

    add_cover(
        prs, 4,
        "Layanan VoIP · TP 2.3.6 · Station Rotation",
        "TROUBLESHOOTING BERLAPIS\n& KUALITAS LAYANAN VoIP",
        "Mendiagnosis gangguan secara runtut memakai 5 fase penalaran Jonassen & Hung serta mengukur mutu jalur suara dengan WinMTR.",
        [("Pertemuan", "4 dari 4 (135')"), ("Evaluasi Akhir", "Post-test B + SUS"), ("Rotasi Awal", "K2 Zona A · K1 Zona B")],
        "Durasi pembuka ±1 menit.\n• Rotasi awal: K2 di Zona A (berpasangan), K1 di Zona B (LogiTrace).\n• Opsi 4 pertemuan: 50 menit akhir untuk Post-test B & kuesioner SUS.",
        title_size=31.5, eyebrow_w=4.16,
    )

    # Slide 2: Agenda P4 & Aturan Berpasangan
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s2, 4, "Bagian 01 · Agenda & Aturan Main", "Alur Pertemuan 4 & Kerja Berpasangan", footer, 2, total, "01")

    add_banner_card(s2, 0.56, 1.48, 6.26, 5.24, banner_h=0.72,
                    banner_fill=C_SLATE, banner_shade=C_SLATE_SHADE,
                    border=C_CARD_BORDER, lip=C_SWAN_DARK, radius=0.20)
    add_icon_chip(s2, 0.80, 1.63, 0.42, "clock", "fox", C_WHITE, radius=0.10)
    add_text(s2, 1.34, 1.56, 5.2, 0.54, "Agenda Pertemuan 4 (Opsi 4 Pertemuan)",
             size=16.5, bold=True, color=C_WHITE, font=FONT_DISP, valign=MSO_ANCHOR.MIDDLE)

    tl4 = [
        ("10'", "Pendahuluan: 5 Fase Diagnosis + Kartu Gejala", C_FOX_HERO, C_FOX_SHADE),
        ("35'", "Rotasi 1: K2 Troubleshooting (A) · K1 LogiTrace (B)", C_BLUE_HERO, C_BLUE_SHADE),
        ("5'",  "Guru Memulihkan Snapshot Gangguan Berbeda", C_AMBER, C_AMBER_SHADE),
        ("35'", "Rotasi 2: Bertukar Zona", C_BLUE_HERO, C_BLUE_SHADE),
        ("40'", "Post-test Bentuk B (LogiTrace Mode Tes, Mandiri)", C_PURPLE_HERO, C_PURPLE_SHADE),
        ("10'", "Isi Kuesioner SUS (±5') & Refleksi Akhir", C_GREEN_HERO, C_GREEN_SHADE),
    ]
    add_rect(s2, 1.21, 2.66, 0.05, 3.60, fill=C_SWAN, line=None)
    for i, (t, desc, fc, lc) in enumerate(tl4):
        yy = 2.42 + i * 0.69
        txt_c = C_AMBER_TEXT if fc == C_AMBER else C_WHITE
        add_pill(s2, 0.82, yy + 0.06, 0.84, 0.44, t, fill=fc, fg=txt_c, size=13, font=FONT_DISP, lip=lc, lip_h=0.04)
        add_slab(s2, 1.82, yy, 4.74, 0.54, fill=C_SNOW, border=C_SWAN, lip=C_SWAN_DARK, radius=0.12, lip_h=0.03)
        add_text(s2, 1.98, yy + 0.04, 4.46, 0.46, desc, size=12.6, bold=True, color=C_EEL, valign=MSO_ANCHOR.MIDDLE)

    add_banner_card(s2, 7.10, 1.48, 5.65, 5.24, banner_h=0.72,
                    banner_fill=C_FOX_HERO, banner_shade=C_FOX_SHADE,
                    border=C_FOX_BORDER, lip=C_FOX_LIP, radius=0.20)
    add_icon_chip(s2, 7.34, 1.63, 0.42, "users", "fox", C_WHITE, radius=0.10)
    add_text(s2, 7.88, 1.56, 4.6, 0.54, "Aturan Troubleshooting Berpasangan",
             size=16.5, bold=True, color=C_WHITE, font=FONT_DISP, valign=MSO_ANCHOR.MIDDLE)
    add_rich_items(s2, 7.40, 2.48, 5.08, 3.28, [
        ("Pembagian Peran:", "1 siswa pegang Server (VM Asterisk), 1 siswa pegang Klien (Zoiper5 / Yealink)."),
        ("Dilarang Menebak:", "Jangan ubah berkas atau reset snapshot sebelum isi LKPD 4 langkah 1–4."),
        ("Batas Slip Bantuan:", "Maksimal 2 Slip Bantuan per pasangan untuk 1 skenario gangguan."),
        ("Opsi 5 Pertemuan:", "Jika opsi 5 pertemuan dipilih, Post-test & SUS pindah ke P5 (rotasi 50 menit)."),
    ], size=14.6, lead_color=C_FOX_DEEP, dot_color=C_FOX_HERO, space_after=15, line_spacing=1.24)
    # Bottom summary pill balancing left card height
    add_slab(s2, 7.40, 5.90, 5.05, 0.60, fill=C_FOX_SOFT, border=C_FOX_BORDER, lip=C_FOX_LIP, radius=0.14, lip_h=0.035)
    add_text(s2, 7.60, 5.96, 4.65, 0.48, "Total waktu: 135 menit (setara 3 × 45' JP)",
             size=13, bold=True, color=C_FOX_DEEP, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    add_notes(s2, "Durasi ±1,5 menit.\n• Konfirmasi apakah kelas berjalan 4 pertemuan atau 5 pertemuan.\n• Tegaskan batas 2 Slip Bantuan dan wajib menulis hipotesis sebelum mengedit config.")

    # Slide 3: 5 Fase Jonassen & Hung (wider gutters + fuller cards!)
    s3 = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s3, 4, "Bagian 02 · Metode Penalaran", "Lima Fase Troubleshooting (Jonassen & Hung, 2006)", footer, 3, total, "02")

    phases = [
        ("01", "Symptom\nRecognition", "Baca gejala & pesan galat persisnya (tanpa IP, 403, 404, timeout).",
         "Registered, tapi saat dial muncul 404.", C_BLUE_HERO, C_BLUE_SHADE, C_BLUE_BORDER, C_BLUE_LIP, C_BLUE_SOFT),
        ("02", "Problem\nSpace", "Batasi lapisan: Jaringan, Registrasi, atau Panggilan? Mana normal?",
         "Jaringan & Reg. OK → fokus Panggilan.", C_PURPLE_HERO, C_PURPLE_SHADE, C_PURPLE_BORDER, C_PURPLE_LIP, C_PURPLE_SOFT),
        ("03", "Fault\nHypothesis", "Rumuskan dugaan logis berdasarkan kaitan konfigurasi.",
         "Dugaan: context sip ≠ extensions.conf.", C_AMBER, C_AMBER_SHADE, C_AMBER_BORDER, C_AMBER_LIP, C_AMBER_SOFT),
        ("04", "Hypothesis\nTesting", "Pilih satu perintah pembeda untuk membuktikan dugaan.",
         "Cek dialplan show & isi sip.conf.", C_FOX_HERO, C_FOX_SHADE, C_FOX_BORDER, C_FOX_LIP, C_FOX_SOFT),
        ("05", "Corrective\n& Verify", "Perbaiki penyebab, reload layanan, uji panggilan dua arah.",
         "Samakan [voice], restart, call 101 ↔ 102.", C_GREEN_HERO, C_GREEN_SHADE, C_GREEN_BORDER, C_GREEN_LIP, C_GREEN_SOFT),
    ]
    pw_f = 2.16
    gap_f = 0.347
    for i, (no, pt, pd, ex, bf, bs, brd, lip, soft) in enumerate(phases):
        cx = 0.56 + i * (pw_f + gap_f)
        add_banner_card(s3, cx, 1.50, pw_f, 3.66, banner_h=1.08,
                        banner_fill=bf, banner_shade=bs, border=brd, lip=lip, radius=0.17)
        fg_b = C_AMBER_TEXT if bf == C_AMBER else C_WHITE
        pill_bg = C_AMBER_TEXT if bf == C_AMBER else C_WHITE
        pill_fg = C_WHITE if bf == C_AMBER else bs
        add_pill(s3, cx + 0.16, 1.62, 0.90, 0.28, f"FASE {no}", fill=pill_bg, fg=pill_fg, size=8.5, font=FONT_BODY)
        add_text(s3, cx + 0.16, 1.94, pw_f - 0.30, 0.58, pt, size=13.5, bold=True,
                 color=fg_b, font=FONT_DISP, line_spacing=1.06)
        add_text(s3, cx + 0.16, 2.74, pw_f - 0.32, 1.24, pd, size=12.8, color=C_EEL,
                 valign=MSO_ANCHOR.MIDDLE, line_spacing=1.24)
        add_slab(s3, cx + 0.12, 4.06, pw_f - 0.24, 0.96, fill=soft, border=brd, lip=brd, radius=0.12, lip_h=0.025)
        add_text(s3, cx + 0.22, 4.12, pw_f - 0.44, 0.84, ex, size=11.2, bold=True, italic=True,
                 color=C_AMBER_TEXT if bf == C_AMBER else bs, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.18)
        if i < 4:
            add_picture_fit(s3, GEN_ASSETS / "ic_arrow_r_slate.png",
                            cx + pw_f + 0.06, 3.04, max_w=0.22, max_h=0.22)

    add_slab(s3, 0.56, 5.44, 12.19, 1.28, fill=C_GREEN_SOFT, border=C_GREEN_BORDER, lip=C_GREEN_LIP, radius=0.20, lip_h=0.055)
    add_icon_chip(s3, 0.84, 5.74, 0.66, "search", "blue", C_WHITE, border=C_GREEN_BORDER, radius=0.14)
    add_pill(s3, 1.68, 5.60, 3.24, 0.30, "PRINSIP PENGUJIAN PEMBEDA (FASE 4)",
             fill=C_GREEN_DEEP, fg=C_WHITE, size=9, font=FONT_BODY)
    add_text(s3, 1.68, 5.96, 10.72, 0.58,
             "Pengamatan yang baik adalah yang hasilnya BERBEDA jika dugaanmu benar dibanding jika dugaanmu salah — bukan sekadar melihat lampu menyala.",
             size=14.5, bold=True, color=C_EEL, valign=MSO_ANCHOR.MIDDLE)

    add_notes(s3, "Durasi ±2 menit.\n• Gunakan 1 contoh nyata: 404 Not Found saat sudah Registered.\n• Tegaskan Fase 4 adalah pembeda teknisi andal vs penebak acak.")

    # Slide 4: Peta Isolasi 3 Lapisan (read-only diagnostic CLI + "Lulus jika" line + wider gutters!)
    s4 = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s4, 4, "Bagian 03 · Peta Diagnosis", "Isolasi Lapisan: Jaringan → Registrasi → Panggilan", footer, 4, total, "03")

    layers = [
        ("LAPISAN 1 · JARINGAN", C_BLUE_HERO, C_BLUE_SHADE, C_BLUE_BORDER, C_BLUE_LIP, C_BLUE_DEEP,
         [("Gejala:", "IP Phone 169.254.x.x / kosong; Zoiper gagal ping."),
          ("Cek:", 'Adapter VMware (Bridged), INTERFACESv4="ens33", DHCP.')],
         "✓ Lulus jika: Yealink dapat IP .10–.100 & ping OK.",
         ["# Perintah Uji (read-only):", ("ip a", C_CODE_GREEN),
          ("systemctl status isc-dhcp-server", C_CODE_CYAN), ("ping 11.12.13.1", C_CODE_GREEN)]),
        ("LAPISAN 2 · REGISTRASI", C_AMBER, C_AMBER_SHADE, C_AMBER_BORDER, C_AMBER_LIP, C_AMBER_TEXT,
         [("Gejala:", "Dapat IP, tapi Registration failed / 401 / 403 / timeout."),
          ("Cek:", "User & secret sip.conf, IP server di klien, service aktif?")],
         "✓ Lulus jika: peer tampil OK (ms) / Registered.",
         ["# Perintah Uji (read-only):", ('asterisk -rx "sip show peers"', C_CODE_AMBER),
          ("systemctl status asterisk", C_CODE_CYAN), ("cat /etc/asterisk/sip.conf", C_CODE_TEXT)]),
        ("LAPISAN 3 · PANGGILAN", C_GREEN_HERO, C_GREEN_SHADE, C_GREEN_BORDER, C_GREEN_LIP, C_GREEN_DEEP,
         [("Gejala:", "Sudah Registered, tapi panggilan gagal / 404 Not Found."),
          ("Cek:", "context sip.conf = [konteks] di extensions.conf?")],
         "✓ Lulus jika: 101 ↔ 102 berdering & bersuara.",
         ["# Perintah Uji (saat menekan Dial):", ('asterisk -rx "dialplan show voice"', C_CODE_GREEN),
          ("asterisk -rvvv", C_CODE_CYAN), ("cat /etc/asterisk/extensions.conf", C_CODE_TEXT)]),
    ]
    cw_l = 3.74
    gap_l = 0.485
    for i, (lt, bf, bs, brd, lip, fg, items, pass_txt, cmds) in enumerate(layers):
        cx = 0.56 + i * (cw_l + gap_l)
        add_banner_card(s4, cx, 1.50, cw_l, 5.20, banner_h=0.72,
                        banner_fill=bf, banner_shade=bs, border=brd, lip=lip, radius=0.20)
        hdr_c = C_AMBER_TEXT if bf == C_AMBER else C_WHITE
        add_text(s4, cx + 0.22, 1.58, cw_l - 0.44, 0.56, lt, size=14.2, bold=True,
                 color=hdr_c, font=FONT_BODY, valign=MSO_ANCHOR.MIDDLE)
        add_rich_items(s4, cx + 0.22, 2.48, cw_l - 0.44, 1.72, items,
                       size=14.0, lead_color=fg, dot_color=bf if bf != C_AMBER else C_AMBER_SHADE, space_after=14)
        # Pass criteria pill to eliminate dead space & reinforce learning!
        add_slab(s4, cx + 0.18, 4.24, cw_l - 0.36, 0.56, fill=C_GREEN_SOFT if i == 2 else (C_AMBER_SOFT if i == 1 else C_BLUE_SOFT),
                 border=brd, lip=brd, radius=0.12, lip_h=0.025)
        add_text(s4, cx + 0.30, 4.30, cw_l - 0.60, 0.44, pass_txt,
                 size=11.0, bold=True, color=fg, valign=MSO_ANCHOR.MIDDLE)

        add_round_rect(s4, cx + 0.18, 4.96, cw_l - 0.36, 1.52, radius=0.14, fill=C_CODE_BG)
        tb = s4.shapes.add_textbox(Inches(cx + 0.30), Inches(5.08), Inches(cw_l - 0.60), Inches(1.28))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
        for ci, line in enumerate(cmds):
            p = tf.paragraphs[0] if ci == 0 else tf.add_paragraph()
            p.line_spacing = 1.24
            r = p.add_run()
            r.font.name = FONT_CODE
            r.font.size = Pt(9.8)
            if isinstance(line, str):
                r.text = line
                r.font.color.rgb = C_CODE_MUTED
                r.font.italic = True
            else:
                r.text = line[0]
                r.font.color.rgb = line[1]
        if i < 2:
            add_picture_fit(s4, GEN_ASSETS / "ic_arrow_r_slate.png",
                            cx + cw_l + 0.12, 3.85, max_w=0.25, max_h=0.25)

    add_notes(s4, "Durasi ±2 menit.\n• Semua perintah uji di sini bersifat read-only (tidak mengubah konfigurasi). Restart hanya dilakukan pada Fase 5 sesudah akar masalah ditemukan!\n• Urutkan selalu dari kiri ke kanan (Lapisan 1 → 2 → 3).")

    # Slide 5: 4 Perintah Diagnostik Pembeda (bright comments + qualify=yes consistency!)
    s5 = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s5, 4, "Bagian 04 · Perangkat CLI", "Empat Perintah Diagnostik yang Wajib Dikuasai", footer, 5, total, "04")

    cmds = [
        ("Cek Jaringan & DHCP",
         ["ip a", [("systemctl status isc-dhcp-server", C_CODE_CYAN)], [("tail -n 20 /var/log/syslog", C_CODE_AMBER)]],
         "Pastikan interface up, IP sesuai, dan penyebab daemon DHCP gagal.",
         "server", "blue", C_BLUE_SOFT, C_BLUE_BORDER, C_BLUE_LIP, C_BLUE_DEEP),
        ("Cek Peer Terdaftar",
         [[('asterisk -rx "sip show peers"', C_CODE_GREEN, True)], "# Dengan qualify=yes: 101  11.12.13.x  OK (ms)"],
         "Cek apakah ext 101/102 sudah terdaftar (OK) dan dari IP mana.",
         "phone", "green", C_GREEN_SOFT, C_GREEN_BORDER, C_GREEN_LIP, C_GREEN_DEEP),
        ("Cek Dial Plan Aktif",
         [[('asterisk -rx "dialplan show voice"', C_CODE_PURPLE, True)], "# Target: '101' => 1. Dial(SIP/101)"],
         "Pastikan konteks [voice] & baris Dial(SIP/...) termuat aktif.",
         "file", "purple", C_PURPLE_SOFT, C_PURPLE_BORDER, C_PURPLE_LIP, C_PURPLE_DEEP),
        ("Lacak Panggilan Real-time",
         [[("asterisk -rvvv", C_CODE_AMBER, True)], "# Amati log saat tombol Dial ditekan"],
         "Menampilkan pesan galat langsung (mis. 404 / No matching exten).",
         "terminal", "fox", C_FOX_SOFT, C_FOX_BORDER, C_FOX_LIP, C_FOX_DEEP),
    ]
    for i, (ct, lines, cd, ic, ic_col, bg, brd, lip, fg) in enumerate(cmds):
        col = i % 2
        row = i // 2
        cx = 0.56 + col * 6.25
        cy = 1.48 + row * 2.68
        add_slab(s5, cx, cy, 5.94, 2.46, fill=C_WHITE, border=brd, lip=lip, radius=0.20, lip_h=0.06)
        add_icon_chip(s5, cx + 0.24, cy + 0.20, 0.44, ic, ic_col, bg, border=brd, radius=0.10)
        add_text(s5, cx + 0.80, cy + 0.22, 4.86, 0.40, ct, size=16.5, bold=True, color=fg, font=FONT_DISP, valign=MSO_ANCHOR.MIDDLE)

        add_round_rect(s5, cx + 0.22, cy + 0.74, 5.50, 0.96, radius=0.13, fill=C_CODE_BG)
        tb = s5.shapes.add_textbox(Inches(cx + 0.36), Inches(cy + 0.84), Inches(5.22), Inches(0.76))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
        for li, ln in enumerate(lines):
            p = tf.paragraphs[0] if li == 0 else tf.add_paragraph()
            p.line_spacing = 1.24
            if isinstance(ln, str):
                r = p.add_run()
                r.text = ln
                r.font.name = FONT_CODE
                r.font.size = Pt(10.6)
                r.font.color.rgb = C_CODE_MUTED if ln.startswith("#") else C_CODE_TEXT
                r.font.italic = ln.startswith("#")
            else:
                for seg in ln:
                    r = p.add_run()
                    r.text = seg[0]
                    r.font.name = FONT_CODE
                    r.font.size = Pt(11.0)
                    r.font.color.rgb = seg[1]
                    r.font.bold = seg[2] if len(seg) > 2 else False
        add_text(s5, cx + 0.24, cy + 1.82, 5.46, 0.52, cd, size=13.0, color=C_SLATE,
                 line_spacing=1.18, valign=MSO_ANCHOR.MIDDLE)

    add_notes(s5, "Durasi ±1,5 menit.\n• Tanpa `qualify = yes` di sip.conf, kolom status menampilkan `Unmonitored` (tetap bisa terdaftar) alih-alih `OK (ms)`.\n• Boleh dibiarkan tampil saat Zona A bekerja.")

    # Slide 6: Kualitas Suara WinMTR & ITU-T G.114 (centered '≤ 150 ms', FLUSH 12.19" chart, RTT nuance!)
    s6 = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s6, 4, "Bagian 05 · Mutu Layanan", "Mengukur Kualitas Suara: WinMTR & ITU-T G.114", footer, 6, total, "05")

    stats = [
        ("≤ 150 ms", "Latency Satu Arah", "Batas ITU-T G.114 agar percakapan terasa seketika.",
         C_GREEN_HERO, C_GREEN_SHADE, C_GREEN_BORDER, C_GREEN_LIP, C_GREEN_DEEP, FONT_BODY),
        ("0%", "Packet Loss Ideal", "Paket hilang membuat audio patah-patah / terpotong.",
         C_BLUE_HERO, C_BLUE_SHADE, C_BLUE_BORDER, C_BLUE_LIP, C_BLUE_DEEP, FONT_DISP),
        ("64 vs 8 kbps", "G.711 vs G.729", "Payload: G.711 jernih, G.729 hemat bandwidth.",
         C_FOX_HERO, C_FOX_SHADE, C_FOX_BORDER, C_FOX_LIP, C_FOX_DEEP, FONT_DISP),
    ]
    cw_q = 3.86
    gap_q = 0.305
    for i, (big, lbl, desc, bf, bs, brd, lip, fg, fnt) in enumerate(stats):
        cx = 0.56 + i * (cw_q + gap_q)
        add_banner_card(s6, cx, 1.46, cw_q, 1.90, banner_h=0.88,
                        banner_fill=bf, banner_shade=bs, border=brd, lip=lip, radius=0.20)
        add_text(s6, cx + 0.14, 1.54, cw_q - 0.28, 0.72, big, size=31, bold=True,
                 color=C_WHITE, font=fnt, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE,
                 margin_x=0, margin_y=0)
        add_text(s6, cx + 0.20, 2.44, cw_q - 0.40, 0.34, lbl, size=14.5, bold=True,
                 color=fg, font=FONT_DISP, align=PP_ALIGN.CENTER)
        add_text(s6, cx + 0.20, 2.76, cw_q - 0.40, 0.50, desc, size=11.8, color=C_SLATE,
                 align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.15)

    # Full flush 12.19" width (1160x226 -> ratio 5.13 -> h = 12.19/5.13 = 2.375"!)
    add_picture_fit(s6, GEN_ASSETS / "diag_p4_qos.png", 0.56, 3.52, max_w=12.19, max_h=2.38)

    # Bottom WinMTR Task Strip (with RTT vs one-way nuance!)
    add_slab(s6, 0.56, 5.98, 12.19, 0.88, fill=C_GREEN_SOFT, border=C_GREEN_BORDER, lip=C_GREEN_LIP, radius=0.18, lip_h=0.05)
    add_icon_chip(s6, 0.80, 6.16, 0.52, "wave", "green", C_WHITE, border=C_GREEN_BORDER, radius=0.12)
    add_pill(s6, 1.48, 6.07, 2.32, 0.28, "TUGAS WINMTR · LKPD 4", fill=C_GREEN_DEEP, fg=C_WHITE, size=9, font=FONT_BODY)
    add_text(s6, 1.48, 6.38, 11.0, 0.40,
             "Uji WinMTR PC → Server (±30 dtk). Catat Sent/Recv, Loss (%), Avg & Worst — ingat: WinMTR mengukur RTT (satu arah ≈ RTT / 2).",
             size=12.8, bold=True, color=C_EEL, valign=MSO_ANCHOR.MIDDLE)

    add_notes(s6, "Durasi ±1,5 menit.\n• Tekankan perbedaan teknis penting: ITU-T G.114 (≤ 150 ms) adalah latency satu arah, sedangkan WinMTR menampilkan RTT (bolak-balik); perkiraan satu arah ≈ RTT/2.\n• 64 vs 8 kbps adalah bitrate payload (sebelum overhead header Ethernet/IP/UDP/RTP).")

    add_closing(
        prs, 4,
        "Pertemuan 4 · Penutup Rangkaian VoIP",
        "Teknisi yang andal tidak menebak-nebak —\nia membaca gejala dan membuktikan perbaikan.",
        "Setelah Zona A/B selesai, kerjakan Post-test Bentuk B secara mandiri di LogiTrace lalu lengkapi angket SUS (±5 menit).",
        "TP 2.3.6 · Troubleshooting VoIP & Evaluasi Akhir",
        "Durasi ±0,5 menit.\n• Apresiasi kerja keras siswa selama rangkaian 4 pertemuan.\n• Mulai rotasi 1: K2 di Zona A (berpasangan), K1 di Zona B (LogiTrace).",
        headline_size=23.5,
    )

    out = OUT_PATHS[4]
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out))
    return out


def main():
    print("=== Building Duo-Clean Educational PPTX Decks V2 ===")
    for fn in (build_p1, build_p2, build_p3, build_p4):
        out = fn()
        print("UPDATED:", out, f"({out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
