"""
LogiTrace: in-process load test before the lab rehearsal (WP8).

Runs the real FastAPI app and SQLite on a throwaway database (the class database is never touched)
and fires two classroom scenarios concurrently, without the network:
  * pretest  — all students join one pre-test sitting at once and answer the 24 two-tier items;
  * kuis     — a Zona B group works through the adaptive quiz (next -> optional hint -> submit),
               reporting focus events now and then.
Each request's latency and status are recorded; the summary gives p50/p95/max per endpoint and the
error count. It measures the server and database only; Wi-Fi and phones are checked in the rehearsal.

Usage (from apps/logitrace):
    python tools/uji_beban.py                       # 39 students pre-test, 20 students x 12 quiz items
    python tools/uji_beban.py --siswa 39 --zona-b 20 --butir-kuis 12 --jeda 0.5
Output: evals/results/uji_beban_<YYYYMMDD_HHMM>.json
"""

import argparse
import asyncio
import json
import os
import random
import statistics
import sys
import tempfile
import time
from collections import defaultdict
from datetime import datetime

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def _prepare_env():
    tmp = tempfile.mkdtemp(prefix="logitrace_beban_")
    url = "sqlite+aiosqlite:///" + os.path.join(tmp, "beban.db").replace("\\", "/")
    os.environ["LOGITRACE_DB_URL"] = os.environ["DATABASE_URL"] = url
    os.environ["LOGITRACE_BANK"] = "voip"
    os.environ["LOGITRACE_HINT_MODE"] = "pregenerated"
    os.environ["DEEPSEEK_API_KEY"] = ""
    os.environ["NINEROUTER_API_KEY"] = ""
    os.environ["LOGITRACE_CLASS_SIZE"] = os.environ.get("LOGITRACE_CLASS_SIZE", "39")
    sys.path.insert(0, ROOT)
    return tmp


class Recorder:
    def __init__(self):
        self.lat = defaultdict(list)
        self.errors = defaultdict(list)

    async def call(self, name, coro):
        t0 = time.perf_counter()
        try:
            r = await coro
            status = r.status_code
        except Exception as exc:  # noqa: BLE001 - a crashed request is a result here
            r, status = None, f"{type(exc).__name__}: {exc}"
        ms = (time.perf_counter() - t0) * 1000
        self.lat[name].append(ms)
        if status != 200:
            self.errors[name].append(status if r is None else f"{status} {r.text[:120]}")
        return r

    def summary(self):
        out = {}
        for name, xs in sorted(self.lat.items()):
            xs = sorted(xs)
            out[name] = {"n": len(xs), "p50_ms": round(statistics.median(xs), 1),
                         "p95_ms": round(xs[min(len(xs) - 1, int(0.95 * len(xs)))], 1),
                         "maks_ms": round(xs[-1], 1), "galat": len(self.errors[name]),
                         "contoh_galat": self.errors[name][:3]}
        return out


async def run(n_students, n_quiz, quiz_items, pause, seed=7):
    from httpx import ASGITransport, AsyncClient
    from backend.app import content_bank
    from backend.app.auth import Principal, require_student, require_teacher, require_teacher_or_student
    from backend.app.db.database import AsyncSessionLocal, init_db
    from backend.app.db.seeder import seed_database
    from backend.app.main import app

    await init_db()
    async with AsyncSessionLocal() as s:
        await seed_database(s)
    wildcard = Principal(is_teacher=True, wildcard=True)
    app.dependency_overrides[require_teacher] = lambda: wildcard
    app.dependency_overrides[require_student] = lambda: Principal(wildcard=True)
    app.dependency_overrides[require_teacher_or_student] = lambda: wildcard

    rng = random.Random(seed)
    rec = Recorder()
    prepost = content_bank.load_prepost("voip")
    codes = [f"std_{i:02d}" for i in range(1, n_students + 1)]

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://beban", timeout=60) as c:
        sitting = (await c.post("/api/tests", json={"kind": "pre"})).json()

        async def pretest_student(code):
            await asyncio.sleep(rng.random() * pause)
            r = await rec.call("tes: join", c.post("/api/tests/join", json={"student_code": code, "code": sitting["code"]}))
            state = r.json() if r is not None and r.status_code == 200 else None
            while state and not state["finished"]:
                item = state["item"]
                await asyncio.sleep(rng.random() * pause)
                r = await rec.call("tes: answer", c.post(
                    f"/api/tests/attempts/{state['attempt_id']}/answer",
                    json={"student_code": code, "item_id": item["item_id"],
                          "choice": rng.choice(list(item["options"])),
                          "reason": rng.choice(list(item["reasoning_options"])),
                          "confidence": rng.randint(1, 4),
                          "response_time_ms": 30000}))
                state = r.json() if r is not None and r.status_code == 200 else None
            await rec.call("meta: self", c.post(
                "/api/metakognisi/self/submit",
                json={"student_code": code, "kind": "pre",
                      **{f"v0{i}": rng.randint(1, 4) for i in range(1, 10)},
                      "duration_ms": 45000}))

        async def quiz_student(code):
            for n in range(quiz_items):
                await asyncio.sleep(rng.random() * pause)
                r = await rec.call("kuis: next", c.get(f"/api/quiz/{code}/next"))
                if r is None or r.status_code != 200:
                    return
                item = r.json()
                if item.get("is_completed"):
                    return
                if rng.random() < 0.3:
                    await rec.call("kuis: hint", c.post("/api/quiz/hint", json={
                        "student_code": code, "item_id": item["item_id"], "requested_level": rng.randint(1, 3)}))
                if rng.random() < 0.1:
                    await rec.call("kuis: focus", c.post("/api/quiz/focus", json={
                        "student_code": code, "state": "hidden", "item_id": item["item_id"]}))
                    await rec.call("kuis: focus", c.post("/api/quiz/focus", json={
                        "student_code": code, "state": "visible", "item_id": item["item_id"], "client_away_ms": 4000}))
                await rec.call("kuis: submit", c.post("/api/quiz/submit", json={
                    "student_code": code, "item_id": item["item_id"], "choice": rng.choice("ABCD"),
                    "response_time_ms": 20000}))

        async def teacher_poll(stop):
            while not stop.is_set():
                await rec.call("guru: ambient", c.get("/api/teacher/ambient"))
                await rec.call("guru: tests", c.get("/api/tests"))
                await asyncio.sleep(1.0)

        results = {}
        for label, tasks in (("pretest", [pretest_student(x) for x in codes]),
                             ("kuis", [quiz_student(x) for x in codes[:n_quiz]])):
            stop = asyncio.Event()
            poller = asyncio.create_task(teacher_poll(stop))
            t0 = time.perf_counter()
            await asyncio.gather(*tasks)
            stop.set()
            await poller
            results[label] = {"durasi_s": round(time.perf_counter() - t0, 1)}
        return rec.summary(), results


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--siswa", type=int, default=39)
    ap.add_argument("--zona-b", type=int, default=20)
    ap.add_argument("--butir-kuis", type=int, default=12)
    ap.add_argument("--jeda", type=float, default=0.3, help="max random pause (s) between a student's requests")
    ap.add_argument("--out-dir", default=os.path.join(ROOT, "evals", "results"))
    args = ap.parse_args(argv)
    tmp = _prepare_env()
    summary, scen = asyncio.run(run(args.siswa, args.zona_b, args.butir_kuis, args.jeda))
    import platform
    res = {"dibuat": datetime.now().isoformat(timespec="seconds"), "db_sementara": tmp,
           "parameter": vars(args), "skenario": scen, "endpoint": summary,
           "mesin": {"python": platform.python_version(), "os": platform.platform(), "cpu": os.cpu_count()}}
    os.makedirs(args.out_dir, exist_ok=True)
    path = os.path.join(args.out_dir, f"uji_beban_{datetime.now():%Y%m%d_%H%M}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(f"{'endpoint':<16}{'n':>6}{'p50 ms':>10}{'p95 ms':>10}{'maks ms':>10}{'galat':>7}")
    for name, s in summary.items():
        print(f"{name:<16}{s['n']:>6}{s['p50_ms']:>10}{s['p95_ms']:>10}{s['maks_ms']:>10}{s['galat']:>7}")
        for e in s["contoh_galat"]:
            print("   ", e)
    print("Skenario:", scen)
    print("Hasil:", path)
    return res


if __name__ == "__main__":
    main()
