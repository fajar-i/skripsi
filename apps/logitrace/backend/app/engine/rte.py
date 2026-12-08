"""
LogiTrace: rapid-guess detection (response-time effort, Wise & Kong, 2005).

A response is a rapid guess when it comes in faster than the student could have read the item.
Rapid guesses are logged (interactions.is_rapid_guess) but do not change the mastery estimate,
and the teacher dashboard lists students who guess rapidly so the roving teacher can visit them.

Threshold per item (no response-time data exists yet, so it is content-based):
    expected reading time = words(stem + options) / READING_WPM
    threshold = THRESHOLD_FRACTION x expected reading time, clamped to [MIN_MS, MAX_MS]
Once pilot data exists, a normative threshold (e.g. NT10 = 10% of the item's mean response time,
capped at 10 s; Wise & Ma, 2012) can replace it without touching the callers.

Response time is measured on the server (item served -> answer received) when available, so it
cannot be shortened or inflated by the client; the client-reported time is only a fallback.

LOGITRACE_RTE=off disables the flag (used by the regression tests that answer instantly).
"""

import os
from typing import Dict, Iterable, Optional

READING_WPM = 200          # words per minute, conservative for Indonesian technical text on a phone
THRESHOLD_FRACTION = 0.30  # answering in < 30% of the expected reading time = not reading
MIN_MS = 3_000
MAX_MS = 10_000


def rte_enabled() -> bool:
    return os.getenv("LOGITRACE_RTE", "on").strip().lower() not in ("off", "0", "false", "no")


def word_count(prompt_text: str, options: Optional[Dict[str, str]] = None) -> int:
    text = prompt_text + " " + " ".join((options or {}).values())
    return len(text.split())


def threshold_ms(prompt_text: str, options: Optional[Dict[str, str]] = None) -> int:
    expected_ms = word_count(prompt_text, options) * 60_000 / READING_WPM
    return int(min(MAX_MS, max(MIN_MS, THRESHOLD_FRACTION * expected_ms)))


def effective_response_ms(client_ms: Optional[int], server_ms: Optional[int]) -> int:
    """Server-measured time wins; the client value is used only when the server has none."""
    if server_ms is not None and server_ms >= 0:
        return int(server_ms)
    return max(0, int(client_ms or 0))


def is_rapid_guess(response_ms: int, threshold: int) -> bool:
    return rte_enabled() and response_ms < threshold


def response_time_effort(flags: Iterable[bool]) -> Optional[float]:
    """RTE = share of responses that were NOT rapid guesses (1.0 = full effort). None if no responses."""
    flags = list(flags)
    if not flags:
        return None
    return round(1 - sum(1 for f in flags if f) / len(flags), 3)
