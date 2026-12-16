# Daftar File untuk Bimbingan Dosen Pembimbing

**Diperbarui:** 15 Desember 2026  
**Tujuan:** Menyiapkan seluruh berkas yang perlu dibuka, ditunjukkan, atau dimintakan penetapannya saat menghadap dosen pembimbing — selaras dengan alur paparan di `master/skrip_bimbingan_dosen.md` dan target kesiapan pra-intervensi **±12 Januari 2027**. Seluruh berkas aktif pada daftar ini juga sudah digabung menjadi satu folder siap bawa di **`Paket_Bimbingan_Dosen/`**.

---

## Ceklis Ringkas: Wajib Dibuka Saat Bimbingan

Jika waktu bimbingan terbatas (±15–20 menit), cukup siapkan **5 berkas/kelompok utama** ini di layar atau map cetak:

1. **`master/proposal_skripsi_bab_1_2_3_revisi_voip.docx`** — Tinjau *tracked changes* ronde ke-2 Bab 1–3 & Lampiran 1–5 (audit teknis & metodologis, progres 15 Des, perampingan -21,5% kata, judul Opsi A) sebelum *Accept All Changes* + minta pengesahan **judul Opsi A** yang sudah dipasang di sampul.
2. **`master/skrip_bimbingan_dosen.md`** — Panduan alur paparan 7–10 menit dari awal + *kartu saku* jawaban atas pertanyaan metodologis kunci.
3. **`master/catatan_keputusan_metodologis.md`** & **`master/todo_logitrace_lanjutan.md`** — Rujukan tertulis KM-01–KM-07 dan posisi progres terkini.
4. **Contoh instrumen validasi untuk penunjukan penelaah/ahli (`1 dosen + 1 guru`):** `master/lembar_validasi_pakar_voip.xlsx` (`P1` & `P2`), `master/lembar_validasi_ahli_media_lori.xlsx` (`V1` & `V2`), `master/lembar_validasi_ahli_materi_voip.xlsx` (`V1` & `V2`), serta `master/telaah_petunjuk_rag_voip_subsampel_D1.xlsx` (`D1` dosen, 54 petunjuk E2).
5. **`master/Modul_Ajar_VoIP_TP2.3_v2.docx`** (+ contoh `modul_ajar/perangkat_siswa/04_LKPD_4_Troubleshooting_Layanan_VoIP.docx`) — Memperlihatkan keterkaitan nyata TP 2.3, 9 KC, 27 indikator, dan 5 fase *troubleshooting* Jonassen & Hung (2006) di kelas.

> **Catatan pembaruan vs draf catatan sebelumnya:** Acuan modul ajar pada daftar langkah sebelumnya masih menyebut `draf_modul_ajar_voip_v1.md` dan `17 isian ⟦…⟧`. Per 9 Desember 2026, acuan resminya sudah diperbarui ke **`Modul_Ajar_VoIP_TP2.3_v2.docx`** dan **`modul_ajar/_sumber_md/draf_modul_ajar_voip_v2.md`** (menyisakan 12 isian `⟦…⟧`: 11 konfirmasi guru mitra/sekolah + 1 ambang keputusan pasca-P1 bersama dosen pembimbing).

---

## A. Berkas Inti Pemaparan & Keputusan Pembimbing

| No | Berkas | Lokasi Utama | Peran Saat Bimbingan | Status |
|:-:|---|---|---|---|
| 1 | Proposal Bab 1–3 & Lampiran 1–5 (*Tracked Changes* Ronde-2) | `master/proposal_skripsi_bab_1_2_3_revisi_voip.docx` *(sumber: `proposal/`; arsip 8 Des di `proposal/old/`)* | Bahan review resmi pasca-audit teknis/metodologis, pembaruan diagram `Gambar 2.1`–`2.2` VoIP/BM25, implikasi Poin 2–4 (`P1–P2`, `D1`), perbaikan histeresis/guard/simulasi BKT-Elo, & perampingan (-21,5% kata; 91 halaman tampilan revisi / 90 halaman bersih pasca-Accept; `16.573` kata; 397 revisi `Claude (audit & perampingan)`) dengan judul Opsi A | Siap ditinjau |
| 2 | Skrip Bimbingan & Kartu Saku | `master/skrip_bimbingan_dosen.md` | Pegangan pribadi saat menjelaskan desain VoIP, 5 fase Jonassen, alasan tanpa DKT/regresi linear, NEDV, & 4 poin arahan pembimbing | Siap pakai |
| 3 | Catatan Keputusan Metodologis (KM-01–KM-07) | `master/catatan_keputusan_metodologis.md` | Bukti tertulis rasional A/B tidak bersilang, tanpa uji coba butir, Aiken's V, RAG di muka, AP terisolasi, persetujuan elektronik, & aturan beku KM-07 | Final |
| 4 | Daftar Tugas & Log Progres | `master/todo_logitrace_lanjutan.md` | Peta progres WP1–WP13 agar dosen melihat pekerjaan yang sudah selesai (`132` test `pytest`) dan sisa tindakan lapangan | Terkini (15 Des) |
| 5 | Bank Tanya-Jawab Penguji Lengkap | `master/tanya-jawab-penguji-rag-kt.md` | Rujukan tambahan bila dosen menggali argumen kritis/sidang lebih dalam | Terkini (15 Des) |
| 6 | Workspace Bimbingan Dosen (HTML Auto-Save) | `Paket_Bimbingan_Dosen/bimbingan_dosen_logitrace.html` *(salinan di `master/`)* | Aplikasi HTML *offline* berfitur *auto-save* catatan bimbingan, ekspor otomatis `.md`, skrip paparan, 9 screenshot VoIP (`05_Screenshot_Produk/`), to-do, & link lokal | Siap pakai |
| 7 | Graf Keterkaitan Bab 1–5 *(opsional visual)* | `master/graf_knowledge_bab_1_5.html` | Peta visual interaktif di browser bila perlu menunjukkan hubungan masalah → teori → metode → evaluasi dalam sekali lihat | Siap pakai |

---

## B. Instrumen Validasi, Telaah, & Non-Tes (Penetapan Penelaah/Validator)

| No | Berkas | Lokasi | Kegunaan Saat Bimbingan / Tindak Lanjut |
|:-:|---|---|---|
| 1 | Lembar Validasi Pakar Soal & Tes (Templat + `P1`, `P2`) | `master/lembar_validasi_pakar_voip.xlsx` & `apps/logitrace/docs/validasi/lembar_validasi_pakar_voip_P1..P2.xlsx` | Diisi oleh **2 penelaah (`1` dosen ahli [`P1`] & `1` guru TKJ mitra [`P2`])** untuk bank 108 butir, tes A & B, serta lembar **Kesetaraan A–B** (`V ≥ 0,70` deskriptif + kesepakatan ≥ 3). Ingatkan sel `Petunjuk!B5` tidak diubah. |
| 2 | Lembar Validasi Ahli Media (LORI 2.0) | `master/lembar_validasi_ahli_media_lori.xlsx` & `apps/logitrace/docs/instrumen_nontes/validasi/lembar_validasi_ahli_media_lori_V1..V2.xlsx` | Penilaian 9 dimensi LORI 2.0 + dukungan penalaran logis (`V1` dosen, `V2` guru). |
| 3 | Lembar Validasi Ahli Materi VoIP | `master/lembar_validasi_ahli_materi_voip.xlsx` & `apps/logitrace/docs/instrumen_nontes/validasi/lembar_validasi_ahli_materi_voip_V1..V2.xlsx` | Penilaian 7 aspek ahli materi (`V1` dosen, `V2` guru) + keselarasan KC/indikator/TP. |
| 4 | Kisi-Kisi Bank Soal, Telaah Pre/Post, Telaah 324 Petunjuk (Guru), & Subsampel 54 (`D1` Dosen) | `master/kisi_kisi_bank_soal_voip.xlsx`, `master/tes_pre_post_voip_telaah.xlsx`, `master/telaah_petunjuk_rag_voip.xlsx`, `master/telaah_petunjuk_rag_voip_subsampel_D1.xlsx` | Guru menelaah seluruh 324 petunjuk; **dosen menilai subsampel berstrata 54 petunjuk (`D1`)** agar `ICC(2,1)` Jalur E2 dapat dihitung lewat `evals/e2_hint_quality.py`. |
| 5 | Observasi Keterlaksanaan & Wawancara Guru | `master/lembar_observasi_keterlaksanaan.docx`, `master/pedoman_wawancara_guru.docx` | Bukti kesiapan instrumen non-tes pelaksanaan kelas P1–P4/P5 dan refleksi guru mitra. |
| 6 | Naskah Persetujuan Elektronik Siswa (KM-06) | `apps/logitrace/backend/app/consent.py` | Teks persetujuan elektronik di aplikasi (ditetapkan pembimbing memadai bersama izin resmi kampus dan sekolah, tanpa *opt-out* wali). |

---

## C. Perangkat Pembelajaran VoIP Terbaru (`modul_ajar/` v2)

*(Disiapkan bila dosen meninjau kesiapan skenario kelas Station Rotation dan operasionalisasi kompetensi troubleshooting)*

| No | Berkas | Lokasi | Peran Saat Bimbingan |
|:-:|---|---|---|
| 1 | Modul Ajar VoIP v2 (Format Word Resmi + Naskah Lengkap) | `master/Modul_Ajar_VoIP_TP2.3_v2.docx` & `master/draf_modul_ajar_voip_v2.md` *(sumber di `modul_ajar/` & `modul_ajar/_sumber_md/`)* | Menunjukkan pemetaan 6 sub-TP (`2.3.1`–`2.3.6`), 9 KC (`V01`–`V09`), 27 indikator, Bloom `C1`–`C5`, 5 fase Jonassen & Hung, rubrik Sikap/K3, Praktik, & LKPD, serta bagian Catatan Pelaksanaan Penelitian yang masih memuat 1 isian `⟦…⟧` untuk disepakati pembimbing (ambang keputusan pasca-P1 *response-time effort*). |
| 2 | Perangkat Cetak Siswa (`00`–`06`) | `modul_ajar/perangkat_siswa/*.docx` | Contoh nyata Bahan Ajar Ringkas (`00`), LKPD 1–4 (`01`–`04`, khususnya `04_LKPD_4_Troubleshooting_Layanan_VoIP.docx` yang menuntun 5 fase Jonassen), Kartu Gejala → Cek (`05`), dan Slip Bantuan (`06`). |
| 3 | Media Presentasi P1–P4 | `modul_ajar/media_ajar/Media_Ajar_P1..P4.pptx` | Slide pembuka 10 menit tiap pertemuan (tema seragam SMKN 4 Bandung & UPI). |
| 4 | Rancangan Cakupan Materi | `master/rancangan_cakupan_voip.md` *(sumber: `modul_ajar/_sumber_md/`)* | Ringkasan awal dekomposisi KC `V01`–`V09` dan sebaran pertemuan. |

---

## D. Dokumen Pendukung (Bila Dosen Menggali Detail Teknis, Studi Pendahuluan, atau SLR)

| No | Berkas | Lokasi | Kapan Dibuka |
|:-:|---|---|---|
| 1 | PRD & Desain Final Sistem LogiTrace | `master/PRD-LogiTrace-RAG-KT.md`, `master/desain-final-rag-kt-logitrace.md` | Bila dosen menanyakan arsitektur deterministik KT, ZPD + DAG, dan alasan penghentian pendekatan lama. |
| 2 | Skrip Analisis Butir Pre-test Beku (KM-02 & KM-07) | `apps/logitrace/tools/analisis_butir_prepost.py` | Bila dosen ingin memastikan aturan gugur butir pre-test ($n = 39$) benar-benar sudah dibekukan (tag Git `aturan-analisis-butir-beku`). |
| 3 | Panduan AP Lab & Gladi | `master/panduan_ap_lab.md` | Bila dosen menanyakan kesiapan jaringan luring terisolasi dan rencana gladi 39 ponsel sebelum intervensi. |
| 4 | Hasil Studi Pendahuluan SMKN 4 | `master/hasil_observasi_smkn4_2026-11-18.md` | Bukti empiris rasio 20 PC : 39 siswa dan kebiasaan pencarian bantuan langsung ke guru pada observasi 18 Nov 2026. |
| 5 | Artikel SINTA 3 LogiTrace & Arsip SLR (Selesai) | `master/draf_artikel_logitrace_sinta3_v3.md` *(arsip SLR di `master/old/slr/`)* | Artikel SINTA 3 LogiTrace aktif (pasca-verifikasi Putaran 2: simulasi *in-silico* BKT/Elo, `§1.1` ber-DOI, & `132` test `pytest`); sedangkan seluruh berkas SLR/J-KIP yang sudah selesai kini diarsipkan ke `master/old/slr/`. |
| 6 | Pedoman Pendidikan UPI 2024 | `tesis/Pedoman_Penyelenggaran_Pendidikan_UPI_Tahun_2024.pdf` | Rujukan aturan formal penulisan/sidang skripsi UPI bila muncul pertanyaan administratif kampus. |

---

## Lima Poin Keputusan untuk Dimintakan ke Dosen Pembimbing

1. **Judul skripsi final** — mengesahkan **Opsi A** (*Knowledge Tracing Tanpa-Latih dan RAG ... Penalaran Troubleshooting Layanan VoIP*) yang sudah dipasang di sampul draf revisi 13 Des menggantikan *Deep Knowledge Tracing* (alternatif Opsi B tersedia di `master/skrip_bimbingan_dosen.md` §6).
2. **Penelaah & validator (*Ditetapkan: 1 dosen & 1 guru*)** — pembimbing menjadi penelaah/validator dosen (`P1`/`V1` + subsampel 54 petunjuk `D1`) dan guru mitra TKJ (`P2`/`V2` + telaah 324 petunjuk).
3. **Persetujuan *tracked changes* Proposal Bab 1–3 & Lampiran 1–5** — apakah seluruh revisi ronde-2 (audit teknis & metodologis, perampingan -21,5% kata, pembaruan `Gambar 2.1` & `2.2` VoIP, implikasi Poin 2–4, histeresis/guard/BKT-Elo, serta progres 15 Des) pada `proposal_skripsi_bab_1_2_3_revisi_voip.docx` sudah dapat di-*Accept All* *(catatan bimbingan: pembimbing mengizinkan 20 soal pre/post atau identik; tetap dipertahankan A & B paralel 20+4 NEDV guna menekan testing effect)*.
4. **Kecukupan persetujuan elektronik (KM-06 / UU PDP — *Ditetapkan: cukup izin kampus & sekolah*)** — pembimbing menyepakati izin resmi kampus + sekolah beserta *assent* elektronik di aplikasi (`consent.py`) tanpa surat *opt-out* wali.
5. **Ambang keputusan pasca-P1 (*response-time effort*)** — menyepakati batas proporsi respons berusaha di Catatan Pelaksanaan Penelitian `draf_modul_ajar_voip_v2.md` (usulan awal `< 0,80`) sebagai pemicu penyesuaian tata cara Zona B/LKPD bila diperlukan.
