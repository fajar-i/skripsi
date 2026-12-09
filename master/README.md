# Folder Master

Salinan versi terbaru setiap dokumen utama skripsi LogiTrace, **per 9 Desember 2026**. Berkas di sini adalah salinan; sumber aslinya tetap di lokasi asal (kolom *Sumber*). Bila sumber diubah, salin ulang ke sini agar folder ini tetap menjadi rujukan tunggal.

| Dokumen | Berkas master | Sumber | Catatan |
|---|---|---|---|
| Proposal Bab 1–3 | `proposal_skripsi_bab_1_2_3_revisi_voip.docx` | `proposal/` | Berisi *tracked changes* revisi VoIP + WP12 KM-01–KM-07 & Lampiran 1–4 (8 Des); belum di-Accept/Reject |
| Artikel LogiTrace (SINTA 3) | `draf_artikel_logitrace_sinta3_v3.md` | `paper SLR/` | Versi VoIP; Tabel 5 dan isian ⟦…⟧ masih kosong |
| Naskah SLR / scoping review | `slr/naskah_slr_lengkap(8).md` | `paper SLR/` | Versi 8 (dipindah ke subfolder `slr/`) |
| PRD aplikasi | `PRD-LogiTrace-RAG-KT.md` | `apps/` | v2.1 |
| Desain sistem | `desain-final-rag-kt-logitrace.md` | `apps/` | Versi lengkap (ekosistem pembelajaran); versi ringkas lama dipindah ke `old/` |
| Tanya-jawab penguji | `tanya-jawab-penguji-rag-kt.md` | (asli di sini) | Diperbarui 8 Des: versi VoIP (39 siswa, 9 KC, 108 butir, DeepSeek/BM25, KM-01–KM-07) |
| Modul ajar VoIP | `draf_modul_ajar_voip_v2.md`, `Modul_Ajar_VoIP_TP2.3_v2.docx` | `modul_ajar/` & `_sumber_md/` | v2 — selaras 9 KC/27 indikator/5 fase Jonassen + rubrik LKPD & sikap; isian ⟦…⟧ menunggu guru (WP11); v1 & skrip pembangun di `old/` & `_builder/` |
| Perangkat cetak siswa | (lihat sumber) | `modul_ajar/perangkat_siswa/` | 7 `.docx` siap cetak (`00` bahan ajar, `01`–`04` LKPD P1–P4, `05` kartu gejala, `06` slip bantuan) |
| Media ajar slide | (lihat sumber) | `modul_ajar/media_ajar/` | 4 dek `.pptx` (`Media_Ajar_P1..P4.pptx`, 8/7/7/7 slide) |
| Rancangan cakupan materi | `rancangan_cakupan_voip.md` | `modul_ajar/_sumber_md/` | KC V01–V09 dan rencana pertemuan |
| Hasil observasi | `hasil_observasi_smkn4_2026-11-18.md` | `studi_pendahuluan_tkj/` | Observasi 18 Nov |
| CP/ATP TKJ Fase F | `cp_atp_tkj_fase-f.md` | root | |
| Kisi-kisi bank soal VoIP | `kisi_kisi_bank_soal_voip.xlsx` | `apps/logitrace/docs/` | 108 butir, untuk telaah guru |
| Tes pre/post VoIP | `tes_pre_post_voip_telaah.xlsx` | `apps/logitrace/docs/` | Bentuk A/B, untuk telaah guru |
| Validasi pakar (Aiken's V) | `lembar_validasi_pakar_voip.xlsx` | `apps/logitrace/docs/` | Templat lembar penelaah: bank 108 butir, tes A/B, kesetaraan A–B; salinan per penelaah di `docs/validasi/`, rekap lewat `tools/aiken_v.py` |
| Instrumen non-tes | `lembar_validasi_ahli_media_lori.xlsx`, `lembar_validasi_ahli_materi_voip.xlsx`, `lembar_observasi_keterlaksanaan.docx`, `pedoman_wawancara_guru.docx` | `apps/logitrace/docs/instrumen_nontes/` | Validasi ahli media & materi (rekap `tools/rekap_validasi_ahli.py`), observasi + tally per pertemuan, wawancara guru |
| Panduan jaringan kelas & gladi | `panduan_ap_lab.md` | `apps/logitrace/docs/` | AP tanpa internet, IP tetap, firewall, DB penelitian baru, kartu, gladi, cadangan, uji beban |
| Telaah petunjuk RAG | `telaah_petunjuk_rag_voip.xlsx` | `apps/logitrace/docs/` | 324 petunjuk (108 butir × 3 tingkat) hasil DeepSeek + retrieval, untuk guru (Setuju/Revisi/Tolak + skor) |
| **Panduan pengerjaan instrumen** | `panduan_pengerjaan_instrumen.md` | (asli di sini) | Untuk sesi AI berikutnya: definisi "instrumen selesai", aturan kerja, paket kerja WP1–WP13, jadwal |
| Catatan Keputusan Metodologis | `catatan_keputusan_metodologis.md` | (asli di sini) | KM-01–KM-07: bentuk A/B, analisis butir tanpa uji coba + rincian beku, Aiken's V, RAG di muka + DeepSeek, AP & teknis, persetujuan elektronik |
| To-do + keputusan | `todo_logitrace_lanjutan.md` | `paper SLR/` | Per 9 Des 2026 (WP1–WP10, WP12, perangkat ajar/media, Modul Ajar v2 selesai; WP11 menunggu guru) |
| Paket naskah J-KIP | `slr/` (`naskah_J-KIP_ringkas.md/.docx`, `checklist_prisma_scr_J-KIP.md`, `lampiran_AB_J-KIP.md`, `daftar_pustaka_polos.txt`, `Suplemen_1/2_*.pdf`, `md2pdf.py`) | (asli di sini) | Naskah ringkas SLR/scoping review untuk J-KIP beserta suplemen PRISMA-ScR & Lampiran A–B |

**Tidak disalin ke sini:** dokumen berisi data pribadi (surat izin, deskripsi penelitian — salinan lokal hanya ada di `Paket_Siap_Sekolah_SMKN4/` yang di-exclude git), jobsheet pihak ketiga, dan versi lama (artikel v1/v2, naskah SLR v4–v7, proposal tanpa revisi). Repo `fajar-i/skripsi` bersifat publik, jadi jangan menaruh dokumen berdata pribadi di folder ini.
