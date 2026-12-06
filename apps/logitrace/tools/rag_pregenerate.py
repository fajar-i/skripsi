"""
LogiTrace: RAG pipeline run ahead of class (retrieve -> generate -> guard -> teacher review).

Tasks
  hints   For every item: retrieve knowledge-base chunks (BM25, tools/build_kb_voip.py), ask the LLM
          for three Socratic hints (L1 attention, L2 intermediate step, L3 reasoning frame) grounded
          in those chunks, then check each hint with the runtime AnswerLeakageGuard.
          -> data/voip/rag/hints_rag_voip.json
  labels  For every item: retrieve chunks and ask the LLM to propose KC, indicator, Bloom level,
          Jonassen phase and difficulty. Agreement with the current labels is reported (Cohen's kappa),
          and the file is the "AI label" input for expert agreement (E1).
          -> data/voip/rag/labels_rag_voip.json

Answer options and the answer key are NEVER sent to the LLM; only the stem, KC/indicator text and
retrieved curriculum chunks. Every record keeps provider, model, timestamp, prompt hash and the ids
of the retrieved chunks, so each generated text can be traced to its sources.

Generated hints start with status "draf_rag". The runtime only serves hints whose status the teacher
has set to "ditinjau_guru" (or "divalidasi_pakar") and whose guard check passed.

Usage
    python tools/rag_pregenerate.py --task hints [--limit 10] [--k 4]
    python tools/rag_pregenerate.py --task labels
The run resumes: items already in the output file are skipped unless --overwrite is given.
Requires the LLM key of the active provider (LOGITRACE_LLM_PROVIDER, default deepseek).
"""

import argparse
import asyncio
import hashlib
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, APP)

from backend.app import content_bank  # noqa: E402
from backend.app.rag.guardrails import AnswerLeakageGuard  # noqa: E402
from backend.app.rag.kb_retriever import KBRetriever, format_context  # noqa: E402
from backend.app.rag.secure_client import SecureLLMClient  # noqa: E402

RAG_DIR = os.path.join(APP, "data", "voip", "rag")
OUT = {"hints": os.path.join(RAG_DIR, "hints_rag_voip.json"),
       "labels": os.path.join(RAG_DIR, "labels_rag_voip.json")}

HINT_SYSTEM = (
    "Kamu guru pendamping TKJ yang memakai pendekatan Sokratik. Tulis tiga petunjuk bertingkat dalam "
    "Bahasa Indonesia untuk satu soal VoIP. Tingkat 1 mengarahkan perhatian siswa ke informasi penting di soal. "
    "Tingkat 2 memberi satu langkah antara. Tingkat 3 memberi kerangka berpikir (urutan pemeriksaan). "
    "Setiap petunjuk maksimal 40 kata, berupa pertanyaan atau arahan, dan DILARANG menyebut jawaban, "
    "nama opsi, atau frasa seperti 'jawabannya adalah'. Gunakan hanya fakta dari KONTEKS. "
    'Balas hanya JSON: {"1": "...", "2": "...", "3": "..."}'
)
LABEL_SYSTEM = (
    "Kamu asisten kurikulum SMK TKJ. Beri label pada satu soal VoIP berdasarkan KONTEKS dan daftar pilihan. "
    "Balas hanya JSON dengan kunci: kc_id, indikator_id, bloom_level (C1-C6), jonassen_phase, "
    "difficulty (1-3), keyakinan (0-1), alasan (maks 25 kata)."
)
PROMPT_LIMIT = 6000  # offline pipeline sends the whole stem + choices + context (runtime T2 keeps the 1,000-char cap)
PHASES = ["SYMPTOM_RECOGNITION", "PROBLEM_SPACE_CONSTRUCTION", "FAULT_HYPOTHESIS_GENERATION",
          "HYPOTHESIS_TESTING_EVALUATION", "CORRECTIVE_ACTION_VERIFICATION"]


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def parse_json(text):
    if not text:
        raise ValueError("empty response")
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        raise ValueError("no JSON object in response")
    return json.loads(m.group(0))


def load_out(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return {"meta": {}, "items": {}}


def save_out(path, doc):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, path)


def hint_prompt(item, kc, ind, context):
    return (f"SOAL:\n{item['prompt_text']}\n\nTopik (KC): {kc['name']}\nIndikator: {ind['rumusan']}\n"
            f"KONTEKS:\n{context}")


def label_prompt(item, context, kcs, indicators):
    kc_list = "\n".join(f"- {k['id']}: {k['name']}" for k in kcs)
    ind_list = "\n".join(f"- {i['id']} ({i['kc_id']}): {i['rumusan']}" for i in indicators)
    return (f"SOAL:\n{item['prompt_text']}\n\nPILIHAN KC:\n{kc_list}\nPILIHAN INDIKATOR:\n{ind_list}\n"
            f"PILIHAN FASE (tulis persis salah satu): {', '.join(PHASES)}\nKONTEKS:\n{context}")


async def run(task, client, limit=None, k=4, overwrite=False, out_path=None, bank="voip"):
    items = content_bank.load_items(bank)
    kcs = {c["id"]: c for c in content_bank.load_kcs(bank)}
    indicators = content_bank._cached("indikator", bank)["indikator"]
    ind_by_id = {i["id"]: i for i in indicators}
    retriever = KBRetriever.for_bank(bank)
    guard = AnswerLeakageGuard()
    out_path = out_path or OUT[task]
    doc = load_out(out_path)
    doc["meta"] = {"task": task, "provider": client.provider, "model": client.model_name,
                   "retrieval": f"BM25 k={k}, KC boost", "updated_at": now(),
                   "note": "Options and answer key are not sent to the LLM."}
    done = 0
    for item in items:
        if limit is not None and done >= limit:
            break
        if item["id"] in doc["items"] and not overwrite:
            continue
        kc, ind = kcs[item["primary_kc"]], ind_by_id[item["indikator_id"]]
        query = f"{item['prompt_text']} {ind['rumusan']}"
        chunks = retriever.retrieve(query, kc_id=item["primary_kc"], k=k)
        context = format_context(chunks)
        if task == "hints":
            system, user, max_tokens = HINT_SYSTEM, hint_prompt(item, kc, ind, context), 400
        else:
            system, user, max_tokens = LABEL_SYSTEM, label_prompt(item, context, kcs.values(), indicators), 300
        if len(system) + len(user) > PROMPT_LIMIT:
            raise SystemExit(f"Prompt for {item['id']} exceeds {PROMPT_LIMIT} chars; shorten the context.")
        text, latency_ms, err = await client.call_chat(system, user, max_tokens=max_tokens, timeout_seconds=60.0,
                                                       max_prompt_chars=PROMPT_LIMIT)
        rec = {"item_id": item["id"], "kc_id": item["primary_kc"], "indikator_id": item["indikator_id"],
               "retrieved": [c["id"] for c in chunks], "provider": client.provider, "model": client.model_name,
               "generated_at": now(), "latency_ms": latency_ms,
               "prompt_sha256": hashlib.sha256((system + "\n" + user).encode("utf-8")).hexdigest()[:16]}
        if err:
            rec.update({"status": "gagal", "error": err})
        else:
            try:
                data = parse_json(text)
            except (ValueError, json.JSONDecodeError) as e:
                rec.update({"status": "gagal", "error": f"parse: {e}", "raw": (text or "")[:500]})
            else:
                if task == "hints":
                    ans = item["options"][item["correct_answer"]]
                    hints = {}
                    for lvl in ("1", "2", "3"):
                        h = client.sanitize_output(str(data.get(lvl, "")).strip())
                        ok, reason = guard.check_leakage(h, ans, list(item["options"].values()))
                        hints[lvl] = {"text": h, "guard": "ok" if ok else reason}
                    rec.update({"status": "draf_rag", "hints": hints})
                else:
                    rec.update({"status": "draf_rag", "label": {key: data.get(key) for key in
                                ("kc_id", "indikator_id", "bloom_level", "jonassen_phase", "difficulty",
                                 "keyakinan", "alasan")}})
        doc["items"][item["id"]] = rec
        save_out(out_path, doc)
        done += 1
        print(f"[{done}] {item['id']}: {rec['status']}{' - ' + rec.get('error', '') if rec['status'] == 'gagal' else ''}")
    if task == "labels":
        print(agreement_report(doc, items))
    return doc


def cohen_kappa(a, b):
    n = len(a)
    if n == 0:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[c] * cb[c] for c in set(ca) | set(cb)) / (n * n)
    return round((po - pe) / (1 - pe), 3) if pe < 1 else 1.0


def agreement_report(doc, items):
    by_id = {it["id"]: it for it in items}
    fields = {"kc_id": "primary_kc", "indikator_id": "indikator_id", "bloom_level": "bloom_level",
              "jonassen_phase": "jonassen_phase", "difficulty": "difficulty"}
    lines = ["Kesepakatan label RAG vs label draf bank (bukan label pakar):"]
    recs = [r for r in doc["items"].values() if r.get("status") != "gagal" and "label" in r]
    for f_rag, f_bank in fields.items():
        a = [str(r["label"].get(f_rag)) for r in recs]
        b = [str(by_id[r["item_id"]][f_bank]) for r in recs]
        agree = sum(x == y for x, y in zip(a, b))
        lines.append(f"  {f_rag:15s} n={len(a):3d} setuju={agree:3d} kappa={cohen_kappa(a, b)}")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", choices=["hints", "labels"], required=True)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--k", type=int, default=4)
    ap.add_argument("--overwrite", action="store_true")
    args = ap.parse_args()
    client = SecureLLMClient()
    if not client.api_key:
        raise SystemExit(f"ABORT: {client.key_env} is not set (provider {client.provider}).")
    asyncio.run(run(args.task, client, limit=args.limit, k=args.k, overwrite=args.overwrite))


if __name__ == "__main__":
    main()
