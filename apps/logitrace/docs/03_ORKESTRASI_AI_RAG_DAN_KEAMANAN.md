# MODUL 03: ORKESTRASI RAG DI MUKA, LAYANAN GURU, & KEAMANAN

> **Baseline Terkini (Desember 2026):** Selaras dengan **KM-04 & KM-06** (`master/catatan_keputusan_metodologis.md`) dan `apps/AGENTS.md`. Pipeline RAG dijalankan **di muka** menggunakan **BM25 + DeepSeek (`deepseek-chat`)**; saat kelas berlangsung, sistem berjalan **luring tanpa internet** pada mode `LOGITRACE_HINT_MODE=pregenerated` (< 50 ms) dan tanpa `pgvector` atau `Ollama`.

## Pipeline RAG Terkendali, Zero-Answer/Zero-PII Isolation, & Pelindungan Data

---

### 1. Spesialisasi Layanan Pedagogis LogiTrace

| Layanan | Implementasi | Kapan Berjalan | Mekanisme Aktual |
|:---|:---|:---|:---|
| **T1 — Pelabelan Butir** | `tools/rag_pregenerate.py --task labels` (riset) & `rag/labeling_service.py` (dasbor) | **Di muka** (bank riset) & *offline* (antrean guru) | Pipeline riset memakai BM25 + DeepSeek (`labels_rag_voip.json`) untuk dibandingkan vs konsensus pakar (E1). Dasbor guru memakai pencocokan kata kunci deterministik (tanpa LLM/pgvector). |
| **T2 — Petunjuk Sokratik** | `tools/rag_pregenerate.py --task hints` & `rag/hint_service.py` | **Di muka** (pembangkitan) → **Saat kelas (`pregenerated`)** | 324 petunjuk (108 × 3 level, ≤ 60 kata) dibangkitkan di muka via BM25 + DeepSeek, disaring `AnswerLeakageGuard`, lalu ditelaah guru (`ditinjau_guru`). Saat kelas disajikan lokal (< 50 ms) dengan penalti $h = 0{,}5$. |
| **T3 — Dasbor & Ringkasan Sesi** | `routers/teacher_ambient.py` & `rag/summary_service.py` | **Real-time / Akhir sesi** | WebSocket memantau *Top-3 Stuck Students*, peta panas $39 \times 9$, RTE, dan keluar aplikasi. Ringkasan sesi & *peer-tutoring* (Tutor $m \ge 0{,}70$, Mentee $m \le 0{,}45$, maks 2 mentee/tutor) otomatis memakai *deterministic fallback* lokal saat luring. |

---

### 2. Alur Pipeline RAG di Muka & Penyajian Luring (KM-04)

```text
[TAHAP PERSIAPAN DI MUKA — Daring oleh Peneliti sebelum Kelas]
  KB VoIP (96 potongan) ──► BM25 Retriever (`kb_retriever.py`)
                                  │
  Stem Butir + KC/Indikator ──────┼──► `PIIScrubber` (Tanpa Opsi, Kunci, atau Data Siswa)
                                  ▼
                       `SecureLLMClient` -> DeepSeek (`deepseek-chat`, T=0)
                                  │
                                  ▼
                       `AnswerLeakageGuard` + Anti-XSS (`guardrails.py`)
                                  │
                                  ▼
                       Telaah Guru (`tools/rag_review.py` -> `ditinjau_guru`)

[TAHAP PELAKSANAAN DI KELAS — Luring Penuh via AP Khusus Tanpa Internet]
  Siswa Klik "Minta Petunjuk" ──► `HintService` (`LOGITRACE_HINT_MODE=pregenerated`)
                                      ├─ 1. Petunjuk RAG berstatus `ditinjau_guru`/`divalidasi_pakar` (< 50 ms)
                                      ├─ 2. Cadangan terkurasi (Indikator L1/L3 → Butir L2 → KC) (< 50 ms)
                                      └─ 3. Petunjuk generik (jika cadangan belum tersedia)
```

*Catatan:* Mode `live` (memanggil LLM saat kelas dengan batas 3,0 detik) dan penyedia alternatif `9router` tetap tersedia secara teknis di `secure_client.py`, namun **tidak dipakai** dalam intervensi Januari 2027 (KM-04).

---

### 3. Arsitektur Keamanan & Kepatuhan Pelindungan Data (KM-06 & UU PDP)

#### A. Prinsip Zero-Answer & Zero-PII Isolation
1. **Tidak Pernah Mengirim Data Siswa atau Kunci Jawaban ke LLM:** Opsi jawaban, kunci jawaban, serta data siswa (`std_01`–`std_39`, riwayat jawaban, waktu respons, persetujuan) **tidak pernah keluar dari SQLite lokal laptop peneliti**.
2. **Pre-Flight Sanitization (`PIIScrubber`):** Sebagai lapisan pengaman tambahan di `secure_client.py`, regex menyensor NISN, NIK, nomor telepon (`+62`/`08xx`), email, kode siswa, nama yang diperkenalkan eksplisit, dan nama sekolah sebelum pemanggilan API.
3. **Keterangan pada Halaman Persetujuan (`consent.py`):** Siswa diberi tahu secara eksplisit bahwa teks soal/materi diproses di muka oleh DeepSeek tanpa data siswa atau kunci jawaban, dan data interaksi disimpan secara anonim di laptop peneliti.

#### B. Credential, Transport, & Post-Flight Guardrail
- **Kredensial Lokal:** `DEEPSEEK_API_KEY`, `LOGITRACE_TEACHER_PASSWORD`, `LOGITRACE_SECRET_KEY`, dan `LOGITRACE_RESEARCHER_CONTACT` disimpan hanya di `.env` lokal (di-ignore Git; tidak pernah dikirim ke browser siswa dan disensor dalam log).
- **Post-Flight Guard (`guardrails.py` & Telaah Guru):**
  - `AnswerLeakageGuard` menolak petunjuk yang menyebut opsi atau teks kunci jawaban maupun frasa pembocor (uji 24 Nov 2026: menangkap dan menolak 3 dari 324 petunjuk mentah).
  - `html.escape()` membersihkan keluaran HTML.
  - Guru mitra menelaah seluruh 324 petunjuk (`Setuju/Revisi/Tolak` + skor 1–4) terutama untuk menyaring kebocoran makna tersirat pada Level 2.

---

### 4. Penyedia LLM yang Didukung (`backend/app/rag/secure_client.py`)

| Penyedia | Status | Endpoint | Model Default | Pemakaian |
|:---|:---|:---|:---|:---|
| **DeepSeek API** | **Default (KM-04)** | `https://api.deepseek.com/chat/completions` | `deepseek-chat` | Pembangkitan label & petunjuk **di muka** (`tools/rag_pregenerate.py`) |
| **9router (Local Proxy)** | Opsi teknis lama | `http://localhost:20128/v1/chat/completions` | `ag/gemini-3.8-flash-low` | Dipertahankan di kode untuk uji/kompatibilitas; tidak dipakai di kelas |
| **Ollama / Groq** | Tidak digunakan | — | — | Dihapus dari konfigurasi runtime |
