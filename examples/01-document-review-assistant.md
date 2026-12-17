# Example: Document review assistant

Input: [`cases/01-document-review-assistant.md`](../cases/01-document-review-assistant.md)

> We want to introduce an internal AI assistant for document review. What are the main technical, security, and adoption risks we should consider?

- **Model:** `gpt-5.4-mini` · **escalation:** `gpt-5.4` (max 2/run) · **generated:** 2026-12-17
- **Heavier model used for:** none

---

## Summary

Overall risk is high: the biggest concerns are incorrect or ungrounded document review outputs, accidental exposure of sensitive or unauthorized content, and low reviewer trust if the tool does not fit the current workflow. A cautious rollout should prioritize retrieval/citation quality, access controls and data handling, then pilot the assistant in narrow use cases with clear human override rules.

## Key Risks

- **R1. Ungrounded or wrong review output** (critical; Technical, Adoption & Change Management): The assistant may retrieve the wrong context, miss relevant clauses in long or multi-file documents, or hallucinate findings, leading to incorrect review decisions.
- **R2. Unauthorized document exposure** (critical; Security & Compliance): If retrieval permissions are imperfect, the assistant could surface documents or excerpts that a user should not be able to see.
- **R3. Sensitive data leakage** (high; Security & Compliance): Prompts, outputs, logs, or vendor processing may expose confidential, regulated, or personal data beyond intended controls.
- **R4. Weak audit and compliance traceability** (medium; Security & Compliance, Technical): Insufficient records of prompts, retrieved documents, model versions, and decisions can hinder investigations, legal holds, and compliance evidence.
- **R5. Poor workflow fit and trust** (medium; Adoption & Change Management, Technical): If the assistant adds friction, behaves inconsistently, or is overused without validation rules, reviewers may bypass it or rely on it too much.

## Recommended Mitigations

- Require cited evidence and confidence thresholds, and route low-confidence or incomplete cases to human review. _(addresses R1)_
- Validate ingestion, chunking, and retrieval with gold-standard test sets before launch. _(addresses R1)_
- Enforce source-system authorization checks at retrieval time and test role- and record-level boundaries. _(addresses R2)_
- Minimize and redact prompts, outputs, and logs, with short retention and restricted access. _(addresses R3)_
- Contractually and technically prevent vendor training or reuse of company data. _(addresses R3)_
- Implement immutable audit logs for prompts, retrieved documents, permissions, model version, and outputs. _(addresses R4)_

_Risk → mitigation map (node colour = severity)_

```mermaid
flowchart LR
    R1["R1: Ungrounded or wrong review output"]:::critical
    R2["R2: Unauthorized document exposure"]:::critical
    R3["R3: Sensitive data leakage"]:::high
    R4["R4: Weak audit and compliance traceability"]:::medium
    R5["R5: Poor workflow fit and trust"]:::medium
    M1("Require cited evidence and confidence thresholds, and route low-confi…")
    R1 --> M1
    M2("Validate ingestion, chunking, and retrieval with gold-standard test s…")
    R1 --> M2
    M3("Enforce source-system authorization checks at retrieval time and test…")
    R2 --> M3
    M4("Minimize and redact prompts, outputs, and logs, with short retention…")
    R3 --> M4
    M5("Contractually and technically prevent vendor training or reuse of com…")
    R3 --> M5
    M6("Implement immutable audit logs for prompts, retrieved documents, perm…")
    R4 --> M6
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
    classDef medium fill:#fff3cd,stroke:#b8860b,color:#000
```

## Open Questions

- Which document types, repositories, and access models will be in scope for the first rollout?
- What accuracy thresholds and false-positive/false-negative tradeoffs are acceptable for the review workflow?
- Will the deployment be self-hosted, private tenant, or external vendor, and what are the exact data retention and reuse terms?
- What audit evidence and retention periods are required by policy, contracts, and applicable regulations?
- Which review tasks should be supported first, and what human validation rules will apply to high-risk cases?

---

<details>
<summary>Plan and specialist outputs</summary>

### Plan

Refined question: The organization is planning to introduce an internal AI assistant for document review. The goal is to understand the main technical, security, and adoption risks before rollout.

- **Technical:** Assess the technical risks of an internal AI assistant for document review, including document ingestion and retrieval quality, accuracy and hallucination risk, context-window limitations, integration with existing document systems, scalability/performance, failure modes, monitoring, and cost predictability. Focus on where the assistant may misread, omit, or overstate findings in review workflows.
- **Security & Compliance:** Assess security and compliance risks for using an internal AI assistant on documents, including data access controls, confidentiality of sensitive documents, prompt/data leakage, tenant and permission boundaries, logging and retention, vendor/model training on company data, auditability, and any regulatory obligations that may apply to internal document handling.
- **Adoption & Change Management:** Assess adoption and organisational risks for introducing the AI assistant into document review workflows, including user trust, change management, training needs, workflow fit, overreliance or misuse, stakeholder buy-in, how reviewers will validate outputs, and how to measure value without disrupting existing review practices.

### Technical specialist

- **TECH-1 Retrieval misses or returns the wrong document context** (likelihood high, impact high): If ingestion, chunking, metadata mapping, or search indexing are imperfect, the assistant may review partial, stale, or unrelated passages and miss key clauses or overstate findings from the wrong source material.
- **TECH-2 Hallucinated or overstated review findings** (likelihood high, impact high): The assistant may confidently infer issues that are not present in the document, or phrase weak signals as definitive findings, which is especially risky in review workflows where omission and false positives both matter.
- **TECH-3 Context-window and multi-document limitations** (likelihood medium, impact high): Long documents, appendices, and cross-referenced document sets may exceed the model's usable context, causing it to drop earlier evidence, miss exceptions, or fail to reconcile conflicting sections.
- **TECH-4 Integration and performance bottlenecks in document workflows** (likelihood medium, impact medium): Connecting to existing repositories, permissions models, and review tools can introduce latency, sync delays, duplicate versions, or availability issues that slow reviewers and create inconsistent results across systems.

_Technical: risk → mitigation map_

```mermaid
flowchart LR
    TECH_1["TECH-1: Retrieval misses or returns the wrong document context"]:::critical
    TECH_2["TECH-2: Hallucinated or overstated review findings"]:::critical
    TECH_3["TECH-3: Context-window and multi-document limitations"]:::high
    TECH_4["TECH-4: Integration and performance bottlenecks in document workflows"]:::medium
    M1("Define and test an ingestion pipeline with document-type-specific par…")
    TECH_1 --> M1
    M2("Use retrieval quality evaluation with gold-standard document sets, an…")
    TECH_1 --> M2
    M3("Constrain outputs to quoted evidence and structured findings with exp…")
    TECH_2 --> M3
    M4("Require human review for high-impact conclusions and measure precisio…")
    TECH_2 --> M4
    M5("Use hierarchical summarization and section-by-section review with exp…")
    TECH_3 --> M5
    M6("Set hard limits and fallbacks for oversized document bundles, includi…")
    TECH_3 --> M6
    M7("Validate end-to-end sync, version control, and permission propagation…")
    TECH_4 --> M7
    M8("Load-test typical and peak review volumes, and define retries, cachin…")
    TECH_4 --> M8
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
    classDef medium fill:#fff3cd,stroke:#b8860b,color:#000
```

Open questions:
- What document systems, formats, and volumes will the assistant need to ingest, and how often do documents change after initial upload?
- Will the assistant be expected to review single documents only, or bundles of related files that may exceed the model context window?
- What accuracy targets are required for this workflow, and what is the acceptable rate of false positives versus false negatives?
- How will source citations, versioning, and reviewer overrides be stored so we can measure retrieval quality and model drift over time?
- What throughput, latency, and concurrency targets must the system meet at launch and at expected peak usage?
- Will there be a fallback/manual review path when retrieval confidence is low or the model cannot produce a fully grounded answer?

### Security & Compliance specialist

- **SEC-1 Over-broad document access through the AI assistant** (likelihood high, impact high): If the assistant can retrieve documents beyond a user’s existing permissions, it may expose confidential files, regulated records, or cross-team information to unauthorized employees.
- **SEC-2 Sensitive content leakage via prompts, outputs, and logs** (likelihood high, impact high): Users may paste confidential or personal data into prompts, and the assistant may echo sensitive excerpts in responses or store them in conversation logs, telemetry, or support tools.
- **SEC-3 Vendor or model reuse of company documents** (likelihood medium, impact high): If an external AI provider can use submitted documents, prompts, or outputs for training, fine-tuning, or service improvement, company confidential information could be retained outside organizational control.
- **SEC-4 Insufficient auditability for document access and AI decisions** (likelihood medium, impact medium): Without detailed records of who asked what, which documents were retrieved, and what the assistant returned, the organization may not be able to investigate misuse, demonstrate compliance, or support legal/records obligations.

_Security & Compliance: risk → mitigation map_

```mermaid
flowchart LR
    SEC_1["SEC-1: Over-broad document access through the AI assistant"]:::critical
    SEC_2["SEC-2: Sensitive content leakage via prompts, outputs, and logs"]:::critical
    SEC_3["SEC-3: Vendor or model reuse of company documents"]:::high
    SEC_4["SEC-4: Insufficient auditability for document access and AI decisions"]:::medium
    M1("Enforce source-system authorization checks at retrieval time so the a…")
    SEC_1 --> M1
    M2("Test permission boundaries with role-based and record-level access ca…")
    SEC_1 --> M2
    M3("Classify what data may be entered, block or redact highly sensitive c…")
    SEC_2 --> M3
    M4("Minimize and protect logs by default: redact content, restrict access…")
    SEC_2 --> M4
    M5("Contractually prohibit training or reuse on company data, and confirm…")
    SEC_3 --> M5
    M6("Review the provider’s data-processing terms, subprocessor list, resid…")
    SEC_3 --> M6
    M7("Log access events, retrieved document IDs, permission decisions, mode…")
    SEC_4 --> M7
    M8("Define review and export procedures for audits, legal holds, and inci…")
    SEC_4 --> M8
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
    classDef medium fill:#fff3cd,stroke:#b8860b,color:#000
```

Open questions:
- Which document repositories and identity systems will the assistant integrate with, and do they support record-level authorization checks at retrieval time?
- What categories of data will the assistant process (e.g., HR, legal, client confidential, personal data, trade secrets), and are any categories prohibited?
- Will the solution be hosted by an external vendor, self-hosted, or in a private tenant, and what are the exact data-processing, retention, and training terms?
- What logging, monitoring, and retention periods are required by company policy, contractual obligations, and applicable laws such as GDPR or sector-specific rules?
- Does the rollout involve EU personal data or other regulated data subjects, and has a DPIA/AI risk assessment been performed or been deemed necessary?
- What audit evidence will be needed for internal compliance, customer commitments, or regulator inquiries (e.g., access logs, transcript retention, deletion proofs)?

### Adoption & Change Management specialist

- **ADOPT-1 Low trust in AI review suggestions** (likelihood high, impact high): Reviewers may not rely on the assistant if it produces inconsistent annotations, unclear rationale, or occasional obvious misses in document review, especially in high-stakes cases.
- **ADOPT-2 Workflow friction and poor fit with current review process** (likelihood high, impact high): If the assistant does not match how reviewers already triage, annotate, escalate, and sign off documents, it may slow work down and be bypassed or used inconsistently.
- **ADOPT-3 Overreliance or unstructured use by reviewers** (likelihood medium, impact high): Reviewers may accept AI output too readily for routine cases or use it inconsistently without clear validation rules, creating uneven review quality and a false sense of coverage.
- **ADOPT-4 Weak stakeholder buy-in and unclear value measurement** (likelihood medium, impact medium): If leaders, team leads, and reviewers do not agree on success criteria, the rollout may be seen as an extra layer of work rather than a productivity or quality improvement.

_Adoption & Change Management: risk → mitigation map_

```mermaid
flowchart LR
    ADOPT_1["ADOPT-1: Low trust in AI review suggestions"]:::critical
    ADOPT_2["ADOPT-2: Workflow friction and poor fit with current review process"]:::critical
    ADOPT_3["ADOPT-3: Overreliance or unstructured use by reviewers"]:::high
    ADOPT_4["ADOPT-4: Weak stakeholder buy-in and unclear value measurement"]:::medium
    M1("Make outputs explainable at the point of use, with cited source passa…")
    ADOPT_1 --> M1
    M2("Start with narrow, low-risk review tasks and publish early accuracy a…")
    ADOPT_1 --> M2
    M3("Map the current review workflow and design the assistant to support e…")
    ADOPT_2 --> M3
    M4("Pilot with a small reviewer group and measure time-to-review, rework,…")
    ADOPT_2 --> M4
    M5("Define when AI output is advisory versus mandatory to verify, and req…")
    ADOPT_3 --> M5
    M6("Provide simple validation checklists and escalation rules so reviewer…")
    ADOPT_3 --> M6
    M7("Agree upfront on a small set of value measures, such as review time,…")
    ADOPT_4 --> M7
    M8("Use a phased rollout with visible feedback loops from pilots so stake…")
    ADOPT_4 --> M8
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
    classDef medium fill:#fff3cd,stroke:#b8860b,color:#000
```

Open questions:
- What specific document review tasks will the assistant support first, and which tasks are out of scope for the initial rollout?
- How experienced are the reviewers, and how much training time can they realistically absorb without disrupting current throughput?
- What is the current review workflow, including handoffs, approvals, and escalation points, and where would the AI assistant sit in that flow?
- What rules will determine when reviewers must validate, override, or escalate AI outputs, especially for high-risk documents?
- Who are the key stakeholder groups that must approve or champion the rollout, and what concerns do they already have?
- What baseline metrics are currently tracked so value can be measured without adding significant process burden?

### Synthesizer: overlaps and conflicts resolved

- Technical findings on retrieval misses, context-window limits, and hallucinations were merged into one higher-severity risk because they all lead to ungrounded or incorrect review output.
- Security findings on prompt/log leakage and vendor reuse were separated from access-control risk because they have different failure modes and mitigations, but both remain high-priority.
- Adoption concerns about low trust, overreliance, and workflow friction were merged into one risk because they stem from the same underlying issue: poor fit and inconsistent human use.
- Where likelihood and impact varied across specialists, the more cautious assessment was chosen for rollout planning.

</details>
