"""
LogiTrace: retrieval over the curriculum knowledge base (the "R" in RAG-KT).

The knowledge base (data/voip/kb/kb_voip.json, built by tools/build_kb_voip.py) holds KC
definitions, competence indicators, common misconceptions, the symptom -> check card,
fault scenarios and configuration steps from the school's jobsheets. Retrieval is Okapi BM25
over these chunks, with a boost for chunks tagged with the item's KC. It is deterministic,
needs no embedding model or vector database, and runs offline in < 1 ms.

The retrieved chunks ground the LLM when it generates Socratic hints and label suggestions
(tools/rag_pregenerate.py) and, when the live LLM path is enabled, the runtime T2 prompt.
"""

import math
import re
from collections import Counter
from typing import Dict, List, Optional

from .. import content_bank

STOPWORDS = {
    "yang", "dan", "di", "ke", "dari", "pada", "untuk", "dengan", "atau", "ini", "itu", "adalah", "akan",
    "dalam", "agar", "bila", "jika", "sudah", "belum", "tidak", "bukan", "juga", "saat", "lalu", "sebuah",
    "para", "oleh", "karena", "sehingga", "tetapi", "namun", "yaitu", "serta", "apa", "mana", "the", "a",
}
K1, B = 1.5, 0.75
KC_BOOST = 1.5


def tokenize(text: str) -> List[str]:
    return [t for t in re.findall(r"[a-z0-9]+(?:[._/-][a-z0-9]+)*", (text or "").lower()) if t not in STOPWORDS]


class KBRetriever:
    def __init__(self, chunks: List[dict]):
        self.chunks = chunks
        self.docs = [tokenize(c["text"]) for c in chunks]
        self.tf = [Counter(d) for d in self.docs]
        self.avgdl = (sum(len(d) for d in self.docs) / len(self.docs)) if self.docs else 1.0
        df = Counter(t for d in self.docs for t in set(d))
        n = len(self.docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    @classmethod
    def for_bank(cls, bank: Optional[str] = None) -> "KBRetriever":
        return cls(content_bank.load_kb(bank))

    def score(self, q_tokens: List[str], i: int) -> float:
        tf, dl = self.tf[i], len(self.docs[i]) or 1
        s = 0.0
        for t in q_tokens:
            f = tf.get(t)
            if f:
                s += self.idf.get(t, 0.0) * f * (K1 + 1) / (f + K1 * (1 - B + B * dl / self.avgdl))
        return s

    def retrieve(self, query: str, kc_id: Optional[str] = None, k: int = 4,
                 types: Optional[List[str]] = None) -> List[Dict]:
        q = tokenize(query)
        scored = []
        for i, c in enumerate(self.chunks):
            if types and c["type"] not in types:
                continue
            s = self.score(q, i)
            if kc_id and kc_id in c.get("kc_ids", []):
                s = s * KC_BOOST + 0.5  # KC-tagged chunks stay reachable even with few shared words
            if s > 0:
                scored.append((s, i))
        scored.sort(key=lambda x: (-x[0], self.chunks[x[1]]["id"]))
        return [dict(self.chunks[i], score=round(s, 3)) for s, i in scored[:k]]


def format_context(chunks: List[Dict], max_chars: int = 900) -> str:
    out, used = [], 0
    for c in chunks:
        line = f"- [{c['type']}] {c['text']}"
        if used + len(line) > max_chars:
            break
        out.append(line)
        used += len(line)
    return "\n".join(out)
