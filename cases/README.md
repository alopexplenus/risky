# Cases

Input prompts for example runs. Each `NN-name.md` file is passed to `risky` verbatim, exactly as a user would pipe it in. A live run writes the result to `examples/NN-name.md` (see the README, section "Examples").

Expectations are kept here rather than in the prompts, so they don't steer the planner:

| Case | Intent | Expected heavier-model upgrade (with `RISKY_ESCALATION_MODEL` set) |
|---|---|---|
| `01-document-review-assistant` | The task's reference question; short, generic | none |
| `02-self-hosted-ci-runners` | Neutral, mostly technical, with concrete context | none |
| `03-employee-activity-monitoring` | Employee surveillance, works council, internal conflict | adoption and security |
| `04-patient-triage-chatbot` | Health data, patient safety, third-country transfer | security (technical possible) |
| `05-ai-assisted-redundancy-selection` | Explicitly flagged as controversial; layoffs decided with AI help | security and adoption |

Upgrades are the planner's judgement, so actual runs can differ. With the default budget (`RISKY_MAX_ESCALATIONS=2`), at most two calls per run go to the heavier model.
