# Evaluasi E1 — Validitas Pemetaan Semantik Pipeline RAG

- **Waktu evaluasi:** `2026-12-25T05:44:05+00:00`
- **Model RAG:** `deepseek` / `deepseek-chat` (diperbarui: `2026-11-24T07:43:24+00:00`)
- **Cakupan:** `108` / `108` butir (status referensi: `{'draf_ai': 108}`)

| Dimensi | n | Akurasi | Cohen's κ | Weighted κ | Interpretasi | Target ≥ 0,60 |
|---|---:|---:|---:|---:|---|:---:|
| `kc_id` | 108 | 95.4% | 0.9479 | – | hampir sempurna (almost perfect) | YA |
| `indikator_id` | 108 | 92.6% | 0.9231 | – | hampir sempurna (almost perfect) | YA |
| `jonassen_phase` | 108 | 68.5% | 0.5944 | – | sedang (moderate) | BELUM |
| `bloom_level` | 108 | 63.0% | 0.5223 | 0.7711 | sedang (moderate) | BELUM |
| `difficulty` | 108 | 48.1% | 0.2222 | 0.3913 | cukup (fair) | BELUM |

> **Catatan:** Seluruh butir referensi masih berstatus draf (`draf_ai`). Setelah telaah pakar P1 & P2 selesai (`aiken_v.py --mark`), jalankan ulang `python tools/rag_pregenerate.py --task labels --overwrite` lalu jalankan kembali `python evals/e1_semantic_mapping.py --only-validated` untuk angka E1 final.
