"""
LogiTrace: Relational Data Models (PRD §4.3).
Enforces strictly append-only integrity for student interactions.
"""

import uuid
from datetime import datetime, timezone
from typing import Dict, List, Optional
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
    event
)
from sqlalchemy.orm import relationship
from .database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def generate_uuid() -> str:
    return str(uuid.uuid4())


class ClassRoom(Base):
    """LMS Class / Rombel standard (Google Classroom model)."""
    __tablename__ = "classrooms"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(100), unique=True, nullable=False)  # e.g. "XI TKJ 1"
    subject = Column(String(150), nullable=False, default="Teknologi Jaringan Kabel dan Nirkabel")
    teacher_name = Column(String(100), nullable=False, default="Pak Budi")
    created_at = Column(DateTime, default=utc_now, nullable=False)

    sessions = relationship("QuizSession", back_populates="classroom", cascade="all")


class QuizSession(Base):
    """
    Standard LMS Assignment / Evaluation Session (Google Classroom model).
    Allows creating multiple sessions, resetting attempts, and selecting active sessions.
    """
    __tablename__ = "quiz_sessions"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    classroom_id = Column(String(36), ForeignKey("classrooms.id"), nullable=True)
    class_rombel = Column(String(64), nullable=False, default="XI TKJ 1")
    title = Column(String(255), nullable=False)  # e.g. "Pertemuan 1: Konsep VoIP, SIP/SCCP, & Simulasi Cisco"
    session_number = Column(Integer, nullable=False, default=1)
    max_items = Column(Integer, nullable=False, default=12)
    allowed_kc_ids = Column(JSON, nullable=True, default=None)  # None = all active KCs; list = cumulative session gate (KM-10)
    is_active = Column(Boolean, nullable=False, default=True)
    join_code = Column(String(8), nullable=True)  # class code shown on the teacher screen; students need it to log in
    created_at = Column(DateTime, default=utc_now, nullable=False)

    classroom = relationship("ClassRoom", back_populates="sessions")
    attempts = relationship("StudentAttempt", back_populates="session", cascade="all")
    materials = relationship("SessionMaterial", back_populates="session", cascade="all, delete-orphan")


class SessionMaterial(Base):
    """Per-meeting Stasiun Praktik attachment (LKPD, PPT, Bahan Ajar, Pendukung, or external/local link)."""
    __tablename__ = "session_materials"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    session_id = Column(String(36), ForeignKey("quiz_sessions.id"), nullable=False, index=True)
    kind = Column(String(24), nullable=False, default="pendukung")  # lkpd | ppt | bahan | pendukung | link
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    url = Column(Text, nullable=True)
    original_filename = Column(String(255), nullable=True)
    stored_filename = Column(String(255), nullable=True)
    mime_type = Column(String(128), nullable=True)
    file_size = Column(Integer, nullable=True)
    source_tag = Column(String(32), nullable=False, default="manual")  # manual | injected
    created_at = Column(DateTime, default=utc_now, nullable=False)

    session = relationship("QuizSession", back_populates="materials")


class StudentAttempt(Base):
    """
    Tracks each student's attempt on a specific session.
    Enables resuming in-progress attempts or resetting attempts cleanly to restart from item 1.
    """
    __tablename__ = "student_attempts"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    student_id = Column(String(36), ForeignKey("students.id"), nullable=False, index=True)
    session_id = Column(String(36), ForeignKey("quiz_sessions.id"), nullable=False, index=True)
    status = Column(String(32), nullable=False, default="NOT_STARTED")  # NOT_STARTED, IN_PROGRESS, COMPLETED
    current_sequence = Column(Integer, nullable=False, default=0)
    answered_item_ids = Column(JSON, nullable=False, default=list)  # list of item IDs answered in this attempt
    final_mastery = Column(Float, nullable=True)
    # Item currently shown and when it was first served (server-side response time for RTE)
    current_item_id = Column(String(64), nullable=True)
    current_item_served_at = Column(DateTime, nullable=True)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=utc_now, nullable=False)

    student = relationship("Student")
    session = relationship("QuizSession", back_populates="attempts")


class Student(Base):
    __tablename__ = "students"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    anonymous_code = Column(String(32), unique=True, nullable=False, index=True)  # e.g., "std_01"
    class_rombel = Column(String(64), nullable=False, default="XI TKJ 1")
    created_at = Column(DateTime, default=utc_now, nullable=False)
    # Login card: hashed 4-digit PIN (printed on the student's card) and the one active device token
    pin_hash = Column(String(160), nullable=True)
    # Research participation consent (KM-06): when the student ticked the terms, and which text version
    consent_at = Column(DateTime, nullable=True)
    consent_version = Column(String(32), nullable=True)
    pin_set_at = Column(DateTime, nullable=True)
    device_token_hash = Column(String(64), nullable=True, index=True)
    device_login_at = Column(DateTime, nullable=True)

    interactions = relationship("Interaction", back_populates="student", cascade="all")
    mastery_snapshots = relationship("MasterySnapshot", back_populates="student", cascade="all")


class KnowledgeComponent(Base):
    __tablename__ = "kc"

    id = Column(String(64), primary_key=True)  # e.g., "WLAN_STANDARDS"
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    prerequisites = Column(JSON, nullable=False, default=list)
    is_active = Column(Boolean, default=True, nullable=False)  # False = belongs to a non-active content bank
    created_at = Column(DateTime, default=utc_now, nullable=False)

    items = relationship("Item", back_populates="kc")


class Item(Base):
    __tablename__ = "items"

    id = Column(String(64), primary_key=True)  # e.g., "ITEM_WLAN_STANDARDS_1_01"
    primary_kc_id = Column(String(64), ForeignKey("kc.id"), nullable=False, index=True)
    prompt_text = Column(Text, nullable=False)
    options = Column(JSON, nullable=False)  # {"A": "...", "B": "...", "C": "...", "D": "..."}
    correct_answer = Column(String(8), nullable=False)  # e.g., "A"
    difficulty_nominal = Column(Integer, nullable=False)  # 1, 2, or 3
    # Kisi-kisi metadata (replaces the former TOLT dimension)
    indikator_id = Column(String(16), nullable=True, index=True)      # e.g. IND-04.3
    bloom_level = Column(String(4), nullable=True)                   # C1..C6
    jonassen_phase = Column(String(48), nullable=True)               # troubleshooting phase
    label_status = Column(String(32), nullable=True, default="draf_ai")
    is_calibration = Column(Boolean, default=False, nullable=False, index=True)
    is_active = Column(Boolean, default=True, nullable=False)
    explanation = Column(Text, nullable=True)
    hint_item = Column(Text, nullable=True)  # curated level-2 hint for this item (L1/L3 come per indicator)
    created_at = Column(DateTime, default=utc_now, nullable=False)

    kc = relationship("KnowledgeComponent", back_populates="items")
    interactions = relationship("Interaction", back_populates="item")


class Interaction(Base):
    """
    Append-Only Student Interaction Logs (PRD §4.3 & Directive #3).
    Strictly prohibited from UPDATE and DELETE statements.
    """
    __tablename__ = "interactions"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    student_id = Column(String(36), ForeignKey("students.id"), nullable=False, index=True)
    item_id = Column(String(64), ForeignKey("items.id"), nullable=False, index=True)
    session_id = Column(String(36), nullable=True, index=True)
    session_number = Column(Integer, nullable=False, default=1)
    sequence_number = Column(Integer, nullable=False)
    response_result = Column(Integer, nullable=False)  # 1 for correct, 0 for incorrect
    student_choice = Column(String(8), nullable=False)
    predicted_p = Column(Float, nullable=False)
    mastery_before = Column(Float, nullable=False)
    mastery_after = Column(Float, nullable=False)
    response_time_ms = Column(Integer, nullable=False, default=0)
    hint_level_used = Column(Integer, nullable=False, default=0)  # 0: none, 1: level 1, etc.
    is_calibration = Column(Boolean, nullable=False, default=False, index=True)
    # Rapid-guess flag (response-time effort): answered faster than the item can be read
    is_rapid_guess = Column(Boolean, nullable=False, default=False, index=True)
    rte_threshold_ms = Column(Integer, nullable=True)
    server_elapsed_ms = Column(Integer, nullable=True)
    # Leaving the app while this item was on screen (tab switch / other app), from focus_events
    left_app_count = Column(Integer, nullable=False, default=0)
    away_ms_total = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, default=utc_now, nullable=False, index=True)

    student = relationship("Student", back_populates="interactions")
    item = relationship("Item", back_populates="interactions")


# Enforcement of Strict Append-Only Integrity
@event.listens_for(Interaction, "before_update")
def block_interaction_update(mapper, connection, target):
    raise PermissionError("Audit Trail Integrity Violation: Table 'interactions' is strictly append-only. SQL UPDATE is prohibited.")


@event.listens_for(Interaction, "before_delete")
def block_interaction_delete(mapper, connection, target):
    raise PermissionError("Audit Trail Integrity Violation: Table 'interactions' is strictly append-only. SQL DELETE is prohibited.")


class MasterySnapshot(Base):
    """Current mastery state per student and KC."""
    __tablename__ = "mastery_snapshot"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    student_id = Column(String(36), ForeignKey("students.id"), nullable=False, index=True)
    kc_id = Column(String(64), ForeignKey("kc.id"), nullable=False, index=True)
    current_mastery = Column(Float, nullable=False, default=0.25)
    confidence = Column(String(16), nullable=False, default="high")  # 'high' or 'low'
    last_updated_at = Column(DateTime, default=utc_now, nullable=False)

    student = relationship("Student", back_populates="mastery_snapshots")


class AgentLog(Base):
    """Audit logs for RAG agent calls (T1, T2, T3)."""
    __tablename__ = "agent_logs"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    trigger_type = Column(String(16), nullable=False)  # 'T1', 'T2', 'T3'
    prompt_hash = Column(String(64), nullable=True)
    model_id = Column(String(64), nullable=False, default="unknown")
    raw_output = Column(Text, nullable=True)
    is_accepted = Column(Boolean, nullable=False, default=True)
    rejection_reason = Column(String(255), nullable=True)
    latency_ms = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, default=utc_now, nullable=False)


class FocusEvent(Base):
    """A student leaving the LogiTrace page (tab switch, other app, screen off) and coming back.

    Only visibility is recorded: nothing about what the student did elsewhere. One row per leave;
    `returned_at`/`away_ms` are filled when the page becomes visible again (server-measured).
    """
    __tablename__ = "focus_events"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    student_id = Column(String(36), ForeignKey("students.id"), nullable=False, index=True)
    session_id = Column(String(36), nullable=True, index=True)
    item_id = Column(String(64), nullable=True, index=True)
    left_at = Column(DateTime, default=utc_now, nullable=False, index=True)
    returned_at = Column(DateTime, nullable=True)
    away_ms = Column(Integer, nullable=True)         # server-measured (left_at -> returned_at)
    client_away_ms = Column(Integer, nullable=True)  # as reported by the browser, for comparison


class HintEvent(Base):
    """Server-side record of every hint served to a student for an item.

    The mastery update uses this table (not a client-supplied flag) to decide whether
    the assistance factor h = 0.5 applies.
    """
    __tablename__ = "hint_events"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    student_id = Column(String(36), ForeignKey("students.id"), nullable=False, index=True)
    item_id = Column(String(64), ForeignKey("items.id"), nullable=False, index=True)
    session_id = Column(String(36), nullable=True, index=True)
    hint_level = Column(Integer, nullable=False)
    source = Column(String(32), nullable=False)  # 'llm_<provider>' | 'fallback_static'
    created_at = Column(DateTime, default=utc_now, nullable=False)


class AuthEvent(Base):
    """
    Append-style log of logins, failed logins, device replacements and PIN changes.
    Lets the study show that every answer came from an authenticated device.
    """
    __tablename__ = "auth_events"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    actor = Column(String(16), nullable=False)          # 'teacher' | 'student'
    student_id = Column(String(36), ForeignKey("students.id"), nullable=True, index=True)
    event = Column(String(48), nullable=False)          # e.g. 'login_ok', 'login_fail', 'device_replaced'
    detail = Column(String(255), nullable=True)
    ip = Column(String(64), nullable=True)
    created_at = Column(DateTime, default=utc_now, nullable=False, index=True)


# --------------------------------------------------------------------------------------------
# Pre-test / post-test (two-tier troubleshooting test, parallel forms A and B; see KM-01)
# --------------------------------------------------------------------------------------------
class TestSession(Base):
    """One sitting of the pre-test or post-test, opened and closed by the teacher."""
    __tablename__ = "test_sessions"
    __test__ = False  # not a pytest test class

    id = Column(String(36), primary_key=True, default=generate_uuid)
    class_rombel = Column(String(50), nullable=False, default="XI TKJ 1")
    kind = Column(String(8), nullable=False)            # 'pre' | 'post'
    form = Column(String(1), nullable=False)            # 'A' | 'B'
    code = Column(String(8), nullable=False, unique=True, index=True)
    duration_minutes = Column(Integer, nullable=False, default=40)
    is_open = Column(Boolean, nullable=False, default=True)
    opened_at = Column(DateTime, default=utc_now, nullable=False)
    closed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=utc_now, nullable=False)


class TestAttempt(Base):
    """A student's single attempt at one test session (the timer runs from started_at)."""
    __tablename__ = "test_attempts"
    __test__ = False  # not a pytest test class

    id = Column(String(36), primary_key=True, default=generate_uuid)
    test_session_id = Column(String(36), ForeignKey("test_sessions.id"), nullable=False, index=True)
    student_id = Column(String(36), ForeignKey("students.id"), nullable=False, index=True)
    form = Column(String(1), nullable=False)
    status = Column(String(16), nullable=False, default="IN_PROGRESS")  # IN_PROGRESS | FINISHED | TIMED_OUT
    started_at = Column(DateTime, default=utc_now, nullable=False)
    deadline_at = Column(DateTime, nullable=False)
    finished_at = Column(DateTime, nullable=True)
    current_item_id = Column(String(64), nullable=True)
    current_item_served_at = Column(DateTime, nullable=True)


class TestResponse(Base):
    """Append-only answer to one test item (tier 1 choice + tier 2 reason, polytomous score)."""
    __tablename__ = "test_responses"
    __test__ = False  # not a pytest test class

    id = Column(String(36), primary_key=True, default=generate_uuid)
    attempt_id = Column(String(36), ForeignKey("test_attempts.id"), nullable=False, index=True)
    student_id = Column(String(36), ForeignKey("students.id"), nullable=False, index=True)
    item_id = Column(String(32), nullable=False, index=True)
    pair_id = Column(String(8), nullable=True)
    phase = Column(String(48), nullable=True)
    is_nedv = Column(Boolean, nullable=False, default=False)
    choice = Column(String(2), nullable=True)
    reason = Column(String(2), nullable=True)
    tier1_correct = Column(Boolean, nullable=False, default=False)
    tier2_correct = Column(Boolean, nullable=False, default=False)
    score = Column(Integer, nullable=False, default=0)   # 2 both tiers, 1 one tier, 0 none
    response_time_ms = Column(Integer, nullable=True)     # client-reported
    server_elapsed_ms = Column(Integer, nullable=True)    # served -> answered, measured by the server
    left_app_count = Column(Integer, nullable=False, default=0)
    away_ms_total = Column(Integer, nullable=False, default=0)
    confidence = Column(Integer, nullable=True)           # KM-08: 1-4 after both tiers; empty = missing
    created_at = Column(DateTime, default=utc_now, nullable=False)


@event.listens_for(TestResponse, "before_update")
def block_test_response_update(mapper, connection, target):
    raise PermissionError("test_responses is append-only: UPDATE is prohibited.")


@event.listens_for(TestResponse, "before_delete")
def block_test_response_delete(mapper, connection, target):
    raise PermissionError("test_responses is append-only: DELETE is prohibited.")


class SusResponse(Base):
    """System Usability Scale answers, one row per student (after the post-test). Append-only."""
    __tablename__ = "sus_responses"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    student_id = Column(String(36), ForeignKey("students.id"), nullable=False, unique=True, index=True)
    version = Column(String(32), nullable=False)
    q1 = Column(Integer, nullable=False)
    q2 = Column(Integer, nullable=False)
    q3 = Column(Integer, nullable=False)
    q4 = Column(Integer, nullable=False)
    q5 = Column(Integer, nullable=False)
    q6 = Column(Integer, nullable=False)
    q7 = Column(Integer, nullable=False)
    q8 = Column(Integer, nullable=False)
    q9 = Column(Integer, nullable=False)
    q10 = Column(Integer, nullable=False)
    score = Column(Float, nullable=False)
    duration_ms = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=utc_now, nullable=False)


@event.listens_for(SusResponse, "before_update")
def _sus_no_update(mapper, connection, target):
    raise PermissionError("sus_responses is append-only")


@event.listens_for(SusResponse, "before_delete")
def _sus_no_delete(mapper, connection, target):
    raise PermissionError("sus_responses is append-only")


class AngketResponse(Base):
    """Short questionnaire (modul ajar Lampiran 6): after the pre-test (3 items) and after the post-test
    (item 3 repeated). One row per student per kind. Append-only."""
    __tablename__ = "angket_responses"
    __table_args__ = (UniqueConstraint("student_id", "kind", name="uq_angket_student_kind"),)

    id = Column(String(36), primary_key=True, default=generate_uuid)
    student_id = Column(String(36), ForeignKey("students.id"), nullable=False, index=True)
    kind = Column(String(8), nullable=False)          # 'pre' | 'post'
    version = Column(String(32), nullable=False)
    q1 = Column(String(1), nullable=True)             # first action when stuck (a-e); pre only
    q2 = Column(String(1), nullable=True)             # main reason for asking the teacher (a-f); pre only, optional
    q2_other = Column(String(200), nullable=True)
    q3 = Column(Integer, nullable=False)              # self-efficacy 1-5
    created_at = Column(DateTime, default=utc_now, nullable=False)


@event.listens_for(AngketResponse, "before_update")
def _angket_no_update(mapper, connection, target):
    raise PermissionError("angket_responses is append-only")


@event.listens_for(AngketResponse, "before_delete")
def _angket_no_delete(mapper, connection, target):
    raise PermissionError("angket_responses is append-only")


class SelfAssessment(Base):
    """KM-08: self-assessment of the nine knowledge components (1-4), after the pre-test and after the
    post-test. One row per student per kind. Append-only. Thesis data; not used by the skripsi analysis."""
    __tablename__ = "self_assessments"
    __table_args__ = (UniqueConstraint("student_id", "kind", name="uq_self_assessment_student_kind"),)

    id = Column(String(36), primary_key=True, default=generate_uuid)
    student_id = Column(String(36), ForeignKey("students.id"), nullable=False, index=True)
    kind = Column(String(8), nullable=False)          # 'pre' | 'post'
    version = Column(String(32), nullable=False)
    v01 = Column(Integer, nullable=False)
    v02 = Column(Integer, nullable=False)
    v03 = Column(Integer, nullable=False)
    v04 = Column(Integer, nullable=False)
    v05 = Column(Integer, nullable=False)
    v06 = Column(Integer, nullable=False)
    v07 = Column(Integer, nullable=False)
    v08 = Column(Integer, nullable=False)
    v09 = Column(Integer, nullable=False)
    duration_ms = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=utc_now, nullable=False)


@event.listens_for(SelfAssessment, "before_update")
def _self_no_update(mapper, connection, target):
    raise PermissionError("self_assessments is append-only")


@event.listens_for(SelfAssessment, "before_delete")
def _self_no_delete(mapper, connection, target):
    raise PermissionError("self_assessments is append-only")
