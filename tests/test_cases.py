"""Example cases in cases/: offline sanity checks, plus opt-in live runs that can write examples/."""

import re
from datetime import date
from pathlib import Path

import pytest

from risky.agents import DOMAINS
from risky.cli import MAX_QUESTION_CHARS
from risky.config import Config, load_config
from risky.llm import EscalatingLLM
from risky.orchestrator import Orchestrator, RunResult, build_llm
from risky.report import render_specialist
from tests.test_orchestrator import FakeLLM, default_responses

ROOT = Path(__file__).resolve().parent.parent
CASES = sorted(p for p in (ROOT / "cases").glob("[0-9][0-9]-*.md"))
EXAMPLES = ROOT / "examples"
CHAPTERS = ["Summary", "Key Risks", "Recommended Mitigations", "Open Questions"]


def test_there_are_five_cases():
    assert len(CASES) == 5


@pytest.mark.parametrize("case", CASES, ids=lambda p: p.stem)
def test_case_is_a_valid_cli_input(case: Path):
    text = case.read_text().strip()
    assert text and len(text) <= MAX_QUESTION_CHARS


@pytest.mark.parametrize("case", CASES, ids=lambda p: p.stem)
def test_case_flows_through_pipeline_offline(case: Path):
    llm = FakeLLM(default_responses())
    Orchestrator(llm).run(case.read_text())
    assert case.read_text().strip() in llm.calls[0][1]  # the planner receives the prompt verbatim


@pytest.mark.live
@pytest.mark.parametrize("case", CASES, ids=lambda p: p.stem)
def test_case_live(case: Path, request: pytest.FixtureRequest):
    cfg = load_config()
    llm = build_llm(cfg)
    result = Orchestrator(llm).run_detailed(case.read_text().strip())

    assert result.plan.in_scope, result.markdown
    assert re.findall(r"^## (.+)$", result.markdown, flags=re.M) == CHAPTERS

    if request.config.getoption("--write-examples"):
        EXAMPLES.mkdir(exist_ok=True)
        (EXAMPLES / case.name).write_text(render_example(case, result, cfg, llm))


ACRONYMS = {"ai": "AI", "ci": "CI"}


def case_title(case: Path) -> str:
    words = case.stem.split("-")[1:]
    title = " ".join(ACRONYMS.get(w, w) for w in words)
    return title[0].upper() + title[1:]


def test_case_titles():
    assert case_title(Path("05-ai-assisted-redundancy-selection.md")) == "AI assisted redundancy selection"
    assert case_title(Path("02-self-hosted-ci-runners.md")) == "Self hosted CI runners"


def render_example(case: Path, result: RunResult, cfg: Config, llm: EscalatingLLM) -> str:
    title = case_title(case)
    quoted = "\n".join(f"> {line}" if line else ">" for line in case.read_text().strip().splitlines())
    escalation = f"`{cfg.escalation_model}` (max {cfg.max_escalations}/run)" if cfg.escalation_model else "off"
    heavy = "; ".join(f"`{name}` ({reason})" for name, reason in llm.escalations) or "none"

    out = [
        f"# Example: {title}",
        "",
        f"Input: [`cases/{case.name}`](../cases/{case.name})",
        "",
        quoted,
        "",
        f"- **Model:** `{cfg.model}` · **escalation:** {escalation} · **generated:** {date.today().isoformat()}",
        f"- **Heavier model used for:** {heavy}",
        "",
        "---",
        "",
        result.markdown.rstrip(),
        "",
        "---",
        "",
        "<details>",
        "<summary>Plan and specialist outputs</summary>",
        "",
        "### Plan",
        "",
        f"Refined question: {result.plan.question}",
        "",
    ]
    for st in result.plan.subtasks:
        tier = f" **Heavier model requested:** {st.heavy_model_reason}" if st.heavy_model_reason else ""
        out.append(f"- **{DOMAINS[st.domain].title}:** {st.instructions}{tier}")
    out.append("")
    for report in result.reports:
        out += [render_specialist(report).rstrip(), ""]
    for domain, error in result.failures.items():
        out += [f"### {DOMAINS[domain].title} specialist", "", f"_Failed: {error}_", ""]
    if result.final and result.final.conflicts_resolved:
        out += ["### Synthesizer: overlaps and conflicts resolved", ""]
        out += [f"- {c}" for c in result.final.conflicts_resolved] + [""]
    out += ["</details>", ""]
    return "\n".join(out)
