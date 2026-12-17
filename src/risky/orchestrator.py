"""Orchestration: planner -> specialists (in parallel) -> synthesizer -> markdown.

Information flow is deliberately narrow: each specialist only sees the refined
question and its own subtask, never the other specialists' output; only the
synthesizer sees everything. That keeps specialists in their lane and makes
overlap resolution an explicit, single step.
"""

import logging
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from risky.agents import DOMAINS, PlannerAgent, SpecialistAgent, SynthesizerAgent
from risky.llm import LLM, LLMError
from risky.models import FinalReport, Plan, SpecialistReport, Subtask
from risky.report import render_final, render_specialist

if TYPE_CHECKING:
    from risky.config import Config
    from risky.llm import EscalatingLLM

log = logging.getLogger(__name__)


@dataclass
class RunResult:
    """Everything a run produced; `markdown` is what the CLI prints."""

    markdown: str
    plan: Plan
    reports: list[SpecialistReport] = field(default_factory=list)
    failures: dict[str, str] = field(default_factory=dict)
    final: FinalReport | None = None  # None when the question was out of scope


class AnalysisError(RuntimeError):
    """The pipeline could not produce a report."""


class Orchestrator:
    def __init__(self, llm: LLM):
        self.planner = PlannerAgent(llm)
        self.specialists = {key: SpecialistAgent(llm, domain) for key, domain in DOMAINS.items()}
        self.synthesizer = SynthesizerAgent(llm)

    def run(self, question: str) -> str:
        return self.run_detailed(question).markdown

    def run_detailed(self, question: str) -> RunResult:
        plan = self._plan(question)
        if not plan.in_scope:
            reason = plan.rejection_reason or "it does not describe an initiative whose risks can be analyzed"
            return RunResult(f"This question is out of scope for a risk analysis: {reason}\n", plan)

        reports, failures = self._run_specialists(plan)
        if not reports:
            raise AnalysisError(f"all specialists failed: {'; '.join(failures.values())}")

        try:
            final = self.synthesizer.run(plan.question, reports)
        except LLMError as exc:
            raise AnalysisError(f"synthesizer failed: {exc}") from exc
        for c in final.conflicts_resolved:
            log.debug("synthesizer resolved: %s", c)
        final.notes += [
            f"The {DOMAINS[d].title} analysis failed, so this report does not cover that domain." for d in failures
        ]
        return RunResult(render_final(final), plan, reports, failures, final)

    def _plan(self, question: str) -> Plan:
        try:
            plan = self.planner.run(question)
        except LLMError as exc:
            log.warning("planner failed (%s); falling back to all specialists", exc)
            return PlannerAgent.fallback(question)
        if plan.in_scope and not plan.subtasks:
            log.warning("planner returned no usable subtasks; falling back to all specialists")
            return PlannerAgent.fallback(plan.question)
        log.debug("plan: %s", plan)
        return plan

    def _run_specialists(self, plan: Plan) -> tuple[list[SpecialistReport], dict[str, str]]:
        """Run specialists concurrently. A failing specialist degrades the report instead of aborting it."""

        def run_one(st: Subtask) -> SpecialistReport:
            return self.specialists[st.domain].run(plan.question, st)

        reports: list[SpecialistReport] = []
        failures: dict[str, str] = {}
        with ThreadPoolExecutor(max_workers=len(plan.subtasks)) as pool:
            futures = {st.domain: pool.submit(run_one, st) for st in plan.subtasks}
            for domain, fut in futures.items():  # dict order keeps output deterministic
                try:
                    report = fut.result()
                except LLMError as exc:
                    log.warning("specialist %s failed: %s", domain, exc)
                    failures[domain] = str(exc)
                    continue
                log.debug("specialist output:\n%s", render_specialist(report))
                reports.append(report)
        return reports, failures


def build_llm(cfg: "Config") -> "EscalatingLLM":
    """Real OpenAI clients wrapped for escalation. Build one per run: the escalation budget is per instance."""
    from risky.llm import EscalatingLLM, OpenAILLM

    primary = OpenAILLM(cfg.api_key, cfg.model, cfg.timeout_s)
    fallback = OpenAILLM(cfg.api_key, cfg.escalation_model, cfg.timeout_s) if cfg.escalation_model else None
    log.debug(
        "model: %s; escalation: %s",
        cfg.model,
        f"{cfg.escalation_model} (max {cfg.max_escalations}/run)" if fallback else "off",
    )
    return EscalatingLLM(primary, fallback, cfg.max_escalations)


def analyze(question: str) -> str:
    """Default CLI handler: build the real LLM client and run the pipeline."""
    from risky.config import load_config

    llm = build_llm(load_config())
    result = Orchestrator(llm).run(question)
    if llm.escalations:
        log.debug("escalated calls: %s", ", ".join(name for name, _ in llm.escalations))
    return result
