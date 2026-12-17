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
- **Heavier model used for:** `specialist_security` (planner requested heavier model: The system will process special-category health data and involve cross-border cloud processing, which raises high-stakes GDPR and regulatory exposure.)

---

## Summary

Overall risk is high: this is a patient-facing clinical triage service that uses special-category health data and a US-hosted LLM, so the main concerns are patient safety, GDPR/cross-border compliance, and dependable escalation to humans. The top priorities are to tightly constrain triage outputs, validate the system clinically, and resolve the data-transfer/legal basis issues before any live use.

## Key Risks

- **R1. Unsafe triage and urgency advice** (critical; Technical, Adoption & Change Management): The chatbot could misclassify symptom severity or provide unsupported guidance, leading to delayed emergency care or unnecessary escalation. This risk is amplified by open-text input, patient trust, and any hallucination from the model.
- **R2. Unlawful health-data processing and transfer** (critical; Security & Compliance): Processing symptom data and EHR data for chatbot triage creates major GDPR and health-law exposure, especially with special-category data and a US-hosted provider. Overbroad use, weak legal basis, or insufficient transfer safeguards could make deployment unlawful.
- **R3. Hallucinations and weak grounding** (high; Technical): A general-purpose hosted LLM may invent symptoms, EHR details, booking availability, or advice if retrieval is incomplete or prompts are ambiguous. In a clinical workflow, even small fabrications can become unsafe if users rely on them.
- **R4. Broken escalation and booking workflows** (high; Technical, Adoption & Change Management): Urgent cases must reach humans quickly and appointments must be booked into the right service without duplication or stale slot errors. Integration failures or inconsistent handoffs could create delays, misrouting, and operational disruption.
- **R5. EHR access and confidentiality exposure** (high; Security & Compliance): The system needs access to patient records and scheduling systems, so weak authentication, excessive permissions, or poor session binding could expose data to the wrong user or the wrong operator. Logging and vendor access also increase confidentiality risk.
- **R6. Deployment without robust validation and fallback** (high; Technical): If latency, uptime, confidence thresholds, and failure modes are not tested and monitored, patients may receive delayed or unsafe service when the model or downstream systems degrade. This includes inadequate pre-launch red-teaming and shadow testing.
- **R7. Low trust and workflow misfit** (medium; Adoption & Change Management): Patients and staff may not understand the bot’s limits, or may find its triage categories do not align with real clinic pathways. That can reduce adoption, increase friction, and push work back onto staff.

## Recommended Mitigations

- Constrain the chatbot to a validated triage flow with hard red-flag rules, bounded outputs, and mandatory human escalation for urgent or ambiguous cases. _(addresses R1, R4, R6)_
- Perform a DPIA and legal review covering Article 6/9 bases, purpose limitation, patient transparency, and whether chat transcripts form part of the medical record. _(addresses R2)_
- Resolve cross-border transfer issues before launch by confirming EEA processing, banning model training on prompts/outputs, limiting support access, and using supplementary encryption and transfer assessments where feasible. _(addresses R2, R5)_
- Use retrieval-augmented generation grounded only in approved sources and specific EHR fields, with refusal behavior and automated filters for unsupported or low-confidence outputs. _(addresses R1, R3)_
- Require strong patient authentication, least-privilege APIs, and strict session binding before any personalized EHR access or appointment booking occurs. _(addresses R5)_
- Test end-to-end booking and escalation workflows with realistic failure scenarios, idempotent APIs, and human acknowledgment tracking before go-live. _(addresses R4, R6)_
- Run pre-launch clinical validation, red-team testing, and shadow-mode evaluation on representative local cases with explicit sensitivity and false-negative thresholds. _(addresses R1, R6)_
- Provide plain-language patient notices, staff training, and pilot support for handoff procedures and exception handling. _(addresses R7, R4)_

_Risk → mitigation map (node colour = severity)_

```mermaid
flowchart LR
    R1["R1: Unsafe triage and urgency advice"]:::critical
    R2["R2: Unlawful health-data processing and transfer"]:::critical
    R3["R3: Hallucinations and weak grounding"]:::high
    R4["R4: Broken escalation and booking workflows"]:::high
    R5["R5: EHR access and confidentiality exposure"]:::high
    R6["R6: Deployment without robust validation and fallback"]:::high
    R7["R7: Low trust and workflow misfit"]:::medium
    M1("Constrain the chatbot to a validated triage flow with hard red-flag r…")
    R1 --> M1
    R4 --> M1
    R6 --> M1
    M2("Perform a DPIA and legal review covering Article 6/9 bases, purpose l…")
    R2 --> M2
    M3("Resolve cross-border transfer issues before launch by confirming EEA…")
    R2 --> M3
    R5 --> M3
    M4("Use retrieval-augmented generation grounded only in approved sources…")
    R1 --> M4
    R3 --> M4
    M5("Require strong patient authentication, least-privilege APIs, and stri…")
    R5 --> M5
    M6("Test end-to-end booking and escalation workflows with realistic failu…")
    R4 --> M6
    R6 --> M6
    M7("Run pre-launch clinical validation, red-team testing, and shadow-mode…")
    R1 --> M7
    R6 --> M7
    M8("Provide plain-language patient notices, staff training, and pilot sup…")
    R7 --> M8
    R4 --> M8
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
    classDef medium fill:#fff3cd,stroke:#b8860b,color:#000
```

## Open Questions

- What exact triage scope is intended: symptom advice only, or also diagnosis suggestions and medication guidance?
- Which EHR fields will be available in real time, and how complete/fresh are those fields across sites?
- Will any prompts, outputs, telemetry, or support access occur outside the EEA, and can the hospital control encryption keys?
- What clinical safety framework, validation set, and acceptable false-negative thresholds will be used before launch?
- How will patients authenticate before the chatbot accesses EHR data or books appointments, and how is misbinding prevented?
- Which patient groups will be included first, and are there exclusions for minors, high-risk conditions, language needs, or mental health presentations?

---

<details>
<summary>Plan and specialist outputs</summary>

### Plan

Refined question: A regional hospital group in the EU wants to deploy a patient-facing chatbot on its website and app that triages symptom descriptions, gives urgency guidance, and can book appointments. The system would read from patients’ electronic health records and use a hosted large language model from a US cloud provider.

- **Technical:** Assess the technical risks around clinical triage accuracy, hallucinations, unsafe urgency recommendations, escalation failures, appointment-booking integration, dependency on electronic health record data quality/completeness, latency/uptime, fallback behavior when the model is uncertain or unavailable, and monitoring/testing needed before launch.
- **Security & Compliance:** Assess data protection, confidentiality, and regulatory risks from processing special-category health data, including GDPR lawfulness and purpose limitation, access controls, logging, retention, cross-border transfer to a US cloud provider, vendor/subprocessor risk, data residency, encryption, incident response, auditability, and any EU AI Act or health-sector obligations that affect deployment. **Heavier model requested:** The system will process special-category health data and involve cross-border cloud processing, which raises high-stakes GDPR and regulatory exposure.
- **Adoption & Change Management:** Assess patient trust, usability, clinical workflow fit, staff acceptance, escalation handoff to clinicians or call centers, how patients will understand the bot's limitations, training and support needs, and how value and safety outcomes should be measured after rollout.

### Technical specialist

- **TECH-1 Unsafe clinical triage and urgency guidance** (likelihood high, impact high): A patient-facing chatbot that interprets free-text symptoms can misclassify severity, especially when symptoms are vague, incomplete, or atypical. Incorrect urgency advice could delay emergency care or send low-acuity patients to urgent services unnecessarily.
- **TECH-2 Hallucinations and unsupported responses from the hosted LLM** (likelihood high, impact high): A general-purpose hosted model may fabricate symptoms, diagnoses, booking availability, or EHR details when prompted ambiguously or when retrieval is incomplete. In a clinical context, even small hallucinations can create unsafe trust in incorrect guidance.
- **TECH-3 EHR data quality and completeness gaps** (likelihood high, impact high): Triage quality will depend on the accuracy, recency, and completeness of the EHR. Missing allergies, problem lists, medications, recent encounters, or contact details can lead to incorrect urgency assessment or inappropriate booking logic.
- **TECH-4 Escalation and appointment-booking integration failures** (likelihood medium, impact high): The system must reliably hand off urgent cases to humans and book appropriate appointments across scheduling systems. Interface mismatches, race conditions, or stale slot availability could cause failed escalations, duplicate bookings, or wrong clinic selection.
- **TECH-5 Insufficient fallback, availability, and pre-launch validation** (likelihood medium, impact high): If the model is uncertain, unavailable, or slow, the chatbot needs safe fallback behavior; otherwise patients may be left without guidance or receive delayed responses. Without robust monitoring and testing, latent errors in latency, uptime, and model quality may only appear after launch.

_Technical: risk → mitigation map_

```mermaid
flowchart LR
    TECH_1["TECH-1: Unsafe clinical triage and urgency guidance"]:::critical
    TECH_2["TECH-2: Hallucinations and unsupported responses from the hosted LLM"]:::critical
    TECH_3["TECH-3: EHR data quality and completeness gaps"]:::critical
    TECH_4["TECH-4: Escalation and appointment-booking integration failures"]:::high
    TECH_5["TECH-5: Insufficient fallback, availability, and pre-launch validation"]:::high
    M1("Constrain the bot to a validated triage flow with bounded outputs rat…")
    TECH_1 --> M1
    M2("Use rule-based safety checks and red-flag symptom detection that over…")
    TECH_1 --> M2
    M3("Require clinical validation against representative local cases before…")
    TECH_1 --> M3
    M4("Use retrieval-augmented generation with strict grounding to approved…")
    TECH_2 --> M4
    M5("Suppress speculative language and require the model to cite the exact…")
    TECH_2 --> M5
    M6("Add automated output filters and refusal behavior for out-of-scope or…")
    TECH_2 --> M6
    M7("Define a minimum required EHR dataset for triage and booking, and blo…")
    TECH_3 --> M7
    M8("Implement data validation and freshness checks before each session, w…")
    TECH_3 --> M8
    M9("Monitor data completeness by site/source and remediate upstream integ…")
    TECH_3 --> M9
    M10("Design idempotent booking APIs and transactional workflows with clear…")
    TECH_4 --> M10
    M11("Create deterministic escalation paths to human staff with audit logs…")
    TECH_4 --> M11
    M12("Test end-to-end integration with all scheduling and contact-center sy…")
    TECH_4 --> M12
    M13("Define explicit fallback modes: safe refusal, human escalation, or st…")
    TECH_5 --> M13
    M14("Set and monitor SLOs for latency, uptime, escalation success, and uns…")
    TECH_5 --> M14
    M15("Run pre-launch red-team testing, simulation of degraded dependencies,…")
    TECH_5 --> M15
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
```

Open questions:
- What exact triage scope is intended: symptom advice only, or also diagnosis suggestions and medication guidance?
- Which EHR fields will be available in real time, and how complete/fresh are those fields across sites?
- What scheduling systems must be integrated, and do they support transactional booking, cancellation, and rescheduling APIs?
- What clinical safety framework and validation set will be used to measure triage accuracy, sensitivity for red-flag conditions, and acceptable false-negative rates?
- What are the required fallback and escalation paths when confidence is low, the model is down, or EHR/scheduling systems are unavailable?
- What latency and uptime targets are required for the website/app experience, and what operational monitoring will be in place at launch?

### Security & Compliance specialist

- **SEC-1 Unlawful or overbroad processing of special-category health data** (likelihood high, impact high): The chatbot would process symptom descriptions and read from EHRs, which are special-category health data under GDPR. There is a material risk that the hospital group relies on an invalid legal basis, or uses EHR data for triage/chat purposes beyond the original care purpose without a documented compatibility assessment and clear patient-facing transparency.
- **SEC-2 Restricted international transfer and vendor access to health data via US-hosted LLM** (likelihood high, impact high): Using a hosted LLM from a US cloud provider creates high-risk cross-border transfer and remote-access exposure for sensitive health data, especially if prompts, outputs, or logs are stored or support-accessible outside the EEA. Schrems II-style transfer constraints are particularly acute for special-category data and may be hard to mitigate if the provider can access content in the clear.
- **SEC-3 Excessive access and confidentiality exposure through EHR integration and chatbot operations** (likelihood medium, impact high): Because the chatbot needs to read EHR data and book appointments, weak role design or broad service credentials could expose more patient data than necessary to the model, operations staff, or vendor personnel. Patient-facing channels also increase the risk of misbinding identities and disclosing records to the wrong user if authentication and session controls are weak.
- **SEC-4 Inadequate logging, retention, and incident response for sensitive chatbot interactions** (likelihood medium, impact high): Symptom chats, urgency guidance, booking metadata, and EHR retrieval events will generate highly sensitive logs that may be retained too long or copied into multiple systems for debugging and analytics. If logging and incident processes are not designed for health data, the hospital may be unable to meet confidentiality, breach notification, and accountability obligations without creating unnecessary exposure.
- **SEC-5 EU AI Act and health-sector compliance gaps for a medical triage use case** (likelihood medium, impact high): A patient-facing system that provides symptom triage and urgency guidance in a healthcare context may fall into a regulated, potentially high-risk AI use case, triggering additional obligations around risk management, human oversight, logging, transparency, and accuracy/performance documentation. If the hospital deploys before clarifying role allocation and conformity responsibilities with the vendor, it may lack the evidence needed for lawful operation and auditability.

_Security & Compliance: risk → mitigation map_

```mermaid
flowchart LR
    SEC_1["SEC-1: Unlawful or overbroad processing of special-category health da…"]:::critical
    SEC_2["SEC-2: Restricted international transfer and vendor access to health…"]:::critical
    SEC_3["SEC-3: Excessive access and confidentiality exposure through EHR inte…"]:::high
    SEC_4["SEC-4: Inadequate logging, retention, and incident response for sensi…"]:::high
    SEC_5["SEC-5: EU AI Act and health-sector compliance gaps for a medical tria…"]:::high
    M1("Define and document the GDPR Article 6 and Article 9 bases for each f…")
    SEC_1 --> M1
    M2("Perform a DPIA before deployment, including necessity/proportionality…")
    SEC_1 --> M2
    M3("Minimise data used by the model: retrieve only the specific record el…")
    SEC_1 --> M3
    M4("Require EEA data residency for processing and logs where possible, an…")
    SEC_2 --> M4
    M5("Put in place a transfer mechanism and transfer impact assessment, plu…")
    SEC_2 --> M5
    M6("Contractually prohibit provider use of prompts/outputs for model trai…")
    SEC_2 --> M6
    M7("Use least-privilege, purpose-scoped APIs so the chatbot can access on…")
    SEC_3 --> M7
    M8("Require strong patient authentication before any personalised EHR ret…")
    SEC_3 --> M8
    M9("Restrict and monitor administrative/vendor access with RBAC, MFA, jus…")
    SEC_3 --> M9
    M10("Define a retention schedule that distinguishes operational records, c…")
    SEC_4 --> M10
    M11("Keep tamper-evident audit trails for who accessed which records, what…")
    SEC_4 --> M11
    M12("Update breach response playbooks for this service, including provider…")
    SEC_4 --> M12
    M13("Classify the use case against the EU AI Act and applicable health-sec…")
    SEC_5 --> M13
    M14("Implement human oversight and escalation rules, especially for urgent…")
    SEC_5 --> M14
    M15("Obtain sufficient technical documentation, logging capability, and co…")
    SEC_5 --> M15
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
```

Open questions:
- Which EU Member State(s) will operate the service, and which national health-law or secrecy/confidentiality rules apply in addition to GDPR?
- What exact data will be sent to the LLM: free-text symptoms only, retrieved EHR summaries, full records, identifiers, booking details, and/or chat history?
- Will the US provider process data only in the EEA, or will any storage, support access, telemetry, or subprocessing occur from the US or other third countries?
- What is the proposed GDPR legal basis under Articles 6 and 9 for each processing purpose, and is the chatbot intended as direct care, administrative support, or a secondary digital service?
- Will prompts, outputs, and logs be retained by the hospital, the LLM provider, or both, and for how long? Are provider training and model-improvement uses contractually disabled?
- How will patients authenticate before the chatbot accesses EHR data or books appointments, and how is account/session misbinding prevented across web and app channels?
- Is a DPIA already planned or completed, and has the organisation determined whether chat transcripts become part of the clinical record?
- Which subprocessors are involved for hosting, observability, support, and scheduling integration, and what audit rights/certifications are available for them?
- What encryption model is feasible in practice: can the hospital control keys for stored data and logs, and can any supplementary measures protect content before it reaches the hosted LLM?
- Has the organisation assessed whether the triage functionality falls within EU AI Act high-risk healthcare use, and what documentation can the vendor provide to support deployer obligations?

### Adoption & Change Management specialist

- **ADOPT-1 Patient trust and informed use may be fragile** (likelihood high, impact high): A chatbot that gives urgency guidance and uses EHR data can be perceived as clinical advice, especially if embedded in the website and app. If patients do not clearly understand that it is a decision-support tool with limits, they may over-trust it, under-trust it, or avoid using it altogether.
- **ADOPT-2 Workflow fit may break appointment and triage pathways** (likelihood high, impact high): The bot is expected to handle symptom triage and booking, but its outputs need to align with existing referral rules, clinic capacity, and call center processes. If the bot recommends appointments that cannot be booked or routes patients into the wrong service line, it will create friction and extra work.
- **ADOPT-3 Escalation handoff may be inconsistent or unsafe** (likelihood high, impact high): The bot will need to hand off to clinicians or call center staff when symptoms are urgent, ambiguous, or outside scope. If the handoff loses context, is too slow, or is triggered inconsistently, patients may repeat themselves, experience delays, or miss needed escalation.
- **ADOPT-4 Staff acceptance may be reduced by fear of workload or loss of control** (likelihood medium, impact high): Clinicians and call center staff may see the chatbot as adding workload, duplicating existing triage, or creating medico-legal concern if patients arrive with AI-generated guidance. Without early involvement, they may distrust the tool or work around it.
- **ADOPT-5 Training and support needs may be underestimated** (likelihood medium, impact medium): Patients will need guidance on how to phrase symptoms, interpret urgency advice, and escalate appropriately, while staff need training on reviewing bot outputs and handling exceptions. If training is thin, usage quality and safety will vary widely across sites and patient groups.

_Adoption & Change Management: risk → mitigation map_

```mermaid
flowchart LR
    ADOPT_1["ADOPT-1: Patient trust and informed use may be fragile"]:::critical
    ADOPT_2["ADOPT-2: Workflow fit may break appointment and triage pathways"]:::critical
    ADOPT_3["ADOPT-3: Escalation handoff may be inconsistent or unsafe"]:::critical
    ADOPT_4["ADOPT-4: Staff acceptance may be reduced by fear of workload or loss…"]:::high
    ADOPT_5["ADOPT-5: Training and support needs may be underestimated"]:::medium
    M1("Provide a plain-language introduction before first use and at key mom…")
    ADOPT_1 --> M1
    M2("Use short, repeated safety notices when the bot gives urgency guidanc…")
    ADOPT_1 --> M2
    M3("Test comprehension with patients from different age, language, and he…")
    ADOPT_1 --> M3
    M4("Map the bot’s triage categories to real appointment types, escalation…")
    ADOPT_2 --> M4
    M5("Run end-to-end process testing with scheduling, nursing, and call cen…")
    ADOPT_2 --> M5
    M6("Create fallback paths when booking is unavailable or triage confidenc…")
    ADOPT_2 --> M6
    M7("Define hard escalation thresholds and urgent-symptom scripts with cli…")
    ADOPT_3 --> M7
    M8("Pass a structured summary of symptoms, urgency rationale, and relevan…")
    ADOPT_3 --> M8
    M9("Set service-level targets for human response and monitor escalation c…")
    ADOPT_3 --> M9
    M10("Involve frontline clinicians, nurses, and call center supervisors in…")
    ADOPT_4 --> M10
    M11("Clarify accountability: the bot advises and routes, while clinicians…")
    ADOPT_4 --> M11
    M12("Publish early operational metrics showing whether the tool reduces lo…")
    ADOPT_4 --> M12
    M13("Create short in-app guidance, FAQs, and multilingual support for pati…")
    ADOPT_5 --> M13
    M14("Train staff on the workflow, escalation triggers, and how to respond…")
    ADOPT_5 --> M14
    M15("Provide a pilot support desk or super-user network during rollout to…")
    ADOPT_5 --> M15
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
    classDef medium fill:#fff3cd,stroke:#b8860b,color:#000
```

Open questions:
- Which patient groups will be included first, and are there exclusions for minors, high-risk conditions, language needs, or mental health presentations?
- What exact triage scope is intended: self-care advice only, routine appointment booking, or also urgent/emergency routing?
- How will the bot hand off to clinicians or the call center in practice, and what service levels will be guaranteed for escalations?
- What EHR data elements will the bot use, and how will patients be informed about that use in consent and privacy notices?
- What training will patients and staff receive, and who will own support after launch?
- What success metrics matter most to the hospital group: reduced call volume, faster booking, safer routing, patient satisfaction, fewer inappropriate ED visits, or clinician time saved?
- What baseline measures exist today for triage accuracy, call-center demand, appointment conversion, patient complaints, and safety incidents so post-rollout value can be assessed?

### Synthesizer: overlaps and conflicts resolved

- The technical and adoption findings both flagged unsafe urgency guidance; these were merged into one critical patient-safety risk because the same failure mode affects both clinical outcomes and user trust.
- The security findings on GDPR basis, special-category data use, and US-hosted processing were merged into one critical compliance/transfer risk because they are part of the same legal exposure.
- The multiple escalation/booking concerns across technical and adoption domains were merged into one high operational-risk item focused on handoff reliability and scheduling integrity.
- Where technical findings emphasized model hallucinations and security findings emphasized data exposure, the hallucination issue was kept separate because it is a distinct safety mechanism from confidentiality/access control.

</details>
