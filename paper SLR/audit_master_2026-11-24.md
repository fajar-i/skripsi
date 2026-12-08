# Audit Folder `master/` — 24 November 2026

Cakupan: 13 berkas di `master/`. Pemeriksaan: (1) konsistensi angka kunci antar-dokumen, (2) klaim naskah vs produk yang benar-benar dibangun, (3) placeholder, data pribadi, dan berkas usang. Teks proposal dibaca dalam tampilan *accepted* (perubahan terlacak dianggap diterima).

## 1. Konsistensi angka kunci

| Fakta | Proposal (revisi) | Artikel v3 | PRD v2.1 | Modul ajar v1 | Desain final | Tanya-jawab |
|---|---|---|---|---|---|---|
| Siswa | 39 (sisa 1× "34" di paragraf ringkasan) | 39 | 39 | 39 | 34 | 34 |
| KC / butir | 9 / 108 | 9 / 108 | 9 / 108 | — | 12 / 180 | 12 / 180 |
| TOLT | dijelaskan sebagai yang diganti | dihapus | dihapus | — | dipakai | dipakai (10×) |
| LLM | 9router (sisa "LLM lokal" di 1 paragraf) | 9router | 9router | — | Ollama/Groq | — |
| Pertemuan | 4–5 (sisa "4 sesi" di 3.1) | — | 4–5 | 4–5 | 4 sesi | — |

Desain final dan tanya-jawab penguji masih versi nirkabel; desain final sudah diberi catatan pembaruan, tanya-jawab belum.

## 2. Klaim proposal yang tidak sesuai produk

| Klaim di proposal | Kenyataan produk | Dampak |
|---|---|---|
| Judul sampul: "Berbasis **Deep Knowledge Tracing**" | Isi proposal justru menolak DKT; sistem memakai aturan deterministik tanpa pelatihan. Judul di §1.1 berbeda lagi ("Knowledge Tracing dan RAG") | Dua judul berbeda; judul sampul bertentangan dengan isi |
| L2: vektorisasi *embedding*, pgvector/FAISS, T1 mengambil "5 butir termirip (embedding)" | Tidak ada embedding; T1 adalah pelabel kata kunci berbasis aturan | Klaim fitur yang tidak ada (2.4.2, Tabel 2.1, Tabel 2.3, 3.2.2) |
| T1 = pelabelan **LLM**; E1 mengukur κ "label LLM vs pakar"; E4 menguji reproduktifitas pelabelan LLM 3× | Label bank disusun dengan bantuan AI secara luring (draf), runtime memakai pelabel aturan | E1 dan E4 perlu dirumuskan ulang atau fiturnya dibangun |
| "RAG" sebagai inti (judul, arsitektur, 3 agen) | T2 hanya memakai deskripsi KC sebagai konteks; artikel v3 sudah menghapus istilah "RAG" | Pembingkaian proposal vs artikel tidak sama |
| Petunjuk statis di "memori Redis/PostgreSQL"; tabel `item_labels_history` | SQLite; tabel tersebut tidak ada | Sisa teks lama, mudah diperbaiki |
| E2: menilai 30 petunjuk yang dibangkitkan agen RAG | Bergantung keputusan A2 (LLM atau petunjuk terkurasi) | Objek E2 belum pasti |

## 3. Kesiapan lapangan (Januari 2027)

- **Uji coba butir** (108 butir + tes A/B) belum dijadwalkan; harus di kelas non-sampel dan sebelum libur akhir Desember.
- **Jaringan lab**: 20 VM Asterisk beralamat sama (11.12.13.1) dengan DHCP aktif di satu switch akan bentrok. Ponsel siswa (Zona B) dan laptop server LogiTrace sebaiknya di jaringan terpisah dari jaringan praktik VoIP; proposal menyebut AP Wi-Fi terisolasi, tetapi perangkatnya belum dipastikan.
- **HP siswa**: hasil observasi "terbatas, boleh dipakai kalau diminta guru"; 39/39 siswa punya HP.
- **Waktu pre-test**: 24 butir two-tier dalam 30 menit (±75 detik/butir) ketat.
- **Kontrol NEDV**: sah hanya bila fiber optik (TP 2.4–2.5) belum diajarkan sampai post-test.
- **Izin dan persetujuan**: surat izin sekolah ada; persetujuan orang tua/wali belum, dan perlu menyebut pencatatan tebakan cepat, keluar aplikasi, serta pengiriman teks soal ke layanan 9router.
- **Aplikasi**: pre/post-test belum ada di LogiTrace (to-do C1); seeder masih 34 siswa (C3).

## 4. Keamanan dan data

- `apps/logitrace/.env` (berisi kunci 9router lama) ter-commit di `5ddd3f5` dan ada di `origin/main` repo **publik** `fajar-i/skripsi`. Penghapusan di commit berikutnya tidak menghapusnya dari riwayat.
- Basis data yang ter-commit (`apps/logitrace.db`, `proposal/logitrace.db`) hanya berisi kode anonim (38 baris, tanpa nama/PIN): aman.
- Berkas master tidak memuat NIM/telepon/email pribadi.

## 5. Placeholder dan berkas usang

- Artikel v3: 51 isian ⟦…⟧ (Tabel 5 konkurensi, 9router, URL repo, CRediT, pembimbing, sitasi Indonesia).
- Modul ajar v1: 15 isian ⟦…⟧ (menunggu guru).
- Tanya-jawab penguji: seluruh angka versi nirkabel; perlu ditulis ulang setelah framing diputuskan.
- Hasil observasi: catatan persentase meja dominan-pasif belum diisi (klaim di proposal bersandar pada konfirmasi guru dan centang observasi).

## 6. Perbaikan mekanis yang bisa langsung dikerjakan (tanpa keputusan)

Sisa "34 siswa", "LLM lokal", "4 sesi", "Redis/PostgreSQL", dan `item_labels_history` di proposal; tabel 5 dimensi TOLT di matriks literatur (Tabel 2.6) cukup diberi keterangan. Embedding/pgvector/RAG menunggu keputusan §2.

## 7. Tindak lanjut 24 November 2026

Keputusan pengguna dan statusnya dicatat di `todo_logitrace_lanjutan.md` (bagian "Keputusan 24 Nov 2026"). Ringkasnya:
- Kunci API: aman. Penyedia LLM: DeepSeek (sudah diterapkan di kode).
- §2 klaim vs produk: dijawab dengan membangun pipeline RAG di muka (basis pengetahuan 96 potongan, retrieval BM25, pembangkitan petunjuk dan label dengan jejak sumber, guard, telaah guru). Klaim embedding/pgvector tetap harus dihapus dari proposal; E1/E2/E4 dirumuskan ulang dari pipeline ini.
- Judul skripsi: belum diputuskan.
- Uji coba butir: ditiadakan; validitas isi lewat penelaah, analisis empiris dari data pre-test.
- Jaringan: AP khusus tanpa internet; mode petunjuk bawaan `pregenerated` sehingga kelas tidak membutuhkan internet.
- Persetujuan: pengguna memilih centang di aplikasi; dicatat sebagai belum aman menurut UU PDP (anak < 18 tahun).
