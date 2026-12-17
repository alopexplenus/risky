"""Markdown rendering, including Mermaid diagrams generated from structured data.

Diagrams are built by code from the agents' structured output instead of asking the
LLM to write Mermaid syntax: that guarantees valid diagrams and keeps them consistent
with the text. A diagram is only emitted when there is structure to show
(at least one risk linked to a mitigation).
"""

import re

from risky.agents.specialist import DOMAINS
from risky.models import FinalReport, SpecialistReport

SEVERITY_STYLES = {
    "critical": "fill:#f8d7da,stroke:#b02a37,color:#000",
    "high": "fill:#fde2c8,stroke:#d9480f,color:#000",
    "medium": "fill:#fff3cd,stroke:#b8860b,color:#000",
    "low": "fill:#e2f0d9,stroke:#2b8a3e,color:#000",
}
MAX_LABEL = 70


def mermaid_label(text: str) -> str:
    """Make arbitrary text safe inside a quoted Mermaid node label."""
    text = re.sub(r"\s+", " ", text).strip()
    text = text.replace('"', "'").replace("<", "(").replace(">", ")")
    text = text.replace("`", "'").replace("[", "(").replace("]", ")").replace("{", "(").replace("}", ")")
    if len(text) > MAX_LABEL:
        text = text[: MAX_LABEL - 1].rstrip() + "…"
    return text


def risk_mitigation_diagram(
    risks: list[tuple[str, str, str]],  # (id, title, severity)
    mitigations: list[tuple[str, list[str]]],  # (action, risk ids it addresses)
) -> str | None:
    """Flowchart: risks (colored by severity) --> the mitigations that address them."""
    known = {rid for rid, _, _ in risks}
    links = [(i, action, [r for r in refs if r in known]) for i, (action, refs) in enumerate(mitigations, start=1)]
    links = [link for link in links if link[2]]
    if not links:
        return None

    def node(rid: str) -> str:
        return re.sub(r"\W", "_", rid)

    lines = ["flowchart LR"]
    for rid, title, severity in risks:
        lines.append(f'    {node(rid)}["{mermaid_label(f"{rid}: {title}")}"]:::{severity}')
    for i, action, refs in links:
        lines.append(f'    M{i}("{mermaid_label(action)}")')
        lines.extend(f"    {node(r)} --> M{i}" for r in refs)
    used = sorted({sev for _, _, sev in risks})
    lines.extend(f"    classDef {sev} {SEVERITY_STYLES[sev]}" for sev in used if sev in SEVERITY_STYLES)
    return "\n".join(lines)


def _mermaid_block(diagram: str | None, caption: str) -> list[str]:
    return [f"_{caption}_", "", "```mermaid", diagram, "```", ""] if diagram else []


def _domain_titles(keys: list[str]) -> str:
    return ", ".join(DOMAINS[k].title for k in keys if k in DOMAINS) or "cross-cutting"


def render_final(report: FinalReport) -> str:
    out = ["## Summary", "", report.summary or "_No summary produced._", ""]
    out += [f"> **Note:** {n}" for n in report.notes]
    if report.notes:
        out.append("")

    out += ["## Key Risks", ""]
    if not report.key_risks:
        out.append("_No key risks identified._")
    for r in report.key_risks:
        out.append(f"- **{r.id}. {r.title}** ({r.severity}; {_domain_titles(r.domains)}): {r.description}")
    out.append("")

    out += ["## Recommended Mitigations", ""]
    if not report.mitigations:
        out.append("_No mitigations proposed._")
    for m in report.mitigations:
        refs = f" _(addresses {', '.join(m.risk_ids)})_" if m.risk_ids else ""
        out.append(f"- {m.action}{refs}")
    out.append("")
    diagram = risk_mitigation_diagram(
        [(r.id, r.title, r.severity) for r in report.key_risks],
        [(m.action, m.risk_ids) for m in report.mitigations],
    )
    out += _mermaid_block(diagram, "Risk → mitigation map (node colour = severity)")

    out += ["## Open Questions", ""]
    out += [f"- {q}" for q in report.open_questions] or ["_None._"]
    return "\n".join(out).rstrip() + "\n"


def _severity_of(likelihood: str, impact: str) -> str:
    score = {"low": 1, "medium": 2, "high": 3}
    total = score[likelihood] * score[impact]
    return "critical" if total >= 9 else "high" if total >= 6 else "medium" if total >= 3 else "low"


def render_specialist(report: SpecialistReport) -> str:
    """Markdown for one specialist's findings (shown with --verbose)."""
    title = DOMAINS[report.domain].title
    out = [f"### {title} specialist", ""]
    for r in report.risks:
        out.append(f"- **{r.id} {r.title}** (likelihood {r.likelihood}, impact {r.impact}): {r.description}")
    out.append("")
    mitigations = [(m, [r.id]) for r in report.risks for m in r.mitigations]
    diagram = risk_mitigation_diagram(
        [(r.id, r.title, _severity_of(r.likelihood, r.impact)) for r in report.risks], mitigations
    )
    out += _mermaid_block(diagram, f"{title}: risk → mitigation map")
    if report.open_questions:
        out += ["Open questions:"] + [f"- {q}" for q in report.open_questions]
    return "\n".join(out).rstrip() + "\n"
