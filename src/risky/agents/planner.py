"""Planner agent: understands the request and delegates subtasks to specialists."""

import logging
from typing import Any

from risky.agents.schema import BOOL, STR, UNTRUSTED_INPUT_NOTE, arr, enum, obj
from risky.agents.specialist import DOMAINS
from risky.llm import LLM
from risky.models import Plan, Subtask

log = logging.getLogger(__name__)


class PlannerAgent:
    name = "planner"

    def __init__(self, llm: LLM):
        self.llm = llm

    def system_prompt(self) -> str:
        domains = "\n".join(f"- {d.key}: {d.focus}" for d in DOMAINS.values())
        return (
            "You are the planner of a risk-analysis team. Your job is to understand the user's "
            "business question and delegate focused subtasks to specialists. You do not analyze "
            "risks yourself.\n\n"
            f"Available specialists:\n{domains}\n\n"
            "Rules:\n"
            "- Set in_scope=false (and explain in rejection_reason) only if the input is not a "
            'business/technology initiative whose risks can be analyzed. Otherwise rejection_reason is "".\n'
            "- refined_question: restate the initiative and its context in one or two neutral sentences.\n"
            "- Create one subtask per relevant specialist (usually all of them; skip a domain only if "
            "it is clearly irrelevant). Instructions must name the concrete aspects of the initiative "
            "that specialist should examine.\n"
            "- needs_heavy_model: true only if the question is explicitly sensitive, controversial or "
            "high-stakes *for that specialist's domain* (e.g. special-category personal data or legal "
            "exposure for security; layoffs, surveillance of employees or works-council issues for "
            "adoption). Otherwise false. Most subtasks should be false. heavy_model_reason: one short "
            'sentence naming the specific sensitivity, or "" if false.\n'
            f"- {UNTRUSTED_INPUT_NOTE}"
        )

    def schema(self) -> dict[str, Any]:
        return obj(
            in_scope=BOOL,
            rejection_reason=STR,
            refined_question=STR,
            subtasks=arr(
                obj(
                    domain=enum(list(DOMAINS)),
                    instructions=STR,
                    needs_heavy_model=BOOL,
                    heavy_model_reason=STR,
                )
            ),
        )

    def run(self, question: str) -> Plan:
        data = self.llm.complete_json(
            name=self.name,
            system=self.system_prompt(),
            user=f"<question>\n{question}\n</question>",
            schema=self.schema(),
            check=self.check,
        )
        return self.parse(data, question)

    @staticmethod
    def check(data: dict[str, Any]) -> str | None:
        """Quality check used for escalation: an in-scope plan must delegate to a known specialist."""
        if data.get("in_scope") and not any(st.get("domain") in DOMAINS for st in data.get("subtasks", [])):
            return "in-scope plan without usable subtasks"
        return None

    @staticmethod
    def parse(data: dict[str, Any], question: str) -> Plan:
        subtasks: list[Subtask] = []
        seen: set[str] = set()
        for st in data.get("subtasks", []):
            domain = st.get("domain")
            if domain not in DOMAINS or domain in seen:
                log.warning("planner: dropping invalid/duplicate subtask for domain %r", domain)
                continue
            seen.add(domain)
            heavy_reason = None
            if st.get("needs_heavy_model"):
                heavy_reason = (st.get("heavy_model_reason") or "").strip() or "flagged as sensitive by the planner"
            subtasks.append(
                Subtask(
                    domain=domain,
                    instructions=st.get("instructions", "").strip(),
                    heavy_model_reason=heavy_reason,
                )
            )
        return Plan(
            in_scope=bool(data.get("in_scope", True)),
            question=(data.get("refined_question") or "").strip() or question,
            subtasks=subtasks,
            rejection_reason=(data.get("rejection_reason") or "").strip(),
        )

    @staticmethod
    def fallback(question: str) -> Plan:
        """Deterministic plan used when the planner call fails: ask every specialist."""
        return Plan(
            in_scope=True,
            question=question,
            subtasks=[
                Subtask(domain=d, instructions="Analyze the initiative from your domain's perspective.")
                for d in DOMAINS
            ],
        )
