"""Generate updated Gambar 2.1 and Gambar 2.2 PNG diagrams for the VoIP RAG-KT proposal.

Renders high-DPI diagrams (2720x3000 and 2720x2760 px) via Chromium Playwright using
the repository's local Plus Jakarta Sans fonts to match original docx media extents.
"""

from pathlib import Path
from playwright.sync_api import sync_playwright

WORKSPACE = Path(r"c:\kuliah\semester_7\skripsi")
OUT_DIR = Path(__file__).resolve().parent / "diagrams"
FONTS_CSS = WORKSPACE / "apps" / "logitrace" / "frontend" / "assets" / "docs-fonts.css"


def load_fonts_css() -> str:
    css = FONTS_CSS.read_text(encoding="utf-8")
    fonts_uri = (FONTS_CSS.parent / "fonts").as_uri()
    return css.replace("./fonts/", fonts_uri + "/")


BASE_CSS = """
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 100%;
    height: 100%;
    background: #ffffff;
    font-family: "Plus Jakarta Sans", "Segoe UI", system-ui, -apple-system, sans-serif;
    color: #1f2937;
    -webkit-font-smoothing: antialiased;
  }
  .canvas {
    width: 100%;
    height: 100%;
    padding: 44px 56px;
    display: flex;
    flex-direction: column;
    align-items: stretch;
    justify-content: space-between;
  }
  .card {
    border-radius: 26px;
    padding: 28px 34px;
    border: 2.2px solid #cbd5e1;
    text-align: center;
  }
  .card-stone { background: #f2f0ec; border-color: #8b867d; }
  .card-indigo { background: #eeeefa; border-color: #6b68d6; }
  .card-slate-indigo { background: #eef1f9; border-color: #6b72a8; }
  .card-mint { background: #e8f6ef; border-color: #1e8760; }
  .card-coral { background: #fcedea; border-color: #bc5b40; }
  .card-olive { background: #eef4e4; border-color: #5b8233; }

  .title { font-size: 31px; font-weight: 700; color: #18202c; letter-spacing: -0.015em; margin-bottom: 8px; }
  .sub { font-size: 24px; font-weight: 600; margin-bottom: 10px; }
  .sub-stone { color: #57534e; font-weight: 500; }
  .sub-indigo { color: #4338ca; }
  .sub-mint { color: #117a53; }
  .sub-coral { color: #a34329; }
  .sub-olive { color: #456b1f; font-weight: 500; }
  .body-txt { font-size: 23px; font-weight: 500; color: #374151; line-height: 1.45; }

  .arrow-v {
    display: flex;
    justify-content: center;
    align-items: center;
    height: 44px;
    flex-shrink: 0;
  }
"""


GAMBAR_2_1_BODY = """
<div class="canvas">
  <div class="card card-stone">
    <div class="title">Domain pengetahuan</div>
    <div class="body-txt">Layanan Voice over IP (VoIP) — TP 2.3 (Fase F TKJ)</div>
    <div class="body-txt" style="color:#4b5563; margin-top:4px;">9 knowledge components (KC V01–V09) · 27 indikator (C1–C5) · DAG 13 sisi</div>
  </div>

  <div class="arrow-v">
    <svg width="28" height="44" viewBox="0 0 28 44">
      <line x1="14" y1="2" x2="14" y2="38" stroke="#64748b" stroke-width="2.6"/>
      <polyline points="6,30 14,39 22,30" fill="none" stroke="#64748b" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
  </div>

  <div class="card card-indigo">
    <div class="title">Konstruk kognitif: logical thinking</div>
    <div class="sub sub-indigo" style="margin-bottom:20px;">Jonassen &amp; Hung (2006) · 5 fase penalaran troubleshooting kausal</div>
    <div style="display:grid; grid-template-columns:repeat(5, 1fr); gap:14px;">
      <div style="background:#f9f9fd; border:1.6px solid #cbd5e1; border-radius:16px; padding:18px 10px; font-size:20px; font-weight:600; color:#1f2937; display:flex; align-items:center; justify-content:center; line-height:1.3;">Identifikasi<br/>Gejala</div>
      <div style="background:#f9f9fd; border:1.6px solid #cbd5e1; border-radius:16px; padding:18px 10px; font-size:20px; font-weight:600; color:#1f2937; display:flex; align-items:center; justify-content:center; line-height:1.3;">Ruang<br/>Masalah</div>
      <div style="background:#f9f9fd; border:1.6px solid #cbd5e1; border-radius:16px; padding:18px 10px; font-size:20px; font-weight:600; color:#1f2937; display:flex; align-items:center; justify-content:center; line-height:1.3;">Hipotesis<br/>Gangguan</div>
      <div style="background:#f9f9fd; border:1.6px solid #cbd5e1; border-radius:16px; padding:18px 10px; font-size:20px; font-weight:600; color:#1f2937; display:flex; align-items:center; justify-content:center; line-height:1.3;">Uji &amp;<br/>Evaluasi</div>
      <div style="background:#f9f9fd; border:1.6px solid #cbd5e1; border-radius:16px; padding:18px 10px; font-size:20px; font-weight:600; color:#1f2937; display:flex; align-items:center; justify-content:center; line-height:1.3;">Koreksi &amp;<br/>Verifikasi</div>
    </div>
  </div>

  <div class="arrow-v">
    <svg width="28" height="44" viewBox="0 0 28 44">
      <line x1="14" y1="2" x2="14" y2="38" stroke="#64748b" stroke-width="2.6"/>
      <polyline points="6,30 14,39 22,30" fill="none" stroke="#64748b" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
  </div>

  <div class="card card-mint">
    <div class="title">Sistem LogiTrace</div>
    <div class="sub sub-mint" style="margin-bottom:20px;">Training-Free RAG-KT engine · 3 lapisan</div>
    <div style="display:grid; grid-template-columns:repeat(3, 1fr); gap:18px;">
      <div style="background:#f7fbf9; border:1.6px solid #b8d8ca; border-radius:18px; padding:20px 18px;">
        <div style="font-size:24px; font-weight:700; color:#111827; margin-bottom:10px;">L1 · Basis pengetahuan</div>
        <div style="font-size:20px; font-weight:500; color:#374151; line-height:1.48;">9 KC (V01–V09), DAG 13 sisi<br/>27 indikator &amp; 96 potongan KB</div>
      </div>
      <div style="background:#f7fbf9; border:1.6px solid #b8d8ca; border-radius:18px; padding:20px 18px;">
        <div style="font-size:24px; font-weight:700; color:#111827; margin-bottom:10px;">L2 · Indeks &amp; RAG di muka</div>
        <div style="font-size:20px; font-weight:500; color:#374151; line-height:1.48;">108 butir · indeks BM25 luring<br/>108 label &amp; 324 petunjuk DeepSeek</div>
      </div>
      <div style="background:#f7fbf9; border:1.6px solid #b8d8ca; border-radius:18px; padding:20px 18px;">
        <div style="font-size:24px; font-weight:700; color:#111827; margin-bottom:10px;">L3 · Mesin deterministik</div>
        <div style="font-size:20px; font-weight:500; color:#374151; line-height:1.48;">Aturan &lt; 1 ms · ZPD &amp; kalibrasi<br/>Saji pregenerated luring (&lt; 50 ms)</div>
      </div>
    </div>
  </div>

  <div class="arrow-v">
    <svg width="28" height="44" viewBox="0 0 28 44">
      <line x1="14" y1="2" x2="14" y2="38" stroke="#64748b" stroke-width="2.6"/>
      <polyline points="6,30 14,39 22,30" fill="none" stroke="#64748b" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
  </div>

  <div class="card card-coral">
    <div class="title">Orkestrasi instruksional</div>
    <div class="sub sub-coral" style="margin-bottom:20px;">Station rotation satu ruang lab · strategi Device-Purpose Split</div>
    <div style="display:grid; grid-template-columns: 1fr 165px 1fr; gap:14px; align-items:center;">
      <div style="background:#fdf8f7; border:1.6px solid #e2c5be; border-radius:18px; padding:22px 20px;">
        <div style="font-size:25px; font-weight:700; color:#111827; margin-bottom:10px;">Zona A · Praktik lab</div>
        <div style="font-size:20.5px; font-weight:500; color:#374151; line-height:1.5;">Packet Tracer, Debian Asterisk, IP phone<br/>Rasio ideal 1 PC : 1 VM pribadi</div>
      </div>
      <div style="display:flex; flex-direction:column; align-items:center; justify-content:center; gap:10px; color:#4b5563; font-size:20px; font-weight:600;">
        <div>Rotasi</div>
        <svg width="118" height="24" viewBox="0 0 118 24">
          <line x1="8" y1="12" x2="110" y2="12" stroke="#64748b" stroke-width="2.4"/>
          <polyline points="16,5 7,12 16,19" fill="none" stroke="#64748b" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
          <polyline points="102,5 111,12 102,19" fill="none" stroke="#64748b" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        <div style="font-size:18.5px; font-weight:500;">1–2 menit<br/>(zero transit loss)</div>
      </div>
      <div style="background:#fdf8f7; border:1.6px solid #e2c5be; border-radius:18px; padding:22px 20px;">
        <div style="font-size:25px; font-weight:700; color:#111827; margin-bottom:10px;">Zona B · Evaluasi adaptif</div>
        <div style="font-size:20.5px; font-weight:500; color:#374151; line-height:1.5;">Kuis ZPD di smartphone (AP luring)<br/>Roving teacher + dasbor Top-3 Stuck</div>
      </div>
    </div>
  </div>

  <div class="arrow-v">
    <svg width="28" height="44" viewBox="0 0 28 44">
      <line x1="14" y1="2" x2="14" y2="38" stroke="#64748b" stroke-width="2.6"/>
      <polyline points="6,30 14,39 22,30" fill="none" stroke="#64748b" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
  </div>

  <div class="card card-olive">
    <div class="title">Luaran penelitian</div>
    <div class="body-txt" style="color:#3f6212;">Peningkatan penalaran troubleshooting VoIP ekosistemik · profil 5 fase Jonassen &amp; dosis-respons</div>
    <div class="body-txt" style="color:#4b5563; margin-top:4px;">Solusi nyata kendala rasio fasilitas lab 1 PC : 2 siswa pada sekolah kejuruan (SMKN 4 Bandung)</div>
  </div>
</div>
"""


GAMBAR_2_2_BODY = """
<div class="canvas" style="padding:40px 56px;">
  <div class="card card-indigo" style="padding:26px 34px;">
    <div class="title">L1 · Basis pengetahuan kurikulum</div>
    <div class="sub sub-indigo" style="margin-bottom:14px;">Statis &amp; terkurasi · Basis konten kurikulum VoIP (TP 2.3)</div>
    <ul style="list-style:none; text-align:left; font-size:22px; line-height:1.62; color:#3730a3; padding-left:6px;">
      <li>• 9 dokumen <em>knowledge component</em> (V01–V09: definisi, prasyarat, miskonsepsi umum)</li>
      <li>• Graf prasyarat terarah (DAG 13 sisi, akar V01) — aturan gerbang prasyarat <em>m</em> ≥ 0,60</li>
      <li>• Kisi-kisi 27 indikator terpetakan ke Taksonomi Bloom (C1–C5) × 5 fase Jonassen</li>
      <li>• 96 potongan basis pengetahuan terkurasi &amp; bank petunjuk L1/L3 untuk indeks BM25</li>
    </ul>
  </div>

  <div class="arrow-v" style="height:36px;">
    <svg width="28" height="36" viewBox="0 0 28 36">
      <line x1="14" y1="2" x2="14" y2="31" stroke="#64748b" stroke-width="2.6"/>
      <polyline points="6,23 14,32 22,23" fill="none" stroke="#64748b" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
  </div>

  <div class="card card-slate-indigo" style="padding:26px 34px;">
    <div class="title">L2 · Indeks butir &amp; pipeline RAG di muka</div>
    <div class="sub sub-indigo" style="margin-bottom:14px;">Pra-kelas (daring sekali di muka) · Bank 108 butir kontekstual</div>
    <ul style="list-style:none; text-align:left; font-size:22px; line-height:1.62; color:#3730a3; padding-left:6px;">
      <li>• Pengindeksan leksikal BM25 atas 96 potongan KB (deterministik tanpa vektor/pgvector)</li>
      <li>• Pelabelan ganda &amp; pembangkitan 324 petunjuk Sokratik (Lv 1–3) oleh DeepSeek (<em>T</em> = 0)</li>
      <li>• Isolasi Zero-PII &amp; <code>AnswerLeakageGuard</code> (≤ 60 kata, tanpa opsi/kunci/siswa) + jejak hash</li>
      <li>• Validasi pakar Aiken's V ≥ 0,70 (<code>divalidasi_pakar</code>) &amp; telaah makna oleh guru mitra</li>
    </ul>
  </div>

  <div class="arrow-v" style="height:36px;">
    <svg width="28" height="36" viewBox="0 0 28 36">
      <line x1="14" y1="2" x2="14" y2="31" stroke="#64748b" stroke-width="2.6"/>
      <polyline points="6,23 14,32 22,23" fill="none" stroke="#64748b" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
  </div>

  <div class="card card-mint" style="padding:26px 34px;">
    <div class="title">L3 · Mesin runtime deterministik &amp; layanan pedagogis</div>
    <div class="sub sub-mint" style="margin-bottom:14px;">Saat kelas berlangsung · Luring penuh di laptop + AP terisolasi</div>
    <ul style="list-style:none; text-align:left; font-size:21.5px; line-height:1.6; color:#0f5c41; padding-left:6px;">
      <li>• Peluang benar p̂(q) = σ(logit(<em>m</em>) + θ<sub><em>d</em></sub>) &amp; pembaruan penguasaan (&lt; 1 ms, <em>m</em> ∈ [0,02; 0,98])</li>
      <li>• Peluruhan memori Ebbinghaus <em>on-read</em> (τ = 60 hari) &amp; bobot bantuan petunjuk (<em>h</em> = 0,5)</li>
      <li>• Seleksi ZPD (0,60 ≤ p̂ ≤ 0,85), deduplikasi lintas sesi, &amp; relaksasi terkendali (<code>allow_relaxation</code>)</li>
      <li>• Kalibrasi <em>cold-start</em> (6 butir sekali per siswa) + penjagaan tebakan cepat (RTE) &amp; keluar aplikasi</li>
      <li>• Saji petunjuk <code>pregenerated</code> (&lt; 50 ms), T1–T3 (<code>deterministic_t3_engine</code>), &amp; Top-3 Stuck</li>
    </ul>
  </div>

  <div style="height:66px; display:flex; justify-content:center; align-items:center; flex-shrink:0;">
    <svg width="100%" height="66" viewBox="0 0 1248 66" preserveAspectRatio="none">
      <line x1="624" y1="0" x2="624" y2="28" stroke="#64748b" stroke-width="2.8"/>
      <line x1="296" y1="28" x2="952" y2="28" stroke="#64748b" stroke-width="2.8"/>
      <line x1="296" y1="28" x2="296" y2="60" stroke="#64748b" stroke-width="2.8"/>
      <line x1="952" y1="28" x2="952" y2="60" stroke="#64748b" stroke-width="2.8"/>
      <polyline points="287,52 296,62 305,52" fill="none" stroke="#64748b" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>
      <polyline points="943,52 952,62 961,52" fill="none" stroke="#64748b" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
  </div>

  <div style="display:grid; grid-template-columns:1fr 80px 1fr; align-items:stretch;">
    <div class="card card-stone" style="padding:22px 24px;">
      <div class="title" style="font-size:28px;">Web siswa</div>
      <div class="body-txt" style="font-size:20px; color:#57534e;">Mobile-first · kuis adaptif, petunjuk, &amp; tes A/B</div>
    </div>
    <div></div>
    <div class="card card-stone" style="padding:22px 24px;">
      <div class="title" style="font-size:28px;">Dasbor guru &amp; SQLite WAL</div>
      <div class="body-txt" style="font-size:20px; color:#57534e;">WebSocket real-time · Top-3 Stuck &amp; log append-only</div>
    </div>
  </div>
</div>
"""


def wrap_html(title: str, body: str, extra_css: str = "") -> str:
    return f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<title>{title}</title>
<style>{load_fonts_css()}</style>
<style>{BASE_CSS}
  code {{ font-family: "JetBrains Mono", monospace; font-size: 0.92em; background: rgba(255,255,255,0.65); padding: 1px 6px; border-radius: 6px; }}
  {extra_css}
</style>
</head>
<body>{body}</body>
</html>"""


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("Gambar 2.1", GAMBAR_2_1_BODY, 1360, 1500, OUT_DIR / "gambar_2_1_voip.png"),
        ("Gambar 2.2", GAMBAR_2_2_BODY, 1360, 1380, OUT_DIR / "gambar_2_2_voip.png"),
    ]
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for title, body, vw, vh, out_png in specs:
            page = browser.new_page(viewport={"width": vw, "height": vh}, device_scale_factor=2)
            page.set_content(wrap_html(title, body), wait_until="load")
            page.evaluate("() => document.fonts.ready")
            page.wait_for_timeout(120)
            page.screenshot(path=str(out_png), full_page=False)
            page.close()
            print(f"Wrote {out_png} ({out_png.stat().st_size} bytes)")
        browser.close()


if __name__ == "__main__":
    main()
