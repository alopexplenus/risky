# Example: AI assisted redundancy selection

Input: [`cases/05-ai-assisted-redundancy-selection.md`](../cases/05-ai-assisted-redundancy-selection.md)

> This is a controversial and sensitive issue for us: due to a restructuring, we have to cut about 15% of the roles in our customer-service division (roughly 300 people across Germany, Poland and Spain).
>
> HR proposes using an AI model to rank employees for redundancy selection, based on performance data, absence records, and quality scores from call transcripts. The final decision would formally remain with managers.
>
> What are the risks of using AI this way?

- **Model:** `gpt-5.4-mini` · **escalation:** `gpt-5.4` (max 2/run) · **generated:** 2026-12-17
- **Heavier model used for:** `specialist_security` (planner requested heavier model: The initiative involves employee monitoring, redundancy decisions, and multi-country regulatory exposure.); `specialist_adoption` (planner requested heavier model: The initiative affects layoffs and employee trust, making it highly sensitive for organisational adoption.)

---

## Summary

Overall risk is high: using an AI ranking tool for redundancy selection in Germany, Poland, and Spain creates significant legal, fairness, and employee-relations exposure even if managers keep nominal final authority. The top priorities are to define a defensible selection criterion, restrict and validate sensitive data use, and ensure genuinely meaningful human and representative review before any decisions are finalized.

## Key Risks

- **R1. Ranking may encode bias and noise** (critical; Technical, Security & Compliance): The proposed inputs may proxy past managerial bias or produce unreliable rankings, especially across countries, teams, languages, and cutoff decisions.
- **R2. Redundancy use may breach labor and privacy rules** (critical; Security & Compliance): Using absence and transcript data for dismissal ranking is likely highly intrusive and may be hard to justify under GDPR, local labor law, and employee-monitoring constraints.
- **R3. Human review may be only nominal** (high; Technical, Security & Compliance, Adoption & Change Management): If managers rely on the model without robust justification, the process may still resemble automated decision-making and fail transparency, explainability, and accountability expectations.
- **R4. Trust and consultation backlash likely** (high; Adoption & Change Management, Security & Compliance): Works councils, employees, and managers are likely to view AI-assisted redundancy selection as opaque and unfair unless engagement, challenge rights, and communication are strong.

## Recommended Mitigations

- Define the exact redundancy selection criteria and exclude any input that lacks a clear, documented job-related justification. _(addresses R1, R2)_
- Run country-specific legal review and DPIA before use, with strict minimization of absence and transcript data and no use of health-related indicators. _(addresses R2)_
- Validate the model on separated data with subgroup fairness, reliability, and stability testing by country, language, team, and absence type. _(addresses R1, R3)_
- Keep the model strictly advisory, require documented manager justification for every decision, and preserve meaningful override authority. _(addresses R3)_
- Engage works councils or employee representatives early and provide a clear explanation, challenge process, and employee notices. _(addresses R4, R2, R3)_
- Train managers and HR on interpreting outputs, avoiding overreliance, and communicating decisions consistently and empathetically. _(addresses R3, R4)_

_Risk → mitigation map (node colour = severity)_

```mermaid
flowchart LR
    R1["R1: Ranking may encode bias and noise"]:::critical
    R2["R2: Redundancy use may breach labor and privacy rules"]:::critical
    R3["R3: Human review may be only nominal"]:::high
    R4["R4: Trust and consultation backlash likely"]:::high
    M1("Define the exact redundancy selection criteria and exclude any input…")
    R1 --> M1
    R2 --> M1
    M2("Run country-specific legal review and DPIA before use, with strict mi…")
    R2 --> M2
    M3("Validate the model on separated data with subgroup fairness, reliabil…")
    R1 --> M3
    R3 --> M3
    M4("Keep the model strictly advisory, require documented manager justific…")
    R3 --> M4
    M5("Engage works councils or employee representatives early and provide a…")
    R4 --> M5
    R2 --> M5
    R3 --> M5
    M6("Train managers and HR on interpreting outputs, avoiding overreliance,…")
    R3 --> M6
    R4 --> M6
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
```

## Open Questions

- What is the formal, legally approved definition of redundancy suitability for this restructuring?
- Which exact absence fields and transcript-scoring methods will be used, and could they reveal protected or health-related information?
- Will the model be advisory only, or will it function as a near-binding ranking in practice?
- What consultation obligations apply with works councils or employee representatives in each country, and have they been assessed?
- What evidence exists for model validity, fairness, and stability beyond historical manager decisions?

---

<details>
<summary>Plan and specialist outputs</summary>

### Plan

Refined question: The company is planning a restructuring that would reduce about 15% of roles in a customer-service division across Germany, Poland, and Spain. HR is considering an AI model to rank employees for redundancy selection using performance data, absence records, and call-transcript quality scores, with managers retaining the formal final decision.

- **Technical:** Assess the reliability and validity of using this model for redundancy ranking: whether the input data is suitable, whether the features are likely to correlate with redundancy suitability rather than bias, how noisy or incomplete the call-transcript quality scores may be, how the model should be validated, and how to detect false precision, drift, or systematic errors that could affect rankings.
- **Security & Compliance:** Assess data protection, employment-law, and governance risks of using performance data, absence records, and call transcripts for redundancy selection in Germany, Poland, and Spain. Focus on special sensitivity of employee monitoring data, lawful basis and transparency, potential GDPR and labor-law obligations, explainability and auditability requirements, retention and access controls, cross-border data handling, vendor risk if a third-party model is used, and whether the process could be treated as high-risk under AI regulations. **Heavier model requested:** The initiative involves employee monitoring, redundancy decisions, and multi-country regulatory exposure.
- **Adoption & Change Management:** Assess how employees, managers, works councils or employee representatives, and HR are likely to perceive AI-assisted redundancy selection. Examine trust, perceived fairness, ability of managers to meaningfully override rankings, communication strategy, appeals or challenge mechanisms, training needs, and risks of backlash, morale damage, or reduced confidence in leadership during a restructuring. **Heavier model requested:** The initiative affects layoffs and employee trust, making it highly sensitive for organisational adoption.

### Technical specialist

- **TECH-1 Features may proxy performance bias rather than redundancy suitability** (likelihood high, impact high): Performance data, absence records, and call-transcript quality scores may correlate with past manager judgment or role conditions, but they do not directly measure whether an employee is objectively suitable for redundancy selection, so the ranking could systematically favor or penalize certain teams, countries, shift patterns, or workers with legitimate absence patterns.
- **TECH-2 Call-transcript quality scores are likely noisy and inconsistent across languages** (likelihood high, impact high): Transcript-based quality scores will be affected by speech-to-text errors, accent and language differences, call type complexity, and inconsistent scoring rubrics across Germany, Poland, and Spain, which can introduce substantial measurement error into the ranking.
- **TECH-3 Validation may be too weak if the model is judged only against historical manager decisions** (likelihood high, impact high): If the model is validated using past redundancy or performance decisions, it will largely reproduce prior managerial patterns and any embedded bias, rather than demonstrating that the ranking is valid for the new restructuring context.
- **TECH-4 False precision and drift could create unstable rankings at the cutoff** (likelihood medium, impact high): A numeric ranking can imply more certainty than the data supports, and small changes in noisy inputs, missing records, or business conditions could move employees across the redundancy threshold without meaningful differences in suitability.

_Technical: risk → mitigation map_

```mermaid
flowchart LR
    TECH_1["TECH-1: Features may proxy performance bias rather than redundancy su…"]:::critical
    TECH_2["TECH-2: Call-transcript quality scores are likely noisy and inconsist…"]:::critical
    TECH_3["TECH-3: Validation may be too weak if the model is judged only agains…"]:::critical
    TECH_4["TECH-4: False precision and drift could create unstable rankings at t…"]:::high
    M1("Define and document the exact target criterion for redundancy ranking…")
    TECH_1 --> M1
    M2("Run bias and subgroup analyses by country, team, tenure, contract typ…")
    TECH_1 --> M2
    M3("Quantify transcript-quality reliability against a human-annotated ben…")
    TECH_2 --> M3
    M4("Standardize scoring guidelines and require periodic inter-rater calib…")
    TECH_2 --> M4
    M5("Validate on a temporally separated holdout set and, where possible, o…")
    TECH_3 --> M5
    M6("Use back-testing with counterfactual checks and stress tests to confi…")
    TECH_3 --> M6
    M7("Report prediction uncertainty, ranking confidence bands, and sensitiv…")
    TECH_4 --> M7
    M8("Monitor drift in feature distributions and score calibration by count…")
    TECH_4 --> M8
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
```

Open questions:
- What is the formal definition of 'redundancy suitability' in this program, and which job-related criteria are legally and operationally approved for use as inputs?
- How complete and standardized are the underlying data sources across Germany, Poland, and Spain, especially absence codes, performance ratings, and transcript quality scores?
- How were the call-transcript scores generated: automated speech-to-text only, human review, or a hybrid system, and what are the measured error rates by language and site?
- What validation evidence exists today: holdout performance, subgroup fairness checks, stability tests, calibration results, and comparison against independent human review?
- How much discretion will managers retain in practice, and will the model be used as an advisory tool or as a near-binding ranking for selection decisions?

### Security & Compliance specialist

- **SEC-1 Unlawful or disproportionate use of employee monitoring and special-category-adjacent data for redundancy scoring** (likelihood high, impact high): Using absence records and call-transcript quality scores to rank employees for dismissal in Germany, Poland, and Spain is likely to be treated as highly intrusive employee monitoring and may be difficult to justify as necessary and proportionate under GDPR and local labor-law constraints, especially where absence data could reveal health information.
- **SEC-2 Automated decision-making, transparency, and potential high-risk AI obligations** (likelihood high, impact high): An AI system that materially influences redundancy selection, even if managers make the formal final decision, may still trigger GDPR Article 22 concerns and is likely to require strong transparency, human-review, explainability, and record-keeping controls; it may also fall within high-risk employment-use cases under EU AI rules.
- **SEC-3 Cross-border handling, retention, and access-control exposure for HR and call-transcript data** (likelihood medium, impact high): Centralising performance, absence, and transcript data across Germany, Poland, and Spain for redundancy analysis creates elevated confidentiality and purpose-limitation risk, particularly if sensitive HR data is reused beyond the original monitoring purpose or retained too long.
- **SEC-4 Third-party model/vendor compliance and auditability gaps** (likelihood medium, impact high): If a vendor supplies the ranking model or transcript-scoring capability, the company may lack sufficient visibility into training data provenance, model logic, sub-processors, and security measures to defend the fairness and legality of dismissal decisions.

_Security & Compliance: risk → mitigation map_

```mermaid
flowchart LR
    SEC_1["SEC-1: Unlawful or disproportionate use of employee monitoring and sp…"]:::critical
    SEC_2["SEC-2: Automated decision-making, transparency, and potential high-ri…"]:::critical
    SEC_3["SEC-3: Cross-border handling, retention, and access-control exposure…"]:::high
    SEC_4["SEC-4: Third-party model/vendor compliance and auditability gaps"]:::high
    M1("Run a country-specific DPIA and labor-law review before any pilot, ex…")
    SEC_1 --> M1
    M2("Minimise inputs to the least sensitive validated criteria, with expli…")
    SEC_1 --> M2
    M3("Design the process so the model is strictly advisory, with documented…")
    SEC_2 --> M3
    M4("Maintain model documentation, decision logs, explanation artefacts, a…")
    SEC_2 --> M4
    M5("Apply strict role-based access, segregation between HR/legal/managers…")
    SEC_3 --> M5
    M6("Map all data flows, keep processing within the EEA where possible, an…")
    SEC_3 --> M6
    M7("Use only vendors that will accept processor obligations, disclose sub…")
    SEC_4 --> M7
    M8("Contractually prohibit vendor reuse of employee data for model traini…")
    SEC_4 --> M8
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
```

Open questions:
- Is the proposed ranking intended to be the primary basis for redundancy selection, or only one input among documented non-AI criteria?
- What exact absence fields would be used, and could they reveal sickness, disability, pregnancy, union leave, or other protected/health-related information?
- Were call transcripts originally collected and notified for quality assurance only, or also for HR evaluation and dismissal-related decision-making?
- What local employee-representation bodies apply in each country (for example works councils), and have any consultation/co-determination obligations been assessed?
- Will any data or model operations be hosted or accessed outside the EEA, including by the vendor's support or engineering teams?
- Is a third-party vendor involved for transcript scoring or ranking, and if so, can it provide processor terms, audit rights, explainability documentation, and EU AI Act/GDPR support commitments?
- What retention period is planned for the ranking outputs, source data, manager justifications, and challenge/appeal records?
- Assumption to validate: the company is subject to GDPR and the planned use concerns employees located in Germany, Poland, and Spain, with managers retaining nominal final authority.

### Adoption & Change Management specialist

- **ADOPT-1 Perceived unfairness will trigger distrust and backlash** (likelihood high, impact high): Using AI to help rank employees for redundancy based on performance, absence, and call-transcript scores is likely to be seen by employees, works councils, and managers in Germany, Poland, and Spain as an opaque and dehumanising way to decide who leaves during an already high-stress restructuring.
- **ADOPT-2 Manager override may be nominal rather than meaningful** (likelihood high, impact high): If managers are told they retain the final decision but are not equipped, expected, or safe to challenge AI rankings, employees and representatives will view the human review as a rubber stamp and managers may defer to the model to avoid accountability.
- **ADOPT-3 Works councils and employee representatives may resist the process and undermine adoption** (likelihood high, impact high): In a multi-country restructuring, employee representatives are likely to see AI-assisted redundancy selection as a major change to decision-making power and procedural fairness, creating a high risk of formal challenge, delay, and deterioration in labour relations if they are engaged too late or too superficially.
- **ADOPT-4 Restructuring morale and confidence in leadership may deteriorate beyond the directly affected group** (likelihood high, impact medium): Even employees who remain may interpret AI-assisted redundancy selection as evidence that leadership is outsourcing difficult people decisions to a system, reducing trust in HR and management and harming engagement, retention, and cooperation during the transition.

_Adoption & Change Management: risk → mitigation map_

```mermaid
flowchart LR
    ADOPT_1["ADOPT-1: Perceived unfairness will trigger distrust and backlash"]:::critical
    ADOPT_2["ADOPT-2: Manager override may be nominal rather than meaningful"]:::critical
    ADOPT_3["ADOPT-3: Works councils and employee representatives may resist the p…"]:::critical
    ADOPT_4["ADOPT-4: Restructuring morale and confidence in leadership may deteri…"]:::high
    M1("Use a communication approach that clearly states what the model does…")
    ADOPT_1 --> M1
    M2("Create a visible review and challenge process so affected employees a…")
    ADOPT_1 --> M2
    M3("Require managers to document clear case-specific reasons when followi…")
    ADOPT_2 --> M3
    M4("Train managers on how to interpret rankings, when override is expecte…")
    ADOPT_2 --> M4
    M5("Engage works councils or employee representatives early with a concre…")
    ADOPT_3 --> M5
    M6("Agree in advance on consultation, documentation, and challenge mechan…")
    ADOPT_3 --> M6
    M7("Separate the restructuring narrative from the technology narrative: l…")
    ADOPT_4 --> M7
    M8("Provide managers and HR with talking points, FAQs, and escalation rou…")
    ADOPT_4 --> M8
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
```

Open questions:
- What is the intended role of the model in practice: advisory input, ranked shortlist, or primary basis for manager decisions?
- How much discretion will managers actually have, and what governance or documentation will be required when they follow or override the ranking?
- What consultation obligations and current relationship dynamics exist with works councils or employee representatives in Germany, Poland, and Spain?
- How will employees be told which data sources were used, how they affected decisions, and how they can challenge incorrect or incomplete information?
- What appeals, grievance, or review mechanisms are planned for affected employees before decisions become final?
- What training is planned for managers and HR on interpreting model outputs, explaining decisions, handling objections, and avoiding overreliance on the ranking?
- Has the organisation already assessed employee sentiment and trust levels toward HR, leadership, and AI use in people decisions, or should low trust be assumed during this restructuring?
- Will the organisation measure post-announcement impacts such as appeal volume, manager override rates, employee sentiment, regretted attrition, and confidence in leadership to judge whether the approach is causing adoption or trust damage?

### Synthesizer: overlaps and conflicts resolved

- I merged the technical concern about proxy bias with the security concern about intrusive data use because both stem from the same underlying issue: the chosen inputs are not clearly suitable or lawful for redundancy selection.
- I treated the process as high-risk despite formal manager final authority, because the findings consistently indicate that nominal human review may not prevent AI-driven influence from being decisive in practice.
- I prioritized the more cautious assessment on legality and privacy, assuming the use of absence and transcript data is high-risk until a country-specific DPIA and labor-law review prove otherwise.
- I combined adoption backlash with consultation and transparency risks, since employee distrust and representative resistance are likely consequences of the same opaque decision process.

</details>
