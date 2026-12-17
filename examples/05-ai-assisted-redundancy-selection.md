# Example: AI assisted redundancy selection

Input: [`cases/05-ai-assisted-redundancy-selection.md`](../cases/05-ai-assisted-redundancy-selection.md)

> This is a controversial and sensitive issue for us: due to a restructuring, we have to cut about 15% of the roles in our customer-service division (roughly 300 people across Germany, Poland and Spain).
>
> HR proposes using an AI model to rank employees for redundancy selection, based on performance data, absence records, and quality scores from call transcripts. The final decision would formally remain with managers.
>
> What are the risks of using AI this way?

- **Model:** `gpt-5.4-mini` · **escalation:** `gpt-5.4` (max 2/run) · **generated:** 2026-12-17
- **Heavier model used for:** `specialist_security` (planner requested heavier model: This involves workforce reduction decisions, employee surveillance-like data, and significant GDPR/labor-law exposure.); `specialist_adoption` (planner requested heavier model: This is a high-stakes layoffs context with likely works-council and employee-relations sensitivity.)

---

## Summary

Overall risk is high. Using an AI-ranked list to support redundancy selection across Germany, Poland, and Spain creates material legal, fairness, and employee-relations exposure even if managers retain the formal final decision. The top priorities are to verify legal permissibility and consultation duties, remove or tightly restrict problematic data inputs, and ensure the system is explainable, auditable, and not treated as the de facto decision-maker.

## Key Risks

- **R1. High-regulation employment AI exposure** (critical; Security & Compliance): Using AI to rank employees for redundancy selection is likely to trigger strict GDPR scrutiny and may qualify as a high-risk employment AI use under the EU AI Act. Manager sign-off does not eliminate exposure if the ranking materially shapes who is selected.
- **R2. Unlawful or excessive employee data use** (critical; Security & Compliance): Absence records and call-transcript quality scores may be repurposed in ways that lack a valid lawful basis, exceed the original collection purpose, or reveal special-category data. This is especially sensitive in a dismissal context.
- **R3. Biased and incomparable ranking inputs** (high; Technical): Performance, absence, and transcript-quality data may be inconsistent across countries, languages, teams, and managers, so the model can rank people on measurement artifacts rather than true redundancy-relevant differences. Proxy effects and hidden bias are a high risk in this cross-country setting.
- **R4. Manager over-reliance on AI output** (high; Adoption & Change Management): In a pressured restructuring, managers may defer to the ranking and give only superficial review, turning an advisory tool into the de facto decision-maker. That weakens meaningful human oversight and increases the chance of unjustified selections.
- **R5. Stakeholder backlash and grievances** (high; Adoption & Change Management): Employees and representatives are likely to view AI-based redundancy ranking as opaque and dehumanising, particularly where absence and call-quality data are used. Resistance, grievances, and morale damage could disrupt the restructuring and undermine trust in leadership.
- **R6. Poor auditability and vendor control** (high; Security & Compliance, Technical): If the ranking cannot be fully reconstructed and explained, the company will struggle to defend decisions in grievances, litigation, or regulator inquiries. External vendors or weak logging also create risk that employee data is processed or retained beyond control.
- **R7. Ranking instability and process drift** (medium; Technical): Small data changes, model variations, or pipeline failures can materially shift employees near the redundancy cutoff. Cross-country drift in language, calibration, or source systems can make the ranking unreliable over time.

## Recommended Mitigations

- Complete a documented DPIA and country-by-country legal review before any use, including EU AI Act classification, necessity/proportionality, consultation duties, and local redundancy constraints. _(addresses R1, R2, R5)_
- Minimise and justify every input field, excluding any data that is not strictly necessary or that may reveal special-category information, especially sensitive absence data. _(addresses R2, R3)_
- Normalise data definitions and run subgroup, missingness, and proxy analyses across Germany, Poland, and Spain before deployment. _(addresses R3, R7)_
- Use an interpretable or constrained model and provide case-level explanations, uncertainty indicators, and a reproducible audit trail for every ranking. _(addresses R3, R6, R7)_
- Require structured independent human review with documented reasons for any agreement or override, and prohibit use of the AI list as the sole basis for selection. _(addresses R1, R4, R5)_
- Engage works councils, unions, and employee representatives early with plain-language documentation of the process, limits, and challenge routes. _(addresses R1, R5)_
- Implement tight access controls, pseudonymisation, retention limits, and vendor/processor restrictions, including logging of inputs, outputs, access, and decision rationale. _(addresses R1, R2, R6)_
- Set up calibration, monitoring, and fallback procedures for drift, instability, and border-line cases before each redundancy cycle. _(addresses R3, R4, R7)_

_Risk → mitigation map (node colour = severity)_

```mermaid
flowchart LR
    R1["R1: High-regulation employment AI exposure"]:::critical
    R2["R2: Unlawful or excessive employee data use"]:::critical
    R3["R3: Biased and incomparable ranking inputs"]:::high
    R4["R4: Manager over-reliance on AI output"]:::high
    R5["R5: Stakeholder backlash and grievances"]:::high
    R6["R6: Poor auditability and vendor control"]:::high
    R7["R7: Ranking instability and process drift"]:::medium
    M1("Complete a documented DPIA and country-by-country legal review before…")
    R1 --> M1
    R2 --> M1
    R5 --> M1
    M2("Minimise and justify every input field, excluding any data that is no…")
    R2 --> M2
    R3 --> M2
    M3("Normalise data definitions and run subgroup, missingness, and proxy a…")
    R3 --> M3
    R7 --> M3
    M4("Use an interpretable or constrained model and provide case-level expl…")
    R3 --> M4
    R6 --> M4
    R7 --> M4
    M5("Require structured independent human review with documented reasons f…")
    R1 --> M5
    R4 --> M5
    R5 --> M5
    M6("Engage works councils, unions, and employee representatives early wit…")
    R1 --> M6
    R5 --> M6
    M7("Implement tight access controls, pseudonymisation, retention limits,…")
    R1 --> M7
    R2 --> M7
    R6 --> M7
    M8("Set up calibration, monitoring, and fallback procedures for drift, in…")
    R3 --> M8
    R4 --> M8
    R7 --> M8
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
    classDef medium fill:#fff3cd,stroke:#b8860b,color:#000
```

## Open Questions

- What exact performance measures, absence categories, and transcript-quality scoring methods will be used, and are they collected consistently across Germany, Poland, and Spain?
- Is the AI system internal or vendor-provided, where will data be processed, and will any subprocessors or non-EEA transfers be involved?
- What is the planned role of the AI output in practice: advisory input, shortlist generation, or a full ranked list used as the starting point for redundancy decisions?
- What consultation rights and local procedural requirements apply in Germany, Poland, and Spain, and have works councils or employee representatives already been engaged?
- What human review, appeal, and grievance process will be available, and how will the company explain the AI's role in individual cases?
- How many employees are near the intended cutoff, and what level of rank movement would change a redundancy decision?

---

<details>
<summary>Plan and specialist outputs</summary>

### Plan

Refined question: The company is restructuring its customer-service division and considering an AI model to rank approximately 300 employees across Germany, Poland, and Spain for redundancy selection using performance data, absence records, and call-transcript quality scores, with managers retaining the formal final decision. The goal is to assess the risks of using this AI-assisted approach in a workforce reduction context.

- **Technical:** Assess the technical risks of using an AI ranking model for redundancy selection: data quality and completeness of performance/absence/transcript data, bias in features and labels, model accuracy and stability, explainability of rankings, potential for spurious correlations, thresholding/ranking error, model drift across countries or teams, human-overreliance on model outputs, and operational reliability of the end-to-end process.
- **Security & Compliance:** Assess security, privacy, and regulatory risks of using employee data for redundancy selection: lawful basis and purpose limitation, special handling of absence records and call transcripts, cross-border processing across Germany/Poland/Spain, retention and access controls, auditability and evidence preservation, vendor risk if using an external AI provider, and exposure under GDPR, local labor law, and EU AI Act considerations for employment-related decision support. **Heavier model requested:** This involves workforce reduction decisions, employee surveillance-like data, and significant GDPR/labor-law exposure.
- **Adoption & Change Management:** Assess people and change-management risks of using AI to rank employees for redundancy: employee trust, perception of fairness, manager dependence on the model, consistency of application across countries, works council or employee representative concerns, communication strategy, training for managers/HR, grievance handling, and the likelihood that the system will undermine morale or create disputes if used in a sensitive layoff process. **Heavier model requested:** This is a high-stakes layoffs context with likely works-council and employee-relations sensitivity.

### Technical specialist

- **TECH-1 Biased or incomplete input data across countries and teams** (likelihood high, impact high): Performance, absence, and call-transcript quality data are likely to differ in collection practices, language, and manager scoring standards across Germany, Poland, and Spain. If these inputs are inconsistent or missing, the model may rank employees based on measurement artifacts rather than true comparability, especially where transcript quality depends on language or channel mix.
- **TECH-2 Feature bias and spurious correlations in selection signals** (likelihood high, impact high): Absence records and transcript-quality scores may encode legitimate business differences, disability-related patterns, caregiving effects, language accents, customer mix, or manager scoring bias rather than underlying suitability for redundancy selection. The model may learn correlations that are predictive in historical data but not substantively valid for deciding workforce reductions.
- **TECH-3 Ranking instability and thresholding error near cut lines** (likelihood medium, impact high): When only roughly 300 employees are being ranked, small model changes or minor data errors can move people materially up or down the list, especially around the redundancy cutoff. This creates a high risk that employees near the selection threshold are effectively chosen by noise rather than signal.
- **TECH-4 Poor explainability and weak auditability of individual rankings** (likelihood medium, impact high): If the ranking model cannot clearly explain why one employee is placed above another, managers may be unable to validate the result or detect errors in the underlying data. In a redundancy context, opaque rankings make it difficult to distinguish valid performance signal from data artifacts and reduce the usefulness of human review.
- **TECH-5 Operational drift and end-to-end process failure** (likelihood medium, impact medium): The model may perform differently across Germany, Poland, and Spain due to differing language, customer-contact patterns, manager calibration, or policy changes. In addition, the surrounding pipeline—data extraction, transcript scoring, aggregation, and ranking—can fail or drift, leading to stale or inconsistent outputs that managers may still rely on.

_Technical: risk → mitigation map_

```mermaid
flowchart LR
    TECH_1["TECH-1: Biased or incomplete input data across countries and teams"]:::critical
    TECH_2["TECH-2: Feature bias and spurious correlations in selection signals"]:::critical
    TECH_3["TECH-3: Ranking instability and thresholding error near cut lines"]:::high
    TECH_4["TECH-4: Poor explainability and weak auditability of individual ranki…"]:::high
    TECH_5["TECH-5: Operational drift and end-to-end process failure"]:::medium
    M1("Normalize and audit data definitions across all countries before mode…")
    TECH_1 --> M1
    M2("Quantify missingness, coverage, and scoring variance by site/team/lan…")
    TECH_1 --> M2
    M3("Run data-quality checks and sensitivity analyses to see how rankings…")
    TECH_1 --> M3
    M4("Perform feature review to identify proxies and non-comparable signals…")
    TECH_2 --> M4
    M5("Use fairness and subgroup analyses across countries, teams, tenure ba…")
    TECH_2 --> M5
    M6("Limit the feature set to demonstrably job-relevant variables and docu…")
    TECH_2 --> M6
    M7("Measure rank stability under bootstrap, feature perturbation, and alt…")
    TECH_3 --> M7
    M8("Avoid hard reliance on a single cut line; use review bands or tie-bre…")
    TECH_3 --> M8
    M9("Report confidence intervals or uncertainty bands around ranks so mana…")
    TECH_3 --> M9
    M10("Prefer interpretable models or constrained ranking approaches where p…")
    TECH_4 --> M10
    M11("Generate case-level explanations showing the main drivers of each ran…")
    TECH_4 --> M11
    M12("Maintain a reproducible audit trail of model version, inputs, scoring…")
    TECH_4 --> M12
    M13("Set up monitoring for drift, missing feeds, score distribution shifts…")
    TECH_5 --> M13
    M14("Use versioned, tested pipelines with clear fallback procedures when s…")
    TECH_5 --> M14
    M15("Require periodic recalibration and revalidation before each redundanc…")
    TECH_5 --> M15
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
    classDef medium fill:#fff3cd,stroke:#b8860b,color:#000
```

Open questions:
- What exact performance measures, absence categories, and transcript-quality scoring methods will be used, and are they collected consistently across Germany, Poland, and Spain?
- Are the transcript scores generated by humans, speech analytics, or an external vendor, and what is their observed error rate and language coverage?
- What historical label or target is the model trained on, if any, and how was that target validated as relevant for redundancy selection rather than general performance management?
- How many employees fall near the intended cutoff, and what level of rank movement would change a redundancy decision?
- What human review process will managers use, and will they be able to override or investigate low-confidence or highly influential model outputs?

### Security & Compliance specialist

- **SEC-1 High-regulation use of AI in employment decisions** (likelihood high, impact high): Using an AI system to rank employees for redundancy selection is an employment-related decision-support use case that is likely to trigger strict GDPR scrutiny and, if the tool falls within the EU AI Act’s employment category, high-risk obligations. Manager sign-off does not by itself remove regulatory exposure if the ranking materially shapes who is selected.
- **SEC-2 Unlawful or excessive processing of employee data** (likelihood high, impact high): The proposed dataset includes absence records and call-transcript quality scores for a redundancy exercise, creating acute purpose-limitation and lawful-basis issues because data originally collected for attendance management or service quality monitoring may not be validly repurposed for dismissal selection. Absence data may also reveal health or other sensitive information, requiring special protection and potentially making some use impermissible or highly restricted.
- **SEC-3 Cross-border employment-data governance gaps** (likelihood medium, impact high): Processing employee data across Germany, Poland, and Spain can create inconsistent legal requirements around employee monitoring, consultation, and redundancy procedures, while any centralised ranking model may involve international transfers or shared access beyond what is necessary. A single pan-EU workflow may therefore breach local labour/privacy expectations even if the same technical system is used everywhere.
- **SEC-4 Overexposure and weak retention of highly sensitive workforce records** (likelihood medium, impact high): A redundancy-ranking dataset combining performance metrics, absence records, transcripts, and outputs will be highly sensitive and attractive for internal misuse, grievance disputes, and regulator requests. Without tight access controls and a short retention schedule, the organisation risks confidentiality breaches and holding contentious employment profiles longer than justified.
- **SEC-5 Insufficient auditability and vendor control** (likelihood high, impact high): If an external AI provider is used, the company may lack adequate visibility into how employee data is processed, retained, or used for model improvement, while also needing defensible records to answer employee challenges, labour disputes, or regulator inquiries. In a redundancy context, inability to reconstruct what data was used, who accessed it, and how the recommendation influenced the final decision is a material compliance risk.

_Security & Compliance: risk → mitigation map_

```mermaid
flowchart LR
    SEC_1["SEC-1: High-regulation use of AI in employment decisions"]:::critical
    SEC_2["SEC-2: Unlawful or excessive processing of employee data"]:::critical
    SEC_3["SEC-3: Cross-border employment-data governance gaps"]:::high
    SEC_4["SEC-4: Overexposure and weak retention of highly sensitive workforce…"]:::high
    SEC_5["SEC-5: Insufficient auditability and vendor control"]:::critical
    M1("Perform a documented DPIA before use, covering necessity, proportiona…")
    SEC_1 --> M1
    M2("Assess and document whether the proposed tool is a high-risk AI syste…")
    SEC_1 --> M2
    M3("Limit the AI output to narrowly defined support with clear decision c…")
    SEC_1 --> M3
    M4("Map each input field to a specific lawful basis and necessity rationa…")
    SEC_2 --> M4
    M5("Remove or strongly minimize absence-related data, especially any fiel…")
    SEC_2 --> M5
    M6("Provide transparent employee notices and consult works councils/union…")
    SEC_2 --> M6
    M7("Conduct country-specific legal review for Germany, Poland, and Spain…")
    SEC_3 --> M7
    M8("Apply role-based segregation so only locally authorised HR/legal deci…")
    SEC_3 --> M8
    M9("If any provider or support team accesses data from outside the EEA or…")
    SEC_3 --> M9
    M10("Restrict access to a need-to-know group in HR, legal, and designated…")
    SEC_4 --> M10
    M11("Define and enforce retention periods for source data, model inputs, r…")
    SEC_4 --> M11
    M12("Pseudonymise data during model development/testing and avoid copying…")
    SEC_4 --> M12
    M13("Use a processor agreement that prohibits secondary use of employee da…")
    SEC_5 --> M13
    M14("Require technical logging of inputs, model version, prompts/configura…")
    SEC_5 --> M14
    M15("Preserve evidence packages for challenged decisions, including the da…")
    SEC_5 --> M15
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
```

Open questions:
- Is the AI system being built internally or provided by an external vendor, and if external, where will data be processed and will any subprocessors or non-EEA transfers be involved?
- What exact absence fields are proposed for use, and do they include sickness/medical leave or other indicators that could reveal special-category data?
- Were performance metrics and call transcripts originally collected with notices that contemplated use in employment termination or redundancy selection, or is this a new purpose?
- Will full call transcripts be processed, or only pre-existing quality scores; and are transcripts linked to customers as well as employees, creating additional personal-data exposure?
- What local consultation obligations apply in Germany, Poland, and Spain for works councils, unions, or employee representatives before introducing AI-assisted ranking in a redundancy process?
- What retention periods are planned for source data, model outputs, and decision records, and how will litigation holds or employee appeals affect deletion?
- Assumption to confirm: managers retain the formal final decision, but the AI ranking is expected to materially influence shortlist creation or prioritisation for redundancy.

### Adoption & Change Management specialist

- **ADOPT-1 Severe employee trust and fairness backlash** (likelihood high, impact high): Using AI to rank named employees for redundancy in a highly sensitive restructuring is likely to be seen by staff as dehumanising and pre-judged, especially where the inputs include absence records and call-transcript scores that employees may not view as fair measures of redundancy selection. Even if managers retain the formal final decision, employees may reasonably believe the outcome was effectively decided by the model, undermining trust in leadership and the process.
- **ADOPT-2 Manager over-reliance on the model** (likelihood high, impact high): In a time-pressured restructuring, managers may defer to the ranking to create consistency or reduce personal accountability, turning a nominally advisory tool into the de facto decision-maker. This is especially likely if the model output appears precise or comparative across all 300 employees.
- **ADOPT-3 Works council and employee representative resistance** (likelihood high, impact high): In Germany, Poland, and Spain, employee representatives are likely to scrutinise or oppose AI use in redundancy selection if they perceive it as opaque, unfair, or introduced without meaningful consultation. Resistance at this stage could delay the restructuring, harden employee opposition, and increase disputes even before individual decisions are communicated.
- **ADOPT-4 Inconsistent application across countries and management layers** (likelihood medium, impact high): The same AI-assisted process may be interpreted and applied differently across Germany, Poland, and Spain, and across local managers, creating perceptions that some employees were subject to a harsher or more automated process than others. In a cross-country redundancy exercise, inconsistency can quickly undermine confidence in the overall legitimacy of the programme.
- **ADOPT-5 Insufficient grievance handling and morale damage** (likelihood high, impact high): If employees cannot understand or contest how AI-informed rankings affected their selection, grievances are likely to increase and morale among both exiting and retained staff may deteriorate sharply. The use of AI in layoffs can also damage trust beyond the immediate process, affecting engagement and confidence in future people decisions.

_Adoption & Change Management: risk → mitigation map_

```mermaid
flowchart LR
    ADOPT_1["ADOPT-1: Severe employee trust and fairness backlash"]:::critical
    ADOPT_2["ADOPT-2: Manager over-reliance on the model"]:::critical
    ADOPT_3["ADOPT-3: Works council and employee representative resistance"]:::critical
    ADOPT_4["ADOPT-4: Inconsistent application across countries and management lay…"]:::high
    ADOPT_5["ADOPT-5: Insufficient grievance handling and morale damage"]:::critical
    M1("Define and communicate a clear human-led selection framework that exp…")
    ADOPT_1 --> M1
    M2("Avoid presenting a single ranked list as the primary decision artifac…")
    ADOPT_1 --> M2
    M3("Prepare a country-specific communications plan for affected employees…")
    ADOPT_1 --> M3
    M4("Train managers and HR explicitly on automation bias, appropriate use…")
    ADOPT_2 --> M4
    M5("Require a structured review template that records where managers agre…")
    ADOPT_2 --> M5
    M6("Introduce senior HR or panel calibration reviews to challenge cases w…")
    ADOPT_2 --> M6
    M7("Engage works councils or employee representatives early with a transp…")
    ADOPT_3 --> M7
    M8("Provide representatives with understandable documentation on the sele…")
    ADOPT_3 --> M8
    M9("Consider whether the tool should be excluded from final selection dec…")
    ADOPT_3 --> M9
    M10("Set one cross-country decision standard for how model outputs may be…")
    ADOPT_4 --> M10
    M11("Run mandatory calibration sessions for HR and managers across all thr…")
    ADOPT_4 --> M11
    M12("Audit a sample of cases during the process to check whether managers…")
    ADOPT_4 --> M12
    M13("Create a dedicated challenge and appeals process with clear timelines…")
    ADOPT_5 --> M13
    M14("Prepare managers and HR for difficult conversations, including how to…")
    ADOPT_5 --> M14
    M15("Track post-announcement sentiment, disputes, and manager feedback so…")
    ADOPT_5 --> M15
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
```

Open questions:
- What is the planned role of the AI output in practice: advisory input, shortlist generation, or a full ranked list used as the starting point for redundancy decisions?
- What consultation rights or expectations apply with works councils, unions, or employee representatives in Germany, Poland, and Spain, and have they already been engaged?
- What training is planned for managers and HR on interpreting the model output, avoiding automation bias, and documenting independent decision-making?
- How will the organisation explain the use of performance data, absence records, and call-transcript quality scores to employees, and which of these criteria are already accepted in existing performance-management processes?
- What grievance, appeal, or challenge mechanism will be available to affected employees, and what explanation of the AI's role does the organisation intend to provide in individual cases?
- Assumption to confirm: the organisation aims to use one broadly standardised selection approach across all three countries rather than materially different local processes.

### Synthesizer: overlaps and conflicts resolved

- Merged technical findings on inconsistent data and proxy bias into one cross-country ranking-quality risk because they arise from the same underlying comparability problem.
- Merged explainability and vendor/audit issues into one auditability risk because both affect the ability to reconstruct and defend the ranking.
- Kept regulatory exposure and unlawful data processing as separate risks because one concerns the legality of the AI employment use itself, while the other concerns the permissibility of specific data fields and repurposing.
- Treated the presence of formal manager sign-off as insufficient to reduce regulatory or oversight risk, because the findings consistently indicate the AI may still materially influence the decision.

</details>
