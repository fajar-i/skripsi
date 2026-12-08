"""
RAG pipeline (retrieve -> generate -> guard -> review) and its runtime use, with a fake LLM client.
"""

import json
import os
import sys

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

from backend.app import content_bank  # noqa: E402
from backend.app.rag.hint_service import HintService  # noqa: E402
from backend.app.rag.kb_retriever import KBRetriever, tokenize  # noqa: E402
import rag_pregenerate as rp  # noqa: E402


class FakeClient:
    provider = "fake"
    model_name = "fake-model"
    key_env = "FAKE_KEY"
    api_key = "x"

    def __init__(self, responder):
        self.responder = responder
        self.prompts = []

    async def call_chat(self, system, user, max_tokens=250, timeout_seconds=5.0, max_prompt_chars=1000):
        self.prompts.append(user)
        return self.responder(user), 42, None

    def sanitize_output(self, text):
        return text


def item_by_id(iid):
    return next(i for i in content_bank.load_items("voip") if i["id"] == iid)


def test_retriever_finds_the_matching_fault_scenario():
    it = item_by_id("ITEM_VOIP_DIALPLAN_3_05")  # context mismatch item
    ids = [c["id"] for c in KBRetriever.for_bank("voip").retrieve(it["prompt_text"], it["primary_kc"], k=4)]
    assert "skenario:5" in ids
    assert tokenize("INTERFACESv4 dan sip.conf") == ["interfacesv4", "sip.conf"]


@pytest.mark.asyncio
async def test_hint_generation_records_sources_guards_and_never_sends_the_key(tmp_path):
    def responder(user):
        return json.dumps({"1": "Perhatikan status akun di layar.",
                           "2": "Bandingkan nilai context dengan nama konteks.",
                           "3": "extensions.conf"})  # level 3 deliberately leaks an option text

    client = FakeClient(responder)
    out = tmp_path / "hints.json"
    doc = await rp.run("hints", client, limit=3, out_path=str(out))
    assert len(doc["items"]) == 3
    for iid, rec in doc["items"].items():
        it = item_by_id(iid)
        assert rec["status"] == "draf_rag" and rec["retrieved"] and rec["prompt_sha256"]
        assert set(rec["hints"]) == {"1", "2", "3"}
    for prompt, iid in zip(client.prompts, doc["items"]):
        it = item_by_id(iid)
        key_text = it["options"][it["correct_answer"]]
        if len(key_text) >= 12 and key_text not in it["prompt_text"]:
            assert key_text not in prompt
    # resume: a second run skips the items already generated and continues with the next ones
    first = set(doc["items"])
    first_stamps = {iid: rec["generated_at"] for iid, rec in doc["items"].items()}
    client2 = FakeClient(responder)
    doc2 = await rp.run("hints", client2, limit=2, out_path=str(out))
    assert len(client2.prompts) == 2 and len(doc2["items"]) == 5
    assert all(doc2["items"][iid]["generated_at"] == first_stamps[iid] for iid in first)


@pytest.mark.asyncio
async def test_label_task_reports_agreement(tmp_path):
    items = {i["id"]: i for i in content_bank.load_items("voip")}
    order = iter(list(items))

    def responder(user):
        it = items[next(order)]
        return json.dumps({"kc_id": it["primary_kc"], "indikator_id": it["indikator_id"],
                           "bloom_level": it["bloom_level"], "jonassen_phase": it["jonassen_phase"],
                           "difficulty": it["difficulty"], "keyakinan": 0.8, "alasan": "uji"})

    doc = await rp.run("labels", FakeClient(responder), limit=5, out_path=str(tmp_path / "labels.json"))
    report = rp.agreement_report(doc, list(items.values()))
    assert "kc_id" in report and "setuju=  5" in report


@pytest.mark.asyncio
async def test_runtime_serves_only_teacher_reviewed_rag_hints(monkeypatch):
    monkeypatch.setenv("LOGITRACE_HINT_MODE", "pregenerated")
    it = item_by_id("ITEM_VOIP_DIALPLAN_3_05")
    svc = HintService()
    svc.static_hints = content_bank.load_kc_hints("voip")
    svc.indicator_hints = content_bank.load_indicator_hints("voip")
    ans = it["options"][it["correct_answer"]]
    args = dict(kc_id=it["primary_kc"], kc_name="Dial plan", level=2, prompt_text=it["prompt_text"],
                correct_answer_text=ans, options=it["options"], indikator_id=it["indikator_id"],
                item_hint=it["hint_item"], item_id=it["id"])

    svc.rag_hints = {it["id"]: {"status": "draf_rag", "hints": {"2": {"text": "Petunjuk draf.", "guard": "ok"}}}}
    text, source, _, reason = await svc.generate_socratic_hint(**args)
    assert source == "fallback_static" and text == it["hint_item"] and "pregenerated" in reason

    svc.rag_hints[it["id"]]["status"] = "ditinjau_guru"
    text, source, _, _ = await svc.generate_socratic_hint(**args)
    assert source == "rag_pregenerated" and text == "Petunjuk draf."

    svc.rag_hints[it["id"]]["hints"]["2"]["guard"] = "Option text detected"
    _, source, _, _ = await svc.generate_socratic_hint(**args)
    assert source == "fallback_static"
