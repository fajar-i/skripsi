"""
LogiTrace: ZPD (Zone of Proximal Development) Adaptive Item Selector.
Implements the selection penalty function and DAG prerequisite gating from PRD §4.1.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Set
from .cognitive import calculate_predicted_p

TARGET_P: float = 0.72
ZPD_P_MIN: float = 0.60
ZPD_P_MAX: float = 0.85
PREREQUISITE_THRESHOLD: float = 0.60
PREREQUISITE_HYSTERESIS_FLOOR: float = 0.50


@dataclass
class ItemCandidate:
    id: str
    primary_kc: str
    difficulty: int
    is_calibration: bool = False


class ZPDSelector:
    def __init__(self, dag_edges: List[Dict[str, str]]):
        """
        Initializes selector with DAG prerequisite dependencies.
        dag_edges format: [{'from': 'PARENT_KC', 'to': 'CHILD_KC'}, ...]
        """
        self.prerequisites: Dict[str, Set[str]] = {}
        nodes: Set[str] = set()
        for edge in dag_edges:
            parent = edge["from"]
            child = edge["to"]
            nodes.add(parent)
            nodes.add(child)
            if child not in self.prerequisites:
                self.prerequisites[child] = set()
            self.prerequisites[child].add(parent)
        self.kc_depth: Dict[str, int] = self._compute_depths(nodes)

    def _compute_depths(self, nodes: Set[str]) -> Dict[str, int]:
        depths: Dict[str, int] = {}

        def depth(kc: str, visiting: Set[str]) -> int:
            if kc in depths:
                return depths[kc]
            parents = self.prerequisites.get(kc, set())
            if not parents or kc in visiting:
                return 0
            visiting.add(kc)
            d = 1 + max(depth(p, visiting) for p in parents)
            visiting.remove(kc)
            depths[kc] = d
            return d

        for node in nodes:
            depths[node] = depth(node, set())
        return depths

    def _parent_is_met(
        self,
        parent_kc: str,
        student_mastery: Dict[str, float],
        persisted_mastery: Optional[Dict[str, float]] = None,
    ) -> bool:
        decayed_m = student_mastery.get(parent_kc, 0.25)
        if decayed_m >= PREREQUISITE_THRESHOLD:
            return True
        if persisted_mastery is not None:
            raw_m = persisted_mastery.get(parent_kc, decayed_m)
            if raw_m >= PREREQUISITE_THRESHOLD and decayed_m >= PREREQUISITE_HYSTERESIS_FLOOR:
                return True
        return False

    def are_prerequisites_met(
        self,
        kc_id: str,
        student_mastery: Dict[str, float],
        persisted_mastery: Optional[Dict[str, float]] = None,
    ) -> bool:
        """
        Returns True if all direct parents satisfy threshold >= 0.60 (or hysteresis >= 0.50
        when persisted session mastery had already cleared 0.60 before temporal decay).
        """
        required_parents = self.prerequisites.get(kc_id, set())
        return all(
            self._parent_is_met(parent_kc, student_mastery, persisted_mastery)
            for parent_kc in required_parents
        )

    def _unmet_parent_count(
        self,
        kc_id: str,
        student_mastery: Dict[str, float],
        persisted_mastery: Optional[Dict[str, float]] = None,
    ) -> int:
        required_parents = self.prerequisites.get(kc_id, set())
        return sum(
            0 if self._parent_is_met(parent_kc, student_mastery, persisted_mastery) else 1
            for parent_kc in required_parents
        )

    def calculate_penalty_score(
        self,
        p_hat: float,
        kc_id: str,
        last_kc_id: Optional[str],
        touched_kcs: Set[str]
    ) -> float:
        """
        Calculates penalty score according to PRD formula:
            Score(q) = |p_hat(q) - 0.72| 
                       - 0.05 * I(KC untouched) 
                       + 0.10 * I(KC same as previous item)
        Lower score is better.
        """
        distance_to_target = abs(p_hat - TARGET_P)
        untouched_bonus = 0.05 if (kc_id not in touched_kcs) else 0.0
        consecutive_penalty = 0.10 if (last_kc_id is not None and kc_id == last_kc_id) else 0.0

        return distance_to_target - untouched_bonus + consecutive_penalty

    def select_next_item(
        self,
        candidate_items: List[ItemCandidate],
        student_mastery: Dict[str, float],
        answered_item_ids: Set[str],
        last_kc_id: Optional[str] = None,
        allow_relaxation: bool = True,
        session_answered_item_ids: Optional[Set[str]] = None,
        persisted_mastery: Optional[Dict[str, float]] = None,
    ) -> Optional[ItemCandidate]:
        """
        Selects the optimal candidate item minimizing the penalty function within the ZPD band.
        When all fully unlocked KCs are exhausted, barrier relaxation advances only to the
        nearest DAG layer (lowest unmet-prerequisite count and topological depth), avoiding
        premature jumps to capstone KCs.
        """
        # 1. Filter out already answered items
        unanswered = [
            item for item in candidate_items 
            if item.id not in answered_item_ids and not item.is_calibration
        ]
        if not unanswered:
            return None

        # 2. Filter by DAG prerequisites (with weekly decay hysteresis when persisted_mastery is provided)
        eligible = [
            item for item in unanswered
            if self.are_prerequisites_met(item.primary_kc, student_mastery, persisted_mastery)
        ]
        if not eligible:
            # Progressive frontier relaxation: pick minimum (unmet_parents, topological_depth) KCs
            # so a struggling student steps to the closest layer instead of unlocking capstone V09.
            def barrier_key(it: ItemCandidate) -> tuple:
                return (
                    self._unmet_parent_count(it.primary_kc, student_mastery, persisted_mastery),
                    self.kc_depth.get(it.primary_kc, 0),
                )

            min_barrier = min(barrier_key(it) for it in unanswered)
            eligible = [it for it in unanswered if barrier_key(it) == min_barrier]

        # Determine touched KCs within the current session (or overall if not provided)
        touched_ids = session_answered_item_ids if session_answered_item_ids is not None else answered_item_ids
        touched_kcs = {
            item.primary_kc for item in candidate_items 
            if item.id in touched_ids
        }

        # 3. Filter candidates within strict ZPD band [0.60, 0.85]
        zpd_candidates = []
        for item in eligible:
            kc_m = student_mastery.get(item.primary_kc, 0.25)
            p_hat = calculate_predicted_p(kc_m, item.difficulty)
            if ZPD_P_MIN <= p_hat <= ZPD_P_MAX:
                penalty = self.calculate_penalty_score(p_hat, item.primary_kc, last_kc_id, touched_kcs)
                zpd_candidates.append((penalty, item))

        if zpd_candidates:
            # Sort by ascending penalty score
            zpd_candidates.sort(key=lambda x: x[0])
            return zpd_candidates[0][1]

        # 4. Fallback relaxation if no item in strict band
        if allow_relaxation:
            relaxed_candidates = []
            for item in eligible:
                kc_m = student_mastery.get(item.primary_kc, 0.25)
                p_hat = calculate_predicted_p(kc_m, item.difficulty)
                penalty = self.calculate_penalty_score(p_hat, item.primary_kc, last_kc_id, touched_kcs)
                relaxed_candidates.append((penalty, item))
            
            if relaxed_candidates:
                relaxed_candidates.sort(key=lambda x: x[0])
                return relaxed_candidates[0][1]

        return None
