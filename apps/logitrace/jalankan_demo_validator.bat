@echo off
rem LogiTrace: jalankan server DEMO khusus untuk validasi Ahli Media / pembimbing.
rem Menggunakan basis data terpisah (demo_validator.db) agar logitrace.db penelitian asli tetap bersih.
cd /d "%~dp0"

set "DEMO_DB_PATH=%~dp0demo_validator.db"
set "DEMO_CLASS_CODE=VOIP26"
set "DEMO_STUDENT_PIN=1234"
set "DEMO_PRETEST_CODE=PRET01"
set "DEMO_POSTTEST_CODE=POST01"

echo =======================================================================
echo   LOGITRACE DEMO VALIDATOR ^(Basis Data Terpisah: demo_validator.db^)
echo =======================================================================
echo   Beranda       : http://localhost:8000/
echo   Halaman Siswa : http://localhost:8000/student/
echo   Dasbor Guru   : http://localhost:8000/teacher/
echo.
echo   Akun Uji Siap Pakai ^(std_01 s.d. std_03 masih bersih dari awal^):
echo   - Kode Siswa : std_01   ^| PIN : 1234   ^| Kode Kelas : VOIP26
echo   - Kode Pre-Test Bentuk A : PRET01
echo   - Kode Post-Test Bentuk B: POST01
echo.
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /C:"IPv4 Address"') do (
  for /f "tokens=* delims= " %%b in ("%%a") do echo   Akses Wi-Fi/Hotspot satu jaringan: http://%%b:8000/student/
)
echo.
echo   Tips akses jarak jauh: jalankan tunnel ke http://127.0.0.1:8000
echo   ^(mis. cloudflared tunnel --url http://127.0.0.1:8000^) atau deploy lewat render.yaml / Dockerfile.
echo =======================================================================
echo.

python tools\start_demo.py
pause
