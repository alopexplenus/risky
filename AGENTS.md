# AGENTS.md

`risky` is a framework-less Python CLI. A planner, three domain specialists and a synthesizer (all LLM agents) turn a business question into a Markdown risk analysis. `SPEC.md` is the authoritative design document: update it whenever behaviour changes. The README covers setup, usage, tests, LLM limitations and AI-use disclosure; key design decisions live in SPEC §3/§3.1.

## Commands

```sh
uv sync                                   # install (Python >= 3.12)
uv run risky "question"                   # or: echo "question" | uv run risky; add -v for stderr debug trace
uv run pytest                             # offline, no API key needed
uv run pytest tests/test_orchestrator.py::test_planner_failure_falls_back_to_all_specialists
uv run ruff check . && uv run ruff format --check .
uv run mypy                               # strict on src/, relaxed for tests/
```

CI (`.github/workflows/ci.yml`) runs `uv sync --locked`, ruff check, ruff format check, mypy and pytest. Run all of them before committing.

A real run makes up to 5 OpenAI calls (plus up to `RISKY_MAX_ESCALATIONS` if escalation is enabled) against a shared, budget-limited key (`OPENAI_API_KEY` in `.env`). Don't run the real pipeline unless it's needed; the tests cover behaviour with a fake LLM. Live tests are the only ones that call the API (see "Examples workflow").

## Examples workflow

`cases/NN-name.md` holds input prompts; `examples/NN-name.md` holds the committed real outputs for them; the README's "Examples" table links each one. `tests/test_cases.py` connects the two.

1. **Add or edit a case.** Write `cases/NN-kebab-name.md` containing only the prompt: it's passed to the CLI verbatim, at most 4,000 characters. Put the intent and the expected heavier-model upgrades in the table in `cases/README.md`, never in the prompt, because it would steer the planner. `test_there_are_five_cases` asserts the count, so update it when adding or removing cases. Offline tests (`uv run pytest`) check every case automatically.
2. **Check live, without writing anything:** `RISKY_ESCALATION_MODEL=gpt-5.4 uv run pytest tests/test_cases.py --live`. It asserts each report has the four chapters.
3. **Regenerate examples:** the same command with `--write-examples`, which overwrites `examples/<case>.md`. To redo a single case, add `-k <word from its name>`, e.g. `-k employee`. Keep `RISKY_ESCALATION_MODEL=gpt-5.4` and the default budget so examples stay comparable with the README's description.
4. **Review before committing:** check the "Heavier model used for" line against `cases/README.md`, and update the README Examples table (and `cases/README.md` if the planner consistently decides differently). Don't hand-edit report content; regenerate instead. Titles come from `case_title()`; add acronyms to `ACRONYMS` there.
5. **Commit** the case, the example and the README/`cases/README.md` changes together.

Rules: live runs cost money on the shared key, so get the user's go-ahead first and prefer `-k` for single cases (a full run is 5 pipelines, about 3 minutes). Live tests must never run in CI: `tests/conftest.py` refuses `--live`/`--write-examples` when `CI` is set, and the workflow runs plain `pytest`, so don't add them there. The example renderer (`render_example`) lives in the test module and uses `Orchestrator.run_detailed()` and `build_llm()`, so changes to `RunResult` or escalation tracking need a matching update there.

## Architecture

Flow (`orchestrator.py`): planner → specialists in parallel (ThreadPoolExecutor) → synthesizer → `report.py` renders Markdown. Control flow is plain code; no LLM decides what runs. Each agent makes one call, which may be escalated once.

- **LLM boundary (`llm.py`):** agents depend only on the `LLM` protocol (`complete_json(name, system, user, schema) -> dict`). `OpenAILLM` uses the Responses API with strict JSON-schema Structured Outputs. The `name` argument is the schema name and also the key the tests' `FakeLLM` dispatches on: `planner`, `specialist_<domain>`, `synthesizer`.
- **Escalation (`EscalatingLLM` in `llm.py`):** wraps the primary model and an optional heavier one, and is always used by `analyze()` (with no fallback when `RISKY_ESCALATION_MODEL` is unset). Specialists whose subtask the planner flagged (`Subtask.heavy_model_reason`, passed as `complete_json(upgrade=...)`) start on the heavier model and are never retried; the synthesizer is never upgraded. Otherwise it retries once on `BadOutputError` or when the agent's `check` (a static method on each agent, passed as `complete_json(check=...)`) returns a problem. `APIError` is never escalated. Upgrades and retries share the budget, which is per instance, so build one per run; it is lock-protected for the parallel specialists. Without a fallback or budget, a failed check only logs a warning. Details are in SPEC §6.1.
- **Schemas (`agents/schema.py`):** build with `obj()/arr()/enum()`, which produce strict schemas (all properties required, `additionalProperties: false`). A test asserts this for every agent; OpenAI rejects non-strict schemas.
- **Parsing:** each agent has a `parse()` step that turns model JSON into dataclasses (`models.py`), normalizes bad enum values, and drops invalid domains and dangling references. Code assigns IDs (`TECH-1`, `R1`), not the model; synthesizer mitigations reference key risks by 1-based number.
- **Domains are data:** `DOMAINS` in `agents/specialist.py` drives the specialist instances, the planner's and synthesizer's domain enums, and the report titles. Adding a domain is one entry there.
- **Information isolation:** a specialist receives only the refined question and its own subtask, and only the synthesizer sees all reports. Tests check this, so keep it that way.
- **Failure policy:** 401/403/404 from the API raise `FatalAPIError`, which deliberately isn't an `LLMError`, so it bypasses every fallback and the run aborts at once. Otherwise, if the planner fails or returns no subtasks, the orchestrator uses a deterministic fallback plan that asks all specialists. A failed specialist adds a note to the report's Summary. The run fails only if all specialists fail or the synthesizer fails (`AnalysisError`, exit 1). Out-of-scope questions print a message and exit 0.
- **Mermaid:** diagrams are generated by code (`risk_mitigation_diagram`) from structured data, never written by the LLM. They're emitted only when at least one risk links to a mitigation, and labels go through `mermaid_label()`.
- **CLI contract (`cli.py`):** the argument wins over stdin. Only the report goes to stdout; logs and errors go to stderr. Exit codes: 0 ok, 1 runtime error, 2 usage error (including input over 4,000 chars). `main()` takes injectable `stdin/stdout/handler` for tests.
- **Config (`config.py`):** `ENV_VARS` is the single source for supported variables and feeds `--help`. A minimal `.env` loader never overrides variables already in the environment. When adding a variable, update `ENV_VARS`, `.env.example` and the README table.

## Repo notes

- The final report must keep exactly four chapters, in order: Summary, Key Risks, Recommended Mitigations, Open Questions (asserted in tests).
- `mystuff/` is the user's private folder (globally git-ignored), it is readable to you, but use it only if instructed. 
- Stage files by name and not wildcards.
- `.claude/settings.json` registers `scripts/guard_api_calls.py` as a PreToolUse hook. It turns commands that spend the OpenAI key (`risky …`, `pytest --live/--write-examples`, anything hitting `api.openai.com`) into a permission prompt. Don't work around it (for example by calling the API from an ad-hoc Python snippet); ask the user instead. When adding a new way to call the API, extend the script and `tests/test_guard_api_calls.py`.
- The session's GitHub token lacks `workflow` scope. Pushes that touch `.github/workflows/` must be done by the user.
