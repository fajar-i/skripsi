"""
LogiTrace: validator for the VoIP pre-test/post-test (parallel forms A and B, two-tier).

Usage:
    python data/voip/validate_voip_prepost.py

Errors fail the run; warnings are for the reviewer.
  - each form: 24 items, 4 per Jonassen phase + 4 NEDV; unique IDs
  - pairs A/B match on phase, KC, indicator, Bloom level and difficulty
  - 4 distinct options, 3 distinct reasons, valid keys; keys spread (A-D 3-9 each, reasons 1-3 5-11 each)
  - KC/indicator exist in kcs_voip.json / indikator_voip.json (NEDV excepted)
  - no prompt overlaps the formative bank (similarity >= 0.60 is an error)
  - warning: correct option/reason clearly the longest; A/B prompts nearly identical (>= 0.90)
"""

import json
import os
import sys
from collections import Counter
from difflib import SequenceMatcher

HERE = os.path.dirname(os.path.abspath(__file__))
PER_PHASE = 4
PHASES = ["SYMPTOM_RECOGNITION", "PROBLEM_SPACE_CONSTRUCTION", "FAULT_HYPOTHESIS_GENERATION",
          "HYPOTHESIS_TESTING_EVALUATION", "CORRECTIVE_ACTION_VERIFICATION", "NEDV_CONTROL"]


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return json.load(f)


def sim(a, b):
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def longest_cue(texts, key):
    lengths = sorted(len(t) for t in texts.values())
    return len(texts[key]) == lengths[-1] and lengths[-1] > 1.3 * lengths[-2]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    test = load("pre_post_test_voip.json")
    bank = load("items_voip.json")
    kcs = {k["id"] for k in load("kcs_voip.json")}
    ind = {i["id"]: i["kc_id"] for i in load("indikator_voip.json")["indikator"]}
    errors, warnings = [], []
    forms = {"A": test["form_a"], "B": test["form_b"]}

    for name, items in forms.items():
        if len(items) != 6 * PER_PHASE:
            errors.append(f"Form {name}: {len(items)} items (expected {6 * PER_PHASE})")
        ph = Counter(it["phase"] for it in items)
        for p in PHASES:
            if ph[p] != PER_PHASE:
                errors.append(f"Form {name}: phase {p} has {ph[p]} items (expected {PER_PHASE})")
        ids = [it["id"] for it in items]
        if len(set(ids)) != len(ids):
            errors.append(f"Form {name}: duplicate ids")
        keys = Counter(it["correct_option"] for it in items)
        rkeys = Counter(it["correct_reasoning"] for it in items)
        for k in "ABCD":
            if not 3 <= keys[k] <= 9:
                errors.append(f"Form {name}: answer key {k} used {keys[k]} times")
        for k in "123":
            if not 5 <= rkeys[k] <= 11:
                errors.append(f"Form {name}: reasoning key {k} used {rkeys[k]} times")
        print(f"Form {name}: keys {dict(sorted(keys.items()))}, reasons {dict(sorted(rkeys.items()))}, "
              f"Bloom {dict(sorted(Counter(it['bloom_level'] for it in items).items()))}")

        for it in items:
            iid = it["id"]
            opts, rs = it["options"], it["reasoning_options"]
            if sorted(opts) != list("ABCD") or len(set(opts.values())) != 4:
                errors.append(f"{iid}: options must be 4 distinct texts A-D")
            if sorted(rs) != ["1", "2", "3"] or len(set(rs.values())) != 3:
                errors.append(f"{iid}: reasoning options must be 3 distinct texts 1-3")
            if it["correct_option"] not in opts or it["correct_reasoning"] not in rs:
                errors.append(f"{iid}: invalid key")
                continue
            if it["phase"] != "NEDV_CONTROL":
                if it["primary_kc"] not in kcs:
                    errors.append(f"{iid}: unknown KC {it['primary_kc']}")
                if ind.get(it["indikator_id"]) != it["primary_kc"]:
                    errors.append(f"{iid}: indikator {it['indikator_id']} not linked to {it['primary_kc']}")
                for b in bank:
                    s = sim(it["prompt"], b["prompt_text"])
                    if s >= 0.60:
                        errors.append(f"{iid}: overlaps formative item {b['id']} (similarity {s:.2f})")
            if longest_cue(opts, it["correct_option"]):
                warnings.append(f"{iid}: correct option clearly the longest")
            if longest_cue(rs, it["correct_reasoning"]):
                warnings.append(f"{iid}: correct reason clearly the longest")

    # parallelism
    by_pair = {name: {it["pair_id"]: it for it in items} for name, items in forms.items()}
    for pid, a in by_pair["A"].items():
        b = by_pair["B"].get(pid)
        if not b:
            errors.append(f"{pid}: missing in form B")
            continue
        for f in ("phase", "primary_kc", "indikator_id", "bloom_level", "difficulty"):
            if a[f] != b[f]:
                errors.append(f"{pid}: {f} differs between forms ({a[f]} vs {b[f]})")
        s = sim(a["prompt"], b["prompt"])
        if s >= 0.90:
            warnings.append(f"{pid}: A/B prompts nearly identical (similarity {s:.2f})")

    for w in warnings:
        print("WARN ", w)
    for e in errors:
        print("ERROR", e)
    print("RESULT:", "FAIL" if errors else "PASS", f"({len(errors)} errors, {len(warnings)} warnings)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
