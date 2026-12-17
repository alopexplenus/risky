"""End-to-end orchestration tests with a scripted fake LLM (no network, no cost)."""

import re

import pytest

from risky.agents import DOMAINS, PlannerAgent, SpecialistAgent, SynthesizerAgent
from risky.llm import FatalAPIError, LLMError
from risky.orchestrator import AnalysisError, Orchestrator

PLAN = {
    "in_scope": True,
    "rejection_reason": "",
    "refined_question": "Introduce an internal AI assistant for document review.",
    "subtasks": [{"domain": d, "instructions": f"look at {d}"} for d in DOMAINS],
}


def specialist_output(domain: str) -> dict:
    return {
        "risks": [
            {
                "title": f"{domain} risk",
                "description": "something specific",
                "likelihood": "high",
                "impact": "medium",
                "mitigations": ["do a thing"],
            }
        ],
        "open_questions": [f"{domain} question?"],
    }


SYNTH = {
    "summary": "Moderate overall risk.",
    "key_risks": [
        {"title": "Hallucinated findings", "description": "d1", "severity": "high", "domains": ["technical"]},
        {"title": "Data leakage", "description": "d2", "severity": "critical", "domains": ["security", "technical"]},
    ],
    "mitigations": [
        {"action": "Human review of outputs", "addresses": [1]},
        {"action": "Private deployment", "addresses": [2, 99]},  # 99 is a dangling reference
    ],
    "open_questions": ["Which document types?"],
    "conflicts_resolved": ["Took the higher leakage severity."],
}


class FakeLLM:
    def __init__(self, responses: dict):
        self.responses = responses  # name -> dict | Exception
        self.calls: list[tuple[str, str]] = []

    def complete_json(self, *, name, system, user, schema, check=None, upgrade=None):
        self.calls.append((name, user))
        resp = self.responses[name]
        if isinstance(resp, Exception):
            raise resp
        return resp


def default_responses(**overrides) -> dict:
    r = {"planner": PLAN, "synthesizer": SYNTH}
    r |= {f"specialist_{d}": specialist_output(d) for d in DOMAINS}
    return r | overrides


def headings(md: str) -> list[str]:
    return re.findall(r"^## (.+)$", md, flags=re.M)


def test_happy_path_produces_four_chapters_with_diagram():
    llm = FakeLLM(default_responses())
    md = Orchestrator(llm).run("What are the risks?")

    assert headings(md) == ["Summary", "Key Risks", "Recommended Mitigations", "Open Questions"]
    assert "**R2. Data leakage** (critical; Security & Compliance, Technical)" in md
    assert "```mermaid\nflowchart LR" in md
    assert "R1 --> M1" in md and "R2 --> M2" in md
    assert "R99" not in md  # dangling reference dropped
    assert llm.calls[0][0] == "planner" and llm.calls[-1][0] == "synthesizer"
    assert len(llm.calls) == 2 + len(DOMAINS)


def test_specialists_only_see_their_own_subtask():
    llm = FakeLLM(default_responses())
    Orchestrator(llm).run("q")
    for name, user in llm.calls:
        if name.startswith("specialist_"):
            domain = name.removeprefix("specialist_")
            assert f"look at {domain}" in user
            assert all(f"look at {d}" not in user for d in DOMAINS if d != domain)


def test_failed_specialist_degrades_report_with_note():
    llm = FakeLLM(default_responses(specialist_security=LLMError("timeout")))
    md = Orchestrator(llm).run("q")
    assert "Security & Compliance analysis failed" in md
    synth_input = llm.calls[-1][1]
    assert "security risk" not in synth_input and "technical risk" in synth_input


def test_all_specialists_failing_raises():
    llm = FakeLLM(default_responses(**{f"specialist_{d}": LLMError("down") for d in DOMAINS}))
    with pytest.raises(AnalysisError, match="all specialists failed"):
        Orchestrator(llm).run("q")


def test_planner_failure_falls_back_to_all_specialists():
    llm = FakeLLM(default_responses(planner=LLMError("bad json")))
    md = Orchestrator(llm).run("q")
    assert headings(md)[0] == "Summary"
    assert sum(name.startswith("specialist_") for name, _ in llm.calls) == len(DOMAINS)


def test_out_of_scope_question_skips_specialists():
    plan = PLAN | {"in_scope": False, "rejection_reason": "this is a cooking recipe", "subtasks": []}
    llm = FakeLLM(default_responses(planner=plan))
    out = Orchestrator(llm).run("how do I bake bread")
    assert "out of scope" in out and "cooking recipe" in out
    assert [c[0] for c in llm.calls] == ["planner"]


def test_planner_drops_unknown_and_duplicate_domains():
    data = PLAN | {
        "subtasks": [
            {"domain": "legal", "instructions": "x"},
            {"domain": "technical", "instructions": "a"},
            {"domain": "technical", "instructions": "b"},
        ]
    }
    plan = PlannerAgent.parse(data, "q")
    assert [(s.domain, s.instructions) for s in plan.subtasks] == [("technical", "a")]


def _assert_strict(schema: dict, path="$"):
    if schema.get("type") == "object":
        assert schema["additionalProperties"] is False, path
        assert set(schema["required"]) == set(schema["properties"]), path
        for k, v in schema["properties"].items():
            _assert_strict(v, f"{path}.{k}")
    elif schema.get("type") == "array":
        _assert_strict(schema["items"], f"{path}[]")


def test_all_agent_schemas_satisfy_strict_structured_output_rules():
    llm = FakeLLM({})
    schemas = [PlannerAgent(llm).schema(), SynthesizerAgent(llm).schema()]
    schemas += [SpecialistAgent(llm, d).schema() for d in DOMAINS.values()]
    for schema in schemas:
        _assert_strict(schema)


def test_fatal_api_error_in_planner_aborts_without_further_calls():
    llm = FakeLLM(default_responses(planner=FatalAPIError("authentication failed")))
    with pytest.raises(FatalAPIError):
        Orchestrator(llm).run("q")
    assert [name for name, _ in llm.calls] == ["planner"]


def test_fatal_api_error_in_specialist_aborts_instead_of_degrading():
    llm = FakeLLM(default_responses(specialist_security=FatalAPIError("model or endpoint not found")))
    with pytest.raises(FatalAPIError):
        Orchestrator(llm).run("q")
    assert "synthesizer" not in [name for name, _ in llm.calls]


def test_planner_parses_heavy_model_request():
    data = PLAN | {
        "subtasks": [
            {"domain": "security", "instructions": "a", "needs_heavy_model": True, "heavy_model_reason": "  "},
            {"domain": "adoption", "instructions": "b", "needs_heavy_model": False, "heavy_model_reason": "x"},
        ]
    }
    plan = PlannerAgent.parse(data, "q")
    assert plan.subtasks[0].heavy_model_reason == "flagged as sensitive by the planner"
    assert plan.subtasks[1].heavy_model_reason is None


def test_synthesizer_parse_enforces_output_limits():
    from risky.agents.synthesizer import MAX_KEY_RISKS, MAX_MITIGATIONS, MAX_OPEN_QUESTIONS

    data = SYNTH | {
        "key_risks": [{"title": f"r{i}", "description": "d", "severity": "low", "domains": []} for i in range(9)],
        "mitigations": [{"action": f"m{i}", "addresses": [1]} for i in range(9)],
        "open_questions": [f"q{i}?" for i in range(9)],
    }
    report = SynthesizerAgent.parse(data)
    assert len(report.key_risks) == MAX_KEY_RISKS == 5
    assert len(report.mitigations) == MAX_MITIGATIONS == 6
    assert len(report.open_questions) == MAX_OPEN_QUESTIONS == 5
