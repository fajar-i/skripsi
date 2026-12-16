"""Generate 4 publication-grade high-DPI PNG figures for the LogiTrace SINTA 3 article.

Outputs (saved in master/figures/):
  1. gambar_1_arsitektur_logitrace.png  — Three-layer offline-first architecture (L1-L3)
  2. gambar_2_dag_voip.png              — 9-KC VoIP prerequisite DAG (11 minimal + 2 direct decay edges)
  3. gambar_3_alur_rag_pragen.png       — Pre-class BM25-RAG & offline serving flow with trust boundary
  4. gambar_4_antarmuka_logitrace.png   — Two-panel demonstration UI composite (student quiz + teacher dashboard)
"""

import base64
from pathlib import Path
from playwright.sync_api import sync_playwright

WORKSPACE = Path(r"c:\kuliah\semester_7\skripsi")
OUT_DIR = Path(__file__).resolve().parent
FONTS_CSS = WORKSPACE / "apps" / "logitrace" / "frontend" / "assets" / "docs-fonts.css"
SCREENSHOTS = WORKSPACE / "apps" / "screenshots_voip"


def load_fonts_css() -> str:
    css = FONTS_CSS.read_text(encoding="utf-8")
    fonts_uri = (FONTS_CSS.parent / "fonts").as_uri()
    return css.replace("./fonts/", fonts_uri + "/")


BASE_CSS = """
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    background: #ffffff;
    font-family: "Plus Jakarta Sans", "Segoe UI", system-ui, -apple-system, sans-serif;
    color: #0f172a;
    -webkit-font-smoothing: antialiased;
  }
  .wrap {
    width: 100%;
    padding: 36px 44px;
    background: #ffffff;
  }
  .badge {
    display: inline-block;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    padding: 4px 12px;
    border-radius: 999px;
    margin-bottom: 10px;
  }
  .card {
    border-radius: 18px;
    padding: 22px 26px;
    border: 2px solid #cbd5e1;
  }
  .c-stone  { background: #f8fafc; border-color: #64748b; }
  .c-indigo { background: #eef2ff; border-color: #4f46e5; }
  .c-mint   { background: #ecfdf5; border-color: #059669; }
  .c-amber  { background: #fffbeb; border-color: #d97706; }
  .c-rose   { background: #fff1f2; border-color: #e11d48; }

  .b-stone  { background: #e2e8f0; color: #334155; }
  .b-indigo { background: #e0e7ff; color: #3730a3; }
  .b-mint   { background: #d1fae5; color: #065f46; }
  .b-amber  { background: #fef3c7; color: #92400e; }
  .b-rose   { background: #ffe4e6; color: #9f1239; }

  .h2 { font-size: 20px; font-weight: 700; color: #0f172a; margin-bottom: 10px; }
  .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
  .grid-3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 14px; }
  .subbox {
    background: #ffffff;
    border: 1.5px solid #cbd5e1;
    border-radius: 12px;
    padding: 13px 16px;
  }
  .subbox-title { font-size: 14.5px; font-weight: 700; color: #1e293b; margin-bottom: 5px; }
  .subbox-txt { font-size: 13.5px; color: #334155; line-height: 1.45; }
  .mono {
    font-family: "Cascadia Code", "Consolas", monospace;
    font-size: 12.5px;
    background: #f1f5f9;
    padding: 1px 5px;
    border-radius: 4px;
    color: #0f172a;
  }
  .arrow-down {
    display: flex;
    justify-content: center;
    align-items: center;
    height: 36px;
  }
"""


FIG1_HTML = """
<div class="wrap" style="width:1180px;">
  <div class="card c-stone">
    <span class="badge b-stone">L1 · Basis Pengetahuan Kurikulum (TP 2.3 VoIP — Fase F TKJ)</span>
    <div class="grid-2">
      <div class="subbox">
        <div class="subbox-title">Struktur Domain &amp; Prasyarat</div>
        <div class="subbox-txt"><b>9 Knowledge Components</b> (V01–V09) · <b>27 Indikator</b> kompetensi · <b>DAG Prasyarat (13 sisi)</b> berakar tunggal pada <span class="mono">V01</span></div>
      </div>
      <div class="subbox">
        <div class="subbox-title">Korpus Retrieval Okapi BM25 (<span class="mono">kb_voip.json</span>)</div>
        <div class="subbox-txt"><b>96 potongan terstruktur</b>: 9 konsep KC, 27 indikator, 27 miskonsepsi, 10 kartu gejala, 8 skenario gangguan, 15 prosedur jobsheet</div>
      </div>
    </div>
  </div>

  <div class="arrow-down">
    <svg width="28" height="36" viewBox="0 0 28 36">
      <line x1="14" y1="2" x2="14" y2="28" stroke="#475569" stroke-width="2.5"/>
      <polyline points="6,21 14,31 22,21" fill="none" stroke="#475569" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
  </div>

  <div class="card c-indigo">
    <span class="badge b-indigo">L2 · Bank Instrumen &amp; Pipeline RAG Pra-Kelas (Offline-Ready)</span>
    <div class="grid-3">
      <div class="subbox">
        <div class="subbox-title">Bank Butir Formatif (108 Butir)</div>
        <div class="subbox-txt">PG 4 opsi kontekstual (12/KC; 4 mudah, 4 sedang, 4 sulit), label Bloom <b>C1–C5</b> &amp; <b>5 fase Jonassen</b>, kunci A–D seimbang (27×)</div>
      </div>
      <div class="subbox">
        <div class="subbox-title">Tes Pre/Post Paralel (A &amp; B)</div>
        <div class="subbox-txt">Masing-masing <b>20 butir target two-tier</b> + <b>4 butir kontrol NEDV</b> (skor 2/1/0), kemiripan stem vs bank <span class="mono">&lt; 0,60</span></div>
      </div>
      <div class="subbox">
        <div class="subbox-title">RAG Pra-Kelas + Cadangan Statis</div>
        <div class="subbox-txt">BM25 (<span class="mono">k=4</span>) + DeepSeek (<span class="mono">temp=0</span>) + Guard → <b>324 petunjuk</b> &amp; <b>108 label</b>; cadangan <b>189 petunjuk statis</b> terkurasi</div>
      </div>
    </div>
  </div>

  <div class="arrow-down">
    <svg width="28" height="36" viewBox="0 0 28 36">
      <line x1="14" y1="2" x2="14" y2="28" stroke="#475569" stroke-width="2.5"/>
      <polyline points="6,21 14,31 22,21" fill="none" stroke="#475569" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
  </div>

  <div class="card c-mint">
    <span class="badge b-mint">L3 · Layanan Runtime Luring (AP Wi-Fi Lokal Tanpa Internet · Bundel Aset Tanpa CDN)</span>
    <div style="font-size:13.5px; color:#065f46; font-weight:600; margin-bottom:12px;">
      FastAPI 0.162 + Uvicorn 0.54 (1 worker) + SQLite 3.50 WAL (<span class="mono">busy_timeout=30.000 ms</span>, tabel <i>append-only</i>)
    </div>
    <div class="grid-2">
      <div class="subbox">
        <div class="subbox-title">Mesin Penguasaan &amp; Seleksi Deterministik</div>
        <div class="subbox-txt">Prior <span class="mono">m0=0,25</span> · kalibrasi 6 butir sekali lintas sesi · <span class="mono">p̂</span> &amp; <span class="mono">m_t</span> · peluruhan <span class="mono">τ=60 hr</span> · ZPD <span class="mono">[0,60; 0,85]</span> + <b>histeresis DAG 0,50</b> + <b>relaksasi progresif</b> · RTE &amp; log fokus <span class="mono">sendBeacon</span></div>
      </div>
      <div class="subbox">
        <div class="subbox-title">Layanan Petunjuk, Ringkasan T3 &amp; Pengamanan</div>
        <div class="subbox-txt"><b>HintService</b> (<span class="mono">pregenerated</span>): RAG tertinjau → 189 statis + guard akronim 3 huruf → generik · <b>SummaryService T3</b>: tutor sebaya <i>greedy</i> + <span class="mono">deterministic_t3_engine</span> · Gerbang <span class="mono">consent.py</span> (KM-06), Mode Tes A–B, SUS &amp; WebSocket Guru</div>
      </div>
    </div>
  </div>
</div>
"""


FIG2_HTML = """
<div class="wrap" style="width:1180px;">
  <div class="card c-amber" style="position:relative;">
    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:14px;">
      <span class="badge b-amber" style="margin-bottom:0;">Tahap 1 · Pra-Kelas (Dengan Internet · Sekali di Muka)</span>
      <span style="font-size:13px; font-weight:700; color:#92400e;">Peladen API DeepSeek (Luar Yurisdiksi RI · Hanya Teks Soal &amp; Modul, 0 Data Siswa)</span>
    </div>
    <div style="display:grid; grid-template-columns:1.15fr 34px 1.0fr 34px 1.15fr 34px 1.0fr; align-items:center;">
      <div class="subbox">
        <div class="subbox-title">1. Input Ter-minimisasi</div>
        <div class="subbox-txt">108 butir VoIP (<b>stem + KC + indikator</b>) + <b>4 potongan BM25</b> (<span class="mono">kb_voip.json</span>). <i>Tanpa opsi, kunci, &amp; data siswa.</i></div>
      </div>
      <div style="text-align:center; font-size:22px; color:#b45309; font-weight:700;">→</div>
      <div class="subbox">
        <div class="subbox-title">2. DeepSeek API</div>
        <div class="subbox-txt"><span class="mono">deepseek-chat</span> (<span class="mono">temp=0</span>)<br/>p50 <b>1,47 s</b> · maks <b>6,07 s</b><br/>→ 324 draf petunjuk</div>
      </div>
      <div style="text-align:center; font-size:22px; color:#b45309; font-weight:700;">→</div>
      <div class="subbox">
        <div class="subbox-title">3. AnswerLeakageGuard</div>
        <div class="subbox-txt">≤ 60 kata, 11 frasa terlarang, kunci ≥ 3 char, opsi ≥ 4 char + <b>akronim huruf ≥ 3 char</b>.<br/>Tolak <b>4/324</b> (1,2%).</div>
      </div>
      <div style="text-align:center; font-size:22px; color:#b45309; font-weight:700;">→</div>
      <div class="subbox" style="border-color:#059669; background:#f0fdf4;">
        <div class="subbox-title" style="color:#065f46;">4. Tinjauan Guru</div>
        <div class="subbox-txt"><span class="mono">rag_review.py</span><br/>Status <span class="mono">draf_rag</span> → <b><span class="mono">ditinjau_guru</span></b> (<i>human-in-the-loop</i>)</div>
      </div>
    </div>
  </div>

  <div style="display:flex; align-items:center; gap:14px; margin:18px 0;">
    <div style="flex:1; border-top:2.5px dashed #dc2626;"></div>
    <div style="background:#fef2f2; border:1.8px solid #dc2626; color:#991b1b; font-size:12.5px; font-weight:700; padding:5px 16px; border-radius:999px; letter-spacing:0.04em;">
      BATAS ZONA KEPERCAYAAN (TRUST BOUNDARY) · NOL TRANSMISI INTERNET SAAT KELAS BERLANGSUNG
    </div>
    <div style="flex:1; border-top:2.5px dashed #dc2626;"></div>
  </div>

  <div class="card c-mint">
    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:14px;">
      <span class="badge b-mint" style="margin-bottom:0;">Tahap 2 · Runtime Kelas Luring (AP Wi-Fi Lokal · Mode Bawaan: pregenerated)</span>
      <span style="font-size:13px; font-weight:700; color:#065f46;">Laptop Server Sekolah (SQLite WAL) · Latensi Saji p95 = 117,9 ms</span>
    </div>
    <div style="display:grid; grid-template-columns:0.88fr 28px 1.2fr 64px 1.2fr 64px 0.82fr; align-items:center;">
      <div class="subbox">
        <div class="subbox-title">Siswa Minta Bantuan</div>
        <div class="subbox-txt">Tingkat 1 / 2 / 3 via peramban di Zona B (<i>h = 0,5</i> dicatat server).</div>
      </div>
      <div style="text-align:center; font-size:20px; color:#059669; font-weight:700;">→</div>
      <div class="subbox" style="border-color:#059669;">
        <div class="subbox-title">Jalur Utama: <span class="mono">get_rag_hint()</span></div>
        <div class="subbox-txt">Cek status <span class="mono">ditinjau_guru</span> + verifikasi ulang <b>Guard</b>.<br/>Lolos → tampil [<span class="mono">rag_pregenerated</span>].</div>
      </div>
      <div style="text-align:center; font-size:11px; color:#475569; font-weight:700; line-height:1.2; padding:0 2px;">belum/<br/>ditolak<br/><span style="font-size:16px;">→</span></div>
      <div class="subbox" style="border-color:#4f46e5;">
        <div class="subbox-title">Cadangan: 189 Statis</div>
        <div class="subbox-txt">L2: <span class="mono">hint_item</span> (108) → L1/L3: indikator (54) → KC (27) + Guard (<b>648/648</b> lolos).</div>
      </div>
      <div style="text-align:center; font-size:11px; color:#475569; font-weight:700; line-height:1.2; padding:0 2px;">cadangan<br/>akhir<br/><span style="font-size:16px;">→</span></div>
      <div class="subbox" style="background:#f8fafc;">
        <div class="subbox-title">Fallback Akhir</div>
        <div class="subbox-txt"><span class="mono">GENERIC_HINT</span> (jaminan respons 100%).</div>
      </div>
    </div>
  </div>
</div>
"""


FIG3_HTML = """
<div class="wrap" style="width:1180px;">
  <div style="border:2px solid #cbd5e1; border-radius:18px; padding:24px 28px; background:#ffffff;">
    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:14px;">
      <div>
        <span class="badge b-indigo" style="margin-bottom:4px;">Graf Prasyarat DAG · 9 KC Layanan VoIP (13 Sisi)</span>
        <div style="font-size:13.5px; color:#475569;">Pembukaan awal induk: <b>m ≥ 0,60</b> · Lantai histeresis pasca-peluruhan 7 hari: <b>m ≥ 0,50</b> · Relaksasi progresif berdasarkan kedalaman topologis</div>
      </div>
      <div style="display:flex; gap:16px; font-size:12.5px; font-weight:600; color:#334155;">
        <div style="display:flex; align-items:center; gap:6px;">
          <svg width="38" height="14" viewBox="0 0 38 14"><line x1="0" y1="7" x2="28" y2="7" stroke="#334155" stroke-width="2.4"/><polygon points="27,3 36,7 27,11" fill="#334155"/></svg>
          11 sisi reduksi transitif
        </div>
        <div style="display:flex; align-items:center; gap:6px;">
          <svg width="38" height="14" viewBox="0 0 38 14"><line x1="0" y1="7" x2="28" y2="7" stroke="#d97706" stroke-width="2.4" stroke-dasharray="5,4"/><polygon points="27,3 36,7 27,11" fill="#d97706"/></svg>
          2 sisi langsung (peluruhan)
        </div>
      </div>
    </div>

    <svg width="1060" height="430" viewBox="0 0 1060 430" style="display:block; margin:0 auto;">
      <defs>
        <marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
          <path d="M 0 1 L 10 5 L 0 9 z" fill="#334155"/>
        </marker>
        <marker id="arr-amb" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
          <path d="M 0 1 L 10 5 L 0 9 z" fill="#d97706"/>
        </marker>
      </defs>

      <!-- Depth bands -->
      <rect x="6" y="8" width="150" height="414" rx="10" fill="#f8fafc" stroke="#e2e8f0"/>
      <text x="81" y="28" text-anchor="middle" font-size="11.5" font-weight="700" fill="#64748b">KEDALAMAN 0</text>
      <rect x="172" y="8" width="155" height="414" rx="10" fill="#f8fafc" stroke="#e2e8f0"/>
      <text x="249" y="28" text-anchor="middle" font-size="11.5" font-weight="700" fill="#64748b">KEDALAMAN 1</text>
      <rect x="343" y="8" width="160" height="414" rx="10" fill="#f8fafc" stroke="#e2e8f0"/>
      <text x="423" y="28" text-anchor="middle" font-size="11.5" font-weight="700" fill="#64748b">KEDALAMAN 2</text>
      <rect x="519" y="8" width="160" height="414" rx="10" fill="#f8fafc" stroke="#e2e8f0"/>
      <text x="599" y="28" text-anchor="middle" font-size="11.5" font-weight="700" fill="#64748b">KEDALAMAN 3</text>
      <rect x="695" y="8" width="160" height="414" rx="10" fill="#f8fafc" stroke="#e2e8f0"/>
      <text x="775" y="28" text-anchor="middle" font-size="11.5" font-weight="700" fill="#64748b">KEDALAMAN 4–5</text>
      <rect x="871" y="8" width="182" height="414" rx="10" fill="#fff1f2" stroke="#fecdd3"/>
      <text x="962" y="28" text-anchor="middle" font-size="11.5" font-weight="700" fill="#be123c">PUNCAK (DEPTH 6)</text>

      <!-- Minimal 11 edges -->
      <!-- V01(146,215) -> V02(182,120) & V03(182,300) -->
      <path d="M 146 205 C 164 175, 164 135, 182 120" fill="none" stroke="#334155" stroke-width="2.2" marker-end="url(#arr)"/>
      <path d="M 146 225 C 164 255, 164 285, 182 300" fill="none" stroke="#334155" stroke-width="2.2" marker-end="url(#arr)"/>

      <!-- V02(317,120) -> V04(353,95) & V06(529,215) -->
      <path d="M 317 112 L 353 102" fill="none" stroke="#334155" stroke-width="2.2" marker-end="url(#arr)"/>
      <path d="M 317 132 C 405 165, 455 188, 529 212" fill="none" stroke="#334155" stroke-width="2.2" marker-end="url(#arr)"/>

      <!-- V03(317,300) -> V04(353,120) & V05(353,300) -->
      <path d="M 317 282 C 335 225, 336 165, 353 125" fill="none" stroke="#334155" stroke-width="2.2" marker-end="url(#arr)"/>
      <path d="M 317 300 L 353 300" fill="none" stroke="#334155" stroke-width="2.2" marker-end="url(#arr)"/>

      <!-- V05(493,300) -> V06(529,235) -->
      <path d="M 493 292 C 512 275, 512 252, 529 238" fill="none" stroke="#334155" stroke-width="2.2" marker-end="url(#arr)"/>

      <!-- V06(669,225) -> V07(700,225) -->
      <path d="M 669 225 L 700 225" fill="none" stroke="#334155" stroke-width="2.2" marker-end="url(#arr)"/>

      <!-- V07(765,260) -> V08(765,320) -->
      <path d="M 765 260 L 765 318" fill="none" stroke="#334155" stroke-width="2.2" marker-end="url(#arr)"/>

      <!-- V04(493,100) -> V09(895,195) -->
      <path d="M 493 100 C 660 88, 795 120, 895 195" fill="none" stroke="#334155" stroke-width="2.2" marker-end="url(#arr)"/>

      <!-- V08(830,355) -> V09(895,245) -->
      <path d="M 830 352 C 865 320, 875 275, 895 248" fill="none" stroke="#334155" stroke-width="2.2" marker-end="url(#arr)"/>

      <!-- 2 Direct decay-guard edges (dashed amber) -->
      <!-- V03(317,322) -> V07(700,250) routed cleanly along bottom -->
      <path d="M 295 335 C 360 402, 620 405, 700 250" fill="none" stroke="#d97706" stroke-width="2.3" stroke-dasharray="6,4" marker-end="url(#arr-amb)"/>
      <text x="510" y="395" text-anchor="middle" font-size="11.5" font-weight="700" fill="#b45309">V03 → V07 (langsung)</text>

      <!-- V07(830,225) -> V09(895,225) -->
      <path d="M 830 225 L 895 225" fill="none" stroke="#d97706" stroke-width="2.3" stroke-dasharray="6,4" marker-end="url(#arr-amb)"/>
      <rect x="833" y="198" width="58" height="18" rx="6" fill="#fffbeb" stroke="#fcd34d" stroke-width="1"/>
      <text x="862" y="211" text-anchor="middle" font-size="10.5" font-weight="700" fill="#b45309">V07→V09</text>

      <!-- NODES -->
      <!-- V01 -->
      <g transform="translate(16,180)">
        <rect width="130" height="70" rx="12" fill="#e0e7ff" stroke="#4338ca" stroke-width="2.2"/>
        <text x="65" y="26" text-anchor="middle" font-size="14" font-weight="800" fill="#312e81">V01 (Akar)</text>
        <text x="65" y="45" text-anchor="middle" font-size="12" font-weight="600" fill="#1e293b">Konsep VoIP</text>
        <text x="65" y="60" text-anchor="middle" font-size="10.5" fill="#475569">Kalibrasi awal</text>
      </g>
      <!-- V02 -->
      <g transform="translate(182,85)">
        <rect width="135" height="70" rx="12" fill="#e0e7ff" stroke="#4f46e5" stroke-width="2"/>
        <text x="67.5" y="26" text-anchor="middle" font-size="14" font-weight="800" fill="#312e81">V02</text>
        <text x="67.5" y="45" text-anchor="middle" font-size="12" font-weight="600" fill="#1e293b">Pensinyalan</text>
        <text x="67.5" y="60" text-anchor="middle" font-size="10.5" fill="#475569">SIP 5060 / SCCP</text>
      </g>
      <!-- V03 -->
      <g transform="translate(182,265)">
        <rect width="135" height="70" rx="12" fill="#e0e7ff" stroke="#4f46e5" stroke-width="2"/>
        <text x="67.5" y="26" text-anchor="middle" font-size="14" font-weight="800" fill="#312e81">V03</text>
        <text x="67.5" y="45" text-anchor="middle" font-size="12" font-weight="600" fill="#1e293b">Jaringan VoIP</text>
        <text x="67.5" y="60" text-anchor="middle" font-size="10.5" fill="#475569">IP, DHCP, Bridge</text>
      </g>
      <!-- V04 -->
      <g transform="translate(353,65)">
        <rect width="140" height="70" rx="12" fill="#ecfdf5" stroke="#059669" stroke-width="2"/>
        <text x="70" y="26" text-anchor="middle" font-size="14" font-weight="800" fill="#065f46">V04</text>
        <text x="70" y="45" text-anchor="middle" font-size="12" font-weight="600" fill="#1e293b">Simulasi Cisco</text>
        <text x="70" y="60" text-anchor="middle" font-size="10.5" fill="#475569">Packet Tracer</text>
      </g>
      <!-- V05 -->
      <g transform="translate(353,265)">
        <rect width="140" height="70" rx="12" fill="#ecfdf5" stroke="#059669" stroke-width="2"/>
        <text x="70" y="26" text-anchor="middle" font-size="14" font-weight="800" fill="#065f46">V05</text>
        <text x="70" y="45" text-anchor="middle" font-size="12" font-weight="600" fill="#1e293b">Server Debian</text>
        <text x="70" y="60" text-anchor="middle" font-size="10.5" fill="#475569">interfaces &amp; DHCP</text>
      </g>
      <!-- V06 -->
      <g transform="translate(529,190)">
        <rect width="140" height="70" rx="12" fill="#ecfdf5" stroke="#059669" stroke-width="2"/>
        <text x="70" y="26" text-anchor="middle" font-size="14" font-weight="800" fill="#065f46">V06</text>
        <text x="70" y="45" text-anchor="middle" font-size="12" font-weight="600" fill="#1e293b">Dial Plan</text>
        <text x="70" y="60" text-anchor="middle" font-size="10.5" fill="#475569">sip/extensions.conf</text>
      </g>
      <!-- V07 -->
      <g transform="translate(700,190)">
        <rect width="130" height="70" rx="12" fill="#ecfdf5" stroke="#059669" stroke-width="2"/>
        <text x="65" y="26" text-anchor="middle" font-size="14" font-weight="800" fill="#065f46">V07</text>
        <text x="65" y="45" text-anchor="middle" font-size="12" font-weight="600" fill="#1e293b">Registrasi Klien</text>
        <text x="65" y="60" text-anchor="middle" font-size="10.5" fill="#475569">Zoiper/Yealink/ATA</text>
      </g>
      <!-- V08 -->
      <g transform="translate(700,320)">
        <rect width="130" height="70" rx="12" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
        <text x="65" y="26" text-anchor="middle" font-size="14" font-weight="800" fill="#92400e">V08</text>
        <text x="65" y="45" text-anchor="middle" font-size="12" font-weight="600" fill="#1e293b">Kualitas QoS</text>
        <text x="65" y="60" text-anchor="middle" font-size="10.5" fill="#475569">Latency/Jitter/WinMTR</text>
      </g>
      <!-- V09 -->
      <g transform="translate(895,185)">
        <rect width="150" height="80" rx="12" fill="#ffe4e6" stroke="#be123c" stroke-width="2.4"/>
        <text x="75" y="28" text-anchor="middle" font-size="14.5" font-weight="800" fill="#9f1239">V09 (Capstone)</text>
        <text x="75" y="48" text-anchor="middle" font-size="12.5" font-weight="700" fill="#1e293b">Troubleshooting</text>
        <text x="75" y="65" text-anchor="middle" font-size="10.5" fill="#475569">Diagnosis berlapis VoIP</text>
      </g>
    </svg>
  </div>
</div>
"""


def _png_data_uri(path: Path) -> str:
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def build_fig4_html() -> str:
    img_a = _png_data_uri(SCREENSHOTS / "06_student_quiz_hint_voip.png")
    img_b = _png_data_uri(SCREENSHOTS / "08_teacher_dashboard_voip.png")
    return f"""
<div class="wrap" style="width:1280px;">
  <div style="display:grid; grid-template-columns:330px 1fr; gap:24px; align-items:stretch;">
    <div style="border:2px solid #cbd5e1; border-radius:16px; padding:16px; background:#f8fafc; display:flex; flex-direction:column;">
      <div style="font-size:14px; font-weight:700; color:#1e293b; margin-bottom:10px;">(a) Antarmuka Siswa Zona B — Butir Kontekstual &amp; Petunjuk 3 Tingkat</div>
      <div style="flex:1; display:flex; align-items:center; justify-content:center; background:#ffffff; border:1px solid #e2e8f0; border-radius:12px; overflow:hidden;">
        <img src="{img_a}" style="width:100%; height:auto; display:block;"/>
      </div>
    </div>
    <div style="border:2px solid #cbd5e1; border-radius:16px; padding:16px; background:#f8fafc; display:flex; flex-direction:column;">
      <div style="font-size:14px; font-weight:700; color:#1e293b; margin-bottom:10px;">(b) Dasbor Triase <i>Roving Teacher</i> — Antrean Bimbingan &amp; Peringatan Tebakan Cepat (Data Sintetis)</div>
      <div style="flex:1; display:flex; align-items:center; justify-content:center; background:#ffffff; border:1px solid #e2e8f0; border-radius:12px; overflow:hidden;">
        <img src="{img_b}" style="width:100%; height:auto; display:block;"/>
      </div>
    </div>
  </div>
</div>
"""


def render_diagram(page, fonts_css: str, body_html: str, out_path: Path, width: int) -> None:
    html = f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8"/>
<style>{fonts_css}\n{BASE_CSS}</style>
</head>
<body>{body_html}</body>
</html>"""
    page.set_viewport_size({"width": width, "height": 900})
    page.set_content(html, wait_until="load")
    page.evaluate("() => document.fonts.ready")
    loc = page.locator(".wrap")
    loc.screenshot(path=str(out_path), type="png")
    print(f"Wrote {out_path.name} ({out_path.stat().st_size:,} bytes)")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    fonts_css = load_fonts_css()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(device_scale_factor=2.5)
        page = context.new_page()
        render_diagram(page, fonts_css, FIG1_HTML, OUT_DIR / "gambar_1_arsitektur_logitrace.png", 1220)
        render_diagram(page, fonts_css, FIG3_HTML, OUT_DIR / "gambar_2_dag_voip.png", 1220)
        render_diagram(page, fonts_css, FIG2_HTML, OUT_DIR / "gambar_3_alur_rag_pragen.png", 1220)
        render_diagram(page, fonts_css, build_fig4_html(), OUT_DIR / "gambar_4_antarmuka_logitrace.png", 1320)
        browser.close()


if __name__ == "__main__":
    main()
