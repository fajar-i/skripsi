@echo off
rem LogiTrace: start the class server (docs/panduan_ap_lab.md).
rem One process, no auto-reload: the dashboard live view and the SQLite database expect a single worker.
cd /d "%~dp0"
echo === Cek kesiapan ===
python tools\cek_kesiapan.py --tanpa-server
echo.
echo === Server LogiTrace (tutup jendela ini atau tekan Ctrl+C untuk berhenti) ===
echo Dasbor guru : http://localhost:8000/teacher/
python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --workers 1
pause
