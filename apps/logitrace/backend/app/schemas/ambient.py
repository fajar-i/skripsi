"""
LogiTrace: Pydantic Schemas for Teacher Ambient Awareness Dashboard (US-04).
Implements minimal cognitive load priority cards and the student x KC heatmap payload.
"""

from typing import Dict, List, Optional
from pydantic import BaseModel


class TopStuckStudent(BaseModel):
    student_code: str
    stuck_kc_id: str
    stuck_kc_name: str
    current_mastery: float
    consecutive_errors: int
    recommended_action: str  # Actionable guidance for roving teacher in Zone B


class RapidGuessStudent(BaseModel):
    student_code: str
    recent_rapid: int      # rapid guesses among the last RECENT_WINDOW answers
    recent_window: int
    rapid_total: int
    answered_total: int


class AppLeaveStudent(BaseModel):
    student_code: str
    leave_count: int          # leaves of >= MIN_AWAY_MS in this session
    away_seconds_total: int
    is_away_now: bool         # left and has not come back yet


class HeatmapCell(BaseModel):
    student_code: str
    kc_id: str
    mastery: float
    confidence: str  # "high" or "low" (striped pattern on UI)


class TeacherAmbientState(BaseModel):
    class_rombel: str = "XI TKJ 1"
    active_students_count: int
    class_average_mastery: float
    top_stuck_students: List[TopStuckStudent]
    heatmap: List[HeatmapCell]
    timestamp: str
    session_id: Optional[str] = None
    session_title: Optional[str] = None
    session_number: Optional[int] = None
    allowed_kc_ids: Optional[List[str]] = None
    not_started_count: Optional[int] = None
    in_progress_count: Optional[int] = None
    completed_count: Optional[int] = None
    # Response-time effort: share of answers that were not rapid guesses (None = no answers yet)
    class_rte: Optional[float] = None
    rapid_guess_students: List[RapidGuessStudent] = []
    app_leave_students: List[AppLeaveStudent] = []
