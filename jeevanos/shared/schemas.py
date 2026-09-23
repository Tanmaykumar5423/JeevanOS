"""Shared data models and contracts for all JeevanOS agents.

Strictly follows Section 2 and Section 18 of the BUILD FOR BILLIONS blueprint.
"""

from __future__ import annotations

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class AgentStatus(str, Enum):
    SUCCESS = "SUCCESS"
    NEEDS_INFORMATION = "NEEDS_INFORMATION"
    NEEDS_HUMAN = "NEEDS_HUMAN"
    FAILED = "FAILED"
    UNSAFE = "UNSAFE"


class UrgencyLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    EMERGENCY = "EMERGENCY"


class SensitivityLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class EvidenceLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    REGULATORY = "REGULATORY"


class SourceType(str, Enum):
    GOVERNMENT_PORTAL = "GOVERNMENT_PORTAL"
    OFFICIAL_GAZETTE = "OFFICIAL_GAZETTE"
    CLINICAL_GUIDELINE = "CLINICAL_GUIDELINE"
    INSTITUTIONAL_POLICY = "INSTITUTIONAL_POLICY"
    LEGAL_STATUTE = "LEGAL_STATUTE"
    VERIFIED_DIRECTORY = "VERIFIED_DIRECTORY"
    USER_INPUT = "USER_INPUT"


class EvidenceItem(BaseModel):
    """Represents a verified claim grounded in official sources."""
    claim: str
    source: str
    source_type: SourceType = SourceType.GOVERNMENT_PORTAL
    date_verified: str = "2026-09-23"
    relevance: float = Field(default=0.9, ge=0.0, le=1.0)
    confidence: float = Field(default=0.9, ge=0.0, le=1.0)
    verification_status: str = "VERIFIED"


class RiskItem(BaseModel):
    """Identifies a potential risk, severity, and mitigation."""
    severity: SensitivityLevel = SensitivityLevel.LOW
    category: str
    description: str
    mitigation: Optional[str] = None


class ActionProposal(BaseModel):
    """An action proposed by an agent that may require human consent before execution."""
    action_id: str
    title: str
    description: str
    category: str  # healthcare, application, financial, civic, calendar
    requires_consent: bool = True
    consent_granted: bool = False
    is_executed: bool = False
    tool_call: Optional[Dict[str, Any]] = None


class TaskPhase(str, Enum):
    TODAY = "TODAY"
    THIS_WEEK = "THIS_WEEK"
    THIS_MONTH = "THIS_MONTH"
    LATER = "LATER"


class TaskStatus(str, Enum):
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    BLOCKED = "BLOCKED"
    FAILED = "FAILED"


class TaskItem(BaseModel):
    """A life admin task with explicit DAG dependencies and timing."""
    task_id: str
    title: str
    description: str
    phase: TaskPhase = TaskPhase.THIS_WEEK
    status: TaskStatus = TaskStatus.PENDING
    priority: UrgencyLevel = UrgencyLevel.MEDIUM
    depends_on: List[str] = Field(default_factory=list)
    deadline: Optional[str] = None
    assigned_agent: Optional[str] = None
    required_documents: List[str] = Field(default_factory=list)
    human_approval_required: bool = False
    outcome: Optional[str] = None


class HandoffRequest(BaseModel):
    """Structured handoff from one specialized agent to another."""
    target_agent: str
    purpose: str
    context: Dict[str, Any] = Field(default_factory=dict)
    priority: UrgencyLevel = UrgencyLevel.MEDIUM
    sensitivity: SensitivityLevel = SensitivityLevel.LOW
    required_output: Optional[str] = None


class AgentScorecard(BaseModel):
    """Objective evaluation metric produced for agent recommendations."""
    relevance: float = Field(default=90.0, ge=0.0, le=100.0)
    evidence: float = Field(default=90.0, ge=0.0, le=100.0)
    confidence: float = Field(default=85.0, ge=0.0, le=100.0)
    urgency: UrgencyLevel = UrgencyLevel.MEDIUM
    risk: SensitivityLevel = SensitivityLevel.LOW
    completeness: float = Field(default=80.0, ge=0.0, le=100.0)


class AgentRequest(BaseModel):
    """Standard input contract passed to all agents."""
    task_id: str
    user_id: str
    session_id: str

    user_message: str
    detected_intent: str = "general"

    user_profile: Dict[str, Any] = Field(default_factory=dict)
    user_preferences: Dict[str, Any] = Field(default_factory=dict)
    known_context: Dict[str, Any] = Field(default_factory=dict)

    location: str = "Karnataka, India"
    language: str = "en"
    accessibility_preferences: Dict[str, Any] = Field(default_factory=dict)

    active_goals: List[str] = Field(default_factory=list)
    active_tasks: List[str] = Field(default_factory=list)

    constraints: List[str] = Field(default_factory=list)
    deadline: Optional[str] = None
    budget: Optional[float] = None
    urgency: UrgencyLevel = UrgencyLevel.LOW

    required_evidence_level: EvidenceLevel = EvidenceLevel.HIGH
    allowed_actions: List[str] = Field(default_factory=list)

    consent_scope: List[str] = Field(default_factory=list)
    sensitivity_level: SensitivityLevel = SensitivityLevel.LOW


class AgentResponse(BaseModel):
    """Standard output contract returned by all agents."""
    task_id: str
    agent_name: str

    status: AgentStatus = AgentStatus.SUCCESS
    summary: str

    findings: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    proposed_actions: List[ActionProposal] = Field(default_factory=list)
    required_documents: List[str] = Field(default_factory=list)
    missing_information: List[str] = Field(default_factory=list)
    evidence: List[EvidenceItem] = Field(default_factory=list)

    confidence: float = Field(default=0.85, ge=0.0, le=1.0)
    scorecard: Optional[AgentScorecard] = None

    risks: List[RiskItem] = Field(default_factory=list)
    tasks: List[TaskItem] = Field(default_factory=list)
    next_steps: List[str] = Field(default_factory=list)

    handoff_to: List[HandoffRequest] = Field(default_factory=list)
    events_to_create: List[Dict[str, Any]] = Field(default_factory=list)

    why_trace: List[str] = Field(default_factory=list)
