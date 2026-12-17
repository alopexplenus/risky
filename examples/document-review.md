# Example: internal AI assistant for document review

`uv run risky "We want to introduce an internal AI assistant for document review. What are the main technical, security, and adoption risks we should consider?"`

_Real output from gpt-5.4-mini (generated 2026-12-17, before the synthesizer length limits were added)._

---

## Summary

The assistant faces a high overall risk profile because the core document-review use case depends on accurate retrieval, reliable outputs, and strong access control. The top priorities are to prevent incorrect or incomplete review results, stop sensitive-data leakage, and design the tool so it fits existing review workflows with clear human oversight. If those controls are not in place, adoption will likely stall and the system could create both operational and compliance problems.

## Key Risks

- **R1. Incorrect or incomplete review results from weak retrieval, parsing, and model behavior** (high; Technical, Adoption & Change Management): If ingestion, chunking, metadata, versioning, or layout parsing is weak, the assistant may miss relevant context or review the wrong document revision. Even with good retrieval, the model can hallucinate, omit subtle issues, or produce inconsistent findings, which is especially dangerous in evaluative review tasks and quickly undermines trust.
- **R2. Sensitive document leakage or unauthorized access** (high; Security & Compliance): Connecting the assistant to internal repositories without strict retrieval-time authorization, redaction, and prompt-injection defenses can expose confidential, personal, privileged, or otherwise restricted content. Overbroad user queries, weak connector controls, and unsafe vendor/data-handling choices can all widen exposure beyond intended access.
- **R3. Poor fit with current workflow and weak change adoption** (high; Adoption & Change Management): If the assistant adds extra steps, does not align with current assign/comment/redline/approve processes, or lacks usable guidance, users will perceive it as friction rather than help. This can drive low adoption even if the underlying model works reasonably well.
- **R4. Insufficient governance, auditability, and human oversight** (high; Security & Compliance, Adoption & Change Management): Without clear rules for when humans must verify outputs, who owns final approval, and how disagreements are escalated, users may over-trust or ignore the assistant. Limited logging and immutable audit trails would also make it hard to investigate incidents, demonstrate compliance, or reconstruct what the system showed to whom.
- **R5. Latency, reliability, and cost constraints limit production use** (medium; Technical): Long-context document review can be slow and expensive, especially when retrieval and multi-step validation are required. If performance is inconsistent or costs rise too quickly, the assistant will not be used regularly and may remain a pilot tool only.
- **R6. Vendor, data residency, and cross-border compliance exposure** (medium; Security & Compliance): Using a third-party model or managed platform may move prompts, embeddings, or logs into jurisdictions or processing arrangements that conflict with policy or legal requirements. This creates contractual, transfer, deletion, and regulatory risks that must be resolved before broad rollout.

## Recommended Mitigations

- Establish a controlled document pipeline with source-of-truth connectors, normalization, metadata extraction, version tracking, OCR/layout-aware parsing, and citation-backed responses. _(addresses R1)_
- Evaluate retrieval and review quality with labeled test cases, measure precision/recall and false negatives, and use regression tests to detect drift after prompt or model changes. _(addresses R1)_
- Require document-level and attribute-based access control at retrieval time, plus redaction/classification controls before indexing or generation. _(addresses R2)_
- Treat retrieved content as untrusted input and add prompt-injection defenses, tool restrictions, outbound exfiltration monitoring, and red-team testing. _(addresses R2)_
- Define explicit human-in-the-loop rules, approval ownership, escalation paths, and confidence/source references in the UI and output format. _(addresses R1, R4)_
- Map the assistant into existing review workflows, start with narrow low-risk use cases, and minimize extra steps through native integration with current document systems. _(addresses R3)_
- Create role-based training, quick-reference guidance, and local champions to support rollout and reinforce appropriate use. _(addresses R3)_
- Set performance and cost budgets, use async processing for large documents, cache repeated work, and monitor cost per reviewed document. _(addresses R5)_
- Perform vendor due diligence on sub-processors, data residency, deletion, and training-use restrictions, and put appropriate contractual and transfer mechanisms in place. _(addresses R6)_
- Implement immutable audit logging for prompts, retrievals, outputs, and admin changes with defined retention and access controls. _(addresses R4, R6)_

_Risk → mitigation map (node colour = severity)_

```mermaid
flowchart LR
    R1["R1: Incorrect or incomplete review results from weak retrieval, parsi…"]:::high
    R2["R2: Sensitive document leakage or unauthorized access"]:::high
    R3["R3: Poor fit with current workflow and weak change adoption"]:::high
    R4["R4: Insufficient governance, auditability, and human oversight"]:::high
    R5["R5: Latency, reliability, and cost constraints limit production use"]:::medium
    R6["R6: Vendor, data residency, and cross-border compliance exposure"]:::medium
    M1("Establish a controlled document pipeline with source-of-truth connect…")
    R1 --> M1
    M2("Evaluate retrieval and review quality with labeled test cases, measur…")
    R1 --> M2
    M3("Require document-level and attribute-based access control at retrieva…")
    R2 --> M3
    M4("Treat retrieved content as untrusted input and add prompt-injection d…")
    R2 --> M4
    M5("Define explicit human-in-the-loop rules, approval ownership, escalati…")
    R1 --> M5
    R4 --> M5
    M6("Map the assistant into existing review workflows, start with narrow l…")
    R3 --> M6
    M7("Create role-based training, quick-reference guidance, and local champ…")
    R3 --> M7
    M8("Set performance and cost budgets, use async processing for large docu…")
    R5 --> M8
    M9("Perform vendor due diligence on sub-processors, data residency, delet…")
    R6 --> M9
    M10("Implement immutable audit logging for prompts, retrievals, outputs, a…")
    R4 --> M10
    R6 --> M10
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
    classDef medium fill:#fff3cd,stroke:#b8860b,color:#000
```

## Open Questions

- Which document types, sizes, languages, and formatting patterns will be in scope first, and how many are scanned or heavily structured?
- Will the assistant be used only for low-risk decision support, or for high-stakes review decisions that require mandatory human approval?
- What are the source systems, versioning rules, and single source of truth for documents?
- What labeled ground-truth review data exists, and how will accuracy be measured (including false-negative tolerance)?
- How will retrieval authorization be enforced at the document, folder, or field level, and what logging/retention rules apply?
- Will the organization use a third-party model, self-hosted model, or both, and in which jurisdictions will prompts, embeddings, and logs be processed and stored?
- How will the assistant fit into the current review workflow without adding avoidable manual steps?

