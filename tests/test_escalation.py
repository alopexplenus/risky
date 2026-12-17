"""Escalation from a light to a heavier model (no network)."""

import logging
import threading
from typing import Any

import pytest

from risky.agents import DOMAINS
from risky.config import DEFAULT_MAX_ESCALATIONS, ConfigError, load_config
from risky.llm import APIError, BadOutputError, EscalatingLLM, FatalAPIError
from risky.orchestrator import Orchestrator
from tests.test_orchestrator import FakeLLM, default_responses, specialist_output

OK = {"value": 1}
CALL: dict[str, Any] = {"system": "s", "user": "u", "schema": {}}


def needs_value(data):
    return None if data.get("value") else "value missing"


def test_bad_output_escalates_to_fallback():
    primary = FakeLLM({"a": BadOutputError("truncated")})
    fallback = FakeLLM({"a": OK})
    llm = EscalatingLLM(primary, fallback, max_escalations=3)
    assert llm.complete_json(name="a", **CALL) == OK
    assert [name for name, _ in llm.escalations] == ["a"]


def test_failed_quality_check_escalates():
    llm = EscalatingLLM(FakeLLM({"a": {"value": 0}}), FakeLLM({"a": OK}), max_escalations=3)
    assert llm.complete_json(name="a", check=needs_value, **CALL) == OK
    assert "value missing" in llm.escalations[0][1]


def test_good_output_does_not_escalate():
    fallback = FakeLLM({})
    llm = EscalatingLLM(FakeLLM({"a": OK}), fallback, max_escalations=3)
    assert llm.complete_json(name="a", check=needs_value, **CALL) == OK
    assert fallback.calls == [] and llm.escalations == []


def test_api_error_is_not_escalated():
    fallback = FakeLLM({"a": OK})
    llm = EscalatingLLM(FakeLLM({"a": APIError("401")}), fallback, max_escalations=3)
    with pytest.raises(APIError):
        llm.complete_json(name="a", **CALL)
    assert fallback.calls == []


def test_fatal_api_error_is_not_escalated():
    fallback = FakeLLM({"a": OK})
    llm = EscalatingLLM(FakeLLM({"a": FatalAPIError("authentication failed")}), fallback, max_escalations=3)
    with pytest.raises(FatalAPIError):
        llm.complete_json(name="a", **CALL)
    assert fallback.calls == []


def test_budget_caps_escalations_per_run(caplog):
    primary = FakeLLM({"a": BadOutputError("bad"), "b": {"value": 0}, "c": BadOutputError("bad")})
    fallback = FakeLLM({"a": OK, "b": OK, "c": OK})
    llm = EscalatingLLM(primary, fallback, max_escalations=1)

    assert llm.complete_json(name="a", **CALL) == OK  # uses the only escalation
    with caplog.at_level(logging.WARNING):
        assert llm.complete_json(name="b", check=needs_value, **CALL) == {"value": 0}  # kept as is
        with pytest.raises(BadOutputError):
            llm.complete_json(name="c", **CALL)
    assert "budget exhausted" in caplog.text
    assert [name for name, _ in fallback.calls] == ["a"]


def test_budget_is_thread_safe():
    primary = FakeLLM({f"n{i}": BadOutputError("bad") for i in range(20)})
    fallback = FakeLLM({f"n{i}": OK for i in range(20)})
    llm = EscalatingLLM(primary, fallback, max_escalations=5)
    results: list[str] = []

    def call(i: int) -> None:
        try:
            llm.complete_json(name=f"n{i}", **CALL)
            results.append("ok")
        except BadOutputError:
            results.append("failed")

    threads = [threading.Thread(target=call, args=(i,)) for i in range(20)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert results.count("ok") == 5 and len(llm.escalations) == 5


def test_without_fallback_behaves_like_primary(caplog):
    llm = EscalatingLLM(FakeLLM({"a": {"value": 0}, "b": BadOutputError("bad")}), None, max_escalations=3)
    with caplog.at_level(logging.WARNING):
        assert llm.complete_json(name="a", check=needs_value, **CALL) == {"value": 0}
    assert "no escalation available" in caplog.text
    with pytest.raises(BadOutputError):
        llm.complete_json(name="b", **CALL)


def test_fallback_failure_propagates():
    llm = EscalatingLLM(FakeLLM({"a": BadOutputError("bad")}), FakeLLM({"a": BadOutputError("worse")}), 3)
    with pytest.raises(BadOutputError, match="worse"):
        llm.complete_json(name="a", **CALL)


def test_pipeline_escalates_specialist_that_returns_no_risks():
    empty: dict[str, list[Any]] = {"risks": [], "open_questions": []}
    clean_synth = default_responses()["synthesizer"] | {"mitigations": [{"action": "Fix", "addresses": [1]}]}
    primary = FakeLLM(default_responses(specialist_security=empty, synthesizer=clean_synth))
    fallback = FakeLLM({"specialist_security": specialist_output("security")})
    llm = EscalatingLLM(primary, fallback, max_escalations=3)

    md = Orchestrator(llm).run("q")

    assert [name for name, _ in fallback.calls] == ["specialist_security"]
    assert "security risk" in primary.calls[-1][1]  # synthesizer got the escalated findings
    assert "analysis failed" not in md


def test_pipeline_escalates_synthesizer_with_dangling_references():
    primary = FakeLLM(default_responses())  # default SYNTH references key risk 99
    fixed = default_responses()["synthesizer"] | {"mitigations": [{"action": "Fix", "addresses": [1]}]}
    fallback = FakeLLM({"synthesizer": fixed})
    llm = EscalatingLLM(primary, fallback, max_escalations=3)

    md = Orchestrator(llm).run("q")

    assert [name for name, _ in fallback.calls] == ["synthesizer"]
    assert "- Fix _(addresses R1)_" in md
    assert len(primary.calls) == 2 + len(DOMAINS)


@pytest.fixture
def clean_env(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)  # keep the repo's real .env out of the test
    for var in ["OPENAI_API_KEY", "RISKY_MODEL", "RISKY_TIMEOUT", "RISKY_ESCALATION_MODEL", "RISKY_MAX_ESCALATIONS"]:
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("OPENAI_API_KEY", "test")
    return monkeypatch


def test_escalation_disabled_unless_model_set(clean_env):
    cfg = load_config()
    assert cfg.escalation_model is None and cfg.max_escalations == DEFAULT_MAX_ESCALATIONS == 2
    clean_env.setenv("RISKY_ESCALATION_MODEL", "  ")
    assert load_config().escalation_model is None
    clean_env.setenv("RISKY_ESCALATION_MODEL", "gpt-heavy")
    assert load_config().escalation_model == "gpt-heavy"


@pytest.mark.parametrize("value", ["abc", "-1", "1.5"])
def test_invalid_max_escalations_is_config_error(clean_env, value):
    clean_env.setenv("RISKY_MAX_ESCALATIONS", value)
    with pytest.raises(ConfigError, match="RISKY_MAX_ESCALATIONS"):
        load_config()


# --- planner-requested upgrades (start on the heavier model) ---


def test_upgrade_goes_straight_to_fallback_and_uses_budget():
    primary = FakeLLM({"a": OK})
    fallback = FakeLLM({"a": {"value": 2}})
    llm = EscalatingLLM(primary, fallback, max_escalations=3)
    assert llm.complete_json(name="a", upgrade="health data", **CALL) == {"value": 2}
    assert primary.calls == []
    assert llm.escalations == [("a", "planner requested heavier model: health data")]


def test_upgrade_ignored_when_escalation_off():
    llm = EscalatingLLM(FakeLLM({"a": OK}), None, max_escalations=3)
    assert llm.complete_json(name="a", upgrade="sensitive", **CALL) == OK
    assert llm.escalations == []


def test_upgrade_falls_back_to_primary_when_budget_spent(caplog):
    primary = FakeLLM({"b": OK})
    fallback = FakeLLM({"a": OK})
    llm = EscalatingLLM(primary, fallback, max_escalations=1)
    llm.complete_json(name="a", upgrade="first", **CALL)
    with caplog.at_level(logging.WARNING):
        assert llm.complete_json(name="b", upgrade="second", **CALL) == OK
    assert "not upgrading b" in caplog.text
    assert [name for name, _ in primary.calls] == ["b"]


def test_upgraded_call_is_not_escalated_again():
    fallback = FakeLLM({"a": BadOutputError("bad heavy output")})
    llm = EscalatingLLM(FakeLLM({"a": OK}), fallback, max_escalations=3)
    with pytest.raises(BadOutputError, match="bad heavy output"):
        llm.complete_json(name="a", upgrade="sensitive", **CALL)
    assert len(fallback.calls) == 1 and len(llm.escalations) == 1


def test_planner_flag_upgrades_only_that_specialist_not_synthesizer():
    plan = default_responses()["planner"] | {
        "subtasks": [
            {
                "domain": d,
                "instructions": f"look at {d}",
                "needs_heavy_model": d == "security",
                "heavy_model_reason": "employee health data" if d == "security" else "",
            }
            for d in DOMAINS
        ]
    }
    clean_synth = default_responses()["synthesizer"] | {"mitigations": [{"action": "Fix", "addresses": [1]}]}
    primary = FakeLLM(default_responses(planner=plan, synthesizer=clean_synth))
    fallback = FakeLLM({"specialist_security": specialist_output("security")})
    llm = EscalatingLLM(primary, fallback, max_escalations=3)

    Orchestrator(llm).run("q")

    assert [name for name, _ in fallback.calls] == ["specialist_security"]
    assert "specialist_security" not in [name for name, _ in primary.calls]
    assert primary.calls[-1][0] == "synthesizer"
    assert llm.escalations == [("specialist_security", "planner requested heavier model: employee health data")]
