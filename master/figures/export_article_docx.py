"""Export master/draf_artikel_logitrace_sinta3_v3.md to a publication-grade A4 DOCX.

Features:
- A4 layout (210x297 mm, 2.5 cm margins; 16.0 cm = 9071 DXA content width)
- Times New Roman academic journal styling (Indonesian SINTA 3 standard)
- Clean LaTeX-to-Word inline & display math rendering (zero raw $ or backslashes)
- Academic journal tables with explicit DXA widths, repeating headers, cantSplit rows, and alignment
- High-DPI embedded PNG figures (Gambar 1-4) with attached captions
- Hanging-indent APA 7th references, running header (suppressed on page 1), and page numbers
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import List, Tuple

from PIL import Image
from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

MASTER_DIR = Path(r"c:\kuliah\semester_7\skripsi\master")
MD_PATH = MASTER_DIR / "draf_artikel_logitrace_sinta3_v3.md"
DOCX_PATH = MASTER_DIR / "draf_artikel_logitrace_sinta3_v3.docx"

CONTENT_WIDTH_CM = 16.0
CONTENT_WIDTH_DXA = 9071  # 16.0 cm in twips (1 cm = 566.93 DXA)

DARK_TEXT = RGBColor(0x11, 0x18, 0x27)
MUTED_TEXT = RGBColor(0x47, 0x55, 0x69)
ACCENT_NAVY = RGBColor(0x1E, 0x3A, 0x5F)
CODE_COLOR = RGBColor(0x0F, 0x17, 0x2A)


def set_cell_shading(cell, fill_hex: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=65, bottom=65, left=95, right=95) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    for ex in tcPr.findall(qn("w:tcMar")):
        tcPr.remove(ex)
    tcMar = OxmlElement("w:tcMar")
    # OOXML CT_TcMar strict order: top, left, bottom, right
    for side, val in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def sort_tcPr(cell) -> None:
    """Enforce OOXML CT_TcPr strict child order."""
    order = [
        "cnfStyle", "tcW", "gridSpan", "hMerge", "vMerge", "tcBorders",
        "shd", "noWrap", "tcMar", "textDirection", "tcFitText", "vAlign", "hideMark",
    ]
    rank = {qn(f"w:{t}"): idx for idx, t in enumerate(order)}
    tcPr = cell._tc.get_or_add_tcPr()
    children = list(tcPr)
    children.sort(key=lambda el: rank.get(el.tag, 999))
    for ch in children:
        tcPr.remove(ch)
    for ch in children:
        tcPr.append(ch)


def sort_tblPr(table) -> None:
    """Enforce OOXML CT_TblPr strict child order."""
    order = [
        "tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize",
        "tblStyleColBandSize", "tblW", "jc", "tblCellSpacing", "tblInd",
        "tblBorders", "shd", "tblLayout", "tblCellMar", "tblLook", "tblCaption", "tblDescription",
    ]
    rank = {qn(f"w:{t}"): idx for idx, t in enumerate(order)}
    tblPr = table._tbl.tblPr
    children = list(tblPr)
    children.sort(key=lambda el: rank.get(el.tag, 999))
    for ch in children:
        tblPr.remove(ch)
    for ch in children:
        tblPr.append(ch)


def set_cell_width_dxa(cell, width_dxa: int) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    for existing in tcPr.findall(qn("w:tcW")):
        tcPr.remove(existing)
    tcW = OxmlElement("w:tcW")
    tcW.set(qn("w:w"), str(width_dxa))
    tcW.set(qn("w:type"), "dxa")
    tcPr.append(tcW)


def set_table_borders_academic(table) -> None:
    """Clean horizontal-dominant journal borders with light inner grid."""
    tblPr = table._tbl.tblPr
    for existing in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(existing)
    # OOXML CT_TblBorders strict order: top, left, bottom, right, insideH, insideV
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '  <w:top w:val="single" w:sz="10" w:space="0" w:color="1E3A5F"/>'
        '  <w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '  <w:bottom w:val="single" w:sz="10" w:space="0" w:color="1E3A5F"/>'
        '  <w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '  <w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        "</w:tblBorders>"
    )
    tblPr.append(borders)


def set_table_width_and_grid(table, col_widths_dxa: List[int]) -> None:
    total = sum(col_widths_dxa)
    tblPr = table._tbl.tblPr
    for tag in ("w:tblW", "w:tblLayout"):
        for ex in tblPr.findall(qn(tag)):
            tblPr.remove(ex)
    tblW = OxmlElement("w:tblW")
    tblW.set(qn("w:w"), str(total))
    tblW.set(qn("w:type"), "dxa")
    tblPr.append(tblW)

    tblLayout = OxmlElement("w:tblLayout")
    tblLayout.set(qn("w:type"), "fixed")
    tblPr.append(tblLayout)

    tblGrid = table._tbl.tblGrid
    if tblGrid is not None:
        table._tbl.remove(tblGrid)
    new_grid = OxmlElement("w:tblGrid")
    for w in col_widths_dxa:
        gc = OxmlElement("w:gridCol")
        gc.set(qn("w:w"), str(w))
        new_grid.append(gc)
    table._tbl.insert(1, new_grid)


def set_row_cant_split(row) -> None:
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def set_row_header(row) -> None:
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))


def add_paragraph_bottom_border(paragraph, color="1E3A5F", sz="6") -> None:
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'  <w:bottom w:val="single" w:sz="{sz}" w:space="4" w:color="{color}"/>'
        "</w:pBdr>"
    )
    # OOXML CT_PPr: pBdr must appear before spacing/ind/jc
    pPr.insert(0, pBdr)


def add_page_number_field(run) -> None:
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


# --- Math conversion (LaTeX -> clean Unicode + sub/superscript tokens) ---

LATEX_REPLACEMENTS = [
    (r"\mathrm{logit}", "logit"),
    (r"\text{MAE}", "MAE"),
    (r"\text{KC belum tersentuh di sesi}", "KC belum tersentuh di sesi"),
    (r"\text{KC sama}", "KC sama"),
    (r"\text{hari}", "hari"),
    (r"\text{last}", "last"),
    (r"\text{indikator}", "indikator"),
    (r"\text{ind}", "ind"),
    (r"\text{KC}", "KC"),
    (r"\text{Bloom}", "Bloom"),
    (r"\text{fase}", "fase"),
    (r"\mathbb{E}", "𝔼"),
    (r"\mathbb{I}", "𝕀"),
    (r"\mathcal{N}", "𝒩"),
    (r"\hat{p}", "p̂"),
    (r"\alpha", "α"),
    (r"\gamma", "γ"),
    (r"\beta", "β"),
    (r"\theta", "θ"),
    (r"\tau", "τ"),
    (r"\kappa", "κ"),
    (r"\sigma", "σ"),
    (r"\Delta", "Δ"),
    (r"\ge", "≥"),
    (r"\le", "≤"),
    (r"\approx", "≈"),
    (r"\times", "×"),
    (r"\in", "∈"),
    (r"\sim", "~"),
    (r"\exp", "exp"),
    (r"\,", " "),
    (r"\ ", " "),
    (r"\{", "{"),
    (r"\}", "}"),
    (r"{,}", ","),
    (r"L^*", "L*"),
]


def clean_latex_str(expr: str) -> str:
    s = expr.strip()
    for src, dst in LATEX_REPLACEMENTS:
        s = s.replace(src, dst)
    # Strip remaining \text{...} or \mathrm{...}
    s = re.sub(r"\\(?:text|mathrm|mathbf)\{([^}]*)\}", r"\1", s)
    # Replace \mathbf{0,4186} already handled; clean stray braces around single comma or simple groups
    s = re.sub(r"\\(?!\w)", "", s)
    return s


def emit_math_runs(paragraph, expr: str, base_size_pt: float, base_bold: bool = False, color=DARK_TEXT) -> None:
    """Emit clean Unicode math with real Word subscript/superscript runs."""
    s = clean_latex_str(expr)
    # Tokenize _{...}, _x, ^{...}, ^x
    pattern = re.compile(r"(_\{[^}]+\}|_[A-Za-z0-9*,]+|\^\{[^}]+\}|\^[A-Za-z0-9*+-]+)")
    pos = 0
    for m in pattern.finditer(s):
        if m.start() > pos:
            chunk = s[pos : m.start()].replace("{", "").replace("}", "")
            if chunk:
                r = paragraph.add_run(chunk)
                r.font.name = "Times New Roman"
                r.font.size = Pt(base_size_pt)
                r.bold = base_bold
                r.italic = False
                r.font.color.rgb = color
        tok = m.group(0)
        is_sub = tok.startswith("_")
        val = tok[1:]
        if val.startswith("{") and val.endswith("}"):
            val = val[1:-1]
        r = paragraph.add_run(val)
        r.font.name = "Times New Roman"
        r.font.size = Pt(base_size_pt)
        r.bold = base_bold
        if is_sub:
            r.font.subscript = True
        else:
            r.font.superscript = True
        r.font.color.rgb = color
        pos = m.end()
    if pos < len(s):
        chunk = s[pos:].replace("{", "").replace("}", "")
        if chunk:
            r = paragraph.add_run(chunk)
            r.font.name = "Times New Roman"
            r.font.size = Pt(base_size_pt)
            r.bold = base_bold
            r.font.color.rgb = color


# --- Inline Markdown parser ---

INLINE_TOKEN_RE = re.compile(
    r"(\$[^$]+?\$|\*\*(?:(?!\*\*).)+?\*\*|`[^`]+`|\*[^*\n]+?\*|\\\*)"
)


def add_inline_runs(
    paragraph,
    text: str,
    size_pt: float = 11.0,
    default_italic: bool = False,
    default_bold: bool = False,
    color=DARK_TEXT,
) -> None:
    pos = 0
    for m in INLINE_TOKEN_RE.finditer(text):
        if m.start() > pos:
            r = paragraph.add_run(text[pos : m.start()])
            r.font.name = "Times New Roman"
            r.font.size = Pt(size_pt)
            r.bold = default_bold
            r.italic = default_italic
            r.font.color.rgb = color

        tok = m.group(0)
        if tok == r"\*":
            r = paragraph.add_run("*")
            r.font.name = "Times New Roman"
            r.font.size = Pt(size_pt)
            r.bold = default_bold
            r.italic = default_italic
            r.font.color.rgb = color
        elif tok.startswith("**") and tok.endswith("**"):
            inner = tok[2:-2]
            # Handle nested `code`, *italic*, or $math$ inside bold
            add_inline_runs(paragraph, inner, size_pt=size_pt, default_italic=default_italic, default_bold=True, color=color)
        elif tok.startswith("`") and tok.endswith("`"):
            r = paragraph.add_run(tok[1:-1])
            r.font.name = "Consolas"
            r.font.size = Pt(max(size_pt - 1.2, 8.0))
            r.bold = default_bold
            r.font.color.rgb = CODE_COLOR
        elif tok.startswith("$") and tok.endswith("$"):
            emit_math_runs(paragraph, tok[1:-1], base_size_pt=size_pt, base_bold=default_bold, color=color)
        elif tok.startswith("*") and tok.endswith("*"):
            inner = tok[1:-1]
            add_inline_runs(paragraph, inner, size_pt=size_pt, default_italic=True, default_bold=default_bold, color=color)
        pos = m.end()

    if pos < len(text):
        r = paragraph.add_run(text[pos:])
        r.font.name = "Times New Roman"
        r.font.size = Pt(size_pt)
        r.bold = default_bold
        r.italic = default_italic
        r.font.color.rgb = color


def parse_md_table(lines: List[str]) -> Tuple[List[str], List[str], List[List[str]]]:
    def split_row(line: str) -> List[str]:
        s = line.strip()
        if s.startswith("|"):
            s = s[1:]
        if s.endswith("|"):
            s = s[:-1]
        return [c.strip() for c in s.split("|")]

    headers = split_row(lines[0])
    align_raw = split_row(lines[1])
    aligns: List[str] = []
    for a in align_raw:
        a = a.strip()
        if a.startswith(":") and a.endswith(":"):
            aligns.append("center")
        elif a.endswith(":"):
            aligns.append("right")
        else:
            aligns.append("left")
    rows = [split_row(ln) for ln in lines[2:] if ln.strip().startswith("|")]
    return headers, aligns, rows


def compute_col_widths(headers: List[str], rows: List[List[str]]) -> List[int]:
    ncols = len(headers)
    # Estimate visual weight of each column (stripping markdown symbols)
    def plain_len(s: str) -> int:
        p = re.sub(r"[*`$\\]", "", s)
        return len(p)

    weights = []
    for c in range(ncols):
        h_len = plain_len(headers[c])
        r_lens = [plain_len(r[c]) if c < len(r) else 0 for r in rows]
        avg_r = sum(r_lens) / max(len(r_lens), 1)
        max_r = max(r_lens) if r_lens else 0
        # Empty spacer column (e.g., Table 2 middle separator)
        if h_len == 0 and max_r == 0:
            weights.append(2.0)
        else:
            w = max(h_len * 0.85, avg_r * 0.75 + max_r * 0.25, 4.5)
            weights.append(min(w, 48.0))

    total_w = sum(weights)
    widths = [max(int(CONTENT_WIDTH_DXA * (w / total_w)), 360) for w in weights]
    # Normalize exact sum to CONTENT_WIDTH_DXA
    diff = CONTENT_WIDTH_DXA - sum(widths)
    widths[widths.index(max(widths))] += diff
    return widths


def add_markdown_table(doc: Document, table_lines: List[str]) -> None:
    headers, aligns, rows = parse_md_table(table_lines)
    ncols = len(headers)
    col_widths = compute_col_widths(headers, rows)

    # Compact font size for wide tables (>= 6 columns or long header)
    font_pt = 8.5 if (ncols >= 6 or sum(len(h) for h in headers) > 100) else 9.5

    tbl = doc.add_table(rows=1 + len(rows), cols=ncols)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders_academic(tbl)
    set_table_width_and_grid(tbl, col_widths)
    sort_tblPr(tbl)

    align_map = {
        "left": WD_ALIGN_PARAGRAPH.LEFT,
        "center": WD_ALIGN_PARAGRAPH.CENTER,
        "right": WD_ALIGN_PARAGRAPH.RIGHT,
    }

    # Header row
    hdr_row = tbl.rows[0]
    set_row_cant_split(hdr_row)
    set_row_header(hdr_row)
    for c, h_text in enumerate(headers):
        cell = hdr_row.cells[c]
        set_cell_width_dxa(cell, col_widths[c])
        set_cell_shading(cell, "E8EEF5")
        set_cell_margins(cell, top=75, bottom=75, left=80, right=80)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        sort_tcPr(cell)
        p = cell.paragraphs[0]
        p.alignment = align_map.get(aligns[c] if c < len(aligns) else "left", WD_ALIGN_PARAGRAPH.LEFT)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.08
        add_inline_runs(p, h_text, size_pt=font_pt, default_bold=True, color=ACCENT_NAVY)

    # Body rows
    for r_idx, row_vals in enumerate(rows):
        row = tbl.rows[r_idx + 1]
        set_row_cant_split(row)
        is_total_or_group = (
            len(row_vals) > 0
            and (
                row_vals[0].startswith("**Total")
                or row_vals[0].startswith("**Sistem & Bank")
                or row_vals[0].startswith("**Regresi Bank")
            )
        )
        for c in range(ncols):
            val = row_vals[c] if c < len(row_vals) else ""
            cell = row.cells[c]
            set_cell_width_dxa(cell, col_widths[c])
            if is_total_or_group:
                set_cell_shading(cell, "F1F5F9")
            elif r_idx % 2 == 1:
                set_cell_shading(cell, "FAFBFC")
            set_cell_margins(cell, top=55, bottom=55, left=80, right=80)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            sort_tcPr(cell)
            p = cell.paragraphs[0]
            p.alignment = align_map.get(aligns[c] if c < len(aligns) else "left", WD_ALIGN_PARAGRAPH.LEFT)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.08
            add_inline_runs(p, val, size_pt=font_pt, color=DARK_TEXT)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(6)


def add_display_equation(doc: Document, eq_text: str) -> None:
    """Render display equation $$...$$ cleanly (special formatting for piecewise m_t)."""
    if r"\begin{cases}" in eq_text:
        p1 = doc.add_paragraph()
        p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p1.paragraph_format.space_before = Pt(4)
        p1.paragraph_format.space_after = Pt(2)
        p1.paragraph_format.keep_with_next = True
        emit_math_runs(p1, r"m_t = m_{t-1} + \alpha_d(1 - m_{t-1}) h,   jika r = 1", base_size_pt=10.5)

        p2 = doc.add_paragraph()
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p2.paragraph_format.space_before = Pt(0)
        p2.paragraph_format.space_after = Pt(6)
        emit_math_runs(p2, r"m_t = m_{t-1} - \gamma_d m_{t-1},   jika r = 0", base_size_pt=10.5)
    else:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(6)
        emit_math_runs(p, eq_text, base_size_pt=10.5)


def add_figure(doc: Document, alt_text: str, rel_path: str) -> None:
    img_path = MASTER_DIR / rel_path
    if not img_path.exists():
        raise FileNotFoundError(f"Missing figure: {img_path}")
    with Image.open(img_path) as im:
        w_px, h_px = im.size
    aspect = h_px / w_px
    target_w_cm = 15.6
    # Cap height so tall figures never overflow a page
    max_h_cm = 19.0
    if target_w_cm * aspect > max_h_cm:
        target_w_cm = max_h_cm / aspect

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    run.add_picture(str(img_path), width=Cm(target_w_cm))


def configure_document() -> Document:
    doc = Document()
    # Fix python-docx default settings.xml <w:zoom> missing required w:percent
    settings_el = doc.settings.element
    for zoom in settings_el.findall(qn("w:zoom")):
        if not zoom.get(qn("w:percent")):
            zoom.set(qn("w:percent"), "100")
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)
    section.different_first_page_header_footer = True

    # Running header (pages 2+)
    hdr = section.header
    hp = hdr.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hrun = hp.add_run("LogiTrace: Evaluasi Formatif Adaptif Berbasis Aturan dan RAG Pra-Kelas untuk SMK TKJ")
    hrun.font.name = "Times New Roman"
    hrun.font.size = Pt(8.5)
    hrun.italic = True
    hrun.font.color.rgb = MUTED_TEXT

    # Footer with page number (pages 2+ and page 1)
    for ftr in (section.footer, section.first_page_footer):
        fp = ftr.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        frun = fp.add_run()
        frun.font.name = "Times New Roman"
        frun.font.size = Pt(9.5)
        frun.font.color.rgb = MUTED_TEXT
        add_page_number_field(frun)

    # Normal style
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(11)
    normal.font.color.rgb = DARK_TEXT
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_after = Pt(5)

    # Override built-in Heading 1 & 2
    h1 = doc.styles["Heading 1"]
    h1.font.name = "Times New Roman"
    h1.font.size = Pt(12)
    h1.font.bold = True
    h1.font.color.rgb = ACCENT_NAVY
    h1.paragraph_format.space_before = Pt(12)
    h1.paragraph_format.space_after = Pt(4)
    h1.paragraph_format.keep_with_next = True

    h2 = doc.styles["Heading 2"]
    h2.font.name = "Times New Roman"
    h2.font.size = Pt(11)
    h2.font.bold = True
    h2.font.color.rgb = DARK_TEXT
    h2.paragraph_format.space_before = Pt(9)
    h2.paragraph_format.space_after = Pt(3)
    h2.paragraph_format.keep_with_next = True

    return doc


def build_docx() -> None:
    lines = MD_PATH.read_text(encoding="utf-8").splitlines()
    doc = configure_document()

    in_references = False
    in_abstract = False
    i = 0
    n = len(lines)

    while i < n:
        raw = lines[i]
        stripped = raw.strip()

        if not stripped:
            i += 1
            continue

        # Horizontal rule -> clean visual separator only after header block
        if stripped == "---":
            if i < 12:
                p = doc.add_paragraph()
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(8)
                add_paragraph_bottom_border(p, color="1E3A5F", sz="8")
            i += 1
            continue

        # Title (# ...)
        if stripped.startswith("# ") and i == 0:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(5)
            p.paragraph_format.line_spacing = 1.15
            add_inline_runs(p, stripped[2:].strip(), size_pt=14, default_bold=True, color=ACCENT_NAVY)
            i += 1
            continue

        # English subtitle (line 2 bold)
        if i <= 3 and stripped.startswith("**") and stripped.endswith("**"):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(10)
            p.paragraph_format.line_spacing = 1.15
            add_inline_runs(p, stripped[2:-2].strip(), size_pt=11.5, default_bold=True, default_italic=True, color=MUTED_TEXT)
            i += 1
            continue

        # Author / Affiliation / Correspondence lines (top metadata block)
        if i <= 8 and (
            "Fajari Arkan" in stripped
            or stripped.startswith("¹")
            or stripped.startswith(r"\* Penulis Korespondensi")
        ):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.12
            is_author = "Fajari Arkan" in stripped
            add_inline_runs(
                p,
                stripped,
                size_pt=11.0 if is_author else 9.5,
                default_bold=is_author,
                color=DARK_TEXT if is_author else MUTED_TEXT,
            )
            i += 1
            continue

        # Section Heading (## ...)
        if stripped.startswith("## "):
            heading_txt = stripped[3:].strip()
            in_references = heading_txt.lower() == "daftar pustaka"
            in_abstract = heading_txt.lower() in ("abstrak", "abstract")
            p = doc.add_heading(level=1)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if in_abstract else WD_ALIGN_PARAGRAPH.LEFT
            add_inline_runs(p, heading_txt, size_pt=12, default_bold=True, color=ACCENT_NAVY)
            i += 1
            continue

        # Subsection Heading (### ...)
        if stripped.startswith("### "):
            in_abstract = False
            heading_txt = stripped[4:].strip()
            p = doc.add_heading(level=2)
            add_inline_runs(p, heading_txt, size_pt=11, default_bold=True, color=DARK_TEXT)
            i += 1
            continue

        # Display equation $$...$$
        if stripped.startswith("$$") and stripped.endswith("$$"):
            add_display_equation(doc, stripped[2:-2].strip())
            i += 1
            continue

        # Image ![alt](path)
        m_img = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", stripped)
        if m_img:
            add_figure(doc, m_img.group(1), m_img.group(2))
            i += 1
            continue

        # Table block
        if stripped.startswith("|") and i + 1 < n and lines[i + 1].strip().startswith("|"):
            tbl_lines = []
            while i < n and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i])
                i += 1
            add_markdown_table(doc, tbl_lines)
            continue

        # Table caption (*Tabel N. ...*)
        if re.match(r"^\*Tabel \d+\.", stripped) and stripped.endswith("*"):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            add_inline_runs(p, stripped[1:-1], size_pt=9.5, default_italic=True, color=DARK_TEXT)
            i += 1
            continue

        # Figure caption (*Gambar N. ...*)
        if re.match(r"^\*Gambar \d+\.", stripped) and stripped.endswith("*"):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(8)
            add_inline_runs(p, stripped[1:-1], size_pt=9.5, default_italic=True, color=MUTED_TEXT)
            i += 1
            continue

        # Indented bullet under numbered list (   - ...)
        if re.match(r"^\s+-\s+", raw):
            content = re.sub(r"^\s+-\s+", "", raw)
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.left_indent = Cm(1.35)
            p.paragraph_format.first_line_indent = Cm(-0.45)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.15
            add_inline_runs(p, "–  " + content, size_pt=10.5)
            i += 1
            continue

        # Numbered list item (1. ...)
        m_num = re.match(r"^(\d+\.)\s+(.*)$", stripped)
        if m_num and not in_references:
            num_label, content = m_num.group(1), m_num.group(2)
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.left_indent = Cm(0.75)
            p.paragraph_format.first_line_indent = Cm(-0.55)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(3.5)
            p.paragraph_format.line_spacing = 1.15
            r_num = p.add_run(num_label + "  ")
            r_num.font.name = "Times New Roman"
            r_num.font.size = Pt(11)
            r_num.bold = True
            r_num.font.color.rgb = DARK_TEXT
            add_inline_runs(p, content, size_pt=11)
            i += 1
            continue

        # References (hanging indent APA 7)
        if in_references:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.left_indent = Cm(0.9)
            p.paragraph_format.first_line_indent = Cm(-0.9)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.line_spacing = 1.12
            add_inline_runs(p, stripped, size_pt=10)
            i += 1
            continue

        # Abstract & Keywords paragraphs
        if in_abstract:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.left_indent = Cm(0.75)
            p.paragraph_format.right_indent = Cm(0.75)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(5)
            p.paragraph_format.line_spacing = 1.12
            add_inline_runs(p, stripped, size_pt=10)
            if stripped.startswith("**Kata Kunci:") or stripped.startswith("**Keywords:"):
                in_abstract = False
            i += 1
            continue

        # Standard body paragraph
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(5)
        p.paragraph_format.line_spacing = 1.15
        add_inline_runs(p, stripped, size_pt=11)
        i += 1

    doc.save(str(DOCX_PATH))
    print(f"Wrote {DOCX_PATH} ({DOCX_PATH.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build_docx()
