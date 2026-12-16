"""Round-2 tracked-changes script for proposal_skripsi_bab_1_2_3_revisi_voip.docx.

Applies all Stage 1 (technical audit), Stage 2 (progress alignment per 13 Dec 2026),
Stage 3 (moderate streamlining ~25%, table conversions, 14 uncited bibliography deletions),
and Stage 4 (Opsi A title update + raw TeX cleanup) on top of an accepted clean base
using proposal/tools/tracked.py.

Idempotent: copies scratch/unpacked_base -> scratch/unpacked_edited on each run.
"""
import copy
import json
import re
import shutil
import sys
from pathlib import Path
from lxml import etree

TOOLS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_DIR))
from tracked import Doc, XML_SPACE, q  # noqa: E402

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"

SCRATCH = Path(
    r"C:\Users\user\.gemini\antigravity\brain\214c8855-b7ad-4e20-9a9a-496d8ad79ac2\scratch"
)
BASE_DIR = SCRATCH / "unpacked_base"
EDIT_DIR = SCRATCH / "unpacked_edited"

AUTHOR = "Claude (audit & perampingan)"
DATE = "2026-12-13T00:00:00Z"

# Strict OOXML CT_RPr child sequence for ordering injected b/i tags safely.
RPR_ORDER = [
    "rStyle", "rFonts", "b", "bCs", "i", "iCs", "caps", "smallCaps",
    "strike", "dstrike", "outline", "shadow", "emboss", "imprint",
    "noProof", "snapToGrid", "vanish", "webHidden", "color", "spacing",
    "w", "kern", "position", "sz", "szCs", "highlight", "u", "effect",
    "bdr", "shd", "fitText", "vertAlign", "rtl", "cs", "em", "lang",
    "eastAsianLayout", "specVanish", "oMath",
]
RPR_RANK = {tag: idx for idx, tag in enumerate(RPR_ORDER)}


PPR_RANK = {
    "pStyle": 0, "keepNext": 1, "keepLines": 2, "pageBreakBefore": 3,
    "widowControl": 4, "numPr": 5, "suppressLineNumbers": 6, "pBdr": 7,
    "shd": 8, "tabs": 9, "suppressAutoHyphens": 10, "kinsoku": 11,
    "wordWrap": 12, "overflowPunct": 13, "topLinePunct": 14, "autoSpaceDE": 15,
    "autoSpaceDN": 16, "bidi": 17, "adjustRightInd": 18, "snapToGrid": 19,
    "spacing": 20, "ind": 21, "contextualSpacing": 22, "mirrorIndents": 23,
    "suppressOverlap": 24, "jc": 25, "textDirection": 26, "textAlignment": 27,
    "outlineLvl": 28, "divId": 29, "cnfStyle": 30, "rPr": 31, "sectPr": 32,
}


def insert_ppr_el(ppr, el):
    """Insert a child element into w:pPr following OOXML CT_PPr sequence."""
    target_rank = PPR_RANK.get(etree.QName(el).localname, 30)
    for i, child in enumerate(list(ppr)):
        local = etree.QName(child).localname
        if PPR_RANK.get(local, 30) > target_rank:
            ppr.insert(i, el)
            return
    ppr.append(el)


def clean_rpr_base(p, *, force_bold=None):
    """Return a cloned rPr stripped of b/i/bCs/iCs (unless force_bold overrides)."""
    chosen = None
    for r in Doc._live_runs(p):
        rpr = r.find(q("rPr"))
        if rpr is not None and rpr.find(q("b")) is None and rpr.find(q("i")) is None:
            chosen = rpr
            break
    if chosen is None:
        chosen = Doc._first_rpr(p)
    rpr = copy.deepcopy(chosen) if chosen is not None else etree.Element(q("rPr"))
    for tag in ("b", "bCs", "i", "iCs"):
        for el in rpr.findall(q(tag)):
            rpr.remove(el)
    if force_bold:
        insert_rpr_flag(rpr, "b")
    return rpr


def insert_rpr_flag(rpr, flag_name):
    """Insert <w:flag_name/> inside rPr in valid OOXML CT_RPr order."""
    if rpr.find(q(flag_name)) is not None:
        return
    el = etree.Element(q(flag_name))
    target_rank = RPR_RANK.get(flag_name, 99)
    for i, child in enumerate(list(rpr)):
        local = etree.QName(child).localname
        if RPR_RANK.get(local, 99) > target_rank:
            rpr.insert(i, el)
            return
    rpr.append(el)


def parse_md_spans(text):
    """Parse ***bold-italic***, **bold**, *italic*, and `code` into (str, bold, italic)."""
    pattern = re.compile(r"(\*\*\*[^*]+\*\*\*|\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)")
    spans = []
    pos = 0
    for m in pattern.finditer(text):
        if m.start() > pos:
            spans.append((text[pos:m.start()], False, False))
        tok = m.group(0)
        if tok.startswith("***"):
            spans.append((tok[3:-3], True, True))
        elif tok.startswith("**"):
            spans.append((tok[2:-2], True, False))
        elif tok.startswith("*"):
            spans.append((tok[1:-1], False, True))
        elif tok.startswith("`"):
            spans.append((tok[1:-1], False, False))
        pos = m.end()
    if pos < len(text):
        spans.append((text[pos:], False, False))
    return spans or [("", False, False)]


def build_ins_runs(doc, md_text, base_rpr):
    """Build a single <w:ins> element containing formatted <w:r> spans."""
    ins = doc.mark("ins")
    for seg, is_bold, is_italic in parse_md_spans(md_text):
        rpr = copy.deepcopy(base_rpr) if base_rpr is not None else etree.Element(q("rPr"))
        if is_bold:
            insert_rpr_flag(rpr, "b")
        if is_italic:
            insert_rpr_flag(rpr, "i")
        ins.append(doc._new_run(seg, rpr))
    return ins


def rewrite_md(doc, p, md_text, *, base_bold=False):
    """Tracked rewrite of p supporting **bold** / *italic* spans without touching math."""
    if p.find(f".//{{{M}}}oMath") is not None:
        raise ValueError("paragraph contains math: " + doc.text(p)[:60])
    base_rpr = clean_rpr_base(p, force_bold=base_bold)
    runs = [
        r for r in doc._live_runs(p)
        if r.find(q("t")) is not None or r.find(q("br")) is not None or r.find(q("tab")) is not None
    ]
    for r in runs:
        doc._del_wrap(r)
    p.append(build_ins_runs(doc, md_text, base_rpr))
    doc.log.append(("rewrite_md", md_text[:50]))


def insert_md_after(doc, p, md_text, like=None):
    """Insert a new tracked paragraph after p with inline markdown bold/italic."""
    src = like if like is not None else p
    np_ = etree.Element(q("p"))
    ppr = src.find(q("pPr"))
    ppr = copy.deepcopy(ppr) if ppr is not None else etree.Element(q("pPr"))
    sect = ppr.find(q("sectPr"))
    if sect is not None:
        ppr.remove(sect)
    prpr = ppr.find(q("rPr"))
    if prpr is None:
        prpr = etree.SubElement(ppr, q("rPr"))
    for old in prpr.findall(q("ins")) + prpr.findall(q("del")):
        prpr.remove(old)
    prpr.insert(0, doc.mark("ins"))
    np_.append(ppr)
    base_rpr = clean_rpr_base(src)
    np_.append(build_ins_runs(doc, md_text, base_rpr))
    p.addnext(np_)
    doc.log.append(("insert_md_after", md_text[:45]))
    return np_


def make_tracked_table(doc, template_tbl, col_widths, rows_md, *, center_cols=()):
    """Build a new XSD-valid w:tbl modeled after template_tbl with tracked w:ins markers."""
    new_tbl = etree.Element(q("tbl"))
    tbl_pr = template_tbl.find(q("tblPr"))
    if tbl_pr is not None:
        new_tbl.append(copy.deepcopy(tbl_pr))
    else:
        tbl_pr = etree.SubElement(new_tbl, q("tblPr"))

    grid = etree.SubElement(new_tbl, q("tblGrid"))
    for w_val in col_widths:
        gc = etree.SubElement(grid, q("gridCol"))
        gc.set(q("w"), str(w_val))

    tmpl_rows = template_tbl.findall(q("tr"))
    tmpl_hdr_tc = tmpl_rows[0].findall(q("tc"))[0]
    tmpl_body_tc = tmpl_rows[1].findall(q("tc"))[0] if len(tmpl_rows) > 1 else tmpl_hdr_tc

    for r_idx, row_cells in enumerate(rows_md):
        is_hdr = r_idx == 0
        tr = etree.SubElement(new_tbl, q("tr"))
        tr_pr = etree.SubElement(tr, q("trPr"))
        if is_hdr:
            etree.SubElement(tr_pr, q("tblHeader"))
        etree.SubElement(tr_pr, q("cantSplit"))
        tr_pr.append(doc.mark("ins"))

        src_tc = tmpl_hdr_tc if is_hdr else tmpl_body_tc
        src_tc_pr = src_tc.find(q("tcPr"))
        src_p = src_tc.find(q("p"))
        base_rpr = clean_rpr_base(src_p, force_bold=is_hdr)

        for c_idx, (w_val, cell_md) in enumerate(zip(col_widths, row_cells)):
            tc = etree.SubElement(tr, q("tc"))
            tc_pr = copy.deepcopy(src_tc_pr) if src_tc_pr is not None else etree.Element(q("tcPr"))
            tc_w = tc_pr.find(q("tcW"))
            if tc_w is None:
                tc_w = etree.Element(q("tcW"))
                tc_pr.insert(0, tc_w)
            tc_w.set(q("w"), str(w_val))
            tc_w.set(q("type"), "dxa")
            tc.append(tc_pr)

            p = etree.SubElement(tc, q("p"))
            ppr = copy.deepcopy(src_p.find(q("pPr"))) if src_p.find(q("pPr")) is not None else etree.Element(q("pPr"))
            if not is_hdr:
                jc = ppr.find(q("jc"))
                want_jc = "center" if c_idx in center_cols else "left"
                if jc is None:
                    jc = etree.Element(q("jc"))
                    insert_ppr_el(ppr, jc)
                jc.set(q("val"), want_jc)
            prpr = ppr.find(q("rPr"))
            if prpr is None:
                prpr = etree.SubElement(ppr, q("rPr"))
            for old in prpr.findall(q("ins")) + prpr.findall(q("del")):
                prpr.remove(old)
            prpr.insert(0, doc.mark("ins"))
            p.append(ppr)
            p.append(build_ins_runs(doc, cell_md, base_rpr))
    return new_tbl


def body_tbls(doc):
    return list(doc.body.iter(q("tbl")))


def main():
    if EDIT_DIR.exists():
        shutil.rmtree(EDIT_DIR)
    shutil.copytree(BASE_DIR, EDIT_DIR)

    xml_path = str(EDIT_DIR / "word" / "document.xml")
    doc = Doc(xml_path, AUTHOR, DATE)

    # Snapshot initial paragraphs & tables by original index before deletions/insertions
    orig_paras = doc.paras()
    tbls = body_tbls(doc)
    assert len(orig_paras) == 1070, f"Unexpected para count: {len(orig_paras)}"
    assert len(tbls) == 14, f"Unexpected tbl count: {len(tbls)}"

    def P(idx, prefix=None):
        p = orig_paras[idx]
        if prefix is not None:
            txt = doc.text(p)
            assert prefix in txt, f"P[{idx}] expected {prefix!r}, got {txt[:80]!r}"
        return p

    # =========================================================================
    # 1. COVER (Opsi A title; preserve NIM. 2304794)
    # =========================================================================
    doc.rewrite(
        P(2, "RANCANG BANGUN EVALUASI FORMATIF ADAPTIF"),
        "PENGEMBANGAN SISTEM EVALUASI FORMATIF ADAPTIF BERBASIS KNOWLEDGE TRACING "
        "TANPA-LATIH DAN RAG DALAM PEMBELAJARAN STATION ROTATION UNTUK MENINGKATKAN "
        "PENALARAN TROUBLESHOOTING LAYANAN VOIP SISWA SMK",
    )

    # =========================================================================
    # 2. KATA PENGANTAR
    # =========================================================================
    rewrite_md(
        doc,
        P(24, "Puji dan syukur"),
        "Puji dan syukur senantiasa penulis panjatkan ke hadirat Tuhan Yang Maha Esa "
        "atas limpahan rahmat dan karunia-Nya sehingga penulis dapat menyelesaikan "
        "penyusunan naskah proposal skripsi ini sebagai salah satu syarat akademis "
        "untuk menempuh mata kuliah Skripsi pada Program Studi Pendidikan Ilmu Komputer, "
        "FPMIPA, Universitas Pendidikan Indonesia.",
    )
    rewrite_md(
        doc,
        P(25, "Penyusunan penelitian ini berakar"),
        "Proposal ini merancang pengembangan sistem evaluasi formatif adaptif **LogiTrace** "
        "(*Training-Free Knowledge Tracing* berbasis basis pengetahuan kurikulum, "
        "*Retrieval-Augmented Generation* di muka, dan aturan penguasaan deterministik) "
        "yang diintegrasikan ke dalam pembelajaran *Station Rotation* dengan strategi "
        "*Device-Purpose Split* untuk melatih kemampuan *Logical Thinking* siswa kelas "
        "XI TKJ 1 SMKN 4 Bandung pada materi layanan *Voice over IP* (VoIP).",
    )
    rewrite_md(
        doc,
        P(26, "Penulis menyadari sepenuhnya"),
        "Penulis menyampaikan rasa hormat dan terima kasih yang mendalam kepada:",
    )

    # =========================================================================
    # 3. DAFTAR ISI (sinkronisasi subbagian, +2.7.1, hapus 3.4.5 fiktif)
    # =========================================================================
    rewrite_md(
        doc,
        P(57, "2.3.2"),
        "2.3.2 Klarifikasi Ontologis: Paradigma Training-Free Knowledge Tracing Berbasis Konten Kurikulum",
    )
    rewrite_md(
        doc,
        P(64, "2.5.2"),
        "2.5.2 Sintaks Pembelajaran Station Rotation Satu Ruangan Terpadu",
    )
    insert_md_after(
        doc,
        P(70, "2.7 Materi"),
        "2.7.1 Kedudukan Kurikuler: Capaian Pembelajaran (CP) dan Alur Tujuan Pembelajaran (ATP) Fase F TKJ",
        like=P(71, "2.7.2"),
    )
    rewrite_md(
        doc,
        P(76, "2.8.2"),
        "2.8.2 Arsitektur Perangkat Lunak Web Ringan dan Kedaulatan Data Lokal",
    )
    rewrite_md(
        doc,
        P(96, "3.3.1"),
        "3.3.1 Desain Pra-Eksperimen Satu Kelompok dengan Kontrol Efek Tes dan Bias Perancu",
    )
    rewrite_md(
        doc,
        P(99, "3.4.1"),
        "3.4.1 Instrumen Non-Tes (Validasi Ahli, Observasi, Wawancara, & Angket)",
    )
    doc.delete_para(P(103, "3.4.5"))
    rewrite_md(
        doc,
        P(110, "3.5.6"),
        "3.5.6 Jalur E6 — Analisis Dampak Belajar, Profil Keseimbangan Dimensi, dan Hubungan Dosis-Respons",
    )

    # =========================================================================
    # 4. BAB I PENDAHULUAN
    # =========================================================================
    rewrite_md(
        doc,
        P(125, "Perkembangan teknologi"),
        "Industri jaringan komputer menuntut lulusan Sekolah Menengah Kejuruan (SMK) "
        "tidak hanya terampil mengoperasikan perangkat, tetapi juga memiliki kemampuan "
        "berpikir logis (*logical thinking*) untuk menganalisis kausalitas sistem dan "
        "mendiagnosis gangguan teknis (Bohle Carbonell et al., 2014; Wardani et al., 2022; "
        "Wing, 2006). Amanat pendidikan kejuruan dalam UU No. 20 Tahun 2003 (Republik "
        "Indonesia, 2003) menuntut pembelajaran ditopang evaluasi formatif yang bersifat "
        "diagnostik—mendeteksi miskonsepsi sejak dini dan menyediakan umpan balik terarah "
        "agar siswa berkembang menjadi praktisi adaptif, bukan sekadar penghafal prosedur "
        "(Black & Wiliam, 1998; Hattie & Timperley, 2007; Sadler, 1989).",
    )
    doc.delete_para(P(126, "Secara ideal"))

    rewrite_md(
        doc,
        P(127, "Kendati demikian"),
        "Di lapangan, evaluasi formatif SMK masih didominasi tes seragam dan statis yang "
        "mengabaikan perbedaan kecepatan belajar, sementara praktik laboratorium kerap "
        "terjebak pada penyelesaian tugas mekanis tanpa pemahaman logika (Robins et al., "
        "2003; Sudira, 2017). Kondisi ini terkonfirmasi melalui studi pendahuluan di SMKN 4 "
        "Bandung (Konsentrasi Keahlian TKJ). Berdasarkan wawancara dengan guru kejuruan "
        "(Bapak Yofi Fikri Islami Anshary, S.Pd.) dan observasi kelas XI TKJ 1 pada mata "
        "pelajaran Teknologi Jaringan Kabel dan Nirkabel (18 November 2026), kelas ini "
        "dinilai guru paling banyak mengalami kesulitan evaluasi formatif dibandingkan kelas "
        "paralel (penilaian guru tanpa rekap nilai). Saat praktik terhenti, sebagian besar "
        "siswa langsung memanggil guru—termasuk untuk kendala yang penjelasannya sudah "
        "tersedia pada lembar kerja—dan jarang menelusuri sumber secara mandiri; pola ini "
        "mencerminkan pencarian bantuan eksekutif alih-alih instrumental (Nelson-Le Gall, 1981). "
        "Disepakati bersama guru bahwa intervensi berfokus pada layanan *Voice over IP* (VoIP) "
        "TP 2.3 pada Januari 2027 karena menuntut diagnosis berlapis (jaringan, registrasi, "
        "lalu panggilan).",
    )
    doc.delete_para(P(128, "Fakta kesenjangan"))

    rewrite_md(
        doc,
        P(129, "Kondisi tersebut"),
        "Kesenjangan tersebut diperberat oleh keterbatasan fasilitas laboratorium: 20 unit PC "
        "untuk 39 siswa (rasio rata-rata 1:2) memicu fenomena pasangan dominan-pasif, sehingga "
        "siswa pasif sulit dinilai penguasaan individunya dan bimbingan diagnostik guru baru "
        "terjadi saat remedial akhir (Truitt & Ku, 2018).",
    )
    rewrite_md(
        doc,
        P(130, "Untuk memecahkan persoalan"),
        "Untuk mempersonalisasi asesmen, literatur AIEd mengajukan paradigma *Knowledge Tracing* "
        "(KT) guna memetakan penguasaan konsep secara sekuensial (Corbett & Anderson, 1994; "
        "Piech et al., 2015; Abdelrahman et al., 2023; Shen et al., 2024). Namun, Tinjauan "
        "Sistematis (SLR) terhadap 21 artikel Scopus (2021–2026) mengungkap tiga celah kritis:",
    )
    rewrite_md(
        doc,
        P(131, "1. Keterbatasan Matematis"),
        "1. **Keterbatasan DKT pada Data Terbatas (*Small Data Regime*):** Model *Deep Knowledge "
        "Tracing* (DKT) menuntut ratusan ribu interaksi; pada skala satu kelas SMK (39 siswa), "
        "pelatihan jaringan saraf mengalami *overfitting* parah dan gagal memprediksi penalaran "
        "langka (F₁ = 0,0; Nkambou et al., 2023), sementara pendekatan transfer seperti CLST "
        "pada 8 siswa baru mencapai AUC 0,635–0,689 dan tetap butuh *fine-tuning* LoRA "
        "(Jung et al., 2025).",
    )
    doc.delete_para(P(132, "Model Deep Knowledge Tracing"))
    rewrite_md(
        doc,
        P(133, "2. Ketiadaan Konstruk"),
        "2. **Ketiadaan Konstruk Penalaran Logis Domain Kejuruan:** Mayoritas studi memakai "
        "dataset matematika atau pemrograman umum (seperti ASSISTments dan EdNet); hanya dua "
        "studi dari satu kelompok peneliti yang membahas logika formal (Nkambou et al., 2023; "
        "Tato & Nkambou, 2022), dan belum ada yang mengukur *logical thinking* pada kurikulum "
        "jaringan vokasi.",
    )
    doc.delete_para(P(134, "Temuan SLR membuktikan"))
    rewrite_md(
        doc,
        P(135, "3. Kesenjangan antara"),
        "3. **Kesenjangan Prediksi Luring dan Intervensi Kelas Nyata:** Sebagian besar riset "
        "KT hanya menguji akurasi pada log luring tanpa kontrol desain kelas nyata (Shukla et al., "
        "2026; Wang et al., 2024, 2026; Zhao et al., 2026), dan tutor LLM sering langsung "
        "memberi jawaban akhir sehingga merusak pergulatan kognitif produktif "
        "(*productive struggle*) siswa (Wang et al., 2026).",
    )
    doc.delete_para(P(136, "Mayoritas studi KT"))
    rewrite_md(
        doc,
        P(137, "Menghadapi ketiga"),
        "Menjawab ketiga celah tersebut, penelitian ini menggeser kebutuhan data dari korpus "
        "perilaku siswa ke korpus konten kurikulum melalui sistem **LogiTrace** "
        "(*Training-Free Knowledge Tracing*). LogiTrace memadukan *Retrieval-Augmented Generation* "
        "(RAG) berbasis BM25 dan LLM terbekukan (DeepSeek) pada pipeline pra-kelas untuk "
        "pelabelan semantik ganda dan penyusunan petunjuk Sokratik (*Guiding, Not Solving*; mode "
        "*pregenerated* luring di kelas), dengan aturan pembaruan penguasaan deterministik yang "
        "transparan (< 1 ms). Secara instruksional, LogiTrace diorkestrasikan melalui "
        "*blended learning* tipe *Station Rotation* satu ruangan dengan strategi "
        "*Device-Purpose Split*: separuh kelas mengerjakan kuis adaptif mandiri di ponsel pribadi "
        "bersama bimbingan guru bergerak (*roving teacher*), sementara separuh lainnya berpraktik "
        "fisik di lab dengan rasio ideal 1 PC : 1 siswa tanpa waktu transisi antar-ruangan "
        "(*zero transit loss*).",
    )
    doc.delete_para(P(138, "Agar sistem perangkat lunak"))
    rewrite_md(
        doc,
        P(139, "Berdasarkan latar belakang masalah"),
        "Berdasarkan landasan tersebut, penelitian pengembangan (*Research and Development*) ini berjudul:",
    )
    doc.rewrite(
        P(140, "Pengembangan Web Evaluasi"),
        '"Pengembangan Sistem Evaluasi Formatif Adaptif Berbasis Knowledge Tracing Tanpa-Latih dan '
        'RAG dalam Pembelajaran Station Rotation untuk Meningkatkan Penalaran Troubleshooting '
        'Layanan VoIP Siswa SMK"',
    )

    # §1.2 - §1.3 clean raw TeX & align 4 baselines + E3 metrics
    doc.replace(P(145, "Cohen's"), r"\kappa", "κ")
    rewrite_md(
        doc,
        P(146, "3. Bagaimana akurasi"),
        "3. Bagaimana akurasi prediksi status penguasaan konsep sistem LogiTrace pada fase "
        "pasca-kalibrasi apabila dibandingkan secara empiris terhadap empat model pembanding "
        "tanpa pelatihan (*base rate*, *running accuracy*, *difficulty-only model*, dan *BKT "
        "prior standar*)?",
    )
    rewrite_md(
        doc,
        P(153, "3. Mengukur dan membuktikan"),
        "3. Mengukur dan membuktikan akurasi prediktif sistem LogiTrace pasca-kalibrasi "
        "secara ketat terhadap empat model *baseline* tanpa pelatihan (tiga pembanding "
        "non-KT dan *BKT prior standar*) menggunakan metrik akurasi, *Brier score*, AUC, uji "
        "berpasangan level siswa, *cluster bootstrap*, serta McNemar pelengkap.",
    )

    # §1.4 Manfaat Penelitian (streamlined)
    doc.delete_para(P(157, "Adapun manfaat teoretis"))
    rewrite_md(
        doc,
        P(158, "1. Manfaat Teoretis"),
        "1. **Manfaat Teoretis:** Membuktikan kelayakan *Training-Free Knowledge Tracing* pada "
        "domain kejuruan tanpa korpus perilaku besar serta menyumbangkan pemetaan ganda "
        "*Knowledge Component* (KC) × indikator kompetensi, level kognitif Bloom revisi, dan "
        "fase *troubleshooting* Jonassen pada layanan VoIP.",
    )
    doc.delete_para(P(159, "Memberikan bukti empiris"))
    rewrite_md(
        doc,
        P(160, "2. Manfaat Praktis bagi Sekolah"),
        "2. **Manfaat Praktis bagi Sekolah dan Guru:** Mengatasi rasio lab 1 PC : 2 siswa menjadi "
        "1:1 melalui *Device-Purpose Split* tanpa pengadaan perangkat baru, serta membekali guru "
        "dengan dasbor orkestrasi kelas *real-time* untuk bimbingan diagnostik terarah.",
    )
    doc.delete_para(P(161, "Menyediakan solusi manajerial"))
    rewrite_md(
        doc,
        P(162, "3. Manfaat Praktis bagi Siswa"),
        "3. **Manfaat Praktis bagi Siswa:** Menyediakan latihan adaptif sesuai ZPD, bantuan "
        "Sokratik bertahap tanpa membocorkan jawaban, dan kesempatan penuh mengoperasikan PC "
        "saat praktikum mandiri.",
    )
    doc.delete_para(P(163, "Memberikan pengalaman evaluasi"))

    # §1.5 Struktur Organisasi (streamlined)
    doc.delete_para(P(166, "Sistematika penulisan"))
    rewrite_md(
        doc,
        P(167, "BAB I Pendahuluan"),
        "• **BAB I Pendahuluan:** Latar belakang empiris SMKN 4 Bandung dan 3 celah SLR, rumusan "
        "masalah, tujuan, manfaat, serta struktur penulisan.",
    )
    rewrite_md(
        doc,
        P(168, "BAB II Tinjauan Pustaka"),
        "• **BAB II Tinjauan Pustaka:** Landasan evaluasi formatif dan ZPD, pergeseran dari BKT/DKT "
        "ke *Training-Free RAG-KT*, arsitektur L1–L3, *Station Rotation*, penalaran "
        "*troubleshooting* Jonassen, materi layanan VoIP (TP 2.3), landasan metodologis, matriks "
        "21 studi SLR, dan kerangka berpikir.",
    )
    rewrite_md(
        doc,
        P(169, "BAB III Metodologi Penelitian"),
        "• **BAB III Metodologi Penelitian:** Prosedur R&D ADDIE, desain pra-eksperimen satu "
        "kelompok (tes A/B dan kontrol NEDV), sensus 39 siswa XI TKJ 1, instrumen tes/non-tes, "
        "jalur evaluasi E1–E6, etika data, keterbatasan, dan jadwal 14 minggu.",
    )
    rewrite_md(
        doc,
        P(170, "BAB IV Hasil Penelitian"),
        "• **BAB IV Hasil Penelitian dan Pembahasan:** Hasil perancangan sistem, validasi ahli & "
        "telaah guru (E1–E2), akurasi prediksi vs 4 *baseline* (E3), reproduktifitas RAG (E4), "
        "kepraktisan SUS (E5), dan dampak *Logical Thinking* serta dosis-respons (E6).",
    )
    rewrite_md(
        doc,
        P(171, "BAB V Kesimpulan"),
        "• **BAB V Kesimpulan, Implikasi, dan Rekomendasi:** Simpulan, implikasi "
        "pedagogis-teknologis, keterbatasan, dan saran riset lanjutan.",
    )

    # =========================================================================
    # 5. BAB II TINJAUAN PUSTAKA
    # =========================================================================
    # §2.1 Tabel 2.1 clean (\kappa)
    doc.replace(P(208, r"\kappa"), r"\kappa", "κ")

    # §2.3.1
    rewrite_md(
        doc,
        P(225, "Knowledge Tracing (KT) adalah"),
        "*Knowledge Tracing* (KT) memetakan status penguasaan pengetahuan siswa secara sekuensial "
        "dari riwayat interaksi soal X = (x₁, x₂, …, xₜ) untuk memprediksi peluang keberhasilan "
        "pada butir berikutnya xₜ₊₁ (Corbett & Anderson, 1994; Abdelrahman et al., 2023). "
        "Pendekatan klasik *Bayesian Knowledge Tracing* (BKT) memakai *Hidden Markov Model* "
        "dengan asumsi independensi keterampilan yang kaku, sedangkan *Deep Knowledge Tracing* "
        "(DKT) berbasis jaringan *LSTM* menuntut ratusan ribu interaksi (Piech et al., 2015; "
        "Shen et al., 2024). Pada skala satu kelas kejuruan (39 siswa), melatih DKT memicu "
        "*overfitting* parah dan gagal memprediksi penalaran langka (F₁ = 0,0; Nkambou et al., "
        "2023), sedangkan transfer generatif seperti CLST pada 8 siswa baru mencapai AUC "
        "0,635–0,689 dan tetap menuntut *fine-tuning* LoRA (Jung et al., 2025).",
    )
    doc.delete_para(P(226, "Pendekatan klasik Bayesian"))
    doc.delete_para(P(227, "Sebagaimana dibuktikan dalam temuan SLR"))

    # §2.3.2 (Klarifikasi Ontologis — replaces vector claim with BM25 + frozen LLM)
    rewrite_md(
        doc,
        P(229, "Guna membangun landasan"),
        "Secara ontologis, LogiTrace memiliki dua pembeda mendasar dibandingkan model KT konvensional:",
    )
    rewrite_md(
        doc,
        P(230, "1. Bukan Estimasi"),
        "1. **Aturan Heuristik Deterministik (Bukan Variabel Laten Neural):** BKT dan DKT "
        "mengestimasi variabel laten tersembunyi melalui *Expectation-Maximization* atau "
        "*backpropagation* dari ribuan sekuens perilaku (Corbett & Anderson, 1994; Piech et al., "
        "2015; Abdelrahman et al., 2023). Sebaliknya, Lapisan 3 (L3) LogiTrace memperbarui "
        "status penguasaan *m*_s,k ∈ [0,02; 0,98] secara deterministik berdasarkan tingkat "
        "kesulitan (*d*) dan kemandirian respons (*h*), sehingga terbebas dari gagal konvergensi, "
        "dieksekusi < 1 ms, transparan untuk diaudit (*white-box*), dan mudah disesuaikan saat "
        "materi berubah.",
    )
    doc.delete_para(P(231, "Dalam literatur klasik"))
    rewrite_md(
        doc,
        P(232, "2. Kekuatan Teoretis"),
        "2. **Representasi Semantik Berbasis Konten Kurikulum (RAG):** Kekakuan psikometrik "
        "statis dihindari dengan memindahkan representasi kognitif ke basis pengetahuan L1 dan "
        "indeks leksikal BM25 + LLM terbekukan (*frozen LLM*) di L2. Kecerdasan sistem berakar "
        "pada pemahaman konten kurikulum (pemetaan ganda KC × indikator × level kognitif serta "
        "petunjuk Sokratik), bukan hafalan statistik pola jawaban siswa.",
    )
    doc.delete_para(P(233, "Meskipun mesin runtime"))
    doc.delete_para(P(234, "3. Justifikasi Ilmiah"))
    doc.delete_para(P(235, "Penggunaan aturan pembaruan"))

    # §2.4.1 (C1-C5 fix & clean math formatting in P0243)
    rewrite_md(
        doc,
        P(243, "2. Graf Prasyarat Terarah"),
        "2. **Graf Prasyarat Terarah (Prerequisite DAG):** Menetapkan urutan dependensi logis "
        "antar-konsep. Aturan pemakaian sistem: suatu butir soal hanya dapat disajikan kepada "
        "siswa apabila **seluruh KC prasyaratnya telah mencapai estimasi penguasaan *m* ≥ 0,60** "
        "(disertai **histeresis lantai 0,50** pasca-pembukaan agar peluruhan mingguan 7 hari tidak "
        "mengunci ulang gerbang). Mekanisme ini mengadopsi prinsip optimasi penguasaan materi "
        "(*mastery learning*) dari Xia et al. (2026) guna mencegah latihan berlebih "
        "(*over-practice*).",
    )
    rewrite_md(
        doc,
        P(244, "3. Kisi-kisi Indikator"),
        "3. **Kisi-kisi Indikator dan Level Kognitif:** Setiap indikator dipetakan ke level "
        "kognitif Taksonomi Bloom revisi (C1–C5; Anderson & Krathwohl, 2001) dan fase "
        "*troubleshooting* Jonassen dan Hung (2006). Pemetaan ini menggunakan fase "
        "*troubleshooting* Jonassen alih-alih dimensi *Test of Logical Thinking* (TOLT), karena "
        "butir TOLT berbasis penalaran matematis-sains yang kurang sesuai dengan konteks "
        "konfigurasi layanan jaringan.",
    )

    # §2.4.2 (Lewis et al. 2020, BM25 order first, remove pgvector/FAISS)
    rewrite_md(
        doc,
        P(247, "Mengadopsi temuan Yang et al."),
        "Mengadopsi paradigma *Retrieval-Augmented Generation* (Lewis et al., 2020) dan "
        "pemisahan kesulitan teks soal dari kesulitan konsep (Yang et al., 2025), setiap butir "
        "dalam bank soal (108 butir; 4 butir per indikator) diproses di muka melalui tiga langkah:",
    )
    rewrite_md(
        doc,
        P(248, "Pelabelan Semantik Otomatis"),
        "• **Pengindeksan Basis Pengetahuan (BM25):** Seluruh 96 potongan basis pengetahuan L1 "
        "(KC, indikator, miskonsepsi, kartu gejala, skenario gangguan, dan langkah jobsheet) "
        "diindeks memakai BM25 (Robertson & Zaragoza, 2009) secara luring dan deterministik tanpa "
        "basis data vektor maupun layanan *embedding*.",
    )
    rewrite_md(
        doc,
        P(249, "Pengindeksan dan Pencarian"),
        "• **Pelabelan Semantik Otomatis:** LLM (DeepSeek) pada pipeline RAG di muka membaca teks "
        "butir bersama konteks hasil retrieval BM25 (tanpa opsi, kunci jawaban, maupun data siswa), "
        "lalu menghasilkan JSON terstruktur berisi `kc_utama`, `kc_sekunder`, `indikator_id`, "
        "`level_bloom`, `fase_jonassen`, tingkat kesulitan (1 = mudah, 2 = sedang, 3 = sulit), "
        "alasan ringkas, dan keyakinan (0,0–1,0).",
    )
    rewrite_md(
        doc,
        P(250, "Kendali Mutu"),
        "• **Kendali Mutu & Jejak Audit:** Hasil `labels_rag_voip.json` menyimpan daftar sumber "
        "retrieval, model, waktu, dan hash prompt untuk dibandingkan terhadap konsensus panel "
        "ahli (Jalur E1). Status validasi butir (`label_status`) diperbarui menjadi "
        "`divalidasi_pakar` setelah lolos telaah pakar (Aiken's V ≥ 0,70).",
    )

    # §2.4.3 C & D: keep math paras P0253..P0297 untouched! Clean raw TeX & sync cross-session/ZPD
    rewrite_md(
        doc,
        P(292, "1. Belum pernah dijawab"),
        "1. Belum pernah dijawab oleh siswa pada seluruh sesi sebelumnya maupun sesi berjalan "
        "(deduplikasi lintas sesi);",
    )
    rewrite_md(
        doc,
        P(294, "3. Nilai estimasi peluang benar"),
        "3. Nilai estimasi peluang benar *p̂* berada dalam **pita sasaran optimal 0,60 ≤ *p̂* ≤ 0,85**.",
    )
    doc.delete_para(P(295, "0{,}60"))
    rewrite_md(
        doc,
        P(298, "Pita sasaran 0,60"),
        "Pita sasaran 0,60–0,85 dengan nilai tengah 0,72 dipilih karena memberikan tantangan "
        "instruksional optimal di mana siswa tidak merasa frustrasi (probabilitas *< 0,60*) dan "
        "tidak mengalami kebosanan (probabilitas *> 0,85*). Perlu dicatat bahwa pada awal sesi "
        "(*m₀* = 0,25), peluang sukses maksimum pada butir mudah (*d* = 1) adalah *p̂* = 0,4505 "
        "(pita *p̂* ≥ 0,60 baru dicapai saat *m* ≥ 0,3788). Apabila pita ketat [0,60; 0,85] kosong "
        "atau seluruh kandidat terbuka yang syarat prasyaratnya terpenuhi telah habis terjawab "
        "sementara induk masih < 0,60, `ZPDSelector` beralih ke **mode relaksasi terkendali** "
        "(`allow_relaxation = True`) serta **relaksasi penghalang progresif** yang hanya membuka "
        "lapisan KC terdekat dengan `(jumlah induk belum terpenuhi, kedalaman topologis DAG)` "
        "terkecil sehingga siswa tidak melompat prematur ke KC puncak `VOIP_TROUBLESHOOT`; rasio "
        "aktivasi relaksasi ini dicatat sebagai indikator *treatment fidelity* (§3.5.7).",
    )
    rewrite_md(
        doc,
        P(300, "Untuk mengatasi permasalahan"),
        "Untuk mengatasi permasalahan ketiadaan riwayat belajar pada awal keikutsertaan siswa "
        "(*cold-start*), pada **satu fase kalibrasi awal lintas sesi**:",
    )
    doc.replace(P(301, "m_k"), "m_k = 0,25", "mₖ = 0,25")
    rewrite_md(
        doc,
        P(302, "2. Siswa secara terstandar"),
        "2. Siswa secara terstandar mengerjakan **6 butir soal kalibrasi** (2 mudah, 2 sedang, "
        "2 sulit) yang mencakup minimal 4 KC materi pertemuan pertama, termasuk akar DAG "
        "(`VOIP_CONCEPT`). Kalibrasi ini dijalankan **hanya sekali per siswa** secara kumulatif "
        "(bila belum genap 6 butir pada Sesi 1, sisanya dituntaskan di awal Sesi 2; pertemuan "
        "berikutnya langsung masuk ke mode adaptif ZPD tanpa kalibrasi ulang dan tanpa pengulangan "
        "butir).",
    )
    rewrite_md(
        doc,
        P(304, "4. Mulai butir ke-7"),
        "4. Setelah genap 6 butir kalibrasi, sistem beroperasi dalam mode adaptif penuh. Seluruh "
        "interaksi berlabel `is_calibration = true` secara ketat dikeluarkan dari evaluasi "
        "akurasi prediksi model guna menghindari bias evaluasi.",
    )

    # §2.4.3 E
    rewrite_md(
        doc,
        P(306, "1. Penanda tebakan cepat"),
        "1. **Penanda Tebakan Cepat (*Response-Time Effort*):** Jawaban yang masuk lebih cepat dari "
        "30% perkiraan waktu baca (200 kata/menit, dibatasi 3–10 detik per butir dari panjang teks "
        "soal dan opsi) ditandai sebagai tebakan cepat oleh server (Wise & Kong, 2005). Tebakan "
        "cepat tetap dicatat, tidak mengubah *m*, dan ditampilkan pada dasbor guru.",
    )
    rewrite_md(
        doc,
        P(307, "2. Pencatatan keluar aplikasi"),
        "2. **Pencatatan Keluar Aplikasi:** Halaman soal mencatat waktu dan durasi perpindahan "
        "tab/aplikasi (tanpa merekam aktivitas luar LogiTrace, dan diberitahukan kepada siswa) "
        "sebagai indikator kualitas data di dasbor guru tanpa mengubah *m*.",
    )

    # §2.4.3 F + TBL02 (Tabel 2.3) + fold Defense-in-Depth 5 lapis
    rewrite_md(
        doc,
        P(308, "F. Tiga Pemicu Agen RAG Tetap"),
        "F. Tiga Pemicu Layanan RAG dan Pengamanan 5 Lapis",
        base_bold=True,
    )
    rewrite_md(
        doc,
        P(309, "Agen RAG dioperasikan"),
        "Layanan RAG dan orkestrasi kelas beroperasi pada tiga fungsi terikat (*fixed triggers*, "
        "Tabel 2.3), dilengkapi pengamanan berlapis (*Defense-in-Depth*): (1) **`PIIScrubber` "
        "pra-kirim** menyensor pola data sensitif sebelum payload keluar; (2) **kredensial sisi "
        "server (`.env`) & transport terpisah**—HTTPS (TLS) untuk panggilan keluar ke DeepSeek saat "
        "pembangkitan di muka, dan AP lokal luring tanpa internet untuk ponsel siswa di kelas; "
        "(3) **batas waktu ketat (SLA)** 3,0 detik untuk T2 serta 5,0 detik untuk T3 dengan "
        "fallback deterministik lokal; (4) **`AnswerLeakageGuard` & anti-XSS (`html.escape`)** "
        "memverifikasi panjang ≤ 60 kata serta ketiadaan kebocoran kata kunci, teks opsi "
        "(≥ 4 karakter), maupun akronim alfabetis 3 karakter (`SIP`, `RTP`, `NAT`, `BYE`); "
        "dan (5) **mode "
        "*pregenerated* luring (< 50 ms)** yang menyajikan 324 petunjuk terkurasi guru langsung "
        "dari berkas lokal (mode *live* nonaktif di kelas).",
    )
    rewrite_md(
        doc,
        P(310, "Tabel 2.3"),
        "**Tabel 2.3** Spesifikasi Tiga Fungsi Layanan RAG dan Orkestrasi Sistem LogiTrace",
    )
    # Rewrite TBL02 rows
    t2 = tbls[2]
    t2_rows = [
        ["Fungsi / Pemicu", "Kondisi Pemicu", "Konteks Retrieval / Masukan", "Aksi dan Batasan Keluaran (*Guardrail*)"],
        [
            "**T1 — Pelabelan Butir (Pra-Kelas)**",
            "Dijalankan di muka pada bank butir (atau saat guru menambah butir baru berkeyakinan < 0,60).",
            "Potongan basis pengetahuan L1 (9 KC, 27 indikator, miskonsepsi, kartu gejala, dan jobsheet) via BM25.",
            "Menghasilkan JSON usulan KC, indikator, level Bloom, fase Jonassen, dan kesulitan via pipeline RAG DeepSeek untuk pembandingan pakar.",
        ],
        [
            "**T2 — Bantuan Sokratik**",
            'Siswa klik "Petunjuk" ATAU salah 2× berturut-turut pada KC yang sama.',
            "Di muka: KB hasil BM25. Saat kelas: berkas petunjuk `pregenerated` terkurasi (< 50 ms).",
            "Prinsip *Guiding, Not Solving* (Wang et al., 2026): petunjuk Sokratik level 1–3, ≤ 60 kata, lolos *leakage guard*; mode *live* nonaktif di kelas.",
        ],
        [
            "**T3 — Ringkasan Sesi & Orkestrasi Guru**",
            "Akhir sesi pembelajaran (ringkasan sesi) dan pembaruan WebSocket saat guru memantau dasbor.",
            "Matriks agregat 9 KC, log interaksi sesi, serta kartu prioritas **Top-3 Stuck Students**.",
            "Ringkasan naratif sesi & rekomendasi *peer tutoring* (1–2 *mentee* per tutor) via LLM atau `deterministic_t3_engine` luring, plus kartu *Top-3 Stuck Students* berbasis aturan.",
        ],
    ]
    for ri, tr in enumerate(t2.findall(q("tr"))):
        for ci, tc in enumerate(tr.findall(q("tc"))):
            rewrite_md(doc, tc.findall(q("p"))[0], t2_rows[ri][ci], base_bold=(ri == 0))

    for idx in range(328, 334):
        doc.delete_para(P(idx))

    # §2.5.2 (Sintaks Station Rotation & TBL03 Tabel 2.4)
    rewrite_md(
        doc,
        P(340, "Di dalam laboratorium komputer"),
        "Di dalam laboratorium komputer, ruang belajar ditata ke dalam **dua zona terpadu** yang "
        "menjalankan tiga fungsi stasiun secara simultan (Tabel 2.4). Peran guru bergerak "
        "(*roving teacher*) di Zona B menghilangkan stigma pemisahan siswa ke meja remedial "
        "khusus sekaligus mencegah friksi logistik perpindahan tempat duduk.",
    )
    t3 = tbls[3]
    t3_rows = [
        None,  # keep header row as-is
        [
            "**Zona A: Praktik Lab Mandiri**",
            "Meja komputer lab; 20 PC (rasio 1 PC : 1 siswa), IP phone, ATA, & VM Asterisk.",
            "Praktik konfigurasi VoIP sesuai titik cek dan memverifikasi panggilan dua arah.",
            "Guru memantau sepintas (*single-glance supervision*); siswa menguji hipotesis yang dilatih di Zona B.",
        ],
        [
            "**Zona B1: Evaluasi Adaptif Mandiri**",
            "Meja non-PC; *smartphone* pribadi terhubung ke Web LogiTrace.",
            "Mengerjakan kuis adaptif pada pita ZPD, menerima umpan balik, & mengakses petunjuk Sokratik.",
            "LogiTrace memilih butir pada pita *0,60 ≤ p̂ ≤ 0,85*, memperbarui *m*, dan menyajikan petunjuk T2 (*pregenerated*).",
        ],
        [
            "**Zona B2: Bimbingan Terarah Guru**",
            "Terintegrasi di Zona B; dasbor guru *real-time* (WebSocket).",
            "Mendiskusikan miskonsepsi secara privat bersama guru di meja masing-masing.",
            "Guru bergerak (*roving teacher*) mendatangi siswa prioritas (*Top-3 Stuck Students*) dengan *stealth targeted scaffolding*.",
        ],
    ]
    for ri, tr in enumerate(t3.findall(q("tr"))):
        if ri == 0:
            continue
        for ci, tc in enumerate(tr.findall(q("tc"))):
            rewrite_md(doc, tc.findall(q("p"))[0], t3_rows[ri][ci])

    for idx in range(359, 362):
        doc.delete_para(P(idx))
    rewrite_md(
        doc,
        P(362, "Alokasi waktu per sesi"),
        "Alokasi waktu per pertemuan (3 JP / ±135 menit) dibagi menjadi:",
    )
    rewrite_md(
        doc,
        P(363, "1. Fase Pembuka"),
        "1. **Fase Pembuka (10 Menit):** Apersepsi dan titik cek praktik. Pertemuan pertama "
        "mencontohkan tangga bantuan dan melaksanakan *pre-test* Bentuk A (30–40 menit sesuai "
        "kesepakatan guru); pertemuan terakhir ditutup *post-test* Bentuk B, pengisian ulang "
        "butir ke-3 angket, dan SUS.",
    )
    rewrite_md(
        doc,
        P(364, "2. Fase Rotasi"),
        "2. **Fase Rotasi (2 × 50 Menit + transisi 1–2 menit):** Kelas dibagi tetap menjadi "
        "Kelompok A (20 siswa) dan Kelompok B (19 siswa) yang berotasi satu kali di ruangan yang "
        "sama (*zero transit loss*) dengan urutan bergantian antarpertemuan. Di Zona B, siswa "
        "mengerjakan 8–12 butir adaptif (±20 menit), menganotasi potongan konfigurasi keliru, "
        "serta mengikuti tangga bantuan bertingkat (kartu gejala → petunjuk LogiTrace/rujukan → "
        "teman → guru dengan slip bantuan).",
    )
    rewrite_md(
        doc,
        P(365, "Putaran 1"),
        "3. **Fase Refleksi & Penutup (20 Menit):** Ulasan kelas berbasis ringkasan sesi otomatis "
        "dan rekomendasi *peer tutoring* dari layanan T3.",
    )
    # Give P365 the same indent as P363/P364 (outer numbered item 1,2,3 instead of inner ▪)
    p365_ind = P(365).find(q("pPr")).find(q("ind"))
    p363_ind = P(363).find(q("pPr")).find(q("ind"))
    if p365_ind is not None and p363_ind is not None:
        p365_ind.set(q("left"), p363_ind.get(q("left")))
        p365_ind.set(q("hanging"), p363_ind.get(q("hanging")))
    for idx in range(366, 370):
        doc.delete_para(P(idx))

    # §2.5.3 Device-Purpose Split
    rewrite_md(
        doc,
        P(371, "Hambatan fasilitas laboratorium"),
        "Strategi *Device-Purpose Split* memisahkan peran perangkat agar hambatan rasio lab 1:2 "
        "teratasi secara sistemik: ponsel pribadi di Zona B menjamin jejak data kognitif murni "
        "individual (*pure individual cognitive trace*), sedangkan pembagian 50% rombel di Zona A "
        "menyediakan rasio **1 PC : 1 Siswa**. Perbaikan rasio 1:1 ini bukan variabel perancu "
        "eksternal, melainkan rekayasa desain instruksional (*deliberate instructional design*) "
        "inti dari model *Station Rotation*.",
    )
    for idx in (372, 373, 374):
        doc.delete_para(P(idx))

    # §2.6.2 Jonassen & Hung
    rewrite_md(
        doc,
        P(380, "Dalam konteks pendidikan kejuruan"),
        "Dalam pendidikan kejuruan teknologi komputer, kemampuan berpikir logis kurang tepat "
        "diukur memakai instrumen sains abstrak seperti *Test of Logical Thinking* (TOLT) "
        "Piagetian (Tobin & Capie, 1981). Jonassen (2006) serta Jonassen dan Hung (2006) "
        "menegaskan bahwa manifestasi paling autentik dari berpikir logis di ranah teknologi "
        "adalah **penalaran *troubleshooting*** berbasis model mental kausal. Dari tiga kelompok "
        "komponen arsitektur mereka (*system knowledge*, *cognitive processes*, dan "
        "*problem characteristics*), penelitian ini mengukur **Kelompok 2 (Lima Fase Kognitif "
        "Troubleshooting)**: (1) *Symptom Recognition*, (2) *Problem Space Construction*, "
        "(3) *Fault Hypothesis Generation*, (4) *Hypothesis Testing & Evaluation*, serta "
        "(5) *Corrective Action & Verification*.",
    )
    for idx in range(381, 387):
        doc.delete_para(P(idx))

    # §2.7.1 Kedudukan Kurikuler
    rewrite_md(
        doc,
        P(418, "Domain pengetahuan dalam penelitian ini"),
        "Domain pengetahuan penelitian ini merujuk elemen **Teknologi Jaringan Kabel dan Nirkabel** "
        "Fase F Konsentrasi Keahlian TKJ berdasarkan Keputusan Kepala BSKAP Nomor 033/H/KR/2022, "
        "yang mencakup instalasi/perawatan jaringan kabel-nirkabel (**TP 2.1–2.2**), layanan "
        "*Voice over IP* (**TP 2.3**), serta jaringan dan perbaikan fiber optik (**TP 2.4–2.5**). "
        "Dalam 4–5 pertemuan (@ 3 JP), cakupan materi dibagi dua:",
    )
    for idx in range(419, 427):
        doc.delete_para(P(idx))
    rewrite_md(
        doc,
        P(427, "1. Materi Target Intervensi"),
        "1. **Materi Target Intervensi (TP 2.3 — Layanan VoIP):** Diturunkan menjadi enam "
        "sub-tujuan (**TP 2.3.1–2.3.2**: konsep, protokol pensinyalan SIP/SCCP, simulasi Cisco "
        "Packet Tracer; **TP 2.3.3–2.3.5**: penyiapan server Asterisk, extension/dial plan, "
        "registrasi klien hingga panggilan dua arah; **TP 2.3.6**: diagnosis gangguan berlapis "
        "dan verifikasi). TP 2.1 dan TP 2.2 yang sudah dipelajari pada semester ganjil berfungsi "
        "sebagai kompetensi prasyarat.",
    )
    for idx in (428, 429, 430):
        doc.delete_para(P(idx))
    rewrite_md(
        doc,
        P(431, "2. Materi Kontrol"),
        "2. **Materi Kontrol *Non-Equivalent Dependent Variable* (NEDV):** Diambil dari **TP 2.4 "
        "& TP 2.5** (Jaringan dan Perbaikan Fiber Optik, 4 butir kontrol) yang sengaja tidak "
        "diajarkan hingga *post-test* selesai untuk mengendalikan ancaman efek tes dan kematangan alami.",
    )
    for idx in (432, 433, 434):
        doc.delete_para(P(idx))

    # §2.8 Kajian Metodologis (2.8.1–2.8.7 streamlined)
    rewrite_md(
        doc,
        P(450, "Penelitian ini merupakan penelitian pengembangan"),
        "Penelitian ini merupakan penelitian pengembangan (*Research and Development* / R&D) "
        "pendidikan (Borg & Gall, 1983; Richey & Klein, 2007). Mengacu pada Judijanto et al. "
        "(2024), alur penelitian memadukan tahapan umum R&D dengan tahapan khusus pengembangan "
        "produk menggunakan model **ADDIE** (*Analysis, Design, Development, Implementation, "
        "Evaluation*; Branch, 2009) agar konstruksi perangkat lunak dan desain pembelajaran "
        "terintegrasi secara iteratif.",
    )
    rewrite_md(
        doc,
        P(451, "2.8.2"),
        "2.8.2 Arsitektur Perangkat Lunak Web Ringan dan Kedaulatan Data Lokal",
        base_bold=True,
    )
    rewrite_md(
        doc,
        P(452, "Pengembangan perangkat lunak"),
        "Sistem dibangun menggunakan tumpukan web ringan (*HTML/JavaScript* dengan *Tailwind CSS* "
        "responsif *mobile-first*, *backend* asinkron *FastAPI*, serta basis data lokal *SQLite* "
        "mode WAL berintegritas *append-only*). Pemrosesan LLM (DeepSeek) pada pipeline RAG di "
        "muka dipisahkan sepenuhnya dari penyimpanan data siswa luring agar kelas tetap berjalan "
        "mandiri tanpa internet melalui mode *pregenerated* (spesifikasi pengembangan dirinci "
        "pada §3.2.2 dan §3.4.4).",
    )
    p452_ind = P(452).find(q("pPr")).find(q("ind"))
    if p452_ind is None:
        ppr452 = P(452).find(q("pPr"))
        ind452 = etree.Element(q("ind"))
        ind452.set(q("firstLine"), "567")
        insert_ppr_el(ppr452, ind452)
    for idx in (453, 454, 455, 456):
        doc.delete_para(P(idx))

    # §2.8.3
    insert_md_after(
        doc,
        P(457, "2.8.3"),
        "Kualitas media dievaluasi menggunakan adaptasi **LORI 2.0** (Leacock & Nesbit, 2007) "
        "yang mencakup sembilan dimensi baku (kualitas konten, keselarasan tujuan, umpan balik dan "
        "adaptasi, motivasi, desain presentasi, kemudahan interaksi, aksesibilitas, penggunaan "
        "kembali, dan kepatuhan standar). Tingkat kepraktisan pengguna akhir diukur melalui "
        "**System Usability Scale (SUS)** 10 butir (Brooke, 1996) dan ditafsirkan menggunakan "
        "skala predikat serta penerimaan Bangor et al. (2008, 2009).",
        like=P(450),
    )
    doc.delete_para(P(458, "Learning Object Review Instrument"))
    doc.delete_para(P(459, "System Usability Scale"))

    # §2.8.4 (clean array formula & fold census)
    rewrite_md(
        doc,
        P(461, "Penelitian ini menerapkan desain"),
        "Penelitian ini menggunakan desain **Pra-Eksperimen *One-Group Pretest-Posttest Design*** "
        "(Sugiyono, 2019; Creswell, 2014; Shadish et al., 2002):",
    )
    doc.delete_para(P(462, "begin{array}"))
    doc.rewrite(P(463, "O_1"), "O₁  ──▶  X  ──▶  O₂")
    doc.delete_para(P(464, "end{array}"))
    rewrite_md(
        doc,
        P(465, "Di mana O_1"),
        "Dengan *O₁* sebagai *pre-test*, *X* sebagai perlakuan *Station Rotation* berbantuan "
        "LogiTrace, dan *O₂* sebagai *post-test* (*within-subjects*), setiap siswa menjadi kontrol "
        "bagi dirinya sendiri untuk mereduksi variansi antarsubjek. Pemilihan sekolah/kelas "
        "memakai *purposive sampling* atas rasio lab 1:2 dan rekomendasi guru, lalu melibatkan "
        "seluruh 39 siswa kelas XI TKJ 1 sebagai **sensus kelas** (*complete census*).",
    )
    doc.delete_para(P(466, "Penentuan subjek penelitian"))

    # §2.8.5
    rewrite_md(
        doc,
        P(468, "Pengukuran konstruk Logical Thinking"),
        "Pengukuran *Logical Thinking* memakai tes pilihan ganda dua tingkat (*two-tier "
        "multiple-choice*) berbasis lima fase *troubleshooting* Jonassen dan Hung (2006) dengan "
        "penskoran polikotomis tiga tingkat (0, 1, 2; Treagust, 1988; Azwar, 2012) guna "
        "memperluas varians dan menangkap penalaran kausal serta miskonsepsi. Validitas sebelum "
        "intervensi mengandalkan validitas isi melalui **Aiken's V** (Aiken, 1985), sedangkan "
        "analisis psikometrik empiris berpedoman pada Teori Tes Klasik (Crocker & Algina, 1986; "
        "Azwar, 2012): korelasi butir-total terkoreksi, reliabilitas **Cronbach's Alpha (α)** "
        "untuk skor polikotomis (Field, 2018), indeks kesukaran, daya pembeda kelompok "
        "atas–bawah (Ebel & Frisbie, 1991), serta efektivitas distraktor. Rincian operasional "
        "tes paralel A/B, kontrol NEDV, dan pembekuan aturan gugur butir dijelaskan pada §3.4.2–§3.4.3.",
    )
    for idx in range(469, 478):
        doc.delete_para(P(idx))

    # §2.8.6
    rewrite_md(
        doc,
        P(479, "Teknik pengumpulan data"),
        "Pengumpulan data memadukan observasi, wawancara, tes kognitif, dan angket (Sugiyono, "
        "2019). Instrumen validasi ahli memakai **Skala Likert 4 poin** (1 = Sangat Tidak Layak "
        "hingga 4 = Sangat Layak) untuk menghindari bias kecenderungan memusat (Likert, 1932).",
    )

    # §2.8.7
    rewrite_md(
        doc,
        P(481, "1. Normalized Gain"),
        "1. **Normalized Gain (*N-Gain*) & Ukuran Efek:** Dihitung memakai rumus Hake (1998, "
        "1999) *g* = (*S*_post − *S*_pre) / (*S*_maks − *S*_pre) (Tinggi *g* ≥ 0,70; Sedang "
        "0,30 ≤ *g* < 0,70; Rendah *g* < 0,30) baik pada tingkat agregat maupun individual "
        "(dengan pengecualian aman serta pelaporan bila terdapat kasus *ceiling* *S*_pre = "
        "*S*_maks), dilengkapi ukuran efek berpasangan *Cohen's* *d*_z.",
    )
    doc.delete_para(P(482, "frac"))
    doc.delete_para(P(483, "Kategori: Tinggi"))
    rewrite_md(
        doc,
        P(484, "2. Uji Prasyarat"),
        "2. **Uji Prasyarat & Uji Beda:** Normalitas selisih skor diuji dengan **Shapiro-Wilk** "
        "(Shapiro & Wilk, 1965; Razali & Wah, 2011; unggul untuk *N* ≤ 50); perbandingan "
        "*pre–post* diuji memakai **Paired Sample t-Test** atau **Wilcoxon Signed-Rank Test** "
        "(Siegel, 1956) pada α = 0,05.",
    )
    doc.delete_para(P(485, "3. Uji Hipotesis"))
    rewrite_md(
        doc,
        P(486, "4. Uji Keseimbangan"),
        "3. **Keseimbangan Antar-Dimensi:** Karena kelima fase diukur pada subjek yang sama "
        "(*within-subjects*), digunakan **One-Way Repeated Measures ANOVA** atas **proporsi "
        "gain terstandar per fase (Δ% = (*S*_post − *S*_pre) / *S*_maks,fase)** bersama uji "
        "sferisitas **Mauchly** dan koreksi **Greenhouse-Geisser / Huynh-Feldt** (atau **Uji "
        "Friedman** jika tidak normal) (Field, 2018; Girden, 1992; Siegel, 1956). Penggunaan "
        "proporsi gain menghindari pembagian nol (0/0) dan distorsi *negative N-Gain* pada "
        "sub-tes 3–4 butir, serta tetap adil bila ada butir gugur `KM-07`, dilengkapi analisis "
        "profil ukuran efek *d*_z agar terhindar dari *Accepting the Null Fallacy* (prosedur "
        "rinci pada §3.5.6).",
    )

    # §2.9 Tabel 2.6 + P0559-P0560
    doc.replace(P(499, "F_1 = 0,0"), "F_1 = 0,0", "F₁ = 0,0")
    doc.replace(
        P(501, "jaringan nirkabel"),
        "jaringan nirkabel.",
        "layanan VoIP (TKJ).",
    )
    rewrite_md(
        doc,
        P(513, "5 dimensi TOLT"),
        "Diterapkan pada *competitive programming*; belum dikontekstualisasikan untuk melacak "
        "5 fase penalaran *troubleshooting* Jonassen.",
    )
    doc.replace(P(559, r"$\times$"), r"$\times$", "×")
    rewrite_md(
        doc,
        P(560, "3. Pengukuran Batas Empiris"),
        "3. **Pengukuran Batas Empiris (Boundary Testing):** Melaporkan secara jujur batas-batas "
        "ketidakmampuan pendekatan tanpa-latih melalui perbandingan ketat terhadap empat model "
        "*baseline*.",
    )

    # §2.10 Kerangka Berpikir (replace ASCII TBL06 with structured table)
    rewrite_md(
        doc,
        P(563, "Kerangka berpikir penelitian"),
        "Kerangka berpikir penelitian berangkat dari kesenjangan evaluasi formatif statis serta "
        "rasio laboratorium 1:2 pada kelas XI TKJ 1, yang diatasi melalui ekosistem "
        "*Training-Free RAG-KT* dalam pembelajaran *Station Rotation* (Gambar 2.3).",
    )
    kb_rows = [
        ["Tahap Kerangka", "Inti Kondisi & Rancangan"],
        [
            "**1. Kondisi Awal**",
            "Evaluasi formatif kejuruan masih seragam dan non-diagnostik; keterbatasan lab (1 PC : 2 siswa) "
            "memicu pasangan dominan-pasif; DKT tidak layak dijalankan karena ketiadaan korpus perilaku masif; "
            "belum ada instrumen KT untuk penalaran *troubleshooting* jaringan SMK.",
        ],
        [
            "**2. Tindakan / Pengembangan (R&D)**",
            "**LogiTrace (3 Lapis):** L1 (9 KC, 27 indikator, DAG prasyarat, 96 potongan KB), L2 (BM25 + "
            "DeepSeek di muka untuk 108 label & 324 petunjuk *pregenerated*), L3 (pembaruan penguasaan "
            "deterministik < 1 ms, ZPD 0,60–0,85, 6 butir *cold-start*, & layanan T1–T3 berpenjaga). "
            "**Orkestrasi *Station Rotation*:** Zona A praktik 1 PC : 1 siswa & Zona B kuis adaptif via "
            "ponsel + *roving teacher* tanpa transisi antar-ruangan.",
        ],
        [
            "**3. Kondisi Akhir yang Diharapkan**",
            "Sistem valid (Aiken's V, Cohen's κ, LORI 2.0, ICC) & praktis (SUS ≥ 68); akurasi prediksi "
            "melampaui 4 *baseline* (termasuk BKT prior standar); peningkatan *Logical Thinking* dan pemetaan profil 5 fase "
            "Jonassen + dosis-respons terverifikasi pada kelas nyata.",
        ],
    ]
    new_kb_tbl = make_tracked_table(doc, tbls[8], [2200, 6097], kb_rows)
    tbls[6].addnext(new_kb_tbl)
    doc.delete_row(P(564))

    # =========================================================================
    # 6. BAB III METODOLOGI PENELITIAN
    # =========================================================================
    # §3.1
    rewrite_md(
        doc,
        P(569, "Penelitian ini merupakan"),
        "Penelitian ini merupakan penelitian pengembangan (*Research and Development* / R&D) "
        "pendidikan (Borg & Gall, 1983; Richey & Klein, 2007) untuk menghasilkan dan menguji "
        "kelayakan sistem web evaluasi formatif adaptif **LogiTrace** dalam pembelajaran "
        "*Station Rotation* guna meningkatkan *Logical Thinking* siswa SMK. Prosedur mengadopsi "
        "model instruksional **ADDIE** (*Analysis, Design, Development, Implementation, Evaluation*; "
        "Branch, 2009) yang dipadukan dengan tahapan umum penelitian R&D menurut Judijanto et al. "
        "(2024), sebagaimana dirinci pada §3.2.",
    )
    for idx in range(570, 576):
        doc.delete_para(P(idx))

    # §3.2.2 B.3
    rewrite_md(
        doc,
        P(588, "3. Perancangan Arsitektur L3"),
        "3. **Perancangan Arsitektur L3 (Mesin Runtime Deterministik & Layanan RAG):** Merancang "
        "mesin peluang benar, pembaruan penguasaan deterministik + peluruhan Ebbinghaus, seleksi "
        "butir ZPD (*0,60 ≤ p̂ ≤ 0,85*), kalibrasi *cold-start* 6 butir (*m₀* = 0,25), penjagaan "
        "kualitas respons (*response-time effort* & keluar aplikasi), serta layanan T1–T3 dan "
        "kartu *Top-3 Stuck Students* WebSocket sesuai spesifikasi §2.4.3.",
    )
    for idx in range(589, 595):
        doc.delete_para(P(idx))

    # §3.2.2 C (Progress Alignment per 13 Dec 2026)
    rewrite_md(
        doc,
        P(597, "1. Rekayasa Perangkat Lunak"),
        "1. **Rekayasa Perangkat Lunak *(Selesai per 13 Des 2026)*:** Mengembangkan antarmuka web "
        "responsif (bundel lokal 100% luring tanpa CDN eksternal), API backend (FastAPI), basis "
        "data SQLite (mode WAL), pipeline RAG di muka berbasis BM25 dan DeepSeek (`deepseek-chat`) "
        "dengan mode penyajian *pregenerated* (< 50 ms tanpa internet), pemeriksa kebocoran jawaban "
        "(`AnswerLeakageGuard`), sensor data pribadi pra-kirim (`PIIScrubber`), mode tes pre/post, "
        "halaman persetujuan partisipasi (KM-06), kuesioner SUS & angket 3 butir, 39 akun siswa "
        "beserta kartu login QR, pelacakan kalibrasi/deduplikasi lintas sesi, histeresis DAG "
        "mingguan serta penghalang progresif, simulasi *in-silico* pembanding BKT/Elo "
        "(`evals/simulate_l3_vs_baselines.py`), serta alat demo "
        "terisolasi (`demo_validator.db`). Sistem telah melewati **132 uji otomatis (`pytest`)** "
        "dan uji beban awal 39 siswa serentak dengan **0 galat** (*p95* kirim jawaban tes **0,07 detik**).",
    )
    rewrite_md(
        doc,
        P(598, "2. Konstruksi Bank Butir Soal"),
        "2. **Konstruksi Bank Butir Soal & Perangkat Pembelajaran *(Selesai disusun; menunggu telaah)*:** "
        "Menyusun bank butir soal adaptif sebanyak 108 butir kontekstual (4 butir per indikator; "
        "12 butir per KC dengan 4 mudah, 4 sedang, dan 4 sulit) mengadopsi paradigma "
        "*Automated Item Generation* (AIG) berbantuan model bahasa besar berbasis dokumen L1 "
        "(Liang et al., 2023; Zhang et al., 2025). Butir menyajikan situasi praktik (pesan galat, "
        "potongan konfigurasi, status klien), diperiksa otomatis lalu disunting peneliti. Selain "
        "itu telah disusun tes *troubleshooting* VoIP 20 butir dua tingkat paralel (Bentuk A dan "
        "B) beserta 4 butir kontrol NEDV, 324 petunjuk & 108 label RAG di muka, perangkat "
        "pembelajaran VoIP v2 (Modul Ajar v2, 7 perangkat cetak siswa `00`–`06`, dan 4 dek slide "
        "Media Ajar P1–P4), serta skrip analisis (`aiken_v.py`, `rekap_validasi_ahli.py`, "
        "`analisis_butir_prepost.py`, `evals/e2_hint_quality.py`, `evals/e3_predictive_accuracy.py`, "
        "`evals/e6_learning_impact.py`).",
    )
    rewrite_md(
        doc,
        P(599, "3. Validasi Ahli"),
        "3. **Validasi Ahli & Telaah Guru *(Sedang berjalan per 15 Des 2026)*:** Paket instrumen "
        "telaah dan validasi — meliputi lembar Aiken's V & kesetaraan A–B (`P1`–`P2`; 1 dosen "
        "ahli & 1 guru mitra), lembar validasi ahli media LORI 2.0 & ahli materi (`V1`–`V2`), "
        "lembar telaah 324 petunjuk RAG guru (`telaah_petunjuk_rag_voip.xlsx`), serta **subsampel "
        "54 petunjuk (`D1` dosen ahli)** — telah dikemas untuk dinilai oleh dosen ahli dan guru "
        "mitra guna merevisi butir (`V < 0,70`) serta melengkapi isian konfirmasi guru sebelum "
        "gladi laboratorium.",
    )

    # §3.2.2 D
    rewrite_md(
        doc,
        P(603, "3. Sesi Post-Test"),
        "3. **Sesi Post-Test & Pengisian SUS:** Pelaksanaan *post-test* kemampuan *Logical Thinking* "
        "(tes troubleshooting VoIP Bentuk B paralel untuk seluruh siswa, dilanjutkan pengisian "
        "ulang butir ke-3 angket singkat dan kuesioner *System Usability Scale* [SUS] di aplikasi).",
    )

    # §3.3.1 (merge 6 controls + unified dosage refs §3.5.6)
    rewrite_md(
        doc,
        P(613, "1. Dua Bentuk Tes Paralel"),
        "1. **Dua Bentuk Tes Paralel (Bentuk A & B):** Seluruh 39 siswa mengerjakan Bentuk A "
        "saat *pre-test* dan Bentuk B saat *post-test* secara tidak bersilang (KM-01) agar sampel "
        "analisis butir *pre-test* penuh (*n* = 39), dengan kesetaraan antarbentuk dikendalikan "
        "melalui kisi-kisi paralel dan telaah penelaah (Crocker & Algina, 1986; rincian di §3.4.2).",
    )
    doc.delete_para(P(614, "Instrumen pre-test"))
    rewrite_md(
        doc,
        P(615, "2. Penyisipan Butir"),
        "2. **Penyisipan Butir *Non-Equivalent Dependent Variable* (NEDV):** Disisipkan 4 butir "
        "kontrol dari TP 2.4–2.5 (Instalasi dan Perbaikan Fiber Optik) yang sengaja tidak "
        "diajarkan hingga *post-test* selesai (dikonfirmasi dengan guru) untuk memisahkan efek "
        "intervensi TP 2.3 dari efek latihan tes (*testing effect*) maupun kematangan (*maturation*).",
    )
    doc.delete_para(P(616, "Instrumen tes menyisipkan"))
    rewrite_md(
        doc,
        P(617, "3. Analisis Hubungan Dosis-Respons"),
        "3. **Analisis Hubungan Dosis-Respons (*Dosage-Response*):** Karena seluruh 39 siswa "
        "memperoleh fasilitas lab 1:1 dan bimbingan guru yang sama, kontribusi komponen digital "
        "LogiTrace diuji melalui hubungan paparan perilaku sah di Zona B (jumlah butir adaptif sah "
        "non-RTE, volume butir pada pita ZPD, frekuensi petunjuk Sokratik, serta proporsi usaha RTE) "
        "terhadap capaian *post-test* dengan mengontrol skor *pre-test* via korelasi parsial, tanpa "
        "memasukkan estimasi penguasaan akhir *m* sebagai variabel dosis (rincian di §3.5.6).",
    )
    doc.delete_para(P(618, "Untuk membedakan kontribusi"))
    rewrite_md(
        doc,
        P(619, "4. Penegasan Konstruk"),
        "4. **Penegasan Konstruk Penalaran *Troubleshooting*:** Tes mengukur penalaran diagnosis "
        "tertulis pada lima fase Jonassen, bukan keterampilan motorik kabel/perintah lab.",
    )
    doc.delete_para(P(620, "Instrumen tes troubleshooting"))
    rewrite_md(
        doc,
        P(621, "5. Pemberian Kode Anonim"),
        "5. **Kode Anonim Siswa:** Analisis memakai kode anonim (`std_01`–`std_39`) untuk "
        "menjaga objektivitas dan privasi.",
    )
    doc.delete_para(P(622, "Analisis data dilakukan"))
    rewrite_md(
        doc,
        P(623, "6. Indikator Kualitas Data Respons"),
        "6. **Indikator Kualitas Data Respons:** Proporsi respons berusaha (*response-time "
        "effort*; Wise & Kong, 2005) dan frekuensi keluar aplikasi dilaporkan per sesi; tebakan "
        "cepat dikecualikan dari evaluasi prediksi (E3), sedangkan penurunan keterlibatan "
        "antarpertemuan dibahas sebagai indikasi *novelty effect*.",
    )
    doc.delete_para(P(624, "Proporsi respons yang menunjukkan"))

    # §3.3.2 Power Analysis (explicit Fisher-z dosage sensitivity)
    rewrite_md(
        doc,
        P(629, "Berdasarkan kalkulasi kekuatan uji"),
        "Berdasarkan kalkulasi kekuatan uji (*power analysis*) untuk uji beda rata-rata "
        "berpasangan (*paired t-test*, dua arah) dengan ukuran sampel *n* = 39, taraf "
        "signifikansi α = 0,05, dan kekuatan statistik yang ditargetkan sebesar 1 − β = 0,80, "
        "ukuran efek minimal yang dapat dideteksi secara andal oleh penelitian ini adalah "
        "*d*_z ≈ 0,46. Untuk korelasi dosis-respons (*n* = 39, dua arah, α = 0,05), daya uji 80% "
        "baru tercapai pada *r* ≥ 0,436 (sedangkan ambang *r* = 0,35 memiliki daya uji ~59,2%). "
        "Peneliti mencantumkan batas sensitivitas statistik ini secara eksplisit agar pembaca "
        "mengetahui batas resolusi pengujian dan tidak mengklaim efek-efek kecil yang tidak "
        "terdeteksi.",
    )

    # §3.4.1 Instrumen Non-Tes (+Observasi/Tally & Angket 3 butir)
    rewrite_md(
        doc,
        P(632, "3.4.1"),
        "3.4.1 Instrumen Non-Tes (Validasi Ahli, Observasi, Wawancara, & Angket)",
        base_bold=True,
    )
    rewrite_md(
        doc,
        P(633, "1. Lembar Validasi Ahli Media"),
        "1. **Lembar Validasi Ahli Media (Adaptasi LORI 2.0):** Dinilai oleh dosen ahli pendidikan "
        "ilmu komputer / rekayasa perangkat lunak untuk mengevaluasi 9 dimensi baku LORI (Leacock "
        "& Nesbit, 2007) beserta dukungan penalaran logis (25 indikator, Skala Likert 4 poin; "
        "Likert, 1932) guna memverifikasi kelayakan arsitektur perangkat lunak, antarmuka "
        "responsif, dan fungsionalitas adaptif (Lampiran 1).",
    )
    rewrite_md(
        doc,
        P(635, "3. Kuesioner System Usability Scale"),
        "3. **Kuesioner System Usability Scale (SUS):** Instrumen baku 10 butir pernyataan "
        "berskala 1–5 yang tertanam di aplikasi setelah *post-test* untuk mengukur kepraktisan "
        "sistem menurut persepsi 39 siswa (Brooke, 1996; Lampiran 3).",
    )
    rewrite_md(
        doc,
        P(636, "4. Pedoman Wawancara Guru"),
        "4. **Pedoman Wawancara Guru:** Wawancara semi-terstruktur kepada guru kejuruan untuk "
        "mengevaluasi kepraktisan implementasi dasbor orkestrasi kelas dan beban kerja pendidik.",
    )
    p_ins5 = insert_md_after(
        doc,
        P(636),
        "5. **Lembar Observasi Keterlaksanaan & Tally:** Instrumen pengamatan 16 aspek sintaks "
        "*Station Rotation* per pertemuan (skor *Ya/Sebagian/Tidak*), catatan kendala teknis, dan "
        "tabel *tally* interaksi kelas.",
        like=P(636),
    )
    insert_md_after(
        doc,
        p_ins5,
        "6. **Angket Singkat Persepsi Siswa (3 Butir):** Instrumen 3 butir di aplikasi (diisi "
        "setelah *pre-test*, dan butir ke-3 diulang setelah *post-test*) untuk memantau kejelasan "
        "instruksi dan kenyamanan belajar di zona rotasi.",
        like=P(636),
    )

    # §3.4.2 (merge tes description)
    rewrite_md(
        doc,
        P(640, "2. Instrumen Tes Kemampuan"),
        "2. **Instrumen Tes Kemampuan Logical Thinking Berbasis Penalaran Troubleshooting Jaringan:** "
        "Terdiri atas paket paralel Bentuk A (*pre-test*) dan Bentuk B (*post-test*) untuk seluruh "
        "39 siswa secara tidak bersilang (KM-01), masing-masing memuat 20 butir target pilihan "
        "ganda dua tingkat (*two-tier*) untuk 5 fase Jonassen (4 butir per fase pada TP 2.3 VoIP; "
        "Lampiran 4) serta 4 butir kontrol NEDV fiber optik (TP 2.4–2.5). Setiap pasangan A–B "
        "setara dalam fase, KC, indikator, level kognitif, dan tingkat kesulitan dengan konteks "
        "kasus berbeda, serta ditelaah kesetaraannya oleh penelaah. Penskoran polikotomis tiga "
        "tingkat (Treagust, 1988; Azwar, 2012) memberi skor **2** (jawaban & alasan benar), "
        "**1** (salah satu benar), dan **0** (keduanya salah/kosong; rubrik rinci di Lampiran 4), "
        "menghasilkan rentang skor target **0–40 poin** (0–8 per fase), sedangkan skor NEDV (0–8) "
        "dianalisis terpisah sebagai kontrol validitas internal. Durasi tes 30–40 menit "
        "(usul 40 menit) disepakati dengan guru mitra.",
    )
    for idx in range(641, 646):
        doc.delete_para(P(idx))

    # §3.4.3 CTT
    rewrite_md(
        doc,
        P(647, "Karena keterbatasan waktu"),
        "Karena keterbatasan waktu sebelum ±12 Januari 2027, tidak dilakukan uji coba butir "
        "terpisah (KM-02). Validitas sebelum intervensi dibuktikan melalui validitas isi oleh "
        "**2 penelaah (1 dosen ahli [`P1`] dan 1 guru kejuruan TKJ mitra [`P2`]; Aiken's V ≥ 0,70, "
        "KM-03)** dan telaah kesetaraan Bentuk A–B. Analisis empiris dijalankan hanya pada data "
        "*pre-test* Bentuk A (20 butir target, *n* = 39, skor 0/1/2) memakai skrip "
        "`analisis_butir_prepost.py` yang dibekukan sebelum *pre-test* (commit & hash SHA-256 "
        "tercatat; KM-07):",
    )
    rewrite_md(
        doc,
        P(648, "Validitas Butir & Aturan Gugur Beku"),
        "• **Validitas & Aturan Gugur Beku (KM-02, KM-07):** Dihitung korelasi butir-total "
        "terkoreksi satu putaran pada 20 butir target (4 butir NEDV tidak pernah digugurkan). Butir "
        "digugurkan bila korelasinya negatif atau `< 0,10` dan penghapusannya menaikkan Cronbach's α "
        "(pembagi *n* − 1). Jawaban kosong saat waktu habis/ditutup bernilai 0; butir tanpa "
        "variasi ditandai tanpa digugurkan; kesukaran rendah saja bukan alasan gugur. Jika A-*k* "
        "gugur, pasangannya B-*k* ikut gugur dari skor *pre-test* dan *post-test*. Batas maksimum "
        "4 butir gugur dengan minimal 3 butir tersisa per fase Jonassen (jika melampaui batas, "
        "seluruh butir dipertahankan dan dicatat sebagai keterbatasan). Statistik *post-test* tetap "
        "dilaporkan, tetapi tidak dipakai menggugurkan butir.",
    )
    rewrite_md(
        doc,
        P(649, "Reliabilitas Tes"),
        "• **Reliabilitas, Kesukaran, Daya Pembeda, & Distraktor:** Reliabilitas dihitung "
        "menggunakan Cronbach's Alpha (target α ≥ 0,70, minimal 0,60; Azwar, 2012; Crocker & "
        "Algina, 1986), sedangkan bank 108 butir formatif dianalisis pasca-intervensi dari log "
        "LogiTrace. Indeks kesukaran *p* (rerata ÷ 2), daya pembeda *D* kelompok atas–bawah 27% "
        "(Ebel & Frisbie, 1991), serta sebaran distraktor (< 5% ditandai) dilaporkan sebagai "
        "informasi pelengkap.",
    )
    doc.delete_para(P(650, "Tingkat Kesukaran"))
    doc.delete_para(P(651, "Efektivitas Distraktor"))

    # §3.5 Replace ASCII TBL07 (E1-E6) with structured 7x3 table
    e_rows = [
        ["Jalur", "Fokus Evaluasi", "Metrik & Target Utama"],
        ["**E1**", "Validitas isi & akurasi pemetaan semantik", "108+48 butir; Aiken's V ≥ 0,70 (**2 penelaah: `P1` dosen & `P2` guru**, *V* diskret deskriptif + kesepakatan ≥ 3) & Cohen's κ ≥ 0,60"],
        ["**E2**", "Mutu pedagogis 324 petunjuk Sokratik RAG", "Telaah guru (324 petunjuk, skor mutu 1–4) + **subsampel 54 (`D1` dosen vs guru)** ICC(2,1) ≥ 0,70 & *weighted* κ"],
        ["**E3**", "Akurasi prediksi pasca-kalibrasi vs 4 *baseline*", "Interaksi adaptif lintas sesi (serta irisan butir 7–20 / maks. 546); keunggulan ≥ 5 poin %, Brier, AUC, *cluster bootstrap*, uji level siswa, McNemar pelengkap"],
        ["**E4**", "Reproduktifitas pipeline RAG & efektivitas guard", "3× ulang pada *T* = 0 (konsistensi ≥ 95%), variasi prompt, guard & `PIIScrubber`"],
        ["**E5**", "Kelayakan teknis, latensi, & *usability*", "L3 < 10 ms, *pregenerated* < 50 ms, SQLite WAL, rata-rata SUS ≥ 68,0"],
        ["**E6**", "Dampak belajar, profil 5 fase, & dosis-respons", "*N-Gain*, Cohen's *d*_z, *Paired t*/Wilcoxon, RM-ANOVA (proporsi gain 5 fase), dosis-respons parsial, NEDV (*p* > 0,05)"],
    ]
    new_e_tbl = make_tracked_table(doc, tbls[8], [900, 2700, 4337], e_rows, center_cols=(0,))
    tbls[7].addnext(new_e_tbl)
    doc.delete_row(P(657))

    # §3.5.1, §3.5.2, §3.5.3, §3.5.5
    rewrite_md(
        doc,
        P(661, "Prosedur:"),
        "• **Prosedur:** Panel terdiri atas **2 penelaah** (**1 dosen ahli [`P1`] dan 1 guru "
        "kejuruan TKJ mitra [`P2`]**; KM-03) yang menilai kesesuaian indikator pada skala 1–4 serta "
        "memberi komentar kejelasan dan pengecoh untuk 108 butir bank formatif, 40 butir target "
        "tes (Bentuk A dan B), dan 8 butir NEDV, ditambah penilaian kesetaraan pasangan A–B. "
        "Label konsensus pakar sekaligus menjadi rujukan pembanding untuk label hasil pipeline RAG "
        "di muka (`labels_rag_voip.json`).",
    )
    rewrite_md(
        doc,
        P(662, "Metrik & Target:"),
        "• **Metrik & Target:** Validitas isi dihitung memakai Aiken's *V* = Σ(*r* − 1)/[*n*(*c* − 1)] "
        "(*n* = 2, *c* = 4; Aiken, 1985) via `tools/aiken_v.py`. Karena pada *n* = 2 nilai *V* "
        "bersifat diskret ({0; 0,167; 0,333; 0,500; 0,667; 0,833; 1,00}) dan tabel signifikansi "
        "Aiken menuntut lebih banyak penilai, nilai *V* dilaporkan **secara deskriptif** dilengkapi "
        "proporsi kesepakatan penelaah (*kedua skor ≥ 3*); butir dengan *V* < 0,70 (termasuk "
        "pasangan skor (3,3) yang bernilai *V* = 0,667) ditandai untuk ditelaah ulang/direvisi "
        "sebelum 12 Januari. Kesepakatan antara label pipeline RAG dan label konsensus pakar "
        "dihitung menggunakan Cohen's Kappa (κ) dengan target κ ≥ 0,60; matriks konfusi disajikan "
        "untuk menganalisis misklasifikasi konsep.",
    )
    doc.replace(P(664, "dibangkitkan oleh agen RAG"), "dibangkitkan oleh agen RAG", "dibangkitkan di muka oleh pipeline RAG")
    rewrite_md(
        doc,
        P(665, "Prosedur:"),
        "• **Prosedur:** Seluruh 324 petunjuk Sokratik (108 butir × 3 tingkat) yang dibangkitkan "
        "pipeline RAG di muka ditelaah oleh guru mitra (`telaah_petunjuk_rag_voip.xlsx`: "
        "keputusan Setuju/Revisi/Tolak serta **skor mutu holistik 1–4** yang memadukan empat "
        "kriteria: relevansi konsep, kesesuaian tingkat bantuan, ketiadaan kebocoran jawaban "
        "terutama kebocoran makna pada L2, dan kejelasan instruksi; petunjuk yang ditolak "
        "dibangkitkan ulang dan ditelaah kembali). Selain itu, **subsampel berstrata 54 "
        "petunjuk** (`18` butir × `3` tingkat lintas seluruh `9` KC; "
        "`telaah_petunjuk_rag_voip_subsampel_D1.xlsx`) dinilai independen oleh **dosen ahli "
        "(`D1`)** untuk mengukur konsistensi antar-penilai (*k* = 2).",
    )
    rewrite_md(
        doc,
        P(666, "Metrik & Target:"),
        "• **Metrik & Target:** Konsistensi penilaian antar-penilai dihitung menggunakan "
        "*Intraclass Correlation Coefficient* model dua arah efek acak, pengukur tunggal, "
        "kesepakatan absolut: **ICC(2,1)** dengan target ICC(2,1) ≥ 0,70 (Koo & Li, 2016) "
        "melalui `evals/e2_hint_quality.py`, dilengkapi *quadratic weighted* κ serta persentase "
        "kesepakatan sebagai pengaman kompresi varians skala 4 poin.",
    )
    rewrite_md(
        doc,
        P(667, "3.5.3 Jalur E3"),
        "3.5.3 Jalur E3 — Evaluasi Akurasi Prediksi Pasca-Kalibrasi terhadap Empat Model Pembanding",
        base_bold=True,
    )
    rewrite_md(
        doc,
        P(669, "Prosedur:"),
        "• **Prosedur:** Pada setiap siswa, 6 butir kalibrasi awal (`is_calibration = true`) "
        "dijalankan sekali lintas sesi dan secara ketat dikeluarkan dari evaluasi E3. Evaluasi "
        "akurasi dijalankan melalui `evals/e3_predictive_accuracy.py` atas **seluruh interaksi "
        "adaptif pasca-kalibrasi non-RTE** lintas pertemuan, serta melaporkan pula irisan 14 "
        "butir adaptif pertama (*butir 7–20*; paling banyak 14 × 39 = 546 prediksi) untuk "
        "komparabilitas.",
    )
    rewrite_md(
        doc,
        P(670, "Tiga Model Pembanding"),
        "• **Empat Model Pembanding Tanpa Pelatihan Ulang:**",
    )
    rewrite_md(
        doc,
        P(671, "1. Base Rate"),
        "1. *Base Rate Kelas:* Memprediksi peluang benar secara sekuensial (*online*) berdasarkan "
        "proporsi akumulasi jawaban benar kelas hingga langkah sebelum *t*.",
    )
    rewrite_md(
        doc,
        P(672, "2. Running Accuracy"),
        "2. *Running Accuracy Siswa:* Memprediksi berdasarkan proporsi jawaban benar kumulatif "
        "siswa bersangkutan hingga sebelum langkah *t*.",
    )
    rewrite_md(
        doc,
        P(673, "3. Difficulty-Only"),
        "3. *Difficulty-Only Model:* Memprediksi keberhasilan murni berdasarkan bobot tingkat "
        "kesulitan σ(θ_d) tanpa status penguasaan siswa.",
    )
    insert_md_after(
        doc,
        P(673),
        "4. *BKT Prior Standar:* Model *Bayesian Knowledge Tracing* 4-parameter berbasis prior "
        "standar literatur (*p*_L0 = 0,25, *p*_T = 0,15, *p*_G = 0,25, *p*_S = 0,10; Corbett & "
        "Anderson, 1994) tanpa estimasi EM/pelatihan dari data lapangan.",
        like=P(673),
    )
    rewrite_md(
        doc,
        P(674, "Metrik & Pengujian Statistik"),
        "• **Metrik & Pengujian Statistik:** Dihitung Akurasi Klasifikasi, *Brier Score* (Brier, "
        "1950), dan AUC dengan interval kepercayaan 95% berbasis ***cluster bootstrap* pada level "
        "siswa** (1.000 iterasi *resampling* klaster siswa, bukan baris; Efron & Tibshirani, 1994). "
        "Karena beberapa prediksi dalam satu siswa saling berkorelasi, signifikansi keunggulan "
        "diuji terutama pada **unit siswa yang independen** (uji *Paired t* / Wilcoxon atas "
        "akurasi per siswa, *n* ≤ 39), sedangkan **Uji McNemar** *pooled* (McNemar, 1947) "
        "dilaporkan sebagai pelengkap beranotasi; target keunggulan minimal 5 poin persentase "
        "secara signifikan (*p* < 0,05).",
    )
    # §3.5.4 (E4 updated acronym guard count)
    rewrite_md(
        doc,
        doc.one("uji awal 24 November 2026: 3 dari 324"),
        "• **Prosedur:** Menjalankan ulang *pipeline* RAG pada subsampel butir sebanyak 3 kali "
        "pengulangan pada *temperature* = 0 (target konsistensi ≥ 95% identik), menguji ketahanan "
        "terhadap dua variasi redaksi *prompt*, melaporkan tingkat penangkapan kebocoran "
        "harfiah oleh *leakage guard* (uji awal 24 November 2026: 3 dari 324 petunjuk ditolak "
        "*guard*, menjadi **4 dari 324** setelah penguatan penyaringan opsi akronim 3 huruf "
        "`SIP`, sementara seluruh 648 pasangan uji statis tetap bebas bocor) serta efektivitas "
        "penyensoran `PIIScrubber`.",
    )

    rewrite_md(
        doc,
        P(681, "Pengukuran Usability"),
        "• **Pengukuran Usability:** Dihitung rata-rata skor SUS dari 39 siswa responden dengan "
        "rumus standar Brooke (1996) dan diklasifikasikan berdasarkan kriteria Bangor et al. "
        "(2008, 2009). Target: rata-rata skor **SUS rata-rata ≥ 68,0** (predikat minimal *Good*). "
        "Ditambah analisis kualitatif wawancara dengan guru kejuruan mitra.",
    )

    # §3.5.6 Jalur E6
    rewrite_md(
        doc,
        P(684, "Metrik Evaluasi"),
        "• **Metrik Evaluasi:** Melalui skrip `evals/e6_learning_impact.py` (dengan opsi "
        "mengeluarkan pasangan butir gugur `KM-07`), dihitung gain skor mentah (*D* = *S*_post − "
        "*S*_pre), *Aggregate Hake N-Gain*, *Safe Individual N-Gain* (mengeluarkan dan melaporkan "
        "bila ada siswa mencapai batas atas *S*_pre = *S*_maks), serta ukuran efek berpasangan "
        "*Cohen's* *d*_z:",
    )
    doc.rewrite(P(685, "frac"), "d_z = D̄ / s_D")
    rewrite_md(
        doc,
        P(686, "Uji Hipotesis Komparatif"),
        "• **Uji Hipotesis Komparatif:** Uji *Paired Sample t-Test* atau *Wilcoxon Signed-Rank "
        "Test* pada taraf α = 0,05.",
    )
    rewrite_md(
        doc,
        P(687, "Pemetaan Profil Keseimbangan"),
        "• **Pemetaan Profil Keseimbangan Antar-Dimensi:** Peningkatan tiap fase Jonassen "
        "(*Symptom Recognition*, *Problem Space Construction*, *Fault Hypothesis Generation*, "
        "*Hypothesis Testing & Evaluation*, dan *Corrective Action & Verification*) distandarkan "
        "sebagai **proporsi gain** (Δ% = (*S*_post − *S*_pre) / *S*_maks,fase) sehingga "
        "terhindar dari pembagian nol (0/0) dan distorsi *negative N-Gain* serta tetap setara jika "
        "ada butir gugur pada salah satu fase. Karena kelima fase diukur pada 39 siswa yang sama "
        "(*within-subject*), digunakan **One-Way Repeated Measures ANOVA** atas proporsi gain "
        "pada α = 0,05 dengan uji sferisitas **Mauchly** dan koreksi **Greenhouse-Geisser / "
        "Huynh-Feldt**, atau **Uji Friedman** jika tidak normal (Field, 2018; Girden, 1992; "
        "Siegel, 1956). Untuk mencegah *Accepting the Null Fallacy*, keseimbangan antar-fase "
        "dievaluasi melalui **analisis profil ukuran efek (*Cohen's* *d*_z) dan interval "
        "kepercayaan 95%**.",
    )
    for idx in range(688, 695):
        doc.delete_para(P(idx))
    rewrite_md(
        doc,
        P(695, "Analisis Hubungan Dosis-Respons"),
        "• **Analisis Hubungan Dosis-Respons:** Untuk menghindari bias sirkular antara kemampuan "
        "dan dosis, variabel dosis dibatasi pada **paparan perilaku sah** (`valid_items_count` "
        "non-RTE, `zpd_items_count` pada pita 0,60–0,85, `hint_events_count`, serta "
        "`rte_share`), lalu diuji hubungannya terhadap skor *post-test* dan *raw gain* via "
        "korelasi bivariat (*Pearson / Spearman*) serta **korelasi parsial terkontrol skor "
        "*pre-test* (*r*_parsial mengontrol O₁)**. Estimasi penguasaan akhir *m* dipisahkan sebagai "
        "indikator deskriptif capaian akhir, bukan variabel dosis. Kriteria indikatif: *r* ≥ 0,35, "
        "*p* < 0,05 (dengan pelaporan daya uji pada *n* = 39).",
    )
    for idx in range(696, 702):
        doc.delete_para(P(idx))
    rewrite_md(
        doc,
        P(702, "Verifikasi Kontrol NEDV"),
        "• **Verifikasi Kontrol NEDV:** Uji beda berpasangan pada 4 butir kontrol fiber optik "
        "(TP 2.4–2.5). Nilai *p* > 0,05 mendukung bahwa kenaikan skor target (TP 2.3) bersumber "
        "dari intervensi, bukan efek tes atau kematangan.",
    )

    # §3.5.7
    rewrite_md(
        doc,
        P(707, "3. Frekuensi pemicuan agen"),
        "3. Frekuensi pemanfaatan bantuan T2 (petunjuk level 1–3) dan ringkasan sesi T3;",
    )
    doc.replace(P(708, "($m$)"), "($m$)", "(m)")
    rewrite_md(
        doc,
        P(709, "5. Verifikasi bahwa tepat 6"),
        "5. Verifikasi bahwa tepat 6 butir kalibrasi disajikan **sekali per siswa lintas sesi** "
        "(tanpa kalibrasi ulang di pertemuan berikutnya) dan tanpa pengulangan butir "
        "antar-pertemuan;",
    )
    rewrite_md(
        doc,
        P(710, "6. Proporsi respons"),
        "6. Proporsi respons yang menunjukkan usaha (RTE) dan frekuensi keluar aplikasi per "
        "pertemuan; serta",
    )
    insert_md_after(
        doc,
        P(710),
        "7. Rasio aktivasi **mode relaksasi pita ZPD** (`allow_relaxation`) dan pelepasan gerbang "
        "prasyarat DAG apabila kandidat ketat kosong.",
        like=P(710),
    )

    # §3.6 Etika Penelitian
    doc.delete_para(P(712, "Mengingat subjek penelitian"))
    rewrite_md(
        doc,
        P(713, "1. Perizinan"),
        "1. **Perizinan & Persetujuan Elektronik (KM-06):** Memperoleh izin resmi kampus dan SMKN 4 "
        "Bandung serta persetujuan elektronik (*assent*) wajib pada layar masuk pertama aplikasi "
        "(memuat tujuan penelitian, data yang dicatat, pemrosesan teks butir oleh DeepSeek tanpa "
        "data siswa, hak menolak/mundur, dan kontak peneliti; waktu serta versi persetujuan "
        "tercatat). Atas arahan pembimbing, perizinan resmi institusi dan persetujuan elektronik di "
        "aplikasi memadai tanpa formulir tertulis wali; siswa yang menolak tetap mengikuti "
        "pembelajaran dengan LKPD tanpa pencatatan data penelitian.",
    )
    rewrite_md(
        doc,
        P(714, "2. Kedaulatan"),
        "2. **Kedaulatan & Anonimitas Data:** Basis data aplikasi (`students`, log interaksi, dan "
        "tabel analisis) di laptop peneliti hanya menyimpan kode anonim (`std_01`–`std_39`), hash "
        "PIN 4 digit, dan hash token perangkat—nama asli hanya ada pada kartu/daftar cetak luring "
        "milik guru. Data siswa tidak pernah dikirim ke LLM; pemrosesan DeepSeek (`deepseek-chat`) "
        "hanya dilakukan di muka pada teks soal/KB dengan pengaman `PIIScrubber`, sementara kelas "
        "berjalan luring (< 50 ms, mode *pregenerated*) lewat AP terisolasi.",
    )
    doc.delete_para(P(715, "3. Anonimisasi Data"))
    rewrite_md(
        doc,
        P(716, "4. Etika Dasbor"),
        "3. **Etika Dasbor & Pengunduran Diri:** Dasbor guru hanya menampilkan status penguasaan "
        "konsep dan indikator deskriptif kualitas data (respons cepat / keluar aplikasi yang sudah "
        "diberitahukan sejak awal), tanpa pelabelan sifat psikologis siswa. Siswa berhak mundur "
        "kapan saja tanpa konsekuensi nilai, dan log mentah dimusnahkan maksimal 1 tahun pasca-sidang.",
    )
    doc.delete_para(P(717, "5. Hak Penarikan"))
    doc.delete_para(P(718, "6. Retensi Data"))

    # §3.7 Keterbatasan Penelitian
    doc.delete_para(P(720, "Peneliti menyatakan dua belas"))
    lims = [
        (721, "1. **Konteks Lokasi Tunggal:** Dilaksanakan pada satu sekolah, satu rombel, dan satu guru pengampu sehingga dampak tidak terisolasi penuh dari interaksi personal guru."),
        (722, "2. **Intervensi Majemuk (*Compound Treatment*):** Desain satu kelompok menguji paket ekosistem (*Station Rotation*, rasio 1:1, *roving teacher*, dan LogiTrace); kontribusi spesifik perangkat lunak diuji terpisah melalui analisis dosis-respons."),
        (723, "3. **Bias Penyusunan Basis Pengetahuan L1:** Disusun oleh peneliti bersama guru mitra; dimitigasi melalui telaah panel ahli pada Jalur E1."),
        (724, "4. **Konfigurasi Provider LLM:** Mutu pelabelan dan petunjuk pra-kelas bergantung pada `deepseek-chat` (`SecureLLMClient`); versi model, *prompt*, potongan BM25, dan `temperature = 0` dibekukan sepanjang penelitian."),
        (725, "5. **Ukuran Bank Soal (108 Butir):** Empat butir per indikator membuka peluang kemiripan konteks antarsesi yang berdekatan."),
        (726, "6. **Batas Generalisasi:** Bersifat transferabilitas bersyarat ke SMK berkarakteristik fasilitas sejenis (rasio lab 1:2), bukan generalisasi populasi luas."),
        (727, "7. **Retensi Jangka Panjang:** *Post-test* berjarak 1–2 minggu pasca-intervensi; retensi jangka panjang (3–6 bulan) di luar cakupan."),
        (728, "8. **Keterbatasan Penanda Kualitas Data:** Ambang tebakan cepat memakai estimasi kecepatan baca, sedangkan pencatatan keluar aplikasi tidak membedakan layar terkunci, perangkat kedua, atau layar terbagi."),
        (729, "9. **Efek Kebaruan:** Antusiasme awal siswa dapat menurun antarpertemuan dan dilaporkan lintas sesi."),
        (730, "10. **Tes A/B Tidak Bersilang (KM-01):** Seluruh 39 siswa mengerjakan Bentuk A (*pre-test*) dan B (*post-test*), sehingga potensi selisih kesukaran dikendalikan lewat pasangan paralel dan telaah kesetaraan."),
        (731, "11. **Analisis Butir Tanpa Uji Coba Terpisah (KM-02/KM-07):** Analisis psikometrik memakai data *pre-test* (*n* = 39) dengan skrip aturan gugur yang dibekukan sebelum *post-test*."),
        (732, "12. **Persetujuan Elektronik Siswa < 18 Tahun (KM-06):** Memakai *assent* elektronik siswa (±17 tahun) tanpa tanda tangan tertulis wali sesuai UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi (Republik Indonesia, 2022); berdasarkan arahan pembimbing saat bimbingan, perizinan resmi kampus/sekolah dan *assent* aplikasi dinyatakan memadai tanpa surat *opt-out* wali, sedangkan aspek UU PDP tetap dicatat secara terbuka."),
    ]
    for p_idx, md_s in lims:
        rewrite_md(doc, P(p_idx), md_s)

    # §3.8 Jadwal & Tabel 3.1 (Status per 15 Desember 2026)
    rewrite_md(
        doc,
        P(734, "Rangkaian pelaksanaan penelitian"),
        "Pelaksanaan penelitian pengembangan LogiTrace berlangsung selama rentang 14 minggu efektif "
        "(November 2026 hingga awal Februari 2027). Per **15 Desember 2026**, fase konstruksi "
        "sistem, bank butir, perangkat ajar, dan instrumen telah rampung; tahap validasi "
        "pakar/guru serta persiapan gladi lab sedang berjalan menjelang implementasi kelas pada "
        "Januari 2027, sebagaimana dipetakan pada Tabel 3.1.",
    )
    rewrite_md(
        doc,
        P(735, "Tabel 3.1"),
        "**Tabel 3.1** Peta Jalan Pelaksanaan Penelitian Skripsi (Status per 15 Desember 2026)",
    )
    t31_rows = [
        ["Minggu / Periode", "Fokus Kegiatan", "Luaran & Tonggak Capaian", "Status"],
        [
            "**1–2** *(Nov 2026)*",
            "Basis Pengetahuan L1 & Observasi",
            "Observasi XI TKJ 1 (18 Nov); 9 KC (`V01`–`V09`), 13 relasi DAG, 27 indikator (`C1`–`C5` & fase Jonassen), 96 potongan KB.",
            "**Selesai**",
        ],
        [
            "**2–3** *(Nov 2026)*",
            "Bank Butir & Pipeline RAG",
            "108 butir formatif + tes paralel A/B (20+4); 108 label & 324 petunjuk DeepSeek + BM25 (4 ditolak *guard* mutakhir; 648/648 statis aman).",
            "**Selesai**",
        ],
        [
            "**4–5** *(Nov – awal Des)*",
            "Aplikasi, Bundel Luring, & Perangkat",
            "L3 (+ histeresis & penghalang progresif), WebSocket, tes A/B, persetujuan KM-06, SUS/angket, bundel tanpa CDN, demo validator, perbaikan lintas sesi, skrip `e2`, `e3`, `e6`, & simulasi BKT/Elo, 132 test lulus, uji beban 0 galat, Modul Ajar v2, 7 perangkat siswa, 4 PPTX, & instrumen validasi/observasi.",
            "**Selesai**",
        ],
        [
            "**6** *(Des 2026)*",
            "Validasi Ahli & Telaah Guru",
            "Pengisian Aiken's V (`P1`–`P2`: 1 dosen & 1 guru), kesetaraan A–B, LORI 2.0 & materi (`V1`–`V2`), telaah 324 petunjuk guru + subsampel 54 (`D1` dosen), revisi butir < 0,70, & 11 isian Modul Ajar v2.",
            "**Berjalan**",
        ],
        [
            "**7–8** *(Akhir Des – pra-12 Jan)*",
            "Gladi Lab AP & Pembekuan",
            "`.env` lokal, AP tanpa internet (≥ 45 klien), DB baru, 39 kartu login, gladi lab, & commit/tag beku `analisis_butir_prepost.py` (`KM-07`).",
            "**Siap Gladi**",
        ],
        [
            "**9–12** *(±12 Jan 2027)*",
            "Implementasi Kelas (4–5 Sesi)",
            "Pre-test A → analisis butir *pre-test* → sesi *Station Rotation* (39 siswa XI TKJ 1) → Post-test B + SUS.",
            "**Terjadwal**",
        ],
        [
            "**13–14** *(Akhir Jan – Awal Feb)*",
            "Evaluasi E1–E6 & Bab IV–V",
            "Analisis E1–E6 (Aiken's V, κ, ICC, *cluster bootstrap* + uji level siswa E3, McNemar pelengkap, *N-Gain*, RM-ANOVA proporsi gain, *d*_z, dosis-respons parsial, SUS) & finalisasi laporan.",
            "**Terjadwal**",
        ],
    ]
    new_t31 = make_tracked_table(doc, tbls[8], [1300, 1800, 3837, 1000], t31_rows, center_cols=(0, 3))
    tbls[8].addnext(new_t31)
    for row in tbls[8].findall(q("tr")):
        first_p = next(row.iter(q("p")))
        doc.delete_row(first_p)

    # =========================================================================
    # 7. DAFTAR PUSTAKA (hapus 14 entri yang tidak disitasi di teks)
    # =========================================================================
    bib_delete_prefixes = [
        "Arends, R. (2015).",
        "Arikunto, S. (2013).",
        "Creswell, J. W., & Creswell, J. D. (2018).",
        "Fisher, R. A. (1925).",
        "Holmes, W., Bialik, M., & Fadel, C. (2019).",
        "Holstein, K., McLaren, B. M., & Aleven, V. (2019).",
        "Koedinger, K. R., Corbett, A. T., & Perfetti, C. (2012).",
        "Lammle, T. (2020).",
        "Levene, H. (1960).",
        "Luckin, R., Holmes, W., Griffiths, M., & Forcier, L. B. (2016).",
        "Odom, W. (2020).",
        "Page, M. J., McKenzie, J. E., Bossuyt, P. M.",
        "Sari, E. D. K., Rustam, A., & Yunita, L. (2021).",
        "Shofiah, S., Bachtiar, E., Permatasari, K. D.",
        "Tanenbaum, A. S., Feamster, N., & Wetherall, D. (2021).",
    ]
    for pref in bib_delete_prefixes:
        p = doc.one(pref)
        doc.delete_para(p)
    rewrite_md(
        doc,
        doc.one("Jung, H., Yoon, Y."),
        "Jung, H., Yoo, J., Yoon, Y., & Jang, Y. (2025). CLST: Cold-start mitigation in knowledge "
        "tracing by aligning a generative language model as a students' knowledge tracer. "
        "*Journal of Educational Data Mining*, 17(2), 86–117.",
    )

    # =========================================================================
    # 8. LAMPIRAN 3, 4, 5
    # =========================================================================
    rewrite_md(
        doc,
        P(921, r"\checkmark"),
        "Petunjuk: Berilah tanda centang (✓) pada kolom skala yang paling sesuai dengan persepsi "
        "Anda (Skala 1 = Sangat Tidak Setuju hingga 5 = Sangat Setuju).",
    )
    t12_hdr_c2_p = tbls[12].findall(q("tr"))[0].findall(q("tc"))[2].findall(q("p"))[0]
    assert "Konteks Kasus" in doc.text(t12_hdr_c2_p)
    rewrite_md(
        doc,
        t12_hdr_c2_p,
        "Konteks Kasus Layanan VoIP & Kontrol Fiber Optik (TKJ)",
        base_bold=True,
    )
    t12_r6_c5_p = tbls[12].findall(q("tr"))[6].findall(q("tc"))[5].findall(q("p"))[0]
    t12_r6_c6_p = tbls[12].findall(q("tr"))[6].findall(q("tc"))[6].findall(q("p"))[0]
    assert "C01" in doc.text(t12_r6_c5_p) and "C01" in doc.text(t12_r6_c6_p)
    rewrite_md(doc, t12_r6_c5_p, "VT_A_NEDV_01–04")
    rewrite_md(doc, t12_r6_c6_p, "VT_B_NEDV_01–04")
    raw_json_p = P(1068, "VOIP_DIALPLAN")
    parsed_json = json.loads(doc.text(raw_json_p))
    pretty_json = json.dumps(parsed_json, indent=2, ensure_ascii=False)
    doc.rewrite(raw_json_p, pretty_json)

    doc.save()
    diagrams_dir = TOOLS_DIR / "diagrams"
    g21 = diagrams_dir / "gambar_2_1_voip.png"
    g22 = diagrams_dir / "gambar_2_2_voip.png"
    assert g21.exists() and g22.exists(), "Missing updated VoIP diagram PNGs in proposal/tools/diagrams/"
    shutil.copy2(g21, EDIT_DIR / "word" / "media" / "image2.png")
    shutil.copy2(g22, EDIT_DIR / "word" / "media" / "image3.png")
    print(f"Applied {len(doc.log)} tracked operations to {xml_path} (+ updated image2.png & image3.png)")


if __name__ == "__main__":
    main()
