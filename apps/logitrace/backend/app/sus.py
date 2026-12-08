"""
LogiTrace: System Usability Scale (Brooke, 1996), Indonesian wording of proposal Lampiran 3.

Score (Brooke, 1996): odd items contribute (r - 1), even items (5 - r); the sum x 2.5 gives 0-100.
Interpretation:
  * acceptability ranges (Bangor, Kortum & Miller, 2008): < 50 not acceptable, 50-70 marginal, > 70 acceptable;
  * adjective rating (Bangor, Kortum & Miller, 2009): the adjective whose mean SUS score in their study is
    closest to the score (means: Worst Imaginable 12.5, Awful 20.3, Poor 35.7, OK 50.9, Good 71.4,
    Excellent 85.5, Best Imaginable 90.9);
  * research target (proposal §3.5.5): class mean >= 68.
Shared by the API (backend/app/routers/sus.py) and the offline scorer (tools/sus_skor.py).
"""

from statistics import mean, median, stdev
from typing import Dict, List, Optional, Sequence

SUS_VERSION = "lampiran3-v1"

ITEMS: List[str] = [
    "Saya merasa ingin sering menggunakan sistem web LogiTrace ini dalam pembelajaran.",
    "Saya merasa sistem web LogiTrace ini terlalu rumit untuk digunakan.",
    "Saya merasa sistem web LogiTrace ini mudah digunakan.",
    "Saya membutuhkan bantuan dari orang teknis untuk dapat menggunakan sistem web ini.",
    "Saya merasa fitur-fitur pada sistem web LogiTrace ini terintegrasi dengan sangat baik.",
    "Saya merasa ada terlalu banyak hal yang tidak konsisten pada sistem web LogiTrace ini.",
    "Saya membayangkan bahwa kebanyakan orang akan dapat mempelajari sistem web ini dengan sangat cepat.",
    "Saya merasa sistem web LogiTrace ini sangat membingungkan saat digunakan.",
    "Saya merasa sangat percaya diri menggunakan sistem web LogiTrace ini.",
    "Saya perlu membiasakan diri terlebih dahulu sebelum saya dapat mengoperasikan sistem web ini dengan lancar.",
]
SCALE: Dict[int, str] = {1: "Sangat tidak setuju", 2: "Tidak setuju", 3: "Netral", 4: "Setuju", 5: "Sangat setuju"}

ADJECTIVE_MEANS = [  # Bangor et al. (2009)
    ("Worst Imaginable", 12.5), ("Awful", 20.3), ("Poor", 35.7), ("OK", 50.9),
    ("Good", 71.4), ("Excellent", 85.5), ("Best Imaginable", 90.9),
]
TARGET_MEAN = 68.0


def sus_score(answers: Sequence[int]) -> float:
    if len(answers) != 10 or any(a not in (1, 2, 3, 4, 5) for a in answers):
        raise ValueError("SUS needs 10 answers, each 1-5")
    total = sum((a - 1) if i % 2 == 0 else (5 - a) for i, a in enumerate(answers))
    return total * 2.5


def acceptability(score: float) -> str:
    if score > 70:
        return "acceptable"
    if score >= 50:
        return "marginal"
    return "not acceptable"


def adjective(score: float) -> str:
    return min(ADJECTIVE_MEANS, key=lambda am: abs(am[1] - score))[0]


def summarize(scores: Sequence[float]) -> Dict[str, Optional[float]]:
    if not scores:
        return {"n": 0, "mean": None, "sd": None, "median": None, "min": None, "max": None,
                "acceptability": None, "adjective": None, "meets_target": None,
                "by_acceptability": {}, "by_adjective": {}}
    m = mean(scores)
    by_acc: Dict[str, int] = {}
    by_adj: Dict[str, int] = {}
    for s in scores:
        by_acc[acceptability(s)] = by_acc.get(acceptability(s), 0) + 1
        by_adj[adjective(s)] = by_adj.get(adjective(s), 0) + 1
    return {"n": len(scores), "mean": round(m, 2), "sd": round(stdev(scores), 2) if len(scores) > 1 else None,
            "median": median(scores), "min": min(scores), "max": max(scores),
            "acceptability": acceptability(m), "adjective": adjective(m), "meets_target": m >= TARGET_MEAN,
            "by_acceptability": by_acc, "by_adjective": by_adj}
