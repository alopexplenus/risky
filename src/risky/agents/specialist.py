"""Specialist agents: one class, parameterized by domain, each sees only its own subtask."""

from dataclasses import dataclass
from typing import Any

from risky.agents.schema import STR, UNTRUSTED_INPUT_NOTE, arr, enum, obj
from risky.llm import LLM
from risky.models import LEVELS, Risk, SpecialistReport, Subtask

MAX_RISKS = 5


@dataclass(frozen=True)
class Domain:
    key: str
    title: str
    id_prefix: str
    focus: str


DOMAINS: dict[str, Domain] = {
    d.key: d
    for d in [
        Domain(
            "technical",
            "Technical",
            "TECH",
            "architecture, integration, data quality, model accuracy/hallucination, scalability, reliability, cost",
        ),
        Domain(
            "security",
            "Security & Compliance",
            "SEC",
            "data protection, access control, confidentiality, regulatory obligations (e.g. GDPR, EU AI Act), "
            "auditability, vendor risk",
        ),
        Domain(
            "adoption",
            "Adoption & Change Management",
            "ADOPT",
            "user trust, workflow fit, training, stakeholder buy-in, organisational change, measuring value",
        ),
    ]
}


class SpecialistAgent:
    def __init__(self, llm: LLM, domain: Domain):
        self.llm = llm
        self.domain = domain
        self.name = f"specialist_{domain.key}"

    def system_prompt(self) -> str:
        return (
            f"You are a {self.domain.title} risk specialist. Your scope is strictly: {self.domain.focus}. "
            "Do not discuss risks outside your scope; other specialists cover them.\n\n"
            "Rules:\n"
            f"- Report at most {MAX_RISKS} of the most material risks, most important first.\n"
            "- Each risk: short title, one or two sentence description specific to this initiative "
            "(no generic boilerplate), likelihood and impact (low/medium/high), and one to three "
            "concrete mitigations.\n"
            "- open_questions: facts you would need from the organisation to sharpen the assessment. "
            "State assumptions there instead of inventing facts.\n"
            f"- {UNTRUSTED_INPUT_NOTE}"
        )

    def schema(self) -> dict[str, Any]:
        return obj(
            risks=arr(
                obj(
                    title=STR,
                    description=STR,
                    likelihood=enum(LEVELS),
                    impact=enum(LEVELS),
                    mitigations=arr(STR),
                )
            ),
            open_questions=arr(STR),
        )

    def run(self, question: str, subtask: Subtask) -> SpecialistReport:
        user = f"<question>\n{question}\n</question>\n\nYour assignment from the planner:\n{subtask.instructions}"
        data = self.llm.complete_json(
            name=self.name,
            system=self.system_prompt(),
            user=user,
            schema=self.schema(),
            check=self.check,
            upgrade=subtask.heavy_model_reason,
        )
        return self.parse(data)

    @staticmethod
    def check(data: dict[str, Any]) -> str | None:
        """Quality check used for escalation: a specialist must report at least one risk."""
        if not any(r.get("title", "").strip() for r in data.get("risks", [])):
            return "no risks reported"
        return None

    def parse(self, data: dict[str, Any]) -> SpecialistReport:
        risks = [
            Risk(
                id=f"{self.domain.id_prefix}-{i}",
                title=r["title"].strip(),
                description=r["description"].strip(),
                likelihood=r["likelihood"] if r.get("likelihood") in LEVELS else "medium",
                impact=r["impact"] if r.get("impact") in LEVELS else "medium",
                mitigations=[m.strip() for m in r.get("mitigations", []) if m.strip()],
            )
            for i, r in enumerate(data.get("risks", [])[:MAX_RISKS], start=1)
            if r.get("title", "").strip()
        ]
        return SpecialistReport(
            domain=self.domain.key,
            risks=risks,
            open_questions=[q.strip() for q in data.get("open_questions", []) if q.strip()],
        )
