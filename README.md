# risky: Multi-Agent Risk Analysis Assistant

`risky` is a framework-less Python CLI. A planner, three domain specialists and a synthesizer work together to turn a business question into a structured risk analysis with four chapters: Summary, Key Risks, Recommended Mitigations, Open Questions. It includes a Mermaid risk → mitigation diagram.

See [`SPEC.md`](SPEC.md) for the full specification and [`examples/document-review.md`](examples/document-review.md) for a real output.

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

## Tests

```sh
uv run pytest
uv run ruff check . && uv run ruff format --check .   # lint + formatting
uv run mypy                                          # strict type checking (src), relaxed for tests
```

GitHub Actions (`.github/workflows/ci.yml`) runs all of these on every push to `main` and on pull requests.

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
