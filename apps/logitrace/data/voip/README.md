# Bank Soal VoIP (TP 2.3) — draf

Status: **draf_ai**, belum ditelaah guru/pakar. **Bank aktif runtime secara default** (`LOGITRACE_BANK=voip`, lihat `backend/app/content_bank.py`); bank nirkabel tetap tersedia dengan `LOGITRACE_BANK=nirkabel`. Saat aplikasi start, seeder memuat bank aktif dan menonaktifkan (tidak menghapus) KC dan butir bank lain. Petunjuk diambil berurutan: L1/L3 per indikator, L2 per butir, lalu per KC.

| Berkas | Isi |
|---|---|
| `kcs_voip.json` | 9 KC (V01–V09) + prasyarat |
| `dag_voip.json` | Graf prasyarat runtime (harus sama dengan `kcs_voip.json`) |
| `indikator_voip.json` | CP, TP 2.3 + turunan 2.3.1–2.3.6, 27 indikator (3 per KC) |
| `items_voip.json` | 108 butir kontekstual: 4 per indikator, 12 per KC (4 mudah, 4 sedang, 4 sulit), label Bloom, fase Jonassen, indikator, `hint_item` (petunjuk L2 per butir). 6 butir kalibrasi (2/2/2) dari 4 KC materi P1, termasuk akar DAG |
| `hints_indikator_voip.json` | Petunjuk L1 (mengarahkan perhatian) dan L3 (kerangka berpikir) per indikator, 27 × 2 |
| `hints_voip.json` | Petunjuk per KC level 1–3, format sama dengan `fallback_hints/static_hints.json` (cadangan bila runtime belum membaca petunjuk per indikator) |
| `validate_voip_bank.py` | Validator: konsistensi KC/indikator/TP, DAG, 4 butir per indikator, kalibrasi, sebaran kunci, kebocoran semua petunjuk (AnswerLeakageGuard runtime), isyarat panjang opsi |
| `pre_post_test_voip.json` | Tes pre/post **two-tier**, bentuk paralel A dan B: 20 butir target (4 per fase Jonassen) + 4 butir kontrol NEDV fiber optik (TP 2.4/2.5) per bentuk; skor 0/1/2; pasangan A–B sama fase, KC, indikator, level, dan kesulitan |
| `validate_voip_prepost.py` | Validator tes: jumlah per fase, kesetaraan pasangan, sebaran kunci jawaban dan alasan, isyarat panjang opsi/alasan, **tidak tumpang tindih** dengan bank formatif (kemiripan teks < 0,60) |
| `export_prepost_telaah.py` | Ekspor `docs/tes_pre_post_voip_telaah.xlsx` (kisi-kisi, bentuk A, bentuk B, lembar kesetaraan) |
| `_build_voip_prepost_draft.py` | Generator draf tes. **Jangan dijalankan ulang setelah JSON ditelaah** |
| `_build_voip_bank_draft.py` | Generator draf awal. **Jangan dijalankan ulang setelah JSON ditelaah**: akan menimpa hasil telaah |

Telaah guru dilakukan di `docs/kisi_kisi_bank_soal_voip.xlsx`, lalu perubahannya dipindahkan ke `items_voip.json` dan `label_status` diubah menjadi `ditinjau_guru`.

```bash
python data/voip/validate_voip_bank.py
python data/l2_item_bank/export_kisi_kisi.py --items data/voip/items_voip.json --indikator data/voip/indikator_voip.json --kcs data/voip/kcs_voip.json --title "Kisi-kisi Bank Soal VoIP (TP 2.3) LogiTrace" --out docs/kisi_kisi_bank_soal_voip.xlsx
```

## Pipeline RAG (dijalankan di muka, sebelum kelas)

| Langkah | Berkas | Keterangan |
|---|---|---|
| Basis pengetahuan | `kb/miskonsepsi_voip.json`, `tools/build_kb_voip.py` → `kb/kb_voip.json` | 96 potongan: definisi KC, 27 indikator, 27 miskonsepsi, kartu gejala → cek, 8 skenario gangguan, 15 langkah jobsheet |
| Retrieval | `backend/app/rag/kb_retriever.py` | BM25 + bobot KC; tanpa embedding/vector DB; deterministik, luring |
| Generation | `tools/rag_pregenerate.py --task hints` / `--task labels` | LLM (DeepSeek bawaan) diberi stem + KC/indikator + potongan hasil retrieval; opsi dan kunci tidak dikirim. Hasil: `rag/hints_rag_voip.json`, `rag/labels_rag_voip.json` (dengan sumber, model, waktu, hash prompt) |
| Guard | AnswerLeakageGuard runtime | Setiap petunjuk dicek terhadap kunci dan opsi butirnya |
| Telaah guru | `tools/rag_review.py export` → `docs/telaah_petunjuk_rag_voip.xlsx` → `import` | Setuju/Revisi/Tolak + skor 1–4 (data E2) |
| Runtime | `LOGITRACE_HINT_MODE=pregenerated` (bawaan) | Petunjuk RAG berstatus `ditinjau_guru` dipakai lebih dulu; bila tidak ada, petunjuk terkurasi. Kelas tidak butuh internet |

Kunci API: isi `DEEPSEEK_API_KEY` di `.env` sendiri, lalu jalankan `python tools/rag_pregenerate.py --task hints --limit 5` untuk mencoba.
