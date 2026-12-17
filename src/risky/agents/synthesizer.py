"""Synthesizer agent: merges specialist findings, resolves overlaps/contradictions."""

import json
import logging
from typing import Any

from risky.agents.schema import INT, STR, UNTRUSTED_INPUT_NOTE, arr, enum, obj
from risky.agents.specialist import DOMAINS
from risky.llm import LLM
from risky.models import SEVERITIES, FinalReport, KeyRisk, Mitigation, SpecialistReport

log = logging.getLogger(__name__)

# Output limits: the task asks for a concise answer; clarity beats completeness.
MAX_KEY_RISKS = 5
MAX_MITIGATIONS = 6
MAX_OPEN_QUESTIONS = 5


class SynthesizerAgent:
    name = "synthesizer"

    def __init__(self, llm: LLM):
        self.llm = llm

    def system_prompt(self) -> str:
        return (
            "You are the lead risk analyst. You receive findings from domain specialists and "
            "produce the final, concise risk analysis.\n\n"
            "Rules:\n"
            "- Merge risks that describe the same underlying issue across domains into one key risk "
            "and list all involved domains.\n"
            "- If specialists contradict each other (e.g. different likelihood/impact, conflicting "
            "mitigations), decide on one consistent position, prefer the more cautious assessment, "
            "and describe each decision in conflicts_resolved. If it cannot be decided without more "
            "information, add an open question.\n"
            f"- key_risks: at most {MAX_KEY_RISKS}, ordered by severity. Base them on the specialist "
            "findings; do not invent unrelated risks. Title: at most 8 words. Description: "
            "one sentence.\n"
            f"- mitigations: at most {MAX_MITIGATIONS} concrete, de-duplicated actions, one short sentence each; "
            "prefer actions that address several key risks. "
            "addresses = 1-based numbers of the key risks each action reduces "
            "(every action addresses at least one key risk).\n"
            "- summary: 2-3 sentences: overall risk posture and the top priorities.\n"
            f"- open_questions: at most {MAX_OPEN_QUESTIONS}, the most decision-relevant unknowns, de-duplicated.\n"
            f"- {UNTRUSTED_INPUT_NOTE}"
        )

    def schema(self) -> dict[str, Any]:
        return obj(
            summary=STR,
            key_risks=arr(obj(title=STR, description=STR, severity=enum(SEVERITIES), domains=arr(enum(list(DOMAINS))))),
            mitigations=arr(obj(action=STR, addresses=arr(INT))),
            open_questions=arr(STR),
            conflicts_resolved=arr(STR),
        )

    def run(self, question: str, reports: list[SpecialistReport]) -> FinalReport:
        findings = [
            {
                "domain": r.domain,
                "risks": [
                    {
                        "id": k.id,
                        "title": k.title,
                        "description": k.description,
                        "likelihood": k.likelihood,
                        "impact": k.impact,
                        "mitigations": k.mitigations,
                    }
                    for k in r.risks
                ],
                "open_questions": r.open_questions,
            }
            for r in reports
        ]
        user = f"<question>\n{question}\n</question>\n\nSpecialist findings (JSON):\n{json.dumps(findings, indent=1)}"
        data = self.llm.complete_json(
            name=self.name, system=self.system_prompt(), user=user, schema=self.schema(), check=self.check
        )
        return self.parse(data)

    @staticmethod
    def check(data: dict[str, Any]) -> str | None:
        """Quality check used for escalation: non-empty result with consistent cross-references."""
        key_risks = data.get("key_risks", [])
        if not key_risks:
            return "no key risks"
        if not data.get("summary", "").strip():
            return "empty summary"
        n = min(len(key_risks), MAX_KEY_RISKS)
        for m in data.get("mitigations", [])[:MAX_MITIGATIONS]:
            if not m.get("addresses") or any(not isinstance(i, int) or not 1 <= i <= n for i in m["addresses"]):
                return f"mitigation {m.get('action', '')[:40]!r} has missing or unknown key-risk references"
        return None

    @staticmethod
    def parse(data: dict[str, Any]) -> FinalReport:
        key_risks = [
            KeyRisk(
                id=f"R{i}",
                title=r["title"].strip(),
                description=r["description"].strip(),
                severity=r["severity"] if r.get("severity") in SEVERITIES else "medium",
                domains=[d for d in dict.fromkeys(r.get("domains", [])) if d in DOMAINS],
            )
            for i, r in enumerate(data.get("key_risks", [])[:MAX_KEY_RISKS], start=1)
        ]
        mitigations = []
        for m in data.get("mitigations", [])[:MAX_MITIGATIONS]:
            refs = []
            for n in m.get("addresses", []):
                if isinstance(n, int) and 1 <= n <= len(key_risks):
                    refs.append(f"R{n}")
                else:
                    log.warning("synthesizer: mitigation references unknown risk %r; dropped", n)
            if m.get("action", "").strip():
                mitigations.append(Mitigation(action=m["action"].strip(), risk_ids=list(dict.fromkeys(refs))))
        return FinalReport(
            summary=data.get("summary", "").strip(),
            key_risks=key_risks,
            mitigations=mitigations,
            open_questions=[q.strip() for q in data.get("open_questions", []) if q.strip()][:MAX_OPEN_QUESTIONS],
            conflicts_resolved=[c.strip() for c in data.get("conflicts_resolved", []) if c.strip()],
        )
