"""
LogiTrace: Socratic Hint Service (Agent T2) & Fallback Manager.

Order of sources for a hint request (item, level):
  1. RAG hint generated ahead of class (tools/rag_pregenerate.py) and reviewed by the teacher;
  2. only in LOGITRACE_HINT_MODE=live: the LLM provider, grounded with retrieved knowledge-base chunks,
     under a hard 3.0 s deadline;
  3. curated static hints (indicator / item / KC), then a generic hint.
Every candidate passes the leakage guard for the item being answered.
Default mode is "pregenerated": no network call during class.
"""

import json
import logging
import os
import time
from typing import Dict, Optional, Tuple

from .guardrails import AnswerLeakageGuard
from .secure_client import SecureLLMClient

logger = logging.getLogger("hint_service")

from ..content_bank import load_indicator_hints, load_kc_hints, load_rag_hints
from .kb_retriever import KBRetriever, format_context

REVIEWED_STATUSES = {"ditinjau_guru", "divalidasi_pakar"}


def hint_mode() -> str:
    mode = os.getenv("LOGITRACE_HINT_MODE", "pregenerated").strip().lower()
    return mode if mode in ("pregenerated", "live") else "pregenerated"

GENERIC_HINT = (
    "Tinjau kembali konsep dasar dan spesifikasi teknis terkait "
    "untuk menganalisis perbedaan parameter pada soal ini secara bertahap."
)


class HintService:
    def __init__(self, client: Optional[SecureLLMClient] = None):
        self.guard = AnswerLeakageGuard()
        self.client = client or SecureLLMClient()
        self.static_hints: Dict[str, Dict[str, str]] = {}
        self.indicator_hints: Dict[str, Dict[str, str]] = {}
        self.rag_hints: Dict[str, dict] = {}
        self._retriever: Optional[KBRetriever] = None
        self._load_static_hints()

    def _load_static_hints(self):
        """Curated hints of the active content bank (per KC, and per indicator when the bank has them)."""
        try:
            self.static_hints = load_kc_hints()
            self.indicator_hints = load_indicator_hints()
            self.rag_hints = load_rag_hints().get("items", {})
        except Exception as e:
            logger.error(f"Failed to load static hints: {e}")

    def get_static_fallback_hint(
        self,
        kc_id: str,
        level: int,
        correct_answer_text: str = "",
        options: Optional[Dict[str, str]] = None,
        indikator_id: Optional[str] = None,
        item_hint: Optional[str] = None,
    ) -> str:
        """
        Curated hint for this item and level, most specific first:
          L1, L3 -> indicator hint; L2 -> the item's own hint; then the KC hint for that level.
        Every candidate passes the leakage guard; the first safe one is returned.
        """
        candidates = []
        if level == 2 and item_hint:
            candidates.append(("item", item_hint))
        if indikator_id:
            ind_hint = self.indicator_hints.get(indikator_id, {}).get(str(level))
            if ind_hint:
                candidates.append(("indikator", ind_hint))
        kc_hint = self.static_hints.get(kc_id, {}).get(str(level))
        if kc_hint:
            candidates.append(("kc", kc_hint))

        for source, hint in candidates:
            is_safe, reason = self.guard.check_leakage(
                hint, correct_answer=correct_answer_text, options=list((options or {}).values())
            )
            if is_safe:
                return hint
            logger.warning(f"Static {source} hint {kc_id}/L{level} rejected for this item: {reason}")
        return GENERIC_HINT

    def get_rag_hint(self, item_id: Optional[str], level: int, correct_answer_text: str = "",
                     options: Optional[Dict[str, str]] = None) -> Optional[str]:
        """Teacher-reviewed RAG hint for (item, level), re-checked by the leakage guard."""
        rec = self.rag_hints.get(item_id or "")
        if not rec or rec.get("status") not in REVIEWED_STATUSES:
            return None
        h = (rec.get("hints") or {}).get(str(level)) or {}
        text = h.get("text")
        if not text or h.get("guard") != "ok":
            return None
        ok, _ = self.guard.check_leakage(text, correct_answer=correct_answer_text,
                                         options=list((options or {}).values()))
        return text if ok else None

    def retrieval_context(self, kc_id: str, prompt_text: str) -> Optional[str]:
        try:
            if self._retriever is None:
                self._retriever = KBRetriever.for_bank()
            chunks = self._retriever.retrieve(prompt_text, kc_id=kc_id, k=3)
            return format_context(chunks, max_chars=500) or None
        except Exception as e:  # retrieval must never block a hint
            logger.warning(f"Retrieval failed: {e}")
            return None

    async def generate_socratic_hint(
        self,
        kc_id: str,
        kc_name: str,
        level: int,
        prompt_text: str,
        correct_answer_text: str,
        options: Dict[str, str],
        timeout_seconds: float = 3.0,
        kc_description: Optional[str] = None,
        indikator_id: Optional[str] = None,
        item_hint: Optional[str] = None,
        item_id: Optional[str] = None,
    ) -> Tuple[str, str, int, Optional[str]]:
        """
        Returns: (hint_text, source: 'rag_pregenerated' | 'llm_<provider>' | 'fallback_static',
                  latency_ms, fallback_reason)
        latency_ms is the total time the student waits, including any failed LLM attempt.
        """
        start_time = time.perf_counter()

        rag = self.get_rag_hint(item_id, level, correct_answer_text, options)
        if rag:
            return rag, "rag_pregenerated", int((time.perf_counter() - start_time) * 1000), None

        if hint_mode() != "live":
            reason = "No reviewed RAG hint for this item/level (pregenerated mode)"
            fallback_text = self.get_static_fallback_hint(
                kc_id, level, correct_answer_text, options, indikator_id=indikator_id, item_hint=item_hint
            )
            return fallback_text, "fallback_static", int((time.perf_counter() - start_time) * 1000), reason

        raw_text, _, err = await self.client.call_api(
            topic=kc_name,
            level=level,
            question_text=prompt_text,
            timeout_seconds=timeout_seconds,
            kc_description=kc_description,
            context=self.retrieval_context(kc_id, prompt_text),
        )

        reason = err
        if raw_text and not err:
            is_safe, guard_reason = self.guard.check_leakage(
                raw_text, correct_answer=correct_answer_text, options=list(options.values())
            )
            if is_safe:
                total_ms = int((time.perf_counter() - start_time) * 1000)
                return self.client.sanitize_output(raw_text), f"llm_{self.client.provider}", total_ms, None
            reason = f"Leakage guard: {guard_reason}"
            logger.warning(f"LLM hint dropped: {guard_reason}")
        elif not raw_text and not err:
            reason = "Empty LLM response"

        fallback_text = self.get_static_fallback_hint(
            kc_id, level, correct_answer_text, options, indikator_id=indikator_id, item_hint=item_hint
        )
        total_ms = int((time.perf_counter() - start_time) * 1000)
        return fallback_text, "fallback_static", total_ms, reason


hint_service = HintService()
