"""Typed data passed between agents. LLM JSON is converted into these at the boundary."""

from dataclasses import dataclass, field

LEVELS = ["low", "medium", "high"]
SEVERITIES = ["low", "medium", "high", "critical"]


@dataclass(frozen=True)
class Subtask:
    domain: str
    instructions: str
    heavy_model_reason: str | None = None  # set when the planner requests the heavier model


@dataclass(frozen=True)
class Plan:
    in_scope: bool
    question: str
    subtasks: list[Subtask]
    rejection_reason: str = ""


@dataclass(frozen=True)
class Risk:
    id: str  # assigned by code, e.g. "SEC-2"
    title: str
    description: str
    likelihood: str
    impact: str
    mitigations: list[str]


@dataclass(frozen=True)
class SpecialistReport:
    domain: str
    risks: list[Risk]
    open_questions: list[str]


@dataclass(frozen=True)
class KeyRisk:
    id: str  # "R1", "R2", ... assigned by code
    title: str
    description: str
    severity: str
    domains: list[str]


@dataclass(frozen=True)
class Mitigation:
    action: str
    risk_ids: list[str]


@dataclass
class FinalReport:
    summary: str
    key_risks: list[KeyRisk]
    mitigations: list[Mitigation]
    open_questions: list[str]
    conflicts_resolved: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)  # pipeline caveats, e.g. a failed specialist
