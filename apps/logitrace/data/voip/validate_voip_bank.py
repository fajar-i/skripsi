"""
LogiTrace: validator for the VoIP (TP 2.3) item bank draft.

Usage:
    python data/voip/validate_voip_bank.py

Checks (errors fail the run, warnings are printed for the reviewer):
  - unique IDs; KC, indicator and TP links consistent with kcs_voip.json / indikator_voip.json
  - every KC has items at difficulty 1, 2 and 3; every indicator has >= 1 item
  - prerequisite graph in kcs_voip.json equals dag_voip.json and is acyclic
  - 4 distinct options, answer key in A-D, answer keys balanced (each 18-32%)
  - 4 items per indicator (warning otherwise); indicator hints L1/L3 present
  - calibration: 6 items, 2 per difficulty, >= 4 KCs, includes a DAG root
  - KC hints, indicator hints and per-item hints pass the runtime AnswerLeakageGuard
  - warning: correct option is clearly the longest (length cue for test-wise students)
"""

import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "backend")))
from app.rag.guardrails import AnswerLeakageGuard  # noqa: E402

PHASES = {"SYMPTOM_RECOGNITION", "PROBLEM_SPACE_CONSTRUCTION", "FAULT_HYPOTHESIS_GENERATION",
          "HYPOTHESIS_TESTING_EVALUATION", "CORRECTIVE_ACTION_VERIFICATION"}
BLOOM = {"C1", "C2", "C3", "C4", "C5", "C6"}
STATUS = {"draf_ai", "ditinjau_guru", "divalidasi_pakar"}
ITEMS_PER_INDICATOR = 4


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return json.load(f)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    kcs = load("kcs_voip.json")
    dag = load("dag_voip.json")
    ind_doc = load("indikator_voip.json")
    items = load("items_voip.json")
    hints = load("hints_voip.json")
    hints_ind = load("hints_indikator_voip.json")
    errors, warnings = [], []

    kc_ids = {k["id"] for k in kcs}
    kc_tp = {k["id"]: k["tujuan_pembelajaran"] for k in kcs}
    ind = {i["id"]: i for i in ind_doc["indikator"]}

    # graph
    edges_kcs = {(p, k["id"]) for k in kcs for p in k["prerequisites"]}
    edges_dag = {(e["from"], e["to"]) for e in dag["edges"]}
    if edges_kcs != edges_dag:
        errors.append(f"DAG mismatch: only in kcs {edges_kcs - edges_dag}, only in dag {edges_dag - edges_kcs}")
    if set(dag["roots"]) != {k["id"] for k in kcs if not k["prerequisites"]}:
        errors.append("DAG roots do not match KCs without prerequisites")
    state = {}

    def visit(n):
        if state.get(n) == 1:
            errors.append(f"Cycle at {n}")
            return
        if state.get(n) == 2:
            return
        state[n] = 1
        for a, b in edges_dag:
            if a == n:
                visit(b)
        state[n] = 2
    for r in dag["roots"]:
        visit(r)
    if set(state) != kc_ids:
        errors.append(f"KCs unreachable from roots: {kc_ids - set(state)}")

    # items
    guard = AnswerLeakageGuard()
    seen, keys = set(), Counter()
    per_kc_diff = Counter()
    per_ind = Counter()
    for it in items:
        iid = it["id"]
        if iid in seen:
            errors.append(f"Duplicate id {iid}")
        seen.add(iid)
        kc = it["primary_kc"]
        if kc not in kc_ids:
            errors.append(f"{iid}: unknown KC {kc}")
            continue
        i_id = it["indikator_id"]
        if i_id not in ind or ind[i_id]["kc_id"] != kc:
            errors.append(f"{iid}: indikator {i_id} not linked to {kc}")
        if it["tujuan_pembelajaran"] != kc_tp[kc]:
            errors.append(f"{iid}: TP {it['tujuan_pembelajaran']} != KC TP {kc_tp[kc]}")
        if it["difficulty"] not in (1, 2, 3):
            errors.append(f"{iid}: bad difficulty")
        if it["bloom_level"] not in BLOOM:
            errors.append(f"{iid}: bad bloom_level")
        if it["jonassen_phase"] not in PHASES:
            errors.append(f"{iid}: bad jonassen_phase")
        if it["label_status"] not in STATUS:
            errors.append(f"{iid}: bad label_status")
        opts = it["options"]
        if sorted(opts) != ["A", "B", "C", "D"] or len(set(opts.values())) != 4:
            errors.append(f"{iid}: options must be 4 distinct texts A-D")
        ans = it["correct_answer"]
        if ans not in opts:
            errors.append(f"{iid}: answer key {ans} not in options")
            continue
        keys[ans] += 1
        per_kc_diff[(kc, it["difficulty"])] += 1
        per_ind[i_id] += 1

        # hint leakage (item hint + KC hints against this item's options)
        if not it.get("hint_item"):
            errors.append(f"{iid}: missing hint_item (L2)")
        texts = [("hint_item", it.get("hint_item", ""))] + [
            (f"KC hint L{lv}", h) for lv, h in hints.get(kc, {}).items()] + [
            (f"indikator hint L{lv}", h) for lv, h in hints_ind.get(i_id, {}).items()]
        for label, text in texts:
            ok, reason = guard.check_leakage(text, opts[ans], list(opts.values()))
            if not ok:
                errors.append(f"{iid}: {label} leaks -> {reason}")

        lengths = sorted(len(v) for v in opts.values())
        if len(opts[ans]) == lengths[-1] and lengths[-1] > 1.3 * lengths[-2]:
            warnings.append(f"{iid}: correct option is clearly the longest ({len(opts[ans])} vs {lengths[-2]} chars)")

    for kc in kc_ids:
        for d in (1, 2, 3):
            if per_kc_diff[(kc, d)] == 0:
                errors.append(f"{kc}: no item at difficulty {d}")
        if kc not in hints or set(hints[kc]) != {"1", "2", "3"}:
            errors.append(f"{kc}: KC hints must have levels 1-3")
    for i_id in ind:
        if per_ind[i_id] != ITEMS_PER_INDICATOR:
            warnings.append(f"{i_id}: {per_ind[i_id]} items (target {ITEMS_PER_INDICATOR})")
        if set(hints_ind.get(i_id, {})) != {"1", "3"}:
            errors.append(f"{i_id}: indicator hints must have levels 1 and 3")

    # calibration (desain-final §5.3): 6 items, 2 per difficulty, >= 4 KCs, includes a DAG root
    calib = [it for it in items if it.get("is_calibration")]
    cdiff = Counter(it["difficulty"] for it in calib)
    ckcs = {it["primary_kc"] for it in calib}
    if len(calib) != 6 or any(cdiff[d] != 2 for d in (1, 2, 3)):
        errors.append(f"Calibration must be 6 items, 2 per difficulty; got {len(calib)} {dict(cdiff)}")
    if len(ckcs) < 4:
        errors.append(f"Calibration covers {len(ckcs)} KCs (< 4)")
    if not ckcs & set(dag["roots"]):
        errors.append("Calibration does not include a DAG root KC")

    n = len(items)
    for k in "ABCD":
        share = keys[k] / n
        if not 0.18 <= share <= 0.32:
            errors.append(f"Answer key {k} share {share:.0%} outside 18-32%")

    bloom = Counter(it["bloom_level"] for it in items)
    phase = Counter(it["jonassen_phase"] for it in items)
    print(f"Items: {n} | KCs: {len(kc_ids)} | indicators: {len(ind)}")
    print("Answer keys:", dict(sorted(keys.items())))
    print("Bloom:", dict(sorted(bloom.items())))
    print("Jonassen phases:", dict(phase))
    print("Difficulty:", dict(sorted(Counter(it['difficulty'] for it in items).items())))
    for w in warnings:
        print("WARN ", w)
    for e in errors:
        print("ERROR", e)
    print("RESULT:", "FAIL" if errors else "PASS", f"({len(errors)} errors, {len(warnings)} warnings)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
