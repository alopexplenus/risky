#!/usr/bin/env python3
"""Claude Code PreToolUse hook: ask before a command that spends the OpenAI API key.

Wired up in .claude/settings.json (matcher "Bash|WebFetch"). Reads the hook payload
from stdin; prints an "ask" decision for commands that call the real API, nothing
otherwise. Standard library only, so it runs without the project environment.

Asks for:
- the real pipeline: `risky ...`, `uv run [opts] risky ...`, `python -m risky ...`
  (except `--help` / `-h`)
- live tests: `pytest ... --live` or `--write-examples` (also via `uv run` / `python -m`)
- anything mentioning api.openai.com (curl, wget, WebFetch, inline scripts)

It is a guard against accidental spending, not a security boundary: code that calls
the API indirectly (e.g. a custom Python snippet importing risky) is not detected.
"""

import json
import os
import re
import shlex
import sys

API_HOST = "api.openai.com"
LIVE_FLAGS = {"--live", "--write-examples"}
HELP_FLAGS = {"--help", "-h"}
# `uv run` options that take a separate value argument.
UV_VALUE_OPTS = {
    "--project",
    "--directory",
    "--with",
    "--python",
    "-p",
    "--env-file",
    "--package",
    "--group",
    "--extra",
}
ENV_ASSIGNMENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
SEGMENT_SPLIT = re.compile(r"&&|\|\||[|;\n]")


def _tokens(segment: str) -> list[str]:
    try:
        return shlex.split(segment)
    except ValueError:  # unbalanced quotes, heredocs, ...
        return segment.split()


def program_and_args(segment: str) -> tuple[str, list[str]]:
    """The program a shell segment runs (unwrapping env vars, `uv run`, `python -m`) and its arguments."""
    tokens = _tokens(segment)
    while tokens and (ENV_ASSIGNMENT.match(tokens[0]) or tokens[0] in {"env", "exec", "time", "timeout"}):
        if tokens[0] == "timeout" and len(tokens) > 1:
            tokens = tokens[1:]  # drop the duration as well
        tokens = tokens[1:]
    if not tokens:
        return "", []

    if os.path.basename(tokens[0]) == "uv" and "run" in tokens[1:]:
        rest = tokens[tokens.index("run") + 1 :]
        while rest and rest[0].startswith("-"):
            opt = rest.pop(0)
            if opt in UV_VALUE_OPTS and rest:
                rest.pop(0)
        tokens = rest
        if not tokens:
            return "", []

    if re.fullmatch(r"python[0-9.]*", os.path.basename(tokens[0])) and "-m" in tokens:
        i = tokens.index("-m")
        if i + 1 < len(tokens):
            return tokens[i + 1], tokens[i + 2 :]
    return os.path.basename(tokens[0]), tokens[1:]


def reason_to_ask(tool_name: str, tool_input: dict[str, object]) -> str | None:
    """Why this tool call would spend the API key, or None if it wouldn't."""
    if tool_name == "WebFetch":
        url = str(tool_input.get("url", ""))
        return "fetches from the external OpenAI API" if API_HOST in url else None
    if tool_name != "Bash":
        return None

    command = str(tool_input.get("command", ""))
    if API_HOST in command:
        return "contacts the external OpenAI API directly"
    for segment in SEGMENT_SPLIT.split(command):
        program, args = program_and_args(segment.strip())
        if program == "risky" and not HELP_FLAGS & set(args):
            return (
                "runs the real risky pipeline: the question is sent to the external OpenAI API "
                "(up to 5 calls, plus escalations)"
            )
        if program in {"pytest", "py.test"} and any(a.split("=")[0] in LIVE_FLAGS for a in args):
            return "runs live tests: the 5 case prompts in cases/ are sent to the external OpenAI API (5 pipelines)"
    return None


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0  # not our business; never block on malformed input
    reason = reason_to_ask(payload.get("tool_name", ""), payload.get("tool_input") or {})
    if reason:
        decision = {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": (
                f"External API call that costs money on the shared OpenAI key: {reason}. Approve only if intended."
            ),
        }
        print(json.dumps({"hookSpecificOutput": decision}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
