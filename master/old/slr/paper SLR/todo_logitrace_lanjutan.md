# To-Do LogiTrace (per 9 Des 2026)

**Target:** semua instrumen selesai dan valid sebelum ±12 Januari 2027 (arahan dosen pembimbing; cara diserahkan ke peneliti).
**Cara mengerjakan setiap paket (WP), definisi "selesai", aturan kerja, dan perintah:** `master/panduan_pengerjaan_instrumen.md`.
**Alasan setiap keputusan:** `master/catatan_keputusan_metodologis.md` (KM-01–KM-07).

Status: ✔ selesai · ▶ sedang · ☐ belum · ⏸ menunggu pihak lain. Siapa: *AI* / *Peneliti* / *Guru* / *Penelaah*.

## Instrumen (definisi selesai: panduan §2)

| ID | Instrumen | Status | Catatan |
|---|---|:-:|---|
| I1 | Bank soal formatif 108 butir | ▶ | Draf + kisi-kisi siap; lembar validasi pakar siap, menunggu isian penelaah (WP3) |
| I2 | Tes pre/post (A pre, B post) | ▶ | Selaras KM-01 dan terpasang di aplikasi; lembar validasi + kesetaraan A–B siap (WP3); aturan analisis butir dikodekan (WP4); menunggu penelaah |
| I3 | Petunjuk RAG 324 | ▶ | Dibangkitkan 24 Nov (3 ditolak guard); menunggu telaah guru (WP9) |
| I4 | Lembar validasi ahli media & materi | ▶ | Lembar + skrip rekap siap (WP10); menunggu validator |
| I5 | SUS | ✔ | Di aplikasi setelah tes akhir + skrip skor (WP5) |
| I6 | Angket 3 butir (opsional) | ✔ | Di aplikasi setelah tes awal; butir 3 diulang setelah tes akhir |
| I7 | Lembar observasi keterlaksanaan + tally | ✔ | `docs/instrumen_nontes/lembar_observasi_keterlaksanaan.docx` (cetak per pertemuan) |
| I8 | Pedoman wawancara guru | ✔ | `docs/instrumen_nontes/pedoman_wawancara_guru.docx` |
| I9 | Modul ajar final | ⏸ | v2 (`.md` & `.docx`) + `perangkat_siswa/` + `media_ajar/` siap; menunggu isian ⟦…⟧ guru (WP11) |
| I10 | Aplikasi siap lapangan | ▶ | RTE, keluar aplikasi, bank VoIP, DeepSeek, RAG, mode pre/post, persetujuan, 39 akun, SUS ✔; kurang kontak peneliti di `.env`, cetak kartu, gladi |
| I11 | Bab 3 proposal selaras | ✔ | Tracked changes KM-01–KM-07 + Lampiran 1–4 (8 Des); lulus validasi OOXML & Word COM |

## Paket kerja

| WP | Tugas | Siapa | Status | Butuh |
|---|---|---|:-:|---|
| WP1 | Tes pre/post sesuai KM-01 (JSON, lembar telaah, modul ajar) | AI | ✔ | — |
| WP2 | Mode pre/post-test di aplikasi | AI | ✔ | WP1 |
| WP3 | Lembar validasi pakar + skrip Aiken's V → kirim ke 2–3 penelaah → revisi butir | AI → Penelaah → AI | ▶ | Bagian AI ✔ (6 Des); menunggu penelaah mengisi lembar |
| WP4 | Skrip analisis butir pre-test (KM-02, KM-07), di-commit sebelum pre-test | AI | ✔ | **Commit + tag sebelum 12 Jan** (bukti aturan beku) |
| WP5 | SUS di aplikasi + skrip skor | AI | ✔ | — |
| WP6 | Halaman persetujuan (KM-06) + `consent_at` | AI | ✔ | Peneliti: isi `LOGITRACE_RESEARCHER_CONTACT` di `.env` lokal |
| WP7 | 39 akun + kartu login | AI | ✔ | Peneliti: cetak kartu dari dasbor (Kelola → Kartu) saat gladi |
| WP8 | Panduan AP + gladi lab | AI → Peneliti | ▶ | Bagian AI ✔ (6 Des); Peneliti: AP ≥ 45 klien, DB penelitian baru, cetak kartu, gladi |
| WP9 | Telaah petunjuk RAG → impor → E1/E2 | Guru → AI | ⏸ | Lembar ke guru |
| WP10 | LORI, ahli materi, observasi, wawancara, angket | AI | ✔ | Peneliti: kirim lembar ke ahli media & materi; WP12: Lampiran 1 tambah Reusability, Lampiran 2 versi VoIP |
| WP11 | Modul ajar final | Peneliti + Guru → AI | ⏸ | Isian guru |
| WP12 | Bab 3 proposal (tracked changes) | AI | ✔ | Selesai 8 Des (KM-01–KM-07 + Lampiran 1–4) |
| WP13 | AGENTS.md, tanya-jawab penguji, commit/push/PR | AI + Peneliti | ▶ | Bagian AI ✔ (8 Des); Peneliti: commit, tag beku, push, perbarui PR #2 |

## Tindakan peneliti minggu ini

1. Kirim `master/telaah_petunjuk_rag_voip.xlsx`, `kisi_kisi_bank_soal_voip.xlsx`, `tes_pre_post_voip_telaah.xlsx` ke guru.
2. Tentukan 2–3 penelaah Aiken's V (guru mitra, dosen ahli, guru TKJ lain) dan kirimkan `apps/logitrace/docs/validasi/lembar_validasi_pakar_voip_P1.xlsx` (P2, P3) — satu berkas per penelaah. Lembar terisi disimpan di `apps/logitrace/docs/validasi_terisi/` (tidak ikut ke repo), lalu jalankan `python tools/aiken_v.py`. Usul tenggat isian: 13 Des.
3. Sepakati dengan guru: 4/5 pertemuan, durasi pre-test (usul 40 menit), alamat VM per meja/switch terpisah, isian modul ajar.
4. Siapkan router/AP khusus (sanggup ≥ 45 perangkat sekaligus, karena tes awal/akhir dikerjakan 39 siswa bersamaan) dan ikuti `apps/logitrace/docs/panduan_ap_lab.md`: atur AP (§3) dan laptop (§4), mulai basis data penelitian baru (§5), cetak kartu (§6), lalu **gladi** (§7) dan catat hasilnya di sini. Hasil `tools/cek_kesiapan.py` di laptop per 6 Des: akun XI TKJ 1 masih campur akun uji, sesi aktif masih berjudul nirkabel, profil Wi-Fi *Public*, `LOGITRACE_STUDENT_URL` kosong — semuanya selesai dengan §4–§5.
5. Putuskan judul skripsi (lihat panduan §8).
6. Isi `LOGITRACE_RESEARCHER_CONTACT` di `apps/logitrace/.env` (kontak yang boleh dilihat siswa; tidak ikut ke repo). Tanpa isian, halaman persetujuan menulis "Tanyakan kontak peneliti kepada guru mata pelajaran".

## Keputusan

| Kode | Keputusan | Tanggal |
|---|---|---|
| K1 | Kunci API lama aman | 24 Nov |
| K2 / KM-04 | DeepSeek; RAG dijalankan di muka; mode `pregenerated` | 24 Nov |
| K3 | Tetap RAG-KT (pipeline nyata, bisa ditelusuri) | 24 Nov |
| KM-01 | Bentuk A pre / B post, tidak bersilang | 25 Nov |
| KM-02 | Tanpa uji coba; aturan analisis butir dari pre-test, dibekukan | 25 Nov |
| KM-03 | Aiken's V dari 2–3 penelaah | 25 Nov |
| KM-05 | AP khusus tanpa internet; jumlah pertemuan & durasi dengan guru | 25 Nov |
| KM-06 | Persetujuan = centang S&K di aplikasi (risiko UU PDP dicatat) | 25 Nov |
| — | Mulai ±12 Januari 2027; izin HP aman | 24 Nov |
| **Terbuka** | Judul skripsi | — |

## Riwayat selesai

- **s.d. 19 Nov:** materi VoIP + modul ajar v1; bank 108 butir + kisi-kisi; tes pre/post paralel; bank VoIP di runtime; autentikasi; RTE; deteksi keluar aplikasi; perbaikan migrasi DB lama; proposal tracked changes; artikel v3; PRD v2.1; folder `master/`.
- **24 Nov:** audit master; DeepSeek sebagai penyedia; basis pengetahuan VoIP (96 potongan); retriever BM25; pipeline RAG di muka (108 butir: 324 petunjuk, 108 label; κ vs label draf: KC 0,95, indikator 0,92, fase 0,60, Bloom 0,52, kesulitan 0,22); lembar telaah petunjuk RAG; mode `pregenerated`/`live`; perbaikan pemotongan prompt; klaim "remedial tertinggi" dikoreksi; 91 test lulus.
- **25 Nov:** catatan keputusan metodologis (KM-01–KM-06); panduan pengerjaan instrumen; alat revisi docx disimpan di `proposal/tools/`.
- **6 Des:** WP1 — `pre_post_test_voip.json` (Bentuk A pre, B post, 40 menit, tidak bersilang), lembar telaah diekspor ulang, modul ajar v1 disesuaikan. WP2 — mode tes di aplikasi: tabel `test_sessions`/`test_attempts`/`test_responses` (respons append-only), router `/api/tests` (guru membuka tes dengan kode 6 karakter, satu tes terbuka per jenis, tutup/buka lagi, hasil per siswa, ekspor CSV per butir), layar tes siswa (satu butir per layar, bagian 1 A–D lalu bagian 2 alasan 1–3, hitung mundur, tanpa petunjuk/umpan balik/skor, bisa dilanjutkan setelah muat ulang), panel "Tes awal & tes akhir" di dasbor guru; skor 2/1/0, target (maks 40) dan NEDV (maks 8) terpisah; keluar aplikasi per butir tercatat. 7 test baru (`tests/test_prepost.py`); 98 test lulus; E2E OK; dicoba di browser (alur siswa lengkap, penutupan tes oleh guru, CSV).
- **6 Des (lanjutan):** WP7 — seeder 39 siswa (`LOGITRACE_CLASS_SIZE`, bawaan 39; DB lama otomatis ditambah std_35–std_39), daftar kode login diambil dari server (`/api/auth/roster`, hanya kode anonim). WP6 — halaman persetujuan penelitian sebelum kuis/tes (`backend/app/consent.py`, versi `v1-2026-12`; tujuan, data yang dicatat, layanan AI DeepSeek, penggunaan hasil, hak menolak/mundur tanpa akibat nilai, kontak dari `.env`), kolom `students.consent_at`/`consent_version`, kuis dan tes ditolak dengan `CONSENT_REQUIRED` sebelum setuju, catatan `consent_given` di `auth_events`, dasbor guru menampilkan "x/39 setuju" dan status per siswa; tombol "Saya tidak ingin ikut" mengarahkan ke guru (LKPD). Kepala halaman siswa diganti ke "Layanan Voice over IP (TP 2.3)". 101 test lulus; E2E dan LEGACY OK; dicoba di browser dengan login asli (DB dan kata sandi uji sementara).
- **6 Des (WP3, bagian AI):** `tools/build_lembar_validasi.py` membuat lembar validasi pakar (`docs/lembar_validasi_pakar_voip.xlsx` + salinan per penelaah `docs/validasi/…_P1/P2/P3.xlsx`): Petunjuk (identitas, skala 1–4 dengan deskriptor, rumus), Bank Formatif 108 butir, Tes Bentuk A dan B (24 butir dua tingkat masing-masing), Kesetaraan A–B (Ya/Tidak), Kemajuan; skor dibatasi 1–4. `tools/aiken_v.py` menghitung V = Σ(r − 1)/[n(c − 1)], c = 4; laporan `docs/hasil_aiken_v_voip.xlsx` (ringkasan, per butir, per KC, per indikator, tes per butir dan per pasangan, komentar; hanya kode penelaah); `--mark` menetapkan `label_status = divalidasi_pakar` pada butir lolos. Lembar terisi di-ignore git. 105 test lulus.
- **6 Des (WP4):** `tools/analisis_butir_prepost.py` menerapkan KM-02 apa adanya pada CSV pre-test (p, r butir-total terkoreksi, α, α bila dihapus, D, sebaran opsi tingkat 1 dan alasan tingkat 2, pengecoh < 5 %); keputusan gugur satu putaran, batas 4 butir dan minimal 3 butir per fase, pasangan ikut gugur; post-test hanya dilaporkan dan memakai keputusan pre-test; skor siswa sebelum/sesudah butir gugur. Rincian operasional dicatat sebagai **KM-07**. SHA-256 skrip (awal `800414fb4f85f235`) tercatat di setiap hasil. 6 test baru.
- **6 Des (WP5):** SUS 10 butir (kalimat Lampiran 3 proposal, skala 1–5) di aplikasi: muncul setelah siswa menyelesaikan tes akhir (tombol "Isi angket") dan sebagai kartu di halaman kelas sampai diisi; server menolak bila siswa belum memulai tes akhir, satu jawaban per siswa, tabel `sus_responses` append-only, skor Brooke dihitung server dan tidak ditampilkan ke siswa. Guru: rekap di panel "Tes awal & tes akhir" (n, rerata, SD, keberterimaan Bangor 2008, kata sifat terdekat Bangor 2009, target ≥ 68) + CSV. `tools/sus_skor.py` menghitung ulang skor dari CSV (ekspor aplikasi atau Google Form cadangan). Diuji di browser (ukuran ponsel): 1 siswa uji, pola 4-2-4-2… → skor 75 tersimpan benar. 114 test lulus.
- **6 Des (WP8, bagian AI):** `docs/panduan_ap_lab.md` (topologi AP tanpa WAN 192.168.50.0/24, laptop IP tetap .10 via kabel, perintah IP/profil Private/firewall/daya, `.env`, DB penelitian baru, kartu, gladi 11 langkah pada salinan DB, hari pelaksanaan, cadangan, masalah umum). `jalankan_kelas.bat` (cek kesiapan + uvicorn satu proses tanpa reload). `tools/cek_kesiapan.py` (OK/PERIKSA/GAGAL; tidak menampilkan nilai rahasia). `tools/cadangkan_db.py` (backup API SQLite + cek integritas). `LOGITRACE_STUDENT_URL` agar kartu/QR memuat alamat AP. **Uji beban** `tools/uji_beban.py` (39 siswa tes awal serentak + 20 kuis): menemukan 9/1.515 permintaan gagal "database is locked" → diperbaiki dengan SQLite WAL + busy_timeout 30 s; setelahnya 0 galat, p95 kirim jawaban tes 0,07 s pada tempo dekat kelas. `.gitignore`: `*.db-wal`, `*.db-shm`, `backups/`, `gladi/`. 114 test lulus.
- **6 Des (WP10):** `tools/build_instrumen_nontes.py` → `docs/instrumen_nontes/`: lembar validasi ahli media (LORI 2.0, 9 dimensi + dukungan penalaran logis, 25 indikator, skala 1–4) dan ahli materi versi VoIP (7 aspek, 17 indikator, lembar Daftar KC + prasyarat + TP), salinan per validator V1/V2; lembar observasi keterlaksanaan (16 aspek sintaks, skor Ya/Sebagian/Tidak → %, tally Lampiran 7, kendala teknis, catatan refleksivitas; 3 halaman lanskap, dicek lewat Word); pedoman wawancara guru (9 pertanyaan + penggalian). `tools/rekap_validasi_ahli.py` (rerata, %, kategori interval sama lebar, Aiken's V; tanpa nama validator). Angket 3 butir (modul ajar Lampiran 6) di aplikasi: setelah tes awal 3 butir, setelah tes akhir butir 3 lalu SUS; rekap + CSV di panel guru. Diuji di browser (ukuran ponsel). 117 test lulus.
- **8 Des (WP12 & WP13 bagian AI):** WP12 — `proposal/tools/tracked.py` (+ `insert_row_after`) dan `proposal/tools/revise_proposal.py` diperbarui untuk seluruh dampak KM-01–KM-07: tes A/B tidak bersilang, aturan analisis butir pre-test tanpa uji coba beserta rincian KM-07, Aiken's V 2–3 penelaah, pipeline RAG di muka berbasis BM25 + DeepSeek (`pregenerated`, tanpa 9router/pgvector/embedding/`item_labels_history`/Redis), rumusan ulang E1/E2/E4/E5, AP khusus tanpa internet, persetujuan elektronik (§3.6) + 3 keterbatasan baru (§3.7, total 12), jadwal 12 Jan 2027, Lampiran 1 (+ Reusability LORI 2.0), Lampiran 2 (7 aspek ahli materi VoIP), Lampiran 4, dan Daftar Pustaka; `proposal_skripsi_bab_1_2_3_revisi_voip.docx` dibangun ulang dari berkas asli dengan 251 operasi tracked changes (`Claude (revisi VoIP)`), lulus `validate.py` dan dibuka bersih di Word COM (130 halaman, 459 revisi), disalin ke `master/`. WP13 (bagian AI) — `apps/AGENTS.md` dan `master/tanya-jawab-penguji-rag-kt.md` diperbarui penuh ke rancangan VoIP (39 siswa, 9 KC, 108 butir, DeepSeek/BM25/SQLite WAL, KM-01–KM-07); `master/README.md` dan `CLAUDE.md` diselaraskan. Sisa WP13 (Peneliti): commit, tag `aturan-analisis-butir-beku`, push, dan perbarui deskripsi PR #2.
- **9 Des (Perangkat ajar & Modul Ajar v2):** Penyusunan `modul_ajar/perangkat_siswa/` (7 `.docx` siap cetak `00`–`06` untuk P1–P4), `modul_ajar/media_ajar/` (`Media_Ajar_P1..P4.pptx` 8/7/7/7 slide tervalidasi `validate.py` & ekspor PDF PowerPoint COM), serta peningkatan `modul_ajar/_sumber_md/draf_modul_ajar_voip_v2.md` & `modul_ajar/Modul_Ajar_VoIP_TP2.3_v2.docx` (dibangun lewat `modul_ajar/_builder/build_modul_ajar_v2_docx.py`, tervalidasi `validate.py` & Word COM 5 halaman) dengan logo SMKN 4 Bandung + UPI, rubrik Sikap/K3, Praktik, dan LKPD, serta penautan penuh ke rumusan kompetensi *troubleshooting* skripsi (9 KC `V01`–`V09`, 27 indikator `IND-V01.1`–`IND-V09.3`, Bloom `C1`–`C5`, 5 fase kognitif Jonassen & Hung 2006 dari Tabel 2.5 & §2.7.1), dengan isian `⟦…⟧` tetap dipertahankan untuk konfirmasi guru mitra (WP11). `draf_modul_ajar_voip_v1.md` di `master/` dan `modul_ajar/` dipindah ke masing-masing `old/` (`apps/logitrace/tools/build_kb_voip.py` ikut diperbarui); v2 serta `todo_logitrace_lanjutan.md` disalin ke `master/`.
- **9 Des (Perapian folder siap sekolah):** Skrip `.py` & `assets/` di `modul_ajar/` dipindahkan ke `modul_ajar/_builder/`, draf `.md` ke `modul_ajar/_sumber_md/`, serta dibuat folder terstruktur siap flashdisk `Paket_Siap_Sekolah_SMKN4/` (`00_Modul_dan_Panduan_Umum/`, `01_Pertemuan_1`–`04_Pertemuan_4`, `05_Instrumen_Telaah_dan_Observasi/` [05a soal/RAG, 05b ahli/observasi/wawancara], dan `06_Administrasi_dan_Lab/`). Seluruh `Paket_Siap_Sekolah_SMKN4/` ditambahkan ke `.git/info/exclude` agar dokumen administrasi bermuatan data pribadi tidak pernah masuk repo publik.
- **9 Des (Daftar file & paket bimbingan dosen + arsip SLR):** Penyusunan `master/daftar_file_bimbingan_dosen.md` dan penggabungan berkas aktif ke `Paket_Bimbingan_Dosen/` (`00`–`04`, di-exclude git agar bebas duplikasi biner); pengarsipan seluruh berkas SLR/J-KIP yang telah selesai dari `master/slr/` ke `master/old/slr/` serta dari `paper SLR/` dan `proposal/naskah_slr_lengkap(4).md` ke `paper SLR/old/` (`extracted_markdowns/`, `extracted_texts/`, `pdf/`, `writing/`, PRISMA, Scopus CSV, `naskah_slr_lengkap`, `paper.docx`, `Salinan dari Template J-KIP 2027.docx`), dengan tetap mempertahankan `todo_logitrace_lanjutan.md` dan berkas artikel LogiTrace SINTA 3 (`v3`, `figures/`) di `paper SLR/`. `master/README.md` & `master/todo_logitrace_lanjutan.md` diselaraskan.
