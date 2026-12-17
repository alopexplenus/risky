# risky: Multi-Agent Risk Analysis Assistant

`risky` is a framework-less Python CLI. A planner, three domain specialists and a synthesizer work together to turn a business question into a structured risk analysis with four chapters: Summary, Key Risks, Recommended Mitigations, Open Questions. It includes a Mermaid risk → mitigation diagram.

See [`SPEC.md`](SPEC.md) for the full specification and [Examples](#examples) for real outputs.

## Agent constellation

```mermaid
flowchart LR
    U([User question]) --> P[Planner]
    P -- "subtask: technical" --> T[Technical specialist]
    P -- "subtask: security" --> S[Security & Compliance specialist]
    P -- "subtask: adoption" --> A[Adoption & Change specialist]
    T -- risks + open questions --> Y[Synthesizer]
    S -- risks + open questions --> Y
    A -- risks + open questions --> Y
    Y --> R[[Renderer: Markdown + Mermaid]]
    R --> O([stdout])

    classDef agent fill:#e7f1ff,stroke:#1c64c4,color:#000
    class P,T,S,A,Y agent
```

```mermaid
sequenceDiagram
    participant CLI
    participant O as Orchestrator (code)
    participant P as Planner
    participant Sp as Specialists ×3
    participant Sy as Synthesizer
    CLI->>O: question
    O->>P: question
    P-->>O: plan (in_scope, refined question, subtasks)
    par one thread per subtask
        O->>Sp: refined question + own subtask only
        Sp-->>O: risks, mitigations, open questions
    end
    O->>Sy: refined question + all specialist reports
    Sy-->>O: merged key risks, mitigations, conflicts resolved
    O-->>CLI: Markdown report (stdout)
```

## Setup

You need [uv](https://docs.astral.sh/uv/) and an OpenAI API key.

```sh
uv sync
cp .env.example .env   # then set OPENAI_API_KEY; .env is git-ignored
```

Configuration is read from environment variables. A `.env` file in the working directory is loaded too, but variables already set in the environment take precedence. `.env.example` lists them all; `uv run risky --help` shows the same list.

| Variable | Default | Purpose |
|---|---|---|
| `OPENAI_API_KEY` | (required) | OpenAI API key |
| `RISKY_MODEL` | `gpt-5.4-mini` | Model used by all agents |
| `RISKY_TIMEOUT` | `90` | Per-request timeout in seconds |
| `RISKY_ESCALATION_MODEL` | (unset: escalation off) | Heavier model. Used from the start for specialist subtasks the planner flags as sensitive or controversial, and to retry a call once when the primary model's output is unusable or fails the agent's quality check |
| `RISKY_MAX_ESCALATIONS` | `2` | Maximum heavier-model calls per run (upgrades and retries combined) |

## Usage

```sh
uv run risky "We want to introduce an internal AI assistant for document review. What are the risks?"
echo "What are the risks of moving our CI to self-hosted runners?" | uv run risky
uv run risky --verbose "..." 2> trace.log > report.md
```

- **stdout:** only the report.
- **stderr:** warnings and errors. With `--verbose` it also shows the plan, each specialist's findings with their own diagram, token usage per call, and the synthesizer's merge/conflict decisions.
- **Exit codes:** `0` OK (or the question was out of scope), `1` runtime error, `2` usage error (empty or over 4,000 characters).

A run makes at most 5 calls to the primary model and takes about 30 s. With the default model it uses about 10k tokens. With escalation enabled, up to `RISKY_MAX_ESCALATIONS` calls may additionally go to the heavier model; each one is logged to stderr with its reason (see SPEC §6.1).

## Running in Codespaces

The repository's dev container (`.devcontainer/devcontainer.json`) sets up the codespace automatically. It uses a Python 3.12 image, the same version as CI, and runs `pipx install uv && uv sync` once when the codespace is created.

1. **Store the API key as a personal Codespaces secret.** `.env` is git-ignored and never reaches the codespace.
   - In your **account** settings, go to **Settings → Codespaces → Secrets → New secret** (github.com/settings/codespaces). Don't use the repository's settings.
   - Name: `OPENAI_API_KEY`. Repository access: this repository only.
   - Optionally add `RISKY_ESCALATION_MODEL` (e.g. `gpt-5.4`) the same way, or `export` it in the terminal.
2. **Create the codespace:** **Code → Codespaces → Create codespace on main**, and wait for the setup command to finish.
3. **Run** as usual: `uv run pytest`, `uv run risky "…"`.

**Who can use the key:** a *personal* secret is injected only into codespaces **you** create, and only for the repositories you selected. Other people's codespaces, forks and CI never receive it. A *repository* Codespaces secret (repo **Settings → Secrets and variables → Codespaces**) would be available to everyone who creates a codespace on the repo, so don't use one for the shared key.

What a personal secret does *not* protect against:
- Code you run in your codespace can read the key, so only run code you trust.
- Sharing a running codespace (e.g. Live Share) shares its environment.
- Commands like `env` print the key into the terminal; `risky` itself never prints it.

**Other notes:**
- If you add or change the secret while a codespace is running, restart the codespace to pick it up.
- Codespace compute time counts against your GitHub quota, separately from the OpenAI cost. Stop the codespace when you're done.
- Claude Code inside a codespace also gets the API-key guard hook (`.claude/settings.json`). It only needs `python3`; start Claude in the repository root (`/workspaces/<repo>`).

## Examples

Real outputs for the five inputs in [`cases/`](cases/). Runs used `gpt-5.4-mini` with escalation to `gpt-5.4`, capped at 2 calls per run. Each example shows the input, which calls used the heavier model and why, the report with its risk → mitigation diagram, and, collapsed, the plan and each specialist's findings with their own diagrams.

| Example | Situation | Heavier model used for |
|---|---|---|
| [Document review assistant](examples/01-document-review-assistant.md) | The reference question: an internal AI assistant for document review | none |
| [Self-hosted CI runners](examples/02-self-hosted-ci-runners.md) | Moving CI from GitHub-hosted runners to Kubernetes | none |
| [Employee activity monitoring](examples/03-employee-activity-monitoring.md) | AI "focus" scores for remote staff in Germany; works council, internal conflict | security, adoption |
| [Patient triage chatbot](examples/04-patient-triage-chatbot.md) | Symptom triage with health-record access on a US-hosted LLM | security |
| [AI-assisted redundancy selection](examples/05-ai-assisted-redundancy-selection.md) | Ranking employees for layoffs, explicitly flagged as controversial | security, adoption |

### Live runs (local only, not in CI)

Both commands call the real OpenAI API with the key from `.env` and cost money (a full run of the five cases takes about 3 minutes).

```sh
# Run the five cases against the real API and check each report's structure; writes nothing
RISKY_ESCALATION_MODEL=gpt-5.4 uv run pytest tests/test_cases.py --live

# Same, and (re)write examples/NN-*.md from the results, for review and commit
RISKY_ESCALATION_MODEL=gpt-5.4 uv run pytest tests/test_cases.py --write-examples
```

Without `RISKY_ESCALATION_MODEL`, everything runs on the primary model and the "heavier model" column above won't be reproduced.

**Live tests are deliberately not part of CI.** The workflow runs plain `uv run pytest`, which skips them; CI has no API key and must not spend the shared budget. Answers also differ from run to run, so a live run is a manual check rather than a reliable gate. As a safeguard, `tests/conftest.py` refuses `--live` and `--write-examples` when the `CI` environment variable is set (GitHub Actions sets it).

## Tests

```sh
uv run pytest
uv run ruff check . && uv run ruff format --check .   # lint + formatting
uv run mypy                                          # strict type checking (src), relaxed for tests
```

GitHub Actions (`.github/workflows/ci.yml`) runs all of these on every push to `main` and on pull requests. CI never runs the live tests (see [Live runs](#live-runs-local-only-not-in-ci)).

The tests run without network access or an API key. A scripted fake LLM stands in for the model. They cover the CLI contract, the order of the report chapters, specialist isolation, all degraded paths (planner failure, specialist failure, out-of-scope question, bad references), Mermaid sanitization, and a check that every agent's JSON schema meets the strict Structured Outputs rules.


## LLM limitations and how they are handled

| Limitation | Handling |
|---|---|
| Malformed or off-schema output | Strict Structured Outputs, plus validation and normalization at parse time; optional one-time escalation to a heavier model |
| Plausible but empty or inconsistent output | Deterministic per-agent quality checks (e.g. no risks, dangling references) trigger escalation when enabled |
| Hallucinated or generic risks | Specialists must be specific to the initiative and record assumptions as open questions; the synthesizer must stay grounded in the findings |
| Inconsistent assessments across agents | One synthesis step with an explicit "prefer the cautious view, log the decision" rule |
| Prompt injection via the question | Question wrapped in delimiters and treated as data in every system prompt (mitigated, not guaranteed) |
| Transient API errors and cost | SDK retries (2, with backoff), per-request timeout, input length cap, fixed number of calls, capped escalations |
| Non-determinism | Accepted. Tests assert structure and behaviour, not wording |
