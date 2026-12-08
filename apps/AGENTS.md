# AGENTS.md — LogiTrace (RAG-KT) Project Directives

> **Project:** LogiTrace — Web Evaluasi Formatif Adaptif Berbasis Knowledge Tracing & RAG dalam Pembelajaran Station Rotation untuk SMK TKJ (Materi Layanan VoIP, TP 2.3)  
> **Primary References:** `../CLAUDE.md`, `../master/panduan_pengerjaan_instrumen.md`, `../master/catatan_keputusan_metodologis.md`, `../master/todo_logitrace_lanjutan.md`  
> **Runtime Stack:** Python 3.13 / FastAPI, SQLite (WAL mode + `busy_timeout=30000`, additive migrations), Vanilla HTML/JS + Tailwind CSS (mobile-first), DeepSeek (`deepseek-chat`) for offline pre-generated RAG pipeline + BM25 lexical retrieval (no Ollama, no pgvector, no Redis).

---

## 1. Core Operating Principles

1. **Deterministic Cognitive Engine (L3 Runtime < 10 ms):**
   - Cognitive state updates ($m$) and probability estimation ($\hat{p}$) MUST remain strictly deterministic and rule-based.
   - NEVER use an LLM to predict student mastery or select items directly.
   - Formulas:
     $$\hat{p}(q) = \sigma\big(\mathrm{logit}(m_{s, k_q}) + \theta_{d_q}\big), \quad \theta_1=+0.9, \ \theta_2=0.0, \ \theta_3=-0.9$$
     $$m \leftarrow \begin{cases} m + \alpha_d (1 - m) h, & \text{if } r = 1 \\ m - \gamma_d m, & \text{if } r = 0 \end{cases}$$
     Where $m \in [0.02, 0.98]$ (clipped), $h=1.0$ (no hint) or $h=0.5$ (hint used).
   - **Response-Time Effort (RTE) & Focus Tracking:** Rapid guesses (below item-length reading threshold, 3–10 s, server-measured) are flagged (`is_rapid_guess`) and excluded from mastery updates and E3 prediction evaluation; app-leave events (`focus_events`) are recorded descriptively without modifying mastery.

2. **Pre-Generated RAG Pipeline & Zero Answer/PII Leakage (KM-04):**
   - Curriculum knowledge base (`data/voip/rag/`, 96 chunks) is indexed with **BM25** and processed offline with **DeepSeek (`deepseek-chat`)** to produce 108 item labels and 324 Socratic hints (108 items × 3 levels), followed by automated leakage guard and teacher review (`ditinjau_guru`).
   - Classroom runtime defaults to `LOGITRACE_HINT_MODE=pregenerated` (< 50 ms, zero internet required, isolated lab AP without WAN). `live` mode exists only as a technical option.
   - **Strict Privacy Rule:** Answer options, answer keys, and student data are NEVER sent to DeepSeek. Only item stems, KC/indicator specs, and KB chunks are sent during offline generation, guarded by `PIIScrubber`.

3. **Strict Audit Trail (Append-Only) & Frozen Analysis Rules (KM-02, KM-07):**
   - Tables `interactions`, `test_responses`, `sus_responses`, and `angket_responses` are append-only (`UPDATE`/`DELETE` prohibited on logs).
   - Cold-start calibration items 1–6 have `is_calibration = TRUE` and are excluded from E3 predictive accuracy calculations.
   - `tools/analisis_butir_prepost.py` encodes the frozen pre-test item analysis rule (KM-02, KM-07) with SHA-256 verification. **Do NOT modify it after pre-test starts.**
   - Do NOT re-run `_build_voip_bank_draft.py` or `_build_voip_prepost_draft.py` (they overwrite curated JSON files).

4. **Verification & Public Repo Safety:**
   - Run `cd apps/logitrace && python -m pytest -q` after every code change (117+ tests must pass; VoIP validators must pass).
   - The repository (`fajar-i/skripsi`) is **public**: never commit `.env`, personal data, third-party jobsheets, `docs/validasi_terisi/`, `backups/`, `gladi/`, or `*.db-wal`/`*.db-shm`. Never print `.env` contents.

---

## 2. Domain & Research Configuration

| Parameter | Current Value |
|---|---|
| Domain | Layanan VoIP (TP 2.3), Kurikulum Merdeka Fase F TKJ |
| Class / Sample | XI TKJ 1 SMKN 4 Bandung, **39 students** (`LOGITRACE_CLASS_SIZE=39`), 20 PCs (1:2) |
| Formative Bank | **9 KCs**, **27 indicators** (Bloom C1–C5 + Jonassen 5 phases), **108 items** (4/indicator) |
| Pre/Post Test | Form A (pre-test) & Form B (post-test), non-counterbalanced (KM-01); 20 target + 4 NEDV (fiber optic) two-tier items per form, graded 0/1/2 |
| Consent & Instruments | Electronic consent gate (`consent_at`, KM-06), in-app SUS (10 items), 3-item help-seeking survey |
| Default Env Vars | `LOGITRACE_BANK=voip`, `LOGITRACE_LLM_PROVIDER=deepseek`, `LOGITRACE_HINT_MODE=pregenerated`, `LOGITRACE_RTE=on` |

---

## 3. Directory & Component Conventions

```text
logitrace/
├── data/
│   ├── voip/          # Active VoIP bank (9 KCs, 27 indicators, 108 items, pre/post A&B, RAG KB/hints/labels)
│   └── l2_item_bank/  # Legacy wireless bank (used by regression tests via tests/conftest.py)
├── backend/app/       # FastAPI app, L3 deterministic engine + RTE, pre/post tests, consent, SUS, angket, SQLite WAL
├── frontend/          # Student mobile-first UI (quiz, test, consent, SUS, angket) & Teacher ambient dashboard
├── tools/             # RAG pipeline, Aiken's V, frozen item analysis, SUS/expert recaps, lab readiness & load test
├── docs/              # Validation workbooks, non-test instruments, AP/gladi guide
├── evals/             # Empirical evaluation scripts & results (E1–E6)
└── tests/             # Pytest suite (legacy wireless regression + VoIP, pre/post, consent, SUS, angket, item analysis)
```
