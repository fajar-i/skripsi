"""
LogiTrace: Cold-Start Calibration Protocol (US-01).
Handles the 6-item standardization protocol for new students.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Set

INITIAL_PRIOR_M: float = 0.25
CALIBRATION_TOTAL_ITEMS: int = 6


@dataclass
class CalibrationItem:
    id: str
    primary_kc: str
    difficulty: int  # 1: easy, 2: medium, 3: hard
    is_calibration: bool = True


class CalibrationManager:
    """Manages the 6-item calibration session for cold-start students."""

    def __init__(self, all_kc_ids: List[str]):
        self.all_kc_ids = all_kc_ids

    def initialize_student_mastery(self) -> Dict[str, float]:
        """Initializes all KCs to prior value 0.25."""
        return {kc_id: INITIAL_PRIOR_M for kc_id in self.all_kc_ids}

    def is_calibrating(self, answered_count: int) -> bool:
        """Returns True if the student is within the first 6 calibration items."""
        return answered_count < CALIBRATION_TOTAL_ITEMS

    def get_next_calibration_item(
        self,
        calibration_bank: List[CalibrationItem],
        answered_ids: Set[str]
    ) -> Optional[CalibrationItem]:
        """
        Retrieves the next unanswered calibration item. The bank flags exactly 6 items
        (2 easy, 2 medium, 2 hard, spread over >= 4 KCs incl. a DAG root, see data/voip/README.md).
        Items are served in difficulty order 1, 1, 2, 2, 3, 3 and, within a difficulty, the KC
        seen least so far comes first, so no KC list is hard-coded here.
        """
        if len(answered_ids) >= CALIBRATION_TOTAL_ITEMS:
            return None

        unanswered = [
            item for item in calibration_bank
            if item.id not in answered_ids and item.is_calibration
        ]
        if not unanswered:
            return None

        answered_items = [item for item in calibration_bank if item.id in answered_ids]
        kc_counts: Dict[str, int] = {}
        diff_counts = {1: 0, 2: 0, 3: 0}
        for it in answered_items:
            kc_counts[it.primary_kc] = kc_counts.get(it.primary_kc, 0) + 1
            if it.difficulty in diff_counts:
                diff_counts[it.difficulty] += 1

        target_diff = next((d for d in (1, 2, 3) if diff_counts[d] < 2), None)
        unanswered.sort(
            key=lambda it: (
                0 if it.difficulty == target_diff else 1,
                it.difficulty,
                kc_counts.get(it.primary_kc, 0),
                it.id,
            )
        )
        return unanswered[0]

    def estimate_unmeasured_kcs(
        self,
        current_mastery: Dict[str, float],
        measured_kcs: Set[str],
        dag_edges: List[Dict[str, str]]
    ) -> Dict[str, Dict[str, any]]:
        """
        Estimates unmeasured KCs from prerequisite parent clusters.
        Returns a dictionary mapping kc_id -> {'m': float, 'confidence': 'low' | 'high'}.
        """
        result = {}
        for kc_id in self.all_kc_ids:
            if kc_id in measured_kcs:
                result[kc_id] = {
                    "m": current_mastery.get(kc_id, INITIAL_PRIOR_M),
                    "confidence": "high"
                }
            else:
                # Find direct parents in DAG
                parents = [e["from"] for e in dag_edges if e["to"] == kc_id]
                if parents:
                    parent_vals = [current_mastery.get(p, INITIAL_PRIOR_M) for p in parents]
                    avg_m = sum(parent_vals) / len(parent_vals)
                else:
                    avg_m = INITIAL_PRIOR_M
                
                result[kc_id] = {
                    "m": avg_m,
                    "confidence": "low"  # Displayed with striped pattern on teacher dashboard
                }
        return result
