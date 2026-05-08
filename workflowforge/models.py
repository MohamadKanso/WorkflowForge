from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class WorkflowStep:
    """A plain-language step found in an operational process."""

    name: str
    owner: str
    input: str
    output: str
    friction: str


@dataclass(frozen=True)
class Bottleneck:
    """A point where work slows down, repeats, or loses ownership."""

    label: str
    evidence: str
    severity: str


@dataclass(frozen=True)
class Opportunity:
    """A ranked automation or workflow improvement opportunity."""

    title: str
    impact: int
    feasibility: int
    complexity: int
    risk: int
    expected_time_saving: str
    rationale: str

    @property
    def score(self) -> int:
        return (self.impact * 2) + self.feasibility - self.complexity - self.risk


@dataclass(frozen=True)
class PrototypeSpec:
    """An implementation-ready outline for a first workflow prototype."""

    name: str
    backend: str
    orchestration: list[str]
    api_schema: dict[str, Any]
    evaluation_plan: list[str]
    observability: list[str]


@dataclass(frozen=True)
class HandoverPack:
    """Production notes a team would need before building the workflow for real."""

    architecture_summary: str
    limitations: list[str]
    security_notes: list[str]
    deployment_notes: list[str]
    success_metrics: list[str]


@dataclass(frozen=True)
class AnalysisResult:
    """The complete output returned by the WorkflowForge engine."""

    summary: str
    workflow_steps: list[WorkflowStep] = field(default_factory=list)
    bottlenecks: list[Bottleneck] = field(default_factory=list)
    opportunities: list[Opportunity] = field(default_factory=list)
    mermaid: str = ""
    prototype: PrototypeSpec | None = None
    handover: HandoverPack | None = None
    memory_updates: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

