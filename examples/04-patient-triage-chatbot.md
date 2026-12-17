# Example: Patient triage chatbot

Input: [`cases/04-patient-triage-chatbot.md`](../cases/04-patient-triage-chatbot.md)

> A regional hospital group wants to launch a patient-facing chatbot on its website and app. Patients describe their symptoms; the bot suggests an urgency level (emergency, see a GP, self-care) and can book appointments.
>
> - The bot would have read access to the patient's electronic health record to personalise its advice.
> - It would be built on a hosted large language model from a US cloud provider.
> - The hospitals are located in the EU.
>
> Which risks do we need to assess before going live?

- **Model:** `gpt-5.4-mini` · **escalation:** `gpt-5.4` (max 2/run) · **generated:** 2026-12-17
- **Heavier model used for:** `specialist_security` (planner requested heavier model: This involves special-category health data, cross-border cloud processing, and potential high-stakes healthcare regulatory exposure.)

---

## Summary

Overall risk is high before go-live because the chatbot sits at the intersection of patient safety, special-category health data, and regulated clinical decision support. The top priorities are to harden triage and emergency escalation, complete GDPR/vendor/regulatory assessments, and narrow EHR access with strong auditability and fallback paths.

## Key Risks

- **R1. Unsafe triage and missed emergencies** (critical; Technical, Adoption & Change Management): The chatbot could give the wrong urgency level or fail to route red-flag symptoms to immediate human or emergency care, causing direct patient harm.
- **R2. Unlawful health-data processing and transfer** (critical; Security & Compliance): Processing symptom narratives and EHR data through a US-hosted LLM creates significant GDPR, cross-border transfer, retention, and vendor-governance risk.
- **R3. Excessive or stale EHR data use** (high; Technical, Security & Compliance): Broad read access or outdated/mismatched EHR data could expose unnecessary information and drive unsafe triage or booking decisions.
- **R4. Regulatory classification gaps** (high; Security & Compliance): The system may fall under EU AI Act high-risk obligations and possibly medical-device rules, but launch could proceed without the required governance and documentation.
- **R5. Workflow and access friction** (medium; Technical, Adoption & Change Management): Poor integration with booking, escalation, accessibility, and service workflows could create operational bottlenecks, frustrate patients and staff, and reduce uptake.

## Recommended Mitigations

- Constrain triage with hard-coded red-flag pathways, conservative uncertainty defaults, and mandatory human escalation for ambiguous or high-risk cases. _(addresses R1)_
- Validate the triage logic offline on representative cases and monitor false negatives, escalation rates, and safety incidents after launch. _(addresses R1)_
- Complete a DPIA, map lawful basis and Article 9 condition, and lock down vendor terms, retention, and training/use restrictions for the US LLM. _(addresses R2, R4)_
- Minimize and pseudonymize data sent to the LLM, restrict EHR access to the minimum fields needed, and enforce tamper-evident audit logging. _(addresses R2, R3)_
- Set freshness, provenance, and identity-verification rules for EHR data, and re-check booking eligibility at commit time. _(addresses R3)_
- Pilot with a narrow scope, train staff, provide accessible multilingual alternatives, and test end-to-end fallback and outage handling. _(addresses R1, R5)_

_Risk → mitigation map (node colour = severity)_

```mermaid
flowchart LR
    R1["R1: Unsafe triage and missed emergencies"]:::critical
    R2["R2: Unlawful health-data processing and transfer"]:::critical
    R3["R3: Excessive or stale EHR data use"]:::high
    R4["R4: Regulatory classification gaps"]:::high
    R5["R5: Workflow and access friction"]:::medium
    M1("Constrain triage with hard-coded red-flag pathways, conservative unce…")
    R1 --> M1
    M2("Validate the triage logic offline on representative cases and monitor…")
    R1 --> M2
    M3("Complete a DPIA, map lawful basis and Article 9 condition, and lock d…")
    R2 --> M3
    R4 --> M3
    M4("Minimize and pseudonymize data sent to the LLM, restrict EHR access t…")
    R2 --> M4
    R3 --> M4
    M5("Set freshness, provenance, and identity-verification rules for EHR da…")
    R3 --> M5
    M6("Pilot with a narrow scope, train staff, provide accessible multilingu…")
    R1 --> M6
    R5 --> M6
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
    classDef medium fill:#fff3cd,stroke:#b8860b,color:#000
```

## Open Questions

- Which symptoms, patient groups, and appointment types are in scope at launch, and which are explicitly excluded from automated triage?
- What exact EHR fields will be read, how often are they refreshed, and is access limited to the verified current patient?
- Will any prompts, outputs, or logs be retained or used by the US LLM provider or its subprocessors, and where will data be processed end to end?
- Is the triage output advisory only, or does it directly influence clinical prioritization in a way that triggers AI Act or MDR obligations?
- What are the required availability, latency, disaster-recovery, and fallback targets for triage, booking, and human escalation flows?

---

<details>
<summary>Plan and specialist outputs</summary>

### Plan

Refined question: A regional hospital group in the EU wants to launch a patient-facing chatbot on its website and mobile app that triages symptoms into urgency levels and books appointments, using read access to electronic health records and a hosted LLM from a US cloud provider. The team wants to know what risks should be assessed before go-live.

- **Technical:** Assess the technical risks of the chatbot’s architecture and operation: symptom-triage accuracy and hallucination risk, safe handling of uncertainty, escalation and fallback logic for emergency cases, EHR integration quality and data freshness, appointment-booking reliability, latency and uptime, logging/monitoring, prompt injection and other adversarial misuse, and scalability under patient demand.
- **Security & Compliance:** Assess data protection, privacy, and regulatory risks: processing of health data and special-category personal data, lawful basis and patient consent/notice, data minimisation and purpose limitation, access controls to EHR data, retention and audit logging, cross-border transfer to a US cloud provider, vendor/subprocessor risk, encryption and key management, incident response, and obligations under GDPR and any applicable EU AI Act or medical-device rules. **Heavier model requested:** This involves special-category health data, cross-border cloud processing, and potential high-stakes healthcare regulatory exposure.
- **Adoption & Change Management:** Assess user trust and operational fit: whether patients will understand the bot’s limits, how to communicate that it is not a clinician, the risk of overreliance on urgency advice, accessibility and language needs, staff workflow impact for bookings/escalations, training and support needs, and how the hospital will measure whether the chatbot improves access without harming patient confidence or care pathways.

### Technical specialist

- **TECH-1 Unsafe triage decisions from LLM error or hallucination** (likelihood high, impact high): The chatbot may assign the wrong urgency level or fabricate clinical guidance when symptoms are ambiguous, incomplete, or outside its training/guardrails, creating a direct patient-safety risk in a patient-facing workflow.
- **TECH-2 Failure to escalate emergency cases safely** (likelihood medium, impact high): If the escalation and fallback logic is brittle, the system may delay or miss emergency referrals when patients describe chest pain, stroke symptoms, suicidal intent, or rapidly worsening conditions.
- **TECH-3 EHR data quality and freshness errors affecting recommendations and booking** (likelihood medium, impact high): Read-only EHR integration may surface stale, incomplete, or mismatched patient data, causing the chatbot to base triage or appointment suggestions on outdated medications, diagnoses, allergies, or encounter history.
- **TECH-4 Operational instability under peak demand or third-party dependency failures** (likelihood medium, impact medium): A hosted US LLM plus EHR and scheduling dependencies can introduce latency, rate limiting, outages, or region-level connectivity issues that degrade response times and prevent appointment booking during patient surges.

_Technical: risk → mitigation map_

```mermaid
flowchart LR
    TECH_1["TECH-1: Unsafe triage decisions from LLM error or hallucination"]:::critical
    TECH_2["TECH-2: Failure to escalate emergency cases safely"]:::high
    TECH_3["TECH-3: EHR data quality and freshness errors affecting recommendatio…"]:::high
    TECH_4["TECH-4: Operational instability under peak demand or third-party depe…"]:::medium
    M1("Use the LLM only as a natural-language interface, with triage determi…")
    TECH_1 --> M1
    M2("Require conservative uncertainty handling: if confidence is low, symp…")
    TECH_1 --> M2
    M3("Perform extensive offline validation on representative EU patient sce…")
    TECH_1 --> M3
    M4("Implement hard-coded emergency red-flag pathways that bypass the LLM…")
    TECH_2 --> M4
    M5("Add deterministic fallback rules for unsupported inputs, language det…")
    TECH_2 --> M5
    M6("Test emergency scenarios end-to-end, including degraded-mode behavior…")
    TECH_2 --> M6
    M7("Define freshness and completeness requirements for each EHR field use…")
    TECH_3 --> M7
    M8("Use patient identity matching, source-of-truth checks, and field-leve…")
    TECH_3 --> M8
    M9("Validate booking decisions against the latest schedule and encounter…")
    TECH_3 --> M9
    M10("Load-test for realistic peak demand and set explicit SLOs for latency…")
    TECH_4 --> M10
    M11("Use circuit breakers, retries with backoff, queued booking requests,…")
    TECH_4 --> M11
    M12("Architect for multi-region resilience where feasible, and confirm the…")
    TECH_4 --> M12
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
    classDef medium fill:#fff3cd,stroke:#b8860b,color:#000
```

Open questions:
- Which symptoms and appointment types are in scope at launch, and which will be explicitly excluded from automated triage?
- What clinical validation has been completed for the triage logic, and what target false-negative rate is considered acceptable by the hospital group?
- Which EHR system(s) and scheduling platform(s) will be integrated, and how often is the patient data refreshed before it is used for triage or booking?
- What are the required availability, latency, and disaster-recovery targets for the chatbot, EHR lookup, and appointment-booking flows?
- Will the hosted LLM process any patient data outside the EU, and what constraints exist on logging, retention, and monitoring data from live conversations?
- What fallback path exists for uncertain, out-of-domain, multilingual, or adversarial inputs, and how will emergency red-flag cases be handled end to end?

### Security & Compliance specialist

- **SEC-1 Unlawful or insufficiently governed processing of special-category health data** (likelihood high, impact high): The chatbot would process patients’ symptom descriptions together with EHR data for triage and booking, which is special-category data under GDPR and requires a clearly documented lawful basis, Article 9 condition, transparent patient notice, and strict purpose limitation before go-live.
- **SEC-2 Excessive EHR access and weak access control/auditability** (likelihood high, impact high): Giving the chatbot broad read access to EHRs risks exposing more patient data than needed for triage and booking, especially if prompts, retrieved records, or staff overrides are not tightly scoped and fully logged.
- **SEC-3 Restricted transfer and vendor risk from using a US-hosted LLM** (likelihood high, impact high): Sending symptom narratives or EHR-derived data to a hosted LLM run by a US cloud provider creates material GDPR transfer, subprocessor, and confidentiality risks, particularly if the provider retains data, uses it for service improvement, or permits onward access from outside the EEA.
- **SEC-4 Potential classification under EU AI Act and medical-device rules** (likelihood medium, impact high): A patient-facing system that triages symptoms into urgency levels using health data may trigger high-risk obligations under the EU AI Act and could also require assessment under medical-device rules if it influences clinical decision-making beyond simple administrative support.

_Security & Compliance: risk → mitigation map_

```mermaid
flowchart LR
    SEC_1["SEC-1: Unlawful or insufficiently governed processing of special-cate…"]:::critical
    SEC_2["SEC-2: Excessive EHR access and weak access control/auditability"]:::critical
    SEC_3["SEC-3: Restricted transfer and vendor risk from using a US-hosted LLM"]:::critical
    SEC_4["SEC-4: Potential classification under EU AI Act and medical-device ru…"]:::high
    M1("Complete a DPIA that defines the precise purposes (triage, scheduling…")
    SEC_1 --> M1
    M2("Provide channel-specific privacy notices and UX controls so patients…")
    SEC_1 --> M2
    M3("Implement least-privilege, purpose-bound access so the chatbot can re…")
    SEC_2 --> M3
    M4("Maintain tamper-evident audit logs of patient identity verification,…")
    SEC_2 --> M4
    M5("Assess whether any personal data can be kept fully in the EEA; if not…")
    SEC_3 --> M5
    M6("Require strong encryption in transit and at rest, clarify who control…")
    SEC_3 --> M6
    M7("Perform a formal legal/regulatory classification of the triage functi…")
    SEC_4 --> M7
    M8("If in scope, establish the required governance package before deploym…")
    SEC_4 --> M8
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
```

Open questions:
- What exact EHR data elements will the chatbot read for triage and booking, and is retrieval limited to the current patient after strong identity verification?
- What GDPR Article 6 lawful basis and Article 9 condition does the hospital group intend to rely on for symptom triage, EHR access, and appointment booking in each channel (web/app)?
- Will any chatbot prompts, outputs, or metadata be retained by the US LLM provider, used for model training, or accessed by any subprocessors outside the EEA?
- Where will data be stored and processed end-to-end, what transfer mechanism is proposed for any US access, and who controls encryption keys?
- Is the triage output purely informational with human review, or does it directly influence care prioritisation in a way that may bring the system within MDR and/or EU AI Act high-risk requirements?
- What retention periods, incident-response procedures, and audit-log contents are planned for chatbot conversations, EHR lookups, and booking actions?

### Adoption & Change Management specialist

- **ADOPT-1 Patients may overtrust triage and treat the chatbot as clinical advice** (likelihood high, impact high): Because the bot will give urgency levels and can read EHR context, patients may assume its guidance is equivalent to a clinician’s judgment, which could delay care-seeking or reduce confidence if advice feels inconsistent with expectations.
- **ADOPT-2 Workflow friction for staff handling bookings and escalations** (likelihood high, impact high): If appointment booking, exception handling, and escalation from bot interactions are not aligned with front-desk and clinical workflows, staff may see more manual work, duplicated bookings, or unresolved patient cases.
- **ADOPT-3 Low adoption or uneven access due to language, accessibility, and digital confidence gaps** (likelihood medium, impact high): A patient-facing bot on web and mobile may exclude or frustrate people with limited digital literacy, disabilities, low health literacy, or non-default language needs, reducing trust and uptake in the very populations the hospital needs to serve.
- **ADOPT-4 Insufficient change management and weak evidence of value** (likelihood high, impact medium): Without clear training, internal messaging, and agreed success measures, clinicians and operational teams may not trust the chatbot, while leadership may be unable to show whether it improves access without harming patient confidence or care pathways.

_Adoption & Change Management: risk → mitigation map_

```mermaid
flowchart LR
    ADOPT_1["ADOPT-1: Patients may overtrust triage and treat the chatbot as clini…"]:::critical
    ADOPT_2["ADOPT-2: Workflow friction for staff handling bookings and escalations"]:::critical
    ADOPT_3["ADOPT-3: Low adoption or uneven access due to language, accessibility…"]:::high
    ADOPT_4["ADOPT-4: Insufficient change management and weak evidence of value"]:::high
    M1("Use prominent, repeated in-product disclosures that the bot is not a…")
    ADOPT_1 --> M1
    M2("Design the triage flow to explain uncertainty, ask safety-net questio…")
    ADOPT_1 --> M2
    M3("Map end-to-end patient journeys with booking and clinical teams befor…")
    ADOPT_2 --> M3
    M4("Define ownership, response times, and fallback procedures for staff,…")
    ADOPT_2 --> M4
    M5("Provide multilingual support, accessible design, and compatibility wi…")
    ADOPT_3 --> M5
    M6("Offer clear alternatives to the chatbot, such as phone or live chat c…")
    ADOPT_3 --> M6
    M7("Train relevant staff on the bot’s scope, limitations, escalation rule…")
    ADOPT_4 --> M7
    M8("Track a balanced scorecard before and after launch, including booking…")
    ADOPT_4 --> M8
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
```

Open questions:
- Which patient populations, languages, and accessibility requirements must be supported at go-live, and what proportion of traffic is expected from each channel (web vs mobile)?
- What exact scope will the chatbot cover on day one: symptom triage only, appointment booking, EHR-informed responses, and escalation to human staff?
- How are booking, escalation, and complaint-handling workflows currently managed, and which teams will own exceptions after launch?
- What training, communications, and service-level commitments will be provided to staff and patients before launch?
- What baseline measures exist for access, patient confidence, complaint volume, no-show rates, and care-pathway adherence so success can be measured credibly?

### Synthesizer: overlaps and conflicts resolved

- Merged the patient-safety concerns from unsafe triage, missed emergencies, and patient overtrust into one highest-severity risk, because they share the same underlying failure mode and require the same conservative escalation controls.
- Treated the cross-border hosting issue as a major privacy/security risk regardless of whether data is pseudonymized, because the US-hosted LLM still introduces transfer and vendor-control exposure.
- Assumed the safer regulatory position that the triage function may be in-scope for AI Act and possibly medical-device review until formal legal classification proves otherwise.

</details>
