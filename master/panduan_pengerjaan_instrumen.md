# Panduan Pengerjaan Instrumen LogiTrace (untuk sesi AI berikutnya)

**Dibuat:** 25 November 2026. **Target:** semua instrumen penelitian **selesai dan valid sebelum ±12 Januari 2027** (awal intervensi). Libur akhir Desember dianggap tidak dapat dipakai untuk kegiatan di sekolah.

> **Baca dulu, berurutan:** (1) berkas ini, (2) `master/catatan_keputusan_metodologis.md` (KM-01–KM-07, alasan setiap keputusan), (3) `master/todo_logitrace_lanjutan.md` (status terkini). Jangan memutuskan ulang hal yang sudah ada di catatan keputusan; bila menemukan alasan kuat untuk mengubahnya, tanyakan pengguna dan catat sebagai entri KM baru.

---

## 1. Konteks singkat

| Hal | Nilai |
|---|---|
| Peneliti | Mahasiswa S1 Pendidikan Ilmu Komputer UPI (skripsi) |
| Arahan dosen pembimbing | Selesaikan sampai instrumen selesai; cara diserahkan ke peneliti selama **valid** |
| Sekolah / kelas | SMKN 4 Bandung, XI TKJ 1, **39 siswa**, lab 20 PC |
| Materi intervensi | **Layanan VoIP, TP 2.3** (Kurikulum Merdeka Fase F TKJ), 4–5 pertemuan @ 3 JP, mulai ±12 Jan 2027 |
| Model pembelajaran | Station Rotation 2 zona: Zona A praktik PC, Zona B asesmen adaptif LogiTrace di HP; peneliti = *roving teacher* |
| Desain | Pra-eksperimen satu kelompok pretest–posttest + kontrol NEDV (fiber optik) + analisis dosis-respons parsial non-sirkular terkontrol *pre-test* + E3 4 *baseline* (termasuk BKT prior standar) |
| Sistem | LogiTrace: FastAPI + SQLite, mesin penguasaan deterministik, seleksi ZPD + DAG, pipeline RAG di muka (DeepSeek), mode petunjuk `pregenerated` |
| Bahasa dokumen | Bahasa Indonesia formal untuk naskah dan instrumen |

## 2. Definisi "instrumen selesai"

Instrumen dianggap selesai bila **semua** baris berikut berstatus ✔. Status terkini dicatat di to-do.

| ID | Instrumen | Selesai bila |
|---|---|---|
| I1 | Bank soal formatif (108 butir, 27 indikator) | Ditelaah **2 penelaah (1 dosen ahli [P1] & 1 guru TKJ mitra [P2])**; Aiken's V ≥ 0,70 deskriptif (`V` diskret + kesepakatan ≥ 3); butir gagal direvisi; `label_status = divalidasi_pakar`; kisi-kisi diekspor ulang; validator lulus |
| I2 | Tes troubleshooting pre/post (Bentuk A pre, B post; 20 target + 4 NEDV per bentuk, two-tier) | Aiken's V ≥ 0,70 (`P1` & `P2`); lembar Kesetaraan A–B diisi; JSON memakai aturan KM-01; validator lulus; aturan analisis butir KM-02 sudah dikodekan sebelum pre-test |
| I3 | Petunjuk Sokratik RAG (324 = 108 × 3) | Ditelaah guru (324 petunjuk: Setuju/Revisi/Tolak + skor 1–4), diimpor, butir yang dipakai berstatus `ditinjau_guru` dengan guard `ok`; **subsampel 54 (`D1`)** dinilai dosen untuk `ICC(2,1)` E2 |
| I4 | Lembar validasi ahli media (LORI 2.0) dan ahli materi | Lembar siap isi (xlsx/docx) sesuai Lampiran 1–2 proposal; skrip rekap |
| I5 | Kuesioner SUS (10 butir, Bahasa Indonesia) | Tersedia untuk siswa setelah post-test (di aplikasi atau Google Form) + skrip skor Brooke |
| I6 | Angket singkat "penyebab bertanya ke guru" (3 butir, opsional) | Tersedia setelah pre-test |
| I7 | Lembar observasi keterlaksanaan + tally observer | Lembar cetak per pertemuan (modul ajar Lampiran 7) + data fidelity dari log |
| I8 | Pedoman wawancara guru | Daftar pertanyaan semi-terstruktur (kepraktisan dasbor, beban kerja) |
| I9 | Modul ajar VoIP | Isian ⟦…⟧ terisi bersama guru; versi final docx/pdf |
| I10 | Aplikasi siap lapangan | Mode pre/post-test, halaman persetujuan, 39 akun + kartu login, petunjuk RAG terpakai, gladi AP + 39 HP lulus |
| I11 | Bab 3 proposal selaras | Semua dampak di catatan keputusan sudah tertulis di proposal (tracked changes) |

## 3. Peta berkas penting

| Apa | Di mana |
|---|---|
| Dokumen versi terbaru (salinan) | `master/` (indeks: `master/README.md`) |
| Catatan keputusan | `master/catatan_keputusan_metodologis.md` |
| To-do | `master/todo_logitrace_lanjutan.md` (rujukan utama; salinan arsip `paper SLR/` di `master/old/slr/paper SLR/`) |
| Proposal (revisi, tracked changes) | `proposal/proposal_skripsi_bab_1_2_3_revisi_voip.docx` (berkas asli `proposal_skripsi_bab_1_2_3.docx` **jangan diubah**) |
| Alat revisi docx | `proposal/tools/tracked.py` (mesin tracked changes) + `revise_proposal.py` (ronde-1: 8 Des, diarsipkan ke `proposal/old/`) + `audit_trim_proposal.py` (ronde-2: 13 Des + Perbaikan #2) |
| Modul ajar | `modul_ajar/Modul_Ajar_VoIP_TP2.3_v2.docx` & `modul_ajar/_sumber_md/draf_modul_ajar_voip_v2.md` (`v1` diarsipkan di `old/`) |
| Aplikasi | `apps/logitrace/` (backend `backend/app/`, frontend `frontend/`, data `data/`, alat `tools/`, test `tests/`) |
| Bank VoIP + tes + RAG | `apps/logitrace/data/voip/` (README di sana menjelaskan setiap berkas) |
| Lembar telaah | `apps/logitrace/docs/kisi_kisi_bank_soal_voip.xlsx`, `tes_pre_post_voip_telaah.xlsx`, `telaah_petunjuk_rag_voip.xlsx` |
| Audit terakhir | `master/old/slr/paper SLR/audit_master_2026-11-24.md` |
| Artikel | `master/draf_artikel_logitrace_sinta3_v3.md` (sumber arsip di `master/old/slr/paper SLR/`; v4 nanti) |

## 4. Aturan kerja wajib

1. **Repo GitHub `fajar-i/skripsi` bersifat publik.** Jangan commit dokumen berdata pribadi (surat izin, deskripsi penelitian berisi NIM/telepon), jobsheet pihak ketiga (`modul_ajar/rujukan/*.docx|pdf|md` selain transkripsi), atau `.env`. Jangan pernah menampilkan isi `.env` di keluaran; ubah hanya baris yang perlu dengan skrip yang tidak mencetak nilai.
2. **Kunci API** (`DEEPSEEK_API_KEY`) diisi pengguna sendiri. Pipeline yang memanggil DeepSeek hanya mengirim teks butir/KC/indikator/potongan basis pengetahuan; **opsi jawaban, kunci, dan data siswa tidak pernah dikirim**.
3. **Jangan menjalankan ulang generator** `apps/logitrace/data/voip/_build_voip_bank_draft.py` atau `_build_voip_prepost_draft.py`: keduanya menimpa JSON yang sudah ditelaah. Ubah JSON langsung, lalu jalankan validator.
4. **Proposal docx:** semua perubahan sebagai *tracked changes* atas nama "Claude (revisi VoIP)". Sebelum menimpa berkas revisi, cek apakah pengguna sudah mengubahnya (bandingkan waktu ubah dengan `master/` atau tanyakan). Bila pengguna sudah meng-Accept/Reject di Word, jangan membangun ulang dari berkas asli; unpack berkas revisi dan terapkan edit baru dengan `tracked.py`. Validasi dengan skrip `validate.py` dari skill docx dan buka di Word (COM) untuk memastikan berkas terbaca.
5. **Test harus lulus** setelah setiap perubahan kode: `cd apps/logitrace && python -m pytest -q` (saat ini **132** lulus, termasuk `tests/test_multi_session_and_evals.py` dan `tests/test_e2_and_two_raters.py`). Test regresi lama memakai bank nirkabel (diatur di `tests/conftest.py`); bank VoIP diuji di `tests/test_voip_bank.py`.
6. **Tidak ada uji coba butir** (KM-02). Jangan menyarankannya lagi; validitas isi lewat Aiken's V, analisis empiris dari pre-test dengan aturan yang dibekukan sebelum post-test.
7. **Jangan mengklaim fitur yang tidak ada** di naskah (pelajaran dari audit: embedding/pgvector, LLM real-time sebagai inti). RAG di LogiTrace = basis pengetahuan + BM25 + pembangkitan DeepSeek di muka + guard + telaah guru.
8. Setelah selesai satu paket kerja: perbarui to-do (status + tanggal), salin berkas yang berubah ke `master/`, dan sebutkan apa yang belum diverifikasi.

## 5. Perintah yang sering dipakai

```bash
cd apps/logitrace
python -m pytest -q                                   # semua test
python data/voip/validate_voip_bank.py                # validator bank 108 butir
python data/voip/validate_voip_prepost.py             # validator tes pre/post
python tools/build_kb_voip.py                         # bangun ulang basis pengetahuan RAG
python tools/rag_pregenerate.py --task hints|labels   # pipeline RAG (butuh DEEPSEEK_API_KEY; melanjutkan otomatis)
python tools/rag_review.py export|import              # lembar telaah petunjuk RAG
python data/l2_item_bank/export_kisi_kisi.py --items data/voip/items_voip.json --indikator data/voip/indikator_voip.json --kcs data/voip/kcs_voip.json --title "Kisi-kisi Bank Soal VoIP (TP 2.3) LogiTrace" --out docs/kisi_kisi_bank_soal_voip.xlsx
python data/voip/export_prepost_telaah.py             # lembar telaah tes pre/post
# server lokal (dari folder apps/logitrace/): python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --workers 1
```

Variabel lingkungan aplikasi: `LOGITRACE_BANK=voip`, `LOGITRACE_LLM_PROVIDER=deepseek`, `LOGITRACE_HINT_MODE=pregenerated`, `LOGITRACE_RTE=on` (lihat `apps/logitrace/.env.example`).

## 6. Paket kerja (urutan disarankan)

Setiap paket: tujuan → langkah → berkas → kriteria selesai. **Siapa:** *AI* = sesi AI bisa mengerjakan penuh; *Peneliti* = butuh tindakan pengguna/guru/penelaah.

### WP1 — Selaraskan tes pre/post dengan KM-01 (AI) — ✔ selesai 6 Des 2026
- Ubah `data/voip/pre_post_test_voip.json`: `administration.counterbalancing` → "Tidak bersilang: semua siswa Bentuk A saat pre-test, Bentuk B saat post-test (KM-01)"; `pretest`/`posttest` menyebut bentuknya.
- Perbarui `export_prepost_telaah.py` (teks Petunjuk) dan ekspor ulang `docs/tes_pre_post_voip_telaah.xlsx`; salin ke `master/`.
- Selesai bila validator lulus dan teks "bersilang/absen ganjil" tidak tersisa di data, lembar telaah, dan modul ajar (Lampiran/kegiatan P1).

### WP2 — Mode pre/post-test di aplikasi (AI) — ✔ selesai 6 Des 2026
> **Hasil:** `backend/app/routers/prepost_tests.py` (prefix `/api/tests`), model `TestSession`/`TestAttempt`/`TestResponse` di `db/models.py`, `content_bank.load_prepost()`, layar siswa `frontend/student/test.js`, panel guru `frontend/teacher/tests.js`, test `tests/test_prepost.py`. Kolom CSV ekspor (masukan WP4): `student_code, kind, form, item_id, pair_id, phase, is_nedv, choice, correct_option, reason, correct_reasoning, tier1_correct, tier2_correct, score, response_time_ms, server_elapsed_ms, left_app_count, away_ms_total, answered_at`. Status percobaan: `FINISHED`, `TIMED_OUT`, `CLOSED` (ditutup guru). Siswa wajib memilih kedua bagian sebelum menyimpan; butir yang belum dijawab saat waktu habis tidak punya baris (WP4 memperlakukannya sebagai skor 0). Urutan butir dan opsi tetap sesuai instrumen (tidak diacak). Angket 3 butir belum dibuat (pindah ke WP10).
> Spesifikasi awal di bawah dipertahankan sebagai acuan.
- Sumber butir: `data/voip/pre_post_test_voip.json` (Bentuk A untuk pre, B untuk post). Butir NEDV ikut dalam tes yang sama.
- Model data (migrasi aditif seperti `_ADDED_COLUMNS` di `db/database.py`): tabel `test_attempts` (student_id, kind pre|post, form A|B, started_at, finished_at) dan `test_responses` (attempt_id, item_id, choice, reason, score 0/1/2, response_ms, server_elapsed_ms); keduanya append-only seperti `interactions`.
- Alur: guru membuka tes dari dasbor (token/kode), siswa melihat satu butir per layar: tier 1 (A–D) lalu tier 2 (alasan 1–3); tanpa petunjuk, tanpa umpan balik benar/salah, opsi tidak diacak antarbentuk tetapi boleh diacak urutan tampilnya bila dicatat; batas waktu total sesuai kesepakatan guru (KM-05; bawaan 40 menit); pencatatan keluar aplikasi (`focus_events`) dan waktu server tetap aktif.
- Penskoran (KM proposal §2.8.5): 2 = jawaban & alasan benar; 1 = hanya salah satu benar; 0 = keduanya salah/kosong. Skor target (20 butir, maks 40) dan skor NEDV (4 butir, maks 8) dipisah.
- Ekspor: CSV per siswa per butir (kode anonim) untuk analisis WP4; endpoint guru.
- Test: alur pre → post, bentuk yang benar, penskoran, tidak ada kunci di respons API, batas waktu.
- Selesai bila test lulus dan uji ujung-ke-ujung (seperti `tests/voip_e2e_check.py`) mengerjakan pre-test lengkap untuk 1 siswa.

### WP3 — Lembar validasi pakar + skrip Aiken's V (AI, lalu Peneliti) — ▶ bagian AI selesai 6 Des 2026
> **Hasil:** `tools/build_lembar_validasi.py` (`--penelaah P1 P2`, `1` dosen & `1` guru) → `docs/lembar_validasi_pakar_voip.xlsx` dan `docs/validasi/lembar_validasi_pakar_voip_<kode>.xlsx`. Kode penelaah ada di sel `Petunjuk!B5`; jangan diubah. Lembar terisi disimpan di `docs/validasi_terisi/` (git-ignored karena memuat nama). `tools/aiken_v.py [berkas…] [--out] [--min-v 0.70] [--mark]` → `docs/hasil_aiken_v_voip.xlsx` (beserta distribusi diskret `V` & kesepakatan `≥ 3` untuk `n = 2`). Status butir: `lolos` (V ≥ 0,70 dan semua penelaah memberi skor), `revisi`, `skor belum lengkap`, `belum dinilai`. Skor di luar 1–4 diabaikan dengan peringatan. `--mark` hanya mengubah `label_status` (format JSON tetap). Test: `tests/test_aiken_v.py`, `tests/test_e2_and_two_raters.py`.
> **Sisa:** penelaah (`P1` dosen & `P2` guru) mengisi → jalankan skrip → revisi butir `revisi` (`V < 0,70`, termasuk pasangan `3,3` = `0,667`) di JSON (bukan lewat skrip `_build_*`), jalankan validator, telaah ulang butir yang direvisi → `--mark` → ekspor ulang kisi-kisi dan lembar telaah tes.
- Buat `docs/lembar_validasi_pakar_voip.xlsx`: satu lembar per penelaah; baris = 108 butir bank + 40 butir target tes + 8 butir NEDV; kolom: ID, indikator, teks butir + opsi + kunci, skor kesesuaian 1–4, komentar kejelasan/pengecoh. Lembar petunjuk berisi definisi skala.
- Skrip `tools/aiken_v.py`: baca lembar terisi dari **2 penelaah (`P1`, `P2`)**; V = Σ(r − 1) / [n(c − 1)] dengan c = 4; keluarkan tabel V per butir, daftar butir V < 0,70, rata-rata per KC/indikator; untuk tes, laporkan juga per pasangan A–B.
- Peneliti: kirim ke **2 penelaah (1 dosen ahli `P1` & 1 guru mitra `P2`)**, kumpulkan, jalankan skrip, revisi butir gagal (lewat JSON + validator).
- Selesai bila I1 dan I2 bagian Aiken terpenuhi.

### WP4 — Skrip analisis butir pre-test, dibekukan sebelum post-test (AI) — ✔ selesai 6 Des 2026 (menunggu commit)
> **Hasil:** `tools/analisis_butir_prepost.py` (`pre <csv> [--exclude …]`, `post <csv> --keputusan <hasil pre .json>`), masukan = CSV dari tombol "CSV" panel tes di dasbor guru; keluaran `evals/results/analisis_butir_<pretest|posttest>_<tgl>.json` + `.md`. Rincian yang belum diatur KM-02 ditetapkan di **KM-07**. Test: `tests/test_analisis_butir.py` (butir r negatif → pasangan gugur dan diterapkan ke post-test; > 4 kandidat → tidak ada yang gugur; 2 kandidat dalam satu fase → tidak ada yang gugur; jawaban kosong = 0; pengecualian siswa; proporsi pengecoh).
> **Pembekuan:** SHA-256 skrip saat ini diawali `800414fb4f85f235`. **Jangan mengubah skrip setelah pre-test.** Peneliti: commit (dan sebaiknya beri tag, mis. `aturan-analisis-butir-beku`) sebelum ±12 Januari; hasil pre-test mencatat hash ini, dan analisis post-test memberi peringatan bila hash berubah.
- `tools/analisis_butir_prepost.py` mengikuti **persis** aturan KM-02 (korelasi butir-total terkoreksi, α, α-bila-dihapus, distribusi pengecoh tier 1 & 2; gugur bila r negatif atau r < 0,10 dan α naik; pasangan ikut gugur; maksimum 4 gugur).
- Uji dengan data sintetis di test; tulis keluaran ke `evals/results/analisis_butir_pretest_<tanggal>.json` + ringkasan markdown.
- Commit skrip **sebelum** pre-test berlangsung (bukti aturan dibekukan).

### WP5 — SUS (AI) — ✔ selesai 6 Des 2026
> **Hasil:** butir dan skor di `backend/app/sus.py` (kalimat Lampiran 3; versi `lampiran3-v1`), router `backend/app/routers/sus.py` (`/api/sus/questions|status|submit|results|export.csv`), model `SusResponse` (append-only, satu per siswa), layar `frontend/student/sus.js`, rekap guru di `frontend/teacher/tests.js`, skrip `tools/sus_skor.py`, test `tests/test_sus.py`. Angket hanya terbuka bagi siswa yang sudah memulai tes akhir. Interpretasi: rentang keberterimaan Bangor et al. (2008) dan kata sifat dengan rerata terdekat menurut Bangor et al. (2009); target rerata ≥ 68 (proposal §3.5.5).
- 10 butir SUS versi Bahasa Indonesia (Lampiran 3 proposal) + skala 1–5; tampil setelah post-test di aplikasi (atau ekspor Google Form bila lebih cepat).
- Skrip skor Brooke: butir ganjil (r − 1), genap (5 − r), jumlah × 2,5; interpretasi Bangor et al.
- Selesai bila data SUS 1 siswa uji tersimpan dan skornya benar.

### WP6 — Halaman persetujuan (KM-06) (AI) — ✔ selesai 6 Des 2026
> **Hasil:** teks dan versi di `backend/app/consent.py` (ubah teks = naikkan `CONSENT_VERSION`); `GET /api/auth/consent`, `POST /api/auth/student/consent`; dependensi `require_consented_student` di `auth.py` dipasang pada `/api/quiz/{code}/next`, `/api/quiz/submit`, `/api/quiz/hint`, dan semua endpoint siswa `/api/tests/*` (tidak pada `/api/quiz/focus`); layar `frontend/student/consent.js`; status per siswa di tab Kartu dasbor guru. `LOGITRACE_CONSENT=off` mematikan gerbang. Kontak peneliti dibaca dari `LOGITRACE_RESEARCHER_CONTACT` (`.env` lokal). Penolakan tidak dicatat di aplikasi; siswa yang mundur setelah setuju dicatat peneliti secara manual dan datanya dikeluarkan saat analisis.
- Halaman syarat & ketentuan saat login pertama: tujuan, data yang dicatat (kode anonim, jawaban, waktu jawab, petunjuk, keluar aplikasi), pemrosesan teks soal oleh DeepSeek, hak menolak/mundur tanpa konsekuensi nilai, kontak peneliti (ambil dari pengguna; **jangan** menulis data pribadi ke repo publik — simpan di konfigurasi lokal).
- Kolom `consent_at` pada `students` (migrasi aditif); siswa tanpa persetujuan tidak bisa mulai kuis/tes; dasbor guru menampilkan jumlah yang sudah setuju.

### WP7 — 39 siswa + kartu login (AI) — ✔ selesai 6 Des 2026
> **Hasil:** `seeder.class_size()` (bawaan 39, `LOGITRACE_CLASS_SIZE`), `GET /api/auth/roster` untuk dropdown login; kartu dicetak dari tab Kartu (daftar dinamis, otomatis 39).
- Seeder: `std_01`–`std_39` (sekarang 34). Kartu login yang sudah ada (fitur autentikasi) dicetak ulang untuk 39.
- Pastikan dasbor dan ringkasan menampilkan 39.

### WP8 — Jaringan dan gladi (AI menulis panduan; Peneliti menjalankan) — ▶ bagian AI selesai 6 Des 2026
> **Hasil:** `apps/logitrace/docs/panduan_ap_lab.md` (acuan utama), `jalankan_kelas.bat`, `tools/cek_kesiapan.py`, `tools/cadangkan_db.py`, `tools/uji_beban.py`, `LOGITRACE_STUDENT_URL`. SQLite kini WAL + `busy_timeout` (`db/database.py`) setelah uji beban menemukan galat "database is locked" pada 39 siswa serentak; **salin basis data hanya lewat `cadangkan_db.py`**. Gladi dilakukan pada salinan basis data penelitian, bukan basis data aslinya. Server dijalankan satu proses tanpa `--reload` (state WebSocket dan pembatas login ada di memori).
> **Sisa (Peneliti):** AP, pengaturan laptop, DB penelitian baru, cetak kartu, gladi 11 langkah; catat merek AP, jumlah ponsel serentak, dan hasil di to-do.
- `apps/logitrace/docs/panduan_ap_lab.md`: router khusus tanpa WAN, SSID + sandi, DHCP, laptop via kabel LAN dengan IP tetap, firewall Windows port aplikasi (profil Private), cek client isolation, QR alamat siswa, laptop **tidak** dicolok ke switch VoIP.
- Daftar gladi: 39 HP terhubung, login, 1 putaran kuis + petunjuk, pre-test uji, dasbor guru, cadangan daya.
- Selesai bila gladi di lab lulus (Peneliti mencatat hasilnya di to-do).

### WP9 — Telaah petunjuk RAG dan data E1/E2 (Peneliti, lalu AI)
- Guru mengisi `docs/telaah_petunjuk_rag_voip.xlsx` (324 petunjuk; salinan di `master/`); fokus kebocoran makna pada L2. **Dosen ahli menilai subsampel 54 petunjuk** pada `docs/telaah_petunjuk_rag_voip_subsampel_D1.xlsx` (`python tools/rag_review.py export-subsample`) untuk `ICC(2,1)` E2.
- `python tools/rag_review.py import`; untuk butir yang ditolak, bangkitkan ulang dengan `rag_pregenerate.py --task hints --overwrite` hanya untuk ID terkait (tambahkan opsi `--ids` bila perlu) lalu telaah ulang.
- AI: skrip E1 (κ label RAG `data/voip/rag/labels_rag_voip.json` vs label pakar hasil WP3) dan E2 (`python evals/e2_hint_quality.py` → `ICC(2,1)` + *weighted κ* dari subsampel 54 skor guru vs dosen `D1`).

### WP10 — Instrumen non-tes (AI) — ✔ selesai 6 Des 2026
> **Hasil:** `tools/build_instrumen_nontes.py [--penelaah V1 V2]` → `apps/logitrace/docs/instrumen_nontes/` (lembar validasi ahli media LORI dan ahli materi VoIP, lembar observasi keterlaksanaan, pedoman wawancara guru; salinan per validator di `validasi/`; isian terisi disimpan di `validasi_terisi/`, git-ignored). `tools/rekap_validasi_ahli.py` → `evals/results/validasi_ahli_<media|materi>_<tgl>.json/.md`. Angket Lampiran 6: `backend/app/routers/angket.py`, model `AngketResponse` (append-only, satu per siswa per jenis), `frontend/student/angket.js`, rekap di panel tes guru. Test: `tests/test_instrumen_nontes.py`, `tests/test_angket.py`.
> **Untuk WP12:** Lampiran 1 proposal belum memuat dimensi *Reusability* LORI 2.0 dan indikatornya masih menyebut TOLT/nirkabel; Lampiran 2 masih nirkabel dan salah menyebut dimensi TOLT sebagai fase Jonassen. Sesuaikan dengan lembar baru.
- `docs/lembar_validasi_ahli_media_lori.xlsx` (9 dimensi LORI 2.0 + dukungan penalaran, skala 1–4, Lampiran 1 proposal) dan `lembar_validasi_ahli_materi.xlsx` (Lampiran 2, versi VoIP).
- Lembar observasi keterlaksanaan + tally (dari modul ajar Lampiran 7) sebagai docx siap cetak.
- Pedoman wawancara guru (± 8 pertanyaan: kepraktisan dasbor, beban kerja, daftar tebakan cepat/keluar aplikasi, petunjuk, rotasi).
- Angket 3 butir (modul ajar Lampiran 6) di aplikasi setelah pre-test (opsional; ikut WP2 bila mudah).

### WP11 — Modul ajar final (Peneliti + AI)
- Peneliti mengisi bersama guru: tanggal, 4/5 pertemuan, durasi JP & pre-test, model IP phone, langkah ATA, subnet VM per meja/switch terpisah, istilah profil pelajar, bentuk KKTP, templat sekolah.
- AI: terapkan isian, hapus ⟦…⟧, sesuaikan kegiatan P1 (pre-test Bentuk A) dan pertemuan terakhir (post-test Bentuk B + SUS), ekspor docx/pdf (Times New Roman 12, rata kiri-kanan) ke `modul_ajar/` dan `master/`.

### WP12 — Selaraskan Bab 1–3 proposal (AI) — ✔ selesai ronde-2, Perbaikan #2, & Diagram 2.1–2.2 (13–14 Des 2026)
- Ronde-1 (`459` revisi, 8 Des) diarsipkan ke `proposal/old/proposal_skripsi_bab_1_2_3_revisi_voip_2026-12-08.docx`; ronde-2 (`audit_trim_proposal.py`, `387` revisi *tracked changes*, judul **Opsi A**, perampingan `-21,5%` kata, penyelaras Perbaikan #1/#2, serta pembaruan diagram PNG `Gambar 2.1` & `Gambar 2.2` via `build_proposal_diagrams.py`) lulus `validate.py` & Word COM (`137` hal. tampilan revisi / `88` hal. bersih pasca-Accept, `3` InlineShapes).
- Ikuti aturan kerja no. 4.

### WP13 — Penutup (AI + Peneliti) — ▶ bagian AI selesai 13 Des 2026
- Perbarui `apps/AGENTS.md`, `master/tanya-jawab-penguji-rag-kt.md`, PRD (`v2.2.1`), desain sistem, `evals/e3_predictive_accuracy.py`, `evals/e6_learning_impact.py`, perbaikan multi-sesi (`student_quiz.py`, `zpd_selector.py`), panduan/HTML bimbingan dosen, dan aset frontend luring bebas CDN.
- Commit bertahap dengan pesan jelas; push; perbarui deskripsi PR/rilis. Pengguna yang memutuskan merge.

## 7. Jadwal yang disarankan

| Minggu | Paket |
|---|---|
| 25 Nov – 1 Des | WP1, WP2, WP7, WP6; kirim WP3 lembar ke penelaah; kirim lembar telaah RAG ke guru |
| 2 – 8 Des | WP4, WP5, WP8 (panduan), WP10; kumpulkan hasil penelaah → hitung Aiken's V, revisi butir |
| 9 – 15 Des | WP9 impor + E1/E2, WP11 (isian guru), WP12; **gladi lab** |
| 16 – 20 Des | Bekukan versi aplikasi + instrumen (commit/tag), cadangan data, cetak lembar |
| Libur | — |
| ±12 Jan 2027 | Intervensi dimulai: pre-test Bentuk A |

## 8. Keputusan yang masih milik pengguna

- **Judul skripsi** — Draf **Opsi A** (*Pengembangan Sistem Evaluasi Formatif Adaptif Berbasis Knowledge Tracing Tanpa-Latih dan RAG...*) sudah dipasang di sampul revisi proposal ronde-2 (13 Des 2026) untuk diajukan; tunggu **pengesahan pembimbing** saat bimbingan sebelum *Accept All Changes*.
- Butir teknis dengan guru (KM-05): jumlah pertemuan, durasi pre-test, alamat VM per meja.

## 9. Ceklis akhir setiap sesi

- [ ] Test lulus (`python -m pytest -q`) dan validator terkait lulus.
- [ ] To-do diperbarui (status, tanggal, siapa) dan disalin ke `master/`.
- [ ] Berkas instrumen yang berubah disalin ke `master/` dan `master/README.md` diperbarui.
- [ ] Keputusan baru dicatat sebagai KM baru di catatan keputusan.
- [ ] Tidak ada data pribadi atau rahasia di berkas yang akan di-commit.
- [ ] Laporkan ke pengguna apa yang belum diverifikasi.
