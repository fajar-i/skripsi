# Skripsi LogiTrace — instruksi untuk sesi AI

Proyek skripsi S1 Pendidikan Ilmu Komputer UPI: LogiTrace, evaluasi formatif adaptif (RAG-KT) dalam pembelajaran Station Rotation, materi layanan VoIP (TP 2.3), XI TKJ 1 SMKN 4 Bandung (39 siswa), intervensi mulai ±12 Januari 2027.

**Sebelum bekerja, baca berurutan:**
1. `master/panduan_pengerjaan_instrumen.md` — target, definisi "instrumen selesai", aturan kerja wajib, paket kerja WP1–WP13, perintah.
2. `master/catatan_keputusan_metodologis.md` — keputusan KM-01–KM-07 beserta alasannya. Jangan memutuskan ulang; keputusan baru = entri KM baru.
3. `master/todo_logitrace_lanjutan.md` — status terkini (rujukan utama; arsip `paper SLR/` dipindah ke `master/old/slr/`).

**Aturan paling penting (detail di panduan §4):**
- Repo `fajar-i/skripsi` publik: jangan commit data pribadi, jobsheet pihak ketiga, atau `.env`; jangan pernah menampilkan isi `.env`.
- Opsi jawaban, kunci, dan data siswa tidak pernah dikirim ke LLM.
- Jangan menjalankan ulang `_build_voip_bank_draft.py` / `_build_voip_prepost_draft.py` (menimpa data yang sudah ditelaah).
- Proposal docx hanya diubah lewat tracked changes (`proposal/tools/tracked.py`); berkas asli tidak disentuh.
- Test aplikasi harus lulus: `cd apps/logitrace && python -m pytest -q`.
- Tidak ada uji coba butir (KM-02); validitas isi lewat Aiken's V.
- Dokumen dan instrumen ditulis dalam Bahasa Indonesia formal.
- Setelah selesai: perbarui `master/todo_logitrace_lanjutan.md`, salin berkas yang berubah ke `master/`, laporkan yang belum diverifikasi.

`apps/AGENTS.md` dan `master/tanya-jawab-penguji-rag-kt.md` telah diselaraskan dengan rancangan VoIP dan KM-01–KM-07 (8 Des 2026).
