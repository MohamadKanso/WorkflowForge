from __future__ import annotations

import re
from collections import Counter

from .models import AnalysisResult, Bottleneck, HandoverPack, Opportunity, PrototypeSpec, WorkflowStep

ROLE_PATTERNS = {
    "Finance": r"\b(finance|accounts|invoice|billing|payroll|reconciliation)\b",
    "Support": r"\b(support|ticket|request|case|account|customer service)\b",
    "Operations": r"\b(operations|ops|handoff|queue|process|sop|approval)\b",
    "Sales": r"\b(sales|proposal|lead|customer|client|contract)\b",
    "Legal": r"\b(legal|compliance|risk|review|policy)\b",
    "Engineering": r"\b(engineering|developer|api|system|integration|deployment)\b",
}

FRICTION_PATTERNS = {
    "Manual work": r"\b(manual|manually|copy|paste|spreadsheet|csv|emailing|typing)\b",
    "Repeated task": r"\b(repeat|repeated|every day|daily|weekly|each week|every month)\b",
    "Approval delay": r"\b(waiting|blocked|approval|sign[- ]off|chasing|delay|stuck)\b",
    "Scattered knowledge": r"\b(slack|teams|notion|docs|pdf|meeting notes|email thread)\b",
    "Unclear ownership": r"\b(who owns|unclear|handoff|passed between|no owner)\b",
    "Customer impact": r"\b(client|customer|urgent|sla|deadline|lost|complaint)\b",
}


def analyse_context(text: str) -> AnalysisResult:
    """Analyse messy operational text and return a structured workflow report."""

    cleaned = _normalise(text)
    sentences = _sentences(cleaned)
    owners = _detect_owners(cleaned)
    bottlenecks = _detect_bottlenecks(sentences)
    steps = _extract_steps(sentences, owners, bottlenecks)
    opportunities = _rank_opportunities(cleaned, bottlenecks, owners)
    mermaid = _build_mermaid(steps)
    prototype = _build_prototype(opportunities, owners)
    handover = _build_handover(opportunities, bottlenecks)
    memory_updates = _build_memory_updates(bottlenecks, opportunities)

    summary = (
        f"Found {len(steps)} workflow steps, {len(bottlenecks)} bottlenecks and "
        f"{len(opportunities)} automation opportunities."
    )

    return AnalysisResult(
        summary=summary,
        workflow_steps=steps,
        bottlenecks=bottlenecks,
        opportunities=opportunities,
        mermaid=mermaid,
        prototype=prototype,
        handover=handover,
        memory_updates=memory_updates,
    )


def _normalise(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip())


def _sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+|\n+", text)
    return [part.strip(" -") for part in parts if len(part.strip()) > 8]


def _detect_owners(text: str) -> list[str]:
    owners = []
    for owner, pattern in ROLE_PATTERNS.items():
        if re.search(pattern, text, flags=re.IGNORECASE):
            owners.append(owner)
    return owners or ["Operations"]


def _detect_bottlenecks(sentences: list[str]) -> list[Bottleneck]:
    found: list[Bottleneck] = []
    seen: set[str] = set()
    for sentence in sentences:
        for label, pattern in FRICTION_PATTERNS.items():
            if re.search(pattern, sentence, flags=re.IGNORECASE) and label not in seen:
                severity = "high" if label in {"Approval delay", "Customer impact"} else "medium"
                found.append(Bottleneck(label=label, evidence=sentence, severity=severity))
                seen.add(label)
    return found


def _extract_steps(
    sentences: list[str], owners: list[str], bottlenecks: list[Bottleneck]
) -> list[WorkflowStep]:
    action_words = r"\b(receive|review|check|approve|send|create|update|match|write|prepare|resolve|triage|analyse|collect)\b"
    candidate_sentences = [
        sentence for sentence in sentences if re.search(action_words, sentence, flags=re.IGNORECASE)
    ]

    if not candidate_sentences:
        candidate_sentences = sentences[:4]

    steps: list[WorkflowStep] = []
    friction_by_text = {b.evidence: b.label for b in bottlenecks}
    for index, sentence in enumerate(candidate_sentences[:6]):
        owner = owners[index % len(owners)]
        name = _step_name(sentence, index)
        friction = friction_by_text.get(sentence, "None detected")
        steps.append(
            WorkflowStep(
                name=name,
                owner=owner,
                input="Operational context",
                output="Decision or next action",
                friction=friction,
            )
        )

    if len(steps) < 3:
        steps.extend(
            [
                WorkflowStep(
                    name="Capture request",
                    owner=owners[0],
                    input="Raw message or document",
                    output="Shared context",
                    friction="Scattered knowledge",
                ),
                WorkflowStep(
                    name="Review and route",
                    owner=owners[-1],
                    input="Shared context",
                    output="Assigned owner",
                    friction="Unclear ownership",
                ),
                WorkflowStep(
                    name="Complete task",
                    owner=owners[0],
                    input="Assigned owner",
                    output="Finished workflow",
                    friction="Manual work",
                ),
            ][: 3 - len(steps)]
        )

    return steps


def _step_name(sentence: str, index: int) -> str:
    words = re.sub(r"[^a-zA-Z0-9 ]", "", sentence).split()
    compact = " ".join(words[:7]).strip()
    return compact.capitalize() if compact else f"Workflow step {index + 1}"


def _rank_opportunities(
    text: str, bottlenecks: list[Bottleneck], owners: list[str]
) -> list[Opportunity]:
    friction_counts = Counter(b.label for b in bottlenecks)
    opportunities: list[Opportunity] = []

    if friction_counts["Manual work"] or re.search(r"\b(invoice|spreadsheet|csv|reconciliation)\b", text, re.I):
        opportunities.append(
            Opportunity(
                title="Automate repetitive document and spreadsheet checks",
                impact=9,
                feasibility=8,
                complexity=5,
                risk=4,
                expected_time_saving="3-6 hours per week for each active team",
                rationale="The context contains manual work, spreadsheets or repeated checking.",
            )
        )

    if friction_counts["Approval delay"] or friction_counts["Unclear ownership"]:
        opportunities.append(
            Opportunity(
                title="Create a routing and approval assistant",
                impact=8,
                feasibility=7,
                complexity=5,
                risk=5,
                expected_time_saving="Faster handoffs and fewer missed approvals",
                rationale="The workflow slows down when ownership or sign-off is unclear.",
            )
        )

    if friction_counts["Scattered knowledge"] or re.search(r"\b(slack|teams|notion|meeting)\b", text, re.I):
        opportunities.append(
            Opportunity(
                title="Build an operational memory layer",
                impact=8,
                feasibility=6,
                complexity=6,
                risk=5,
                expected_time_saving="Less time searching through old messages and documents",
                rationale="The same context appears to live across meetings, docs and messages.",
            )
        )

    if not opportunities:
        opportunities.append(
            Opportunity(
                title="Standardise the workflow before adding automation",
                impact=6,
                feasibility=9,
                complexity=2,
                risk=2,
                expected_time_saving="Clearer work before AI is introduced",
                rationale="The process needs clearer structure before automation would be useful.",
            )
        )

    opportunities.append(
        Opportunity(
            title=f"Generate a deployable prototype for {owners[0].lower()} operations",
            impact=7,
            feasibility=7,
            complexity=4,
            risk=4,
            expected_time_saving="A working first prototype instead of another planning document",
            rationale="The analysis can be converted into a small API, queue and evaluation harness.",
        )
    )

    return sorted(opportunities, key=lambda item: item.score, reverse=True)


def _build_mermaid(steps: list[WorkflowStep]) -> str:
    lines = ["flowchart LR"]
    for index, step in enumerate(steps, start=1):
        safe_name = re.sub(r"[^a-zA-Z0-9 ]", "", step.name)[:42]
        lines.append(f'  S{index}["{safe_name}"]')
        if index > 1:
            lines.append(f"  S{index - 1} --> S{index}")
    return "\n".join(lines)


def _build_prototype(opportunities: list[Opportunity], owners: list[str]) -> PrototypeSpec:
    top = opportunities[0]
    return PrototypeSpec(
        name=top.title,
        backend="FastAPI service with a small worker queue for long-running analysis",
        orchestration=[
            "Ingest messy documents or transcripts",
            "Extract workflow steps and bottlenecks",
            "Rank automation opportunities",
            "Generate a prototype plan",
            "Ask a human owner to approve next steps",
        ],
        api_schema={
            "POST /analyse": {"input": "text or files", "output": "workflow report"},
            "POST /prototype": {"input": "chosen opportunity", "output": "implementation spec"},
        },
        evaluation_plan=[
            "Check whether repeated tasks are found correctly",
            "Compare opportunity rankings with human reviewers",
            "Track false positives on sensitive or risky workflow suggestions",
        ],
        observability=[
            "Trace each analysis run",
            "Log detected bottlenecks without storing private raw text by default",
            f"Report adoption metrics by owner group, starting with {owners[0]}",
        ],
    )


def _build_handover(opportunities: list[Opportunity], bottlenecks: list[Bottleneck]) -> HandoverPack:
    top_title = opportunities[0].title if opportunities else "the selected workflow"
    return HandoverPack(
        architecture_summary=(
            f"Start with a small service that analyses context, stores structured workflow memory "
            f"and generates an approved prototype for {top_title.lower()}."
        ),
        limitations=[
            "This is a transparent rule-based engine for the open-source starter version.",
            "Real company data should be reviewed for privacy before ingestion.",
            "Opportunity scores are decision support, not automatic business approval.",
        ],
        security_notes=[
            "Avoid storing raw confidential documents unless a team explicitly enables it.",
            "Keep human approval before triggering production automations.",
            "Log model and rule decisions so teams can review mistakes.",
        ],
        deployment_notes=[
            "Run the demo locally or on GitHub Pages without an API key.",
            "Use FastAPI, Postgres and Redis when turning the spec into a backend service.",
            "Add tracing before connecting the system to real operational tools.",
        ],
        success_metrics=[
            "Hours saved per workflow",
            "Number of repeated manual tasks removed",
            "Average handoff time before and after automation",
            "Human approval rate for generated workflow recommendations",
        ],
    )


def _build_memory_updates(
    bottlenecks: list[Bottleneck], opportunities: list[Opportunity]
) -> list[str]:
    updates = [f"Recurring pain point: {item.label}" for item in bottlenecks[:4]]
    updates.extend(f"Automation candidate: {item.title}" for item in opportunities[:3])
    return updates
