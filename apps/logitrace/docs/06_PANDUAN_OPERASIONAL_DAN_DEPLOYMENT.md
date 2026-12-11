# MODUL 06: PANDUAN OPERASIONAL & PENERAPAN (DEPLOYMENT GUIDE)

> **Acuan Teknis Lapangan:** Rincian langkah demi langkah pengaturan router/AP, alamat IP Windows, firewall, pembuatan basis data penelitian bersih, pencetakan 39 kartu login, gladi 11 langkah, dan pencadangan harian tersedia di [**`panduan_ap_lab.md`**](file:///c:/kuliah/semester_7/skripsi/apps/logitrace/docs/panduan_ap_lab.md) (salinan di `master/panduan_ap_lab.md`). Modul ini merangkum arsitektur *deployment* yang selaras dengan **KM-04 & KM-05**.

---

### 1. Model Hosting & Topologi Jaringan Kelas (Lokal Luring)

LogiTrace di-hosting secara **lokal (*self-hosted*) di laptop peneliti** dan diakses melalui **AP/router Wi-Fi khusus tanpa internet**, terpisah dari switch jaringan praktik VoIP (yang memuat 20 PC dan VM DHCP Asterisk):

```text
  39 Ponsel Siswa (Wi-Fi) ))) AP/Router Khusus (>= 45 klien, WAN KOSONG) ((( Ponsel/Tablet Guru (opsional)
                                │  port LAN 1 (192.168.50.0/24)
                                └── kabel UTP ── Laptop Server LogiTrace (IP tetap 192.168.50.10)

  Switch Lab VoIP + 20 PC + VM Asterisk  ← Terpisah total (laptop server TIDAK dicolokkan ke sini)
```

- **Alamat Siswa:** `http://192.168.50.10:8000/student/` (tercetak beserta QR di 39 kartu login; aset CSS & QR sudah dibundel lokal di `frontend/assets/` tanpa ketergantungan CDN internet).
- **Dasbor Guru:** `http://localhost:8000/teacher/`.

---

### 2. Prasyarat & Instalasi Lingkungan Python

- **Sistem Operasi & Python:** Windows 10/11, Python 3.11–3.13.
- **Basis Data:** SQLite lokal mode **WAL + `busy_timeout=30000`** (`logitrace.db`, tidak membutuhkan PostgreSQL/Redis).

```powershell
cd c:\kuliah\semester_7\skripsi\apps\logitrace
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

---

### 3. Konfigurasi Lingkungan (`.env`)

Salin `.env.example` menjadi `.env` lokal (**jangan pernah di-commit ke repo publik**):

```env
LOGITRACE_BANK=voip
LOGITRACE_LLM_PROVIDER=deepseek
LOGITRACE_HINT_MODE=pregenerated
LOGITRACE_RTE=on
LOGITRACE_CONSENT=on
LOGITRACE_CLASS_SIZE=39
LOGITRACE_STUDENT_URL=http://192.168.50.10:8000/student/
LOGITRACE_RESEARCHER_CONTACT=<kontak peneliti untuk halaman persetujuan>
DEEPSEEK_API_KEY=<hanya diperlukan saat menjalankan tools/rag_pregenerate.py di muka>
```

---

### 4. Menjalankan Server Kelas (Tanpa `--reload`, 1 Worker)

Gunakan skrip bawaan [`jalankan_kelas.bat`](file:///c:/kuliah/semester_7/skripsi/apps/logitrace/jalankan_kelas.bat) atau jalankan langsung dari `apps/logitrace/`:

```powershell
python tools\cek_kesiapan.py --tanpa-server
python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --workers 1
```

- **Wajib 1 proses (`--workers 1`) dan tanpa `--reload`:** state WebSocket dasbor guru dan pembatas percobaan login tersimpan di memori satu proses.
- **Cetak Kartu Login & QR:** Buka dasbor guru → **Kelola → Kartu → Cetak semua**. Pustaka QR (`/assets/qrcode.js`) sudah dibundel lokal sehingga tetap bekerja tanpa internet.
- **Pencadangan Pasca-Pertemuan:** Karena SQLite memakai mode WAL, selalu cadangkan dengan:
  `python tools\cadangkan_db.py` (lalu salin hasilnya dari `backups/` ke flashdisk).
