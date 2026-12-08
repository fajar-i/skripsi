"""
LogiTrace: readiness check on the server laptop before a lesson (WP8, docs/panduan_ap_lab.md).

Prints one line per check (OK / PERIKSA / GAGAL). Never prints secret values: settings are reported
as "terisi" (set) or "kosong" (empty) only. Read-only: the database is opened in read-only mode.

Usage (from apps/logitrace):
    python tools/cek_kesiapan.py                # all checks, including whether the server answers
    python tools/cek_kesiapan.py --tanpa-server # before starting the server
"""

import argparse
import hashlib
import json
import os
import socket
import sqlite3
import subprocess
import sys
import urllib.request
from urllib.parse import urlparse

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RESULTS = {"OK": 0, "PERIKSA": 0, "GAGAL": 0}


def report(level, text):
    RESULTS[level] += 1
    print(f"[{level:^7}] {text}")


def read_env():
    env = {}
    path = os.path.join(ROOT, ".env")
    if os.path.exists(path):
        try:
            from dotenv import dotenv_values
            env = {k: (v or "") for k, v in dotenv_values(path).items()}
        except ImportError:
            report("PERIKSA", "python-dotenv tidak terpasang; .env tidak dibaca")
    else:
        report("PERIKSA", ".env tidak ada; aplikasi memakai nilai bawaan")
    merged = dict(env)
    for k, v in os.environ.items():  # the server also sees variables set in the shell
        if k.startswith(("LOGITRACE_", "DEEPSEEK_")) and k not in merged:
            merged[k] = v
    return merged


def local_ipv4():
    ips = set()
    try:
        ips.update(ip for ip in socket.gethostbyname_ex(socket.gethostname())[2] if not ip.startswith("127."))
    except OSError:
        pass
    return sorted(ips)


def check_packages():
    missing = []
    for mod in ("fastapi", "uvicorn", "sqlalchemy", "aiosqlite", "pydantic", "httpx", "dotenv", "openpyxl"):
        try:
            __import__(mod)
        except ImportError:
            missing.append(mod)
    if missing:
        report("GAGAL", f"Paket Python belum terpasang: {', '.join(missing)} (pip install -r requirements.txt)")
    else:
        report("OK", f"Paket Python lengkap (Python {sys.version.split()[0]})")


def check_settings(env):
    def get(k, default=""):
        return (env.get(k) or default).strip()
    bank = get("LOGITRACE_BANK", "voip").lower()
    report("OK" if bank == "voip" else "GAGAL", f"Bank soal: {bank} (harus voip)")
    mode = get("LOGITRACE_HINT_MODE", "pregenerated").lower()
    report("OK" if mode == "pregenerated" else "GAGAL",
           f"Mode petunjuk: {mode} (harus pregenerated; kelas tanpa internet, KM-04)")
    consent = get("LOGITRACE_CONSENT", "on").lower()
    report("OK" if consent not in ("off", "0", "false", "no") else "GAGAL", f"Halaman persetujuan: {consent}")
    report("OK" if get("LOGITRACE_RTE", "on").lower() != "off" else "PERIKSA", "Penanda tebakan cepat (RTE) aktif")
    report("OK" if get("LOGITRACE_RESEARCHER_CONTACT") else "PERIKSA",
           f"Kontak peneliti di halaman persetujuan: {'terisi' if get('LOGITRACE_RESEARCHER_CONTACT') else 'kosong'}")
    size = get("LOGITRACE_CLASS_SIZE", "39")
    report("OK" if size == "39" else "PERIKSA", f"Jumlah siswa: {size}")
    url = get("LOGITRACE_STUDENT_URL")
    if not url:
        report("PERIKSA", "LOGITRACE_STUDENT_URL kosong; kartu login memakai alamat yang terdeteksi saat dicetak")
        return None
    host = urlparse(url).hostname
    ips = local_ipv4()
    if host in ips:
        report("OK", f"Alamat siswa {url} cocok dengan IP laptop")
    else:
        report("GAGAL", f"Alamat siswa {url} tidak cocok dengan IP laptop saat ini ({', '.join(ips) or 'tidak ada'}); "
                        "periksa kabel ke AP dan IP tetap")
    return url


def check_database(env):
    url = env.get("LOGITRACE_DB_URL") or env.get("DATABASE_URL") or ""
    path = url.split("///", 1)[1] if url.startswith("sqlite") else os.path.join(ROOT, "logitrace.db")
    if not os.path.exists(path):
        report("PERIKSA", f"Basis data belum ada ({os.path.basename(path)}); dibuat saat server pertama kali jalan")
        return
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    q = lambda sql, *a: con.execute(sql, a).fetchone()[0]  # noqa: E731
    try:
        n = q("SELECT COUNT(*) FROM students WHERE class_rombel='XI TKJ 1'")
        report("OK" if n >= 39 else "GAGAL", f"Akun siswa XI TKJ 1: {n}")
        pins = q("SELECT COUNT(*) FROM students WHERE class_rombel='XI TKJ 1' AND pin_hash IS NOT NULL")
        report("OK" if pins >= 39 else "PERIKSA", f"Kartu login (PIN) sudah dibuat: {pins}/{n}")
        cols = {r[1] for r in con.execute("PRAGMA table_info(students)")}
        if "consent_at" in cols:
            agreed = q("SELECT COUNT(*) FROM students WHERE class_rombel='XI TKJ 1' AND consent_at IS NOT NULL")
            report("OK", f"Siswa yang sudah menyetujui penelitian: {agreed}/{n}")
        items = q("SELECT COUNT(*) FROM items WHERE is_active=1 AND id LIKE 'ITEM_VOIP_%'")
        report("OK" if items == 108 else "GAGAL", f"Butir VoIP aktif: {items}/108")
        active = con.execute("SELECT title, join_code FROM quiz_sessions WHERE is_active=1 AND class_rombel='XI TKJ 1'").fetchall()
        if len(active) == 1 and active[0][1]:
            report("OK", f"Sesi latihan aktif: {active[0][0]} (kode kelas ada)")
        else:
            report("PERIKSA", f"Sesi latihan aktif: {len(active)} (harus 1 dengan kode kelas; atur di dasbor guru)")
        mode = q("PRAGMA journal_mode")
        report("OK", f"Mode jurnal SQLite: {mode} (WAL diaktifkan otomatis oleh server)")
    except sqlite3.Error as exc:
        report("GAGAL", f"Basis data tidak bisa dibaca: {exc}")
    finally:
        con.close()


def check_hints():
    path = os.path.join(ROOT, "data", "voip", "rag", "hints_rag_voip.json")
    if not os.path.exists(path):
        report("PERIKSA", "Petunjuk RAG belum dibangkitkan")
        return
    items = json.load(open(path, encoding="utf-8")).get("items", {})
    reviewed = sum(1 for v in items.values() if v.get("status") in ("ditinjau_guru", "divalidasi_pakar"))
    report("OK" if reviewed else "PERIKSA",
           f"Petunjuk RAG yang sudah ditinjau guru: {reviewed}/{len(items)} butir "
           "(yang belum ditinjau diganti petunjuk kurasi)")


def check_freeze():
    path = os.path.join(ROOT, "tools", "analisis_butir_prepost.py")
    sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
    try:
        out = subprocess.run(["git", "status", "--porcelain", "--", path], cwd=ROOT, capture_output=True,
                             text=True, timeout=10)
        clean = out.returncode == 0 and not out.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        clean = None
    if clean:
        report("OK", f"Skrip analisis butir sudah di-commit (SHA-256 {sha[:16]}…)")
    else:
        report("PERIKSA", f"Skrip analisis butir belum di-commit atau git tidak tersedia (SHA-256 {sha[:16]}…); "
                          "commit sebelum pre-test (KM-07)")


def check_server(url):
    target = (url or "http://127.0.0.1:8000/student/").replace("/student/", "/api/auth/roster")
    try:
        with urllib.request.urlopen(target, timeout=3) as r:
            codes = json.loads(r.read().decode("utf-8"))
        report("OK", f"Server menjawab di {target} ({len(codes)} kode siswa)")
    except Exception as exc:  # noqa: BLE001
        report("GAGAL", f"Server tidak menjawab di {target}: {exc.__class__.__name__}. "
                        "Jalankan server, periksa firewall (panduan §4)")


def check_windows_network():
    if os.name != "nt":
        return
    try:
        out = subprocess.run(["powershell", "-NoProfile", "-Command",
                              "Get-NetConnectionProfile | ForEach-Object { $_.InterfaceAlias + '=' + $_.NetworkCategory }"],
                             capture_output=True, text=True, timeout=15)
        for line in filter(None, out.stdout.splitlines()):
            alias, _, cat = line.partition("=")
            report("OK" if cat.strip() == "Private" else "PERIKSA",
                   f"Profil jaringan {alias.strip()}: {cat.strip()} (harus Private agar aturan firewall berlaku)")
    except (OSError, subprocess.SubprocessError):
        report("PERIKSA", "Profil jaringan Windows tidak bisa dibaca")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tanpa-server", action="store_true", help="skip the HTTP check")
    args = ap.parse_args(argv)
    print("Cek kesiapan LogiTrace\n")
    check_packages()
    env = read_env()
    url = check_settings(env)
    check_database(env)
    check_hints()
    check_freeze()
    check_windows_network()
    if not args.tanpa_server:
        check_server(url)
    print(f"\nRingkasan: {RESULTS['OK']} OK, {RESULTS['PERIKSA']} perlu diperiksa, {RESULTS['GAGAL']} gagal")
    return 1 if RESULTS["GAGAL"] else 0


if __name__ == "__main__":
    sys.exit(main())
