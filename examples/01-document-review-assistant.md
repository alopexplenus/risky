# Example: Document review assistant

Input: [`cases/01-document-review-assistant.md`](../cases/01-document-review-assistant.md)

> We want to introduce an internal AI assistant for document review. What are the main technical, security, and adoption risks we should consider?

- **Model:** `gpt-5.4-mini` · **escalation:** `gpt-5.4` (max 2/run) · **generated:** 2026-12-17
- **Heavier model used for:** none

---

## Summary

Overall risk is high: the biggest threats are exposing sensitive internal content and producing incorrect or ungrounded review output that users may trust. The most important priorities before launch are to lock down access controls and prompt-injection defenses, then prove retrieval/grounding quality on representative documents with citations and human review. Adoption will depend on fitting the assistant into a clear workflow with explicit accountability, training, and measurable value.

## Key Risks

- **R1. Sensitive content exposure** (high; Security & Compliance): The assistant could reveal confidential documents or snippets to users who should not see them, especially if permissions are inherited loosely or malicious document text tries to override instructions. This is a direct confidentiality risk for HR, legal, financial, and client materials.
- **R2. Weak governance and auditability** (high; Security & Compliance): If logging, retention, vendor terms, or privacy controls are not designed up front, the organization may create unnecessary exposure and fail policy or regulatory obligations. This includes poor audit trails, unclear data-processing terms, and unsupported handling of personal or regulated records.
- **R3. Ungrounded or incorrect review findings** (high; Technical): Retrieval failures, stale ingestion, hallucinations, and domain-specific misreads can cause the assistant to review the wrong evidence or invent plausible but unsupported findings. In document review, that can lead to missed issues, false alarms, and low-quality recommendations.
- **R4. Workflow fit and accountability gaps** (high; Adoption & Change Management): If the assistant is inserted at the wrong step or ownership is unclear, it can create duplicate work, slow approvals, or confusion over who is responsible for final decisions. This can undermine both compliance and operational effectiveness.
- **R5. Low trust and weak change management** (high; Adoption & Change Management): Reviewers may ignore the assistant or over-check every output if it is inconsistent, opaque, or poorly explained. Without role-based training and visible value, adoption will likely be uneven and productivity gains limited.
- **R6. Latency and cost may scale poorly** (medium; Technical): Long documents, OCR, multiple retrieval calls, and citation generation can make the assistant slow or expensive under real workloads. Outages or degraded dependencies could also interrupt review processes.

## Recommended Mitigations

- Enforce least-privilege, document-level authorization at query time and run red-team tests for permission leakage before launch and after access-model changes. _(addresses R1)_
- Treat document text as untrusted input by filtering instructions, sanitizing hostile content, and testing prompt-injection scenarios on representative documents. _(addresses R1)_
- Minimize and protect logs, define retention/deletion rules, centralize audit trails, and complete privacy/vendor reviews before any production data is sent to third parties. _(addresses R2)_
- Build a gold-set evaluation for retrieval and grounding, requiring citations or quotes for substantive claims and abstention when evidence is insufficient. _(addresses R3)_
- Implement ingestion validation and version-lineage controls so the assistant only indexes complete, current, and authoritative documents. _(addresses R3)_
- Place the assistant at one clearly defined workflow step, update SOPs, and state explicitly that humans retain final decision accountability. _(addresses R4, R5)_
- Pilot the tool on one narrow document class, with role-based training and feedback loops to build trust and refine usage. _(addresses R4, R5)_
- Set size, context, and cost budgets, add caching and fallback modes, and monitor latency and per-document cost during pilot and rollout. _(addresses R6)_

_Risk → mitigation map (node colour = severity)_

```mermaid
flowchart LR
    R1["R1: Sensitive content exposure"]:::high
    R2["R2: Weak governance and auditability"]:::high
    R3["R3: Ungrounded or incorrect review findings"]:::high
    R4["R4: Workflow fit and accountability gaps"]:::high
    R5["R5: Low trust and weak change management"]:::high
    R6["R6: Latency and cost may scale poorly"]:::medium
    M1("Enforce least-privilege, document-level authorization at query time a…")
    R1 --> M1
    M2("Treat document text as untrusted input by filtering instructions, san…")
    R1 --> M2
    M3("Minimize and protect logs, define retention/deletion rules, centraliz…")
    R2 --> M3
    M4("Build a gold-set evaluation for retrieval and grounding, requiring ci…")
    R3 --> M4
    M5("Implement ingestion validation and version-lineage controls so the as…")
    R3 --> M5
    M6("Place the assistant at one clearly defined workflow step, update SOPs…")
    R4 --> M6
    R5 --> M6
    M7("Pilot the tool on one narrow document class, with role-based training…")
    R4 --> M7
    R5 --> M7
    M8("Set size, context, and cost budgets, add caching and fallback modes,…")
    R6 --> M8
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
    classDef medium fill:#fff3cd,stroke:#b8860b,color:#000
```

## Open Questions

- Which document types and sensitivity classes are in scope first, and which source system is authoritative for each?
- What citation standard is required for user verification: page anchors, paragraph anchors, exact quotes, or line/section references?
- Which document classes are highest risk, and what accuracy threshold triggers mandatory human review?
- Will a third-party model or managed AI platform be used, and where will prompts, embeddings, logs, and outputs be processed and retained?
- What fallback behavior is acceptable when retrieval confidence is low or the model cannot support a claim?
- What are the expected scale and performance requirements: corpus size, average document length, concurrent users, and peak daily volume?

---

<details>
<summary>Plan and specialist outputs</summary>

### Plan

Refined question: The organization wants to introduce an internal AI assistant to support document review. The goal is to identify the main risks across technical, security, and adoption dimensions before implementation.

- **Technical:** Assess the document-review assistant’s architecture and integration risks, including document ingestion, retrieval quality, citation/grounding, model hallucinations, accuracy on domain-specific content, scalability, latency, uptime, fallback behavior, monitoring, and cost control. Identify failure modes specific to reviewing internal documents and how quality should be measured.
- **Security & Compliance:** Assess data protection and access-control risks for an internal document-review assistant, including confidential document exposure, permission inheritance, prompt injection from documents, logging and retention, vendor/data-processing terms, auditability, segregation of duties, and any regulatory or policy obligations relevant to handling internal business documents.
- **Adoption & Change Management:** Assess user trust and workflow-fit risks for introducing the assistant into document review, including how reviewers will validate outputs, where it fits in existing approval processes, training needs, stakeholder buy-in, change management, accountability, and how to measure whether it actually improves review speed or quality.

### Technical specialist

- **TECH-1 Retrieval misses or surfaces the wrong document context** (likelihood high, impact high): If ingestion, chunking, metadata, or search ranking are weak, the assistant may review the wrong section or omit key clauses, leading to incorrect summaries or missed issues in internal documents. This is especially risky for long, versioned, or highly similar files where the relevant evidence is easy to disambiguate only with strong metadata and citations.
- **TECH-2 Hallucinated or weakly grounded review findings** (likelihood high, impact high): The model may invent findings, overstate confidence, or connect unrelated evidence when the retrieved context is incomplete or ambiguous. In document review this can create false positives, false negatives, or unsupported recommendations that look plausible but are not traceable to the source text.
- **TECH-3 Poor accuracy on domain-specific and document-type-specific content** (likelihood medium, impact high): A general-purpose model may misread legal, finance, technical, or policy language, especially where definitions, exceptions, tables, or cross-references matter. Internal documents often rely on organization-specific terminology and template conventions, so the assistant may miss material issues unless tuned and evaluated on those formats.
- **TECH-4 Ingestion and versioning failures create stale or incomplete evidence** (likelihood medium, impact high): If the pipeline does not correctly parse PDFs, scanned documents, tables, comments, tracked changes, or attachments, the assistant may review partial content only. Version drift is a common failure mode for internal documents, where the model can cite an outdated draft or ignore the final approved version.
- **TECH-5 Unbounded latency, uptime, and cost under real usage patterns** (likelihood medium, impact medium): Document review workloads can be large and bursty, with long-context prompts, multiple retrieval calls, OCR, and citation generation increasing latency and token spend. Without controls, the assistant may become slow or expensive on long documents, while outages or degraded dependencies can interrupt review workflows.

_Technical: risk → mitigation map_

```mermaid
flowchart LR
    TECH_1["TECH-1: Retrieval misses or surfaces the wrong document context"]:::critical
    TECH_2["TECH-2: Hallucinated or weakly grounded review findings"]:::critical
    TECH_3["TECH-3: Poor accuracy on domain-specific and document-type-specific c…"]:::high
    TECH_4["TECH-4: Ingestion and versioning failures create stale or incomplete…"]:::high
    TECH_5["TECH-5: Unbounded latency, uptime, and cost under real usage patterns"]:::medium
    M1("Use document-level and section-level metadata (owner, version, date,…")
    TECH_1 --> M1
    M2("Evaluate retrieval with gold sets of document queries and measure rec…")
    TECH_1 --> M2
    M3("Preserve stable document IDs and page/section anchors so every answer…")
    TECH_1 --> M3
    M4("Require all substantive claims to be backed by quoted or paraphrased…")
    TECH_2 --> M4
    M5("Add refusal behavior when evidence is insufficient, with an explicit…")
    TECH_2 --> M5
    M6("Test groundedness with human-labeled samples and track unsupported-cl…")
    TECH_2 --> M6
    M7("Build a domain-specific evaluation set covering the most common docum…")
    TECH_3 --> M7
    M8("Use prompt templates and, where needed, specialized extraction/rules…")
    TECH_3 --> M8
    M9("Route high-risk document classes to stricter workflows or human revie…")
    TECH_3 --> M9
    M10("Implement content validation on ingestion: page counts, OCR quality c…")
    TECH_4 --> M10
    M11("Maintain version lineage and effective-date metadata, and exclude sup…")
    TECH_4 --> M11
    M12("Monitor ingestion error rates and run periodic reconciliation between…")
    TECH_4 --> M12
    M13("Set explicit budgets for document size, retrieval depth, and maximum…")
    TECH_5 --> M13
    M14("Add caching for embeddings, retrieval results, and repeated queries;…")
    TECH_5 --> M14
    M15("Design fallback modes such as partial-answer, queued processing, or h…")
    TECH_5 --> M15
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
    classDef medium fill:#fff3cd,stroke:#b8860b,color:#000
```

Open questions:
- What document types must be supported first (PDFs, Office files, scanned images, emails, spreadsheets, contracts, policies), and what share are scanned or image-based?
- Where will the corpus live and how is version control handled today (DMS, SharePoint, file shares, e-mail archives), including which source is authoritative?
- What citation standard is required: page-level, paragraph-level, exact quotes, or line/section anchors, and how will users verify answers?
- What are the highest-risk domains or document classes for this assistant, and what accuracy threshold is acceptable before human review is required?
- What scale is expected: number of documents, average length, concurrent users, and peak daily review volume?
- What fallback behavior is acceptable when retrieval confidence is low or the model cannot support a claim: abstain, escalate, or provide a partial answer?
- How will success be measured before launch: retrieval recall, groundedness, reviewer agreement, time saved, false-negative rate, and cost per reviewed document?
- Are there constraints on model hosting or data residency that affect architecture choices, caching, logging, or third-party dependencies?

### Security & Compliance specialist

- **SEC-1 Unauthorized exposure of confidential documents through retrieval or chat responses** (likelihood high, impact high): An internal assistant that can search and summarize documents may surface content to users who would not normally have access, especially if it inherits broad repository permissions or uses imperfect document-level filtering. This creates a direct confidentiality risk for sensitive business, HR, legal, financial, or client materials.
- **SEC-2 Prompt injection and malicious content embedded in documents** (likelihood high, impact high): If the assistant reads internal documents, attackers or careless authors can embed instructions that override system prompts, exfiltrate nearby context, or steer the model to reveal restricted information. This is especially relevant when the assistant summarizes or answers questions using untrusted document text.
- **SEC-3 Insufficient logging, retention controls, and auditability** (likelihood medium, impact high): Document review assistants often generate prompts, retrieved snippets, outputs, and user metadata that may contain sensitive information. If logs are over-retained, copied to non-approved systems, or incomplete, the organization may create unnecessary exposure while also lacking evidence for investigations, access reviews, and compliance checks.
- **SEC-4 Vendor and data-processing terms may not support internal document handling** (likelihood medium, impact high): If a third-party AI service is used, internal documents and prompts may be processed outside the organization’s intended control boundaries. Weak contractual terms can create risks around secondary use of data, cross-border transfers, subprocessors, breach notification, and inability to delete or restrict training on customer data.
- **SEC-5 Misalignment with internal policies and regulatory obligations for document handling** (likelihood medium, impact high): An AI assistant used for internal business documents may process personal data, employee information, client data, trade secrets, or regulated records, triggering obligations under GDPR and internal records/privacy policies. If the organization cannot explain lawful basis, data minimization, purpose limitation, and automated-processing safeguards, deployment may violate policy or regulatory expectations.

_Security & Compliance: risk → mitigation map_

```mermaid
flowchart LR
    SEC_1["SEC-1: Unauthorized exposure of confidential documents through retrie…"]:::critical
    SEC_2["SEC-2: Prompt injection and malicious content embedded in documents"]:::critical
    SEC_3["SEC-3: Insufficient logging, retention controls, and auditability"]:::high
    SEC_4["SEC-4: Vendor and data-processing terms may not support internal docu…"]:::high
    SEC_5["SEC-5: Misalignment with internal policies and regulatory obligations…"]:::high
    M1("Enforce strict document- and field-level access controls at query tim…")
    SEC_1 --> M1
    M2("Map the assistant’s authorization model to existing identity and docu…")
    SEC_1 --> M2
    M3("Test for permission leakage with red-team cases before launch and aft…")
    SEC_1 --> M3
    M4("Treat document content as untrusted input and isolate it from system…")
    SEC_2 --> M4
    M5("Use content sanitization, instruction filtering, and retrieval constr…")
    SEC_2 --> M5
    M6("Run adversarial testing on representative internal documents, includi…")
    SEC_2 --> M6
    M7("Define a logging standard that minimizes sensitive content, redacts d…")
    SEC_3 --> M7
    M8("Centralize audit logs for user access, retrieved documents, model out…")
    SEC_3 --> M8
    M9("Ensure logs are tamper-evident and reviewable by security/compliance…")
    SEC_3 --> M9
    M10("Review and negotiate the DPA, SCCs or transfer mechanism, subprocesso…")
    SEC_4 --> M10
    M11("Confirm hosting region, data residency needs, and whether prompts/out…")
    SEC_4 --> M11
    M12("Perform a vendor security and privacy assessment, including incident…")
    SEC_4 --> M12
    M13("Classify the document types in scope and complete a DPIA or equivalen…")
    SEC_5 --> M13
    M14("Define allowed use cases, prohibited content classes, and human-revie…")
    SEC_5 --> M14
    M15("Update records of processing, retention schedules, user notices, and…")
    SEC_5 --> M15
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
```

Open questions:
- What document repositories, file types, and sensitivity classes will the assistant access, and which are explicitly out of scope?
- Will the assistant inherit existing user permissions from source systems, or will it use a separate authorization layer with least-privilege rules?
- Is any third-party model or managed AI platform involved, and if so in which jurisdictions will prompts, embeddings, logs, and outputs be processed and retained?
- What logging fields are planned, who can access them, and what retention/deletion schedule is required by policy or law?
- Will the assistant be used on documents containing personal data, employee data, client-confidential information, legal advice, or regulated records requiring a DPIA, works council consultation, or other approval?
- What segregation-of-duties controls are needed for admins, reviewers, and auditors, and who can override access or policy settings?

### Adoption & Change Management specialist

- **ADOPT-1 Low trust in AI-generated review suggestions** (likelihood high, impact high): Reviewers may not rely on the assistant if its comments are seen as inconsistent, opaque, or occasionally wrong. In document review, even a few visible errors can quickly reduce confidence and lead people to ignore the tool or over-check every output, erasing productivity gains.
- **ADOPT-2 Poor fit with the existing approval workflow** (likelihood high, impact high): If the assistant is inserted at the wrong point in the review/approval chain, it can create duplicate work, slow approvals, or conflict with current sign-off responsibilities. Reviewers need to know whether the assistant is a pre-screening aid, a drafting aid, or a required checkpoint, otherwise adoption will be inconsistent.
- **ADOPT-3 Unclear accountability for final decisions** (likelihood medium, impact high): If the assistant flags issues or suggests edits but ownership is not explicit, reviewers may assume the tool is responsible for missed problems or over-rely on it as a decision-maker. This can create confusion, reluctance to use the tool, and resistance from managers or compliance owners.
- **ADOPT-4 Insufficient training for reviewers and managers** (likelihood high, impact medium): Users may not understand the assistant’s strengths, limitations, or how to validate its outputs efficiently. Without role-based training, reviewers may use it inconsistently, mistrust it after early mistakes, or miss opportunities to use it in ways that improve speed and quality.
- **ADOPT-5 No credible way to measure value or adoption** (likelihood medium, impact high): If success metrics are vague, the organization may not know whether the assistant is actually improving review speed, quality, or consistency. Without baseline measures, it will be hard to prove value, refine the workflow, or secure stakeholder buy-in after rollout.

_Adoption & Change Management: risk → mitigation map_

```mermaid
flowchart LR
    ADOPT_1["ADOPT-1: Low trust in AI-generated review suggestions"]:::critical
    ADOPT_2["ADOPT-2: Poor fit with the existing approval workflow"]:::critical
    ADOPT_3["ADOPT-3: Unclear accountability for final decisions"]:::high
    ADOPT_4["ADOPT-4: Insufficient training for reviewers and managers"]:::high
    ADOPT_5["ADOPT-5: No credible way to measure value or adoption"]:::high
    M1("Define a clear human-validation step for every AI suggestion, includi…")
    ADOPT_1 --> M1
    M2("Show confidence levels, rationale, or source references so reviewers…")
    ADOPT_1 --> M2
    M3("Start with a narrow use case and a limited document type to build cre…")
    ADOPT_1 --> M3
    M4("Map the current document review process and place the assistant at a…")
    ADOPT_2 --> M4
    M5("Update SOPs to specify what the assistant does, what humans must do,…")
    ADOPT_2 --> M5
    M6("Pilot the tool with one team or document class to validate workflow f…")
    ADOPT_2 --> M6
    M7("State explicitly that the human reviewer remains accountable for the…")
    ADOPT_3 --> M7
    M8("Document escalation paths for disagreements between the assistant and…")
    ADOPT_3 --> M8
    M9("Align legal, compliance, and business leaders on accountability langu…")
    ADOPT_3 --> M9
    M10("Provide short role-based training on how to interpret, validate, and…")
    ADOPT_4 --> M10
    M11("Offer examples of good and bad use cases specific to document review.")
    ADOPT_4 --> M11
    M12("Equip managers with guidance so they reinforce the intended process c…")
    ADOPT_4 --> M12
    M13("Establish baseline metrics before launch, such as review cycle time,…")
    ADOPT_5 --> M13
    M14("Track both efficiency and quality metrics during pilot and post-launc…")
    ADOPT_5 --> M14
    M15("Use a regular feedback loop with reviewers to identify where the assi…")
    ADOPT_5 --> M15
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
```

Open questions:
- What is the current document review process, and at which step is the assistant expected to be used?
- Who will remain accountable for final approval when the assistant is used?
- What types of documents are in scope first, and how variable or sensitive are they?
- What baseline measures are available today for review speed, quality, rework, and reviewer satisfaction?
- What training capacity and change champions are available to support rollout?
- What level of transparency will the assistant provide to help reviewers validate its suggestions (for example, citations, confidence scores, or reasoning)?

### Synthesizer: overlaps and conflicts resolved

- Merged retrieval misses, hallucinations, stale ingestion, and domain-specific misreads into one technical risk because they share the same underlying failure mode: unreliable evidence grounding.
- Merged authorization leakage and prompt-injection exposure into one confidentiality risk because both can reveal restricted content to unauthorized users or via manipulated outputs.
- No material specialist contradictions were found; severity was assigned conservatively to the higher-impact interpretation where issues overlapped.

</details>
