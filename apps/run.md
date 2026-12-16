# Panduan Menjalankan Server LogiTrace (Lokal & Cloudflare Tunnel)

Panduan ringkas untuk menjalankan server **LogiTrace** dari folder [`apps/logitrace/`](logitrace/) secara lokal maupun online sementara melalui **Cloudflare Quick Tunnel**.

> **Catatan keamanan & repo publik:**
> - Runtime aplikasi memakai mode hint `pregenerated` (`LOGITRACE_HINT_MODE=pregenerated`), sehingga tidak memanggil API LLM saat dijalankan.
> - Jangan pernah meng-commit `.env`, `teacher_password.txt`, `demo_teacher_password.txt`, `.secret_key`, `.demo_secret_key`, atau berkas `*.db`.

---

## 1. Mode Demo / Validasi *(Disarankan untuk Uji Coba & Demo Online)*

Mode ini memakai basis data terpisah ([`demo_validator.db`](logitrace/demo_validator.db)) agar basis data penelitian asli ([`logitrace.db`](logitrace/logitrace.db)) tidak tercampur data uji coba. Skrip [`tools/start_demo.py`](logitrace/tools/start_demo.py) otomatis menolak berjalan bila diarahkan ke `logitrace.db`.

**Lewat PowerShell:**
```powershell
cd c:\kuliah\semester_7\skripsi\apps\logitrace
python tools\start_demo.py
```

Atau klik dua kali [`logitrace/jalankan_demo_validator.bat`](logitrace/jalankan_demo_validator.bat).

**Kredensial Demo Siap Pakai** *(sesuai [`jalankan_demo_validator.bat`](logitrace/jalankan_demo_validator.bat))* :
- **Kode Kelas:** `VOIP26`
- **Kode Siswa (`std_01` s.d. `std_03` bersih dari awal):** `std_01` | **PIN:** `1234`
- **Kode Pre-Test Bentuk A:** `PRET01`
- **Kode Post-Test Bentuk B:** `POST01`
- **Sandi Dasbor Guru (demo):** tersimpan otomatis di `apps/logitrace/demo_teacher_password.txt` (lokal, di-ignore Git)

---

## 2. Mode Kelas / Penelitian Asli

Mode ini membaca `.env` lokal dan memakai basis data penelitian [`logitrace.db`](logitrace/logitrace.db).

**Lewat PowerShell:**
```powershell
cd c:\kuliah\semester_7\skripsi\apps\logitrace
python tools\cek_kesiapan.py --tanpa-server
python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --workers 1
```

Atau klik dua kali [`logitrace/jalankan_kelas.bat`](logitrace/jalankan_kelas.bat).

**Aturan operasional penting** *(lihat [`06_PANDUAN_OPERASIONAL_DAN_DEPLOYMENT.md`](logitrace/docs/06_PANDUAN_OPERASIONAL_DAN_DEPLOYMENT.md) & [`panduan_ap_lab.md`](logitrace/docs/panduan_ap_lab.md))* :
- **Wajib `--workers 1` dan tanpa `--reload`:** state WebSocket dasbor guru dan rate limiter login disimpan di memori satu proses, sementara SQLite menggunakan mode WAL.
- **Pencadangan setelah pertemuan kelas:**
  ```powershell
  cd c:\kuliah\semester_7\skripsi\apps\logitrace
  python tools\cadangkan_db.py
  ```

---

## 3. Alamat Akses Lokal & Wi-Fi/Hotspot Satu Jaringan

Setelah server berjalan di port `8000`:

- **Beranda:** `http://localhost:8000/`
- **Halaman Siswa:** `http://localhost:8000/student/`
- **Dasbor Guru:** `http://localhost:8000/teacher/`

Untuk diakses dari HP/perangkat lain di **Wi-Fi atau router yang sama**, ganti `localhost` dengan alamat IPv4 komputer server (cek lewat `ipconfig`), misalnya `http://192.168.50.10:8000/student/` (topologi AP lab di [`panduan_ap_lab.md`](logitrace/docs/panduan_ap_lab.md)).

---

## 4. Akses Online Sementara via Cloudflare Quick Tunnel

`cloudflared` (`version 2026.12.0`) sudah terpasang di Windows (`C:\Program Files (x86)\cloudflared\cloudflared.exe`) dan masuk ke `PATH`.

Jalankan **2 jendela PowerShell secara bersamaan** (biarkan keduanya tetap terbuka selama link digunakan):

### Terminal 1 — Nyalakan Server Lokal
Gunakan mode demo agar `logitrace.db` tetap aman:
```powershell
cd c:\kuliah\semester_7\skripsi\apps\logitrace
python tools\start_demo.py
```

### Terminal 2 — Buka Tunnel Cloudflare
Setelah server port `8000` siap, jalankan:
```powershell
cloudflared tunnel --url http://127.0.0.1:8000
```

### Cara Memakai URL Online
1. Tunggu hingga log di Terminal 2 menampilkan URL publik sementara berakhiran `https://<acak>.trycloudflare.com`.
2. Bagikan atau buka alamat berikut:
   - **Beranda:** `https://<acak>.trycloudflare.com/`
   - **Siswa / Validator:** `https://<acak>.trycloudflare.com/student/`
   - **Dasbor Guru:** `https://<acak>.trycloudflare.com/teacher/`

> **Catatan Quick Tunnel:**
> - Gratis tanpa akun atau billing Cloudflare.
> - Link hanya aktif selama laptop menyala (tidak sleep/restart) dan Terminal 1 serta Terminal 2 masih berjalan.
> - Setiap kali `cloudflared` dijalankan ulang, URL `trycloudflare.com` akan berubah dengan subdomain acak baru.
> - Untuk menghentikan, tekan `Ctrl + C` di kedua terminal.
