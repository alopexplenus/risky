"""The Claude Code hook that asks before commands spending the OpenAI API key."""

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "guard_api_calls.py"
_spec = importlib.util.spec_from_file_location("guard_api_calls", SCRIPT)
assert _spec and _spec.loader
guard = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(guard)


@pytest.mark.parametrize(
    "command",
    [
        'uv run risky "What are the risks?"',
        "echo q | uv run risky -v",
        "cd /home/x/risky && uv run -q --project /home/x/risky risky q",
        "OPENAI_API_KEY=x RISKY_MODEL=m uv run risky q",
        "risky q",
        ".venv/bin/risky q",
        "uv run python -m risky q",
        "uv run pytest tests/test_cases.py --live",
        "RISKY_ESCALATION_MODEL=gpt-5.4 uv run pytest tests/test_cases.py --write-examples -k employee",
        "uv run -q pytest -q --live 2>&1 | tail -1",
        "python -m pytest --live",
        "curl -s https://api.openai.com/v1/models -H 'Authorization: Bearer x'",
        "timeout 60 uv run risky q",
    ],
)
def test_asks_for_api_spending_commands(command):
    assert guard.reason_to_ask("Bash", {"command": command})


@pytest.mark.parametrize(
    "command",
    [
        "uv run pytest",
        "uv run -q pytest -q tests/test_cases.py",
        "uv run ruff check . && uv run ruff format --check .",
        "uv run mypy",
        "uv run risky --help",
        "uv run -q risky -h | grep ESCALATION",
        "cd /home/nik/projects/risk/risky && git status",
        "ls examples/ && cat cases/README.md",
        'git commit -m "document pytest --live and uv run risky"',
        "grep -rn risky src",
    ],
)
def test_lets_free_commands_through(command):
    assert guard.reason_to_ask("Bash", {"command": command}) is None


def test_webfetch_to_openai_asks_other_urls_do_not():
    assert guard.reason_to_ask("WebFetch", {"url": "https://api.openai.com/v1/models"})
    assert guard.reason_to_ask("WebFetch", {"url": "https://docs.astral.sh/uv/"}) is None
    assert guard.reason_to_ask("Edit", {"file_path": "api.openai.com.md"}) is None


def run_hook(payload: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(SCRIPT)], input=payload, capture_output=True, text=True, check=False)


def test_hook_protocol_output():
    result = run_hook(json.dumps({"tool_name": "Bash", "tool_input": {"command": "uv run risky q"}}))
    assert result.returncode == 0
    out = json.loads(result.stdout)["hookSpecificOutput"]
    assert out["hookEventName"] == "PreToolUse" and out["permissionDecision"] == "ask"
    reason = out["permissionDecisionReason"]
    assert "External API call that costs money" in reason and "question is sent to the external OpenAI API" in reason


def test_hook_is_silent_for_free_commands_and_bad_input():
    assert run_hook(json.dumps({"tool_name": "Bash", "tool_input": {"command": "uv run pytest"}})).stdout == ""
    bad = run_hook("not json")
    assert bad.returncode == 0 and bad.stdout == ""
