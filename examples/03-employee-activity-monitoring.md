# Example: Employee activity monitoring

Input: [`cases/03-employee-activity-monitoring.md`](../cases/03-employee-activity-monitoring.md)

> Our management wants to roll out a tool that monitors the productivity of remote employees: it records active application time, takes periodic screenshots, and uses AI to score "focus" per person. Team leads would see individual scores weekly.
>
> Context:
> - About 800 employees, most of them in Germany; we have a works council.
> - The topic is already causing heated discussion internally, and some staff have threatened to leave.
>
> What are the risks of introducing this tool?

- **Model:** `gpt-5.4-mini` · **escalation:** `gpt-5.4` (max 2/run) · **generated:** 2026-12-17
- **Heavier model used for:** `specialist_security` (planner requested heavier model: The tool involves employee surveillance in Germany and likely significant GDPR/works-council exposure.); `specialist_adoption` (planner requested heavier model: The initiative is already causing heated internal conflict and may trigger employee departures.)

---

## Summary

Overall risk is high: the proposed tool combines invasive monitoring, AI-derived individual scoring, and a Germany-heavy employee base, which creates significant legal, employee-relations, and accuracy risks. The top priorities are to reduce intrusiveness, clarify lawful purpose and works-council terms, and avoid using the data as a performance-management proxy until validity is proven.

## Key Risks

- **R1. Likely unlawful intrusive monitoring** (critical; Security & Compliance, Adoption & Change Management): Continuous app tracking, screenshots, and individual AI scores for a Germany-heavy workforce create a high risk of violating GDPR, German employment privacy rules, and co-determination requirements.
- **R2. Employee backlash and attrition** (high; Adoption & Change Management, Security & Compliance): The tool is likely to be experienced as surveillance rather than support, which can damage trust, increase resistance, and raise voluntary turnover in an already contentious rollout.
- **R3. Misleading productivity scoring** (high; Technical, Adoption & Change Management): Active-application time, screenshots, and AI summarization are poor proxies for real knowledge work and can produce inaccurate or biased focus scores that misrepresent employees.
- **R4. Manager misuse of scores** (high; Technical, Security & Compliance, Adoption & Change Management): Weekly per-person scores may be over-weighted in 1:1s, reviews, or discipline, turning a weak signal into a de facto performance metric and amplifying profiling concerns.
- **R5. Data exposure and vendor governance risk** (medium; Security & Compliance, Technical): Screenshots, telemetry, and AI outputs may capture sensitive personal or business information and create retention, access, and cross-border vendor-processing risks if not tightly controlled.

## Recommended Mitigations

- Run a DPIA and German labor/privacy legal review, then negotiate a works agreement before any rollout. _(addresses R1, R2)_
- Remove or sharply limit screenshots and per-person scoring; use the least intrusive design possible. _(addresses R1, R2, R3, R4, R5)_
- Pilot with representative roles and validate accuracy against ground truth before exposing any score to managers. _(addresses R3, R4)_
- Prohibit standalone use of scores for performance, discipline, promotion, or compensation decisions. _(addresses R1, R2, R4)_
- Implement strict data governance: role-based access, short retention, audit logs, DPA/SCCs, and no vendor training reuse. _(addresses R1, R5)_
- Create a transparent change plan with employee and works-council involvement, plus an appeal/challenge process. _(addresses R2, R4)_

_Risk → mitigation map (node colour = severity)_

```mermaid
flowchart LR
    R1["R1: Likely unlawful intrusive monitoring"]:::critical
    R2["R2: Employee backlash and attrition"]:::high
    R3["R3: Misleading productivity scoring"]:::high
    R4["R4: Manager misuse of scores"]:::high
    R5["R5: Data exposure and vendor governance risk"]:::medium
    M1("Run a DPIA and German labor/privacy legal review, then negotiate a wo…")
    R1 --> M1
    R2 --> M1
    M2("Remove or sharply limit screenshots and per-person scoring; use the l…")
    R1 --> M2
    R2 --> M2
    R3 --> M2
    R4 --> M2
    R5 --> M2
    M3("Pilot with representative roles and validate accuracy against ground…")
    R3 --> M3
    R4 --> M3
    M4("Prohibit standalone use of scores for performance, discipline, promot…")
    R1 --> M4
    R2 --> M4
    R4 --> M4
    M5("Implement strict data governance: role-based access, short retention,…")
    R1 --> M5
    R5 --> M5
    M6("Create a transparent change plan with employee and works-council invo…")
    R2 --> M6
    R4 --> M6
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
    classDef medium fill:#fff3cd,stroke:#b8860b,color:#000
```

## Open Questions

- What is the exact business purpose and lawful basis for the tool in Germany: compliance, capacity planning, employee support, or performance management?
- Will the scores influence any formal people decisions such as reviews, compensation, promotion, discipline, or termination?
- What roles are in scope, and are there job types where app-time and screenshots are a poor proxy for work?
- How often will screenshots be captured, will they be full-screen or redacted, and can employees pause monitoring?
- Where will the data be hosted and accessed, which vendors/subprocessors are involved, and what retention periods will apply?

---

<details>
<summary>Plan and specialist outputs</summary>

### Plan

Refined question: The company is considering a remote-employee productivity monitoring tool that tracks active application time, captures periodic screenshots, and uses AI to generate per-person focus scores for team leads to review weekly. The workforce is about 800 employees, mostly in Germany, and a works council is involved; the initiative is already contentious internally and may affect retention.

- **Technical:** Assess the technical risks of the proposed monitoring stack: reliability and accuracy of active-application tracking, screenshot capture, and AI-generated focus scoring; likelihood of false positives/negatives; susceptibility to gaming or evasion; data quality issues; scalability for 800 employees; integration with existing endpoints/identity systems; operational burden; and any risks of algorithmic bias or misleading metrics when used for individual weekly reviews.
- **Security & Compliance:** Assess privacy, data protection, and regulatory risks for a Germany-heavy workforce with a works council. Cover GDPR lawful basis, purpose limitation, data minimization, employee surveillance concerns, transparency, retention, access control, auditability, cross-border/vendor data processing, and whether the screenshots and AI scoring create heightened legal exposure or special procedural obligations. **Heavier model requested:** The tool involves employee surveillance in Germany and likely significant GDPR/works-council exposure.
- **Adoption & Change Management:** Assess employee trust, morale, retention, manager behavior, and organizational change risks. Consider the impact of individual weekly scores on remote work culture, likely perceptions of surveillance and unfairness, potential resignation risk, works council resistance, manager misuse of scores, communication and change-management requirements, and how adoption could succeed or fail in practice. **Heavier model requested:** The initiative is already causing heated internal conflict and may trigger employee departures.

### Technical specialist

- **TECH-1 Unreliable activity signals create misleading per-person scores** (likelihood high, impact high): Active-application tracking and periodic screenshots will systematically misclassify real work patterns such as reading, thinking, meetings, paired work, or context switching, producing false positives/negatives that make weekly focus scores poor proxies for productivity.
- **TECH-2 AI focus scoring can amplify noise, bias, and hallucinated interpretation** (likelihood high, impact high): An AI layer that summarizes screenshots and app metadata into weekly scores may infer intent from incomplete context, over-weight visible computer activity, and produce inconsistent explanations that leaders may treat as authoritative even when the underlying data is ambiguous.
- **TECH-3 Employees can game or evade the monitoring signals** (likelihood medium, impact medium): Because the system observes only endpoint activity and periodic captures, users can suppress, route around, or optimize for visible activity patterns, making the metric easy to manipulate while still appearing legitimate.
- **TECH-4 Endpoint and identity integration may be brittle at 800-user scale** (likelihood medium, impact medium): Capturing app usage and screenshots across mixed device fleets, VPN states, and identity sources can create device drift, missing telemetry, duplicated users, and high support load if enrollment, permissions, and sync are not standardized.

_Technical: risk → mitigation map_

```mermaid
flowchart LR
    TECH_1["TECH-1: Unreliable activity signals create misleading per-person scor…"]:::critical
    TECH_2["TECH-2: AI focus scoring can amplify noise, bias, and hallucinated in…"]:::critical
    TECH_3["TECH-3: Employees can game or evade the monitoring signals"]:::medium
    TECH_4["TECH-4: Endpoint and identity integration may be brittle at 800-user…"]:::medium
    M1("Validate each signal against ground-truth samples from representative…")
    TECH_1 --> M1
    M2("Keep screenshots and app time as raw audit signals only; avoid conver…")
    TECH_1 --> M2
    M3("Use a transparent, rules-based scoring prototype first, with explicit…")
    TECH_2 --> M3
    M4("Require human review with access to underlying evidence and model unc…")
    TECH_2 --> M4
    M5("Assume the metric is gamable and design it as a coarse operational ai…")
    TECH_3 --> M5
    M6("Monitor for abnormal patterns such as scripted input, rapid app-switc…")
    TECH_3 --> M6
    M7("Define a single source of truth for identity and device enrollment, a…")
    TECH_4 --> M7
    M8("Build telemetry health checks, backfill logic, and clear failure-stat…")
    TECH_4 --> M8
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef medium fill:#fff3cd,stroke:#b8860b,color:#000
```

Open questions:
- What endpoints and identity systems must the tool integrate with (MDM/EDR, SSO, directory, VPN), and how standardized is the device fleet across Germany?
- What exact activities should count as "focus," and are there role-specific differences that require separate scoring models or rules?
- Will screenshots be captured at fixed intervals or event-based, and what proportion of the workday is expected to be observable on-screen for each role?
- What baseline accuracy, false-positive/negative thresholds, and human-review process would the organization require before any score is shown to team leads?
- Assumption: if no validated ground truth exists, the current signals should be treated as exploratory analytics only, not as a decision-grade performance metric.

### Security & Compliance specialist

- **SEC-1 Employee surveillance may lack a valid GDPR/legal basis in Germany and trigger co-determination constraints** (likelihood high, impact high): For a Germany-heavy workforce, continuous app tracking, periodic screenshots, and individual AI-derived focus scores for manager review create a high-risk employee monitoring regime that is unlikely to rely on freely given consent and may be challenged under GDPR, German employment privacy rules, and mandatory works council participation.
- **SEC-2 Screenshots and focus scores create excessive data collection and purpose-creep risk** (likelihood high, impact high): Periodic screenshots can capture personal messages, special-category data, customer information, and home-environment details, while weekly per-person focus scores invite reuse for performance management or disciplinary decisions beyond any stated productivity purpose.
- **SEC-3 AI scoring introduces profiling and heightened transparency/auditability obligations** (likelihood medium, impact high): Generating individual focus scores for team leads is employee profiling that may require additional transparency, explainability, human review safeguards, and documented testing for bias, accuracy, and proportionality, especially if the scores materially influence evaluation or treatment of employees.
- **SEC-4 Vendor processing, retention, and cross-border transfers may expose confidential employee and business data** (likelihood medium, impact high): A monitoring vendor receiving screenshots, usage telemetry, and AI outputs may process sensitive employee and business information outside the EEA or through subprocessors, creating transfer, security, retention, and access-governance risks that are acute given weekly manager-level review of named individuals.

_Security & Compliance: risk → mitigation map_

```mermaid
flowchart LR
    SEC_1["SEC-1: Employee surveillance may lack a valid GDPR/legal basis in Ger…"]:::critical
    SEC_2["SEC-2: Screenshots and focus scores create excessive data collection…"]:::critical
    SEC_3["SEC-3: AI scoring introduces profiling and heightened transparency/au…"]:::high
    SEC_4["SEC-4: Vendor processing, retention, and cross-border transfers may e…"]:::high
    M1("Complete a DPIA and German labor/privacy legal assessment before roll…")
    SEC_1 --> M1
    M2("Reduce the monitoring model to the least intrusive design possible—av…")
    SEC_1 --> M2
    M3("Eliminate or heavily constrain screenshots (for example, event-based…")
    SEC_2 --> M3
    M4("Define and enforce narrow purpose limitation in policy and system con…")
    SEC_2 --> M4
    M5("Provide clear notice on how the score is produced, what data it uses,…")
    SEC_3 --> M5
    M6("Maintain auditable documentation of model logic, validation, access t…")
    SEC_3 --> M6
    M7("Require a robust DPA, full subprocessor transparency, EU data residen…")
    SEC_4 --> M7
    M8("Apply strict role-based access, short retention with automatic deleti…")
    SEC_4 --> M8
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
```

Open questions:
- What exact business purpose is being relied on for this tool in Germany: security/compliance, workload planning, productivity improvement, or performance management? The necessity/proportionality assessment depends on this.
- Will screenshots be full-screen, how often are they captured, are they blurred/redacted, and can employees pause monitoring during breaks or personal activity?
- Are the AI focus scores used only as an informational signal, or can they influence performance reviews, promotions, compensation, disciplinary action, or termination?
- What is the proposed GDPR lawful basis, and has the company assumed consent? For employees in Germany, consent is often not freely given in the employment context.
- Has the works council already been engaged on a draft works agreement, and what limits on individual monitoring, scoring, and manager access are being discussed?
- Where will data be hosted and accessed, which vendor/subprocessors are involved, and will any data or support access occur outside the EEA/UK?
- What retention periods are planned for raw screenshots, app activity logs, and derived scores, and is there a documented deletion schedule?
- Will the vendor use customer data to train or improve its AI models, and can that be contractually disabled?
- Has a DPIA been started, and does the organization expect screenshots to capture customer data, private communications, or special-category data incidentally?
- Who exactly can view named employee data and screenshots—team leads only, HR, security, executives—and will access be logged and periodically reviewed?

### Adoption & Change Management specialist

- **ADOPT-1 Trust and retention backlash from perceived surveillance** (likelihood high, impact high): For a mostly Germany-based remote workforce, periodic screenshots plus individual weekly AI focus scores are very likely to be experienced as intrusive monitoring rather than support, damaging morale and increasing voluntary attrition in an already contentious rollout.
- **ADOPT-2 Works council resistance can stall or delegitimize adoption** (likelihood high, impact high): Because the initiative affects employee monitoring and performance perception in Germany, works council opposition could substantially delay implementation or cause employees to reject the tool even if technically deployed.
- **ADOPT-3 Manager misuse of weekly scores will distort behavior and harm remote culture** (likelihood high, impact high): Giving team leads weekly per-person focus scores creates a strong risk that managers will over-index on the metric in 1:1s, performance discussions, or return-to-office pressure, reducing psychological safety and encouraging presenteeism over real outcomes.
- **ADOPT-4 Low workflow fit and weak value proof may cause change failure** (likelihood high, impact medium): Active-app time, screenshots, and AI focus scoring are unlikely to map cleanly to knowledge-work productivity across varied roles, so employees and managers may see the tool as unfair noise unless the company can prove it improves work rather than merely measures activity.

_Adoption & Change Management: risk → mitigation map_

```mermaid
flowchart LR
    ADOPT_1["ADOPT-1: Trust and retention backlash from perceived surveillance"]:::critical
    ADOPT_2["ADOPT-2: Works council resistance can stall or delegitimize adoption"]:::critical
    ADOPT_3["ADOPT-3: Manager misuse of weekly scores will distort behavior and ha…"]:::critical
    ADOPT_4["ADOPT-4: Low workflow fit and weak value proof may cause change failu…"]:::high
    M1("Re-scope the initiative away from individual surveillance features wh…")
    ADOPT_1 --> M1
    M2("Run a formal change plan with early employee/works-council involvemen…")
    ADOPT_1 --> M2
    M3("Engage the works council as a co-designer of guardrails, use cases, a…")
    ADOPT_2 --> M3
    M4("Document and communicate strict boundaries on purpose, review frequen…")
    ADOPT_2 --> M4
    M5("Limit score use to narrowly defined coaching contexts with explicit p…")
    ADOPT_3 --> M5
    M6("Train managers before rollout on interpreting weak signals, avoiding…")
    ADOPT_3 --> M6
    M7("Pilot with a small, representative group and predefine success measur…")
    ADOPT_4 --> M7
    M8("Tailor or exclude roles where the signals are a poor proxy for work,…")
    ADOPT_4 --> M8
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
```

Open questions:
- What business problem is the company specifically trying to solve: performance management, capacity planning, compliance, employee support, or something else?
- Assumption: the proposed weekly 'focus score' would be visible at individual employee level to direct managers/team leads; please confirm exact audiences and uses.
- Has the works council been engaged only as a reviewer, or is it already co-designing scope, safeguards, and acceptable use cases?
- Which employee groups/roles are in scope, and are there role types where active-app time or screenshots would be especially misleading as a productivity proxy?
- Will the data be used in any formal people processes such as performance reviews, disciplinary action, promotion, compensation, or return-to-office decisions?
- What is the current baseline on employee trust, engagement, remote-work sentiment, and regretted attrition, so adoption impact can be measured?
- What manager training, employee communication, and appeal/challenge mechanisms are planned if employees believe a score or screenshot misrepresents their work?
- Assumption: the initiative is already contentious internally and may affect retention; is there any pulse-survey or turnover evidence quantifying that risk today?

### Synthesizer: overlaps and conflicts resolved

- All specialists converge on a high-risk assessment; where technical validity and adoption impact differ, the more cautious view was adopted that the signals are not decision-grade and are likely to damage trust if used individually.
- Technical findings treat the score as unreliable, while security/adoption findings emphasize governance and misuse; these were merged into a single risk that the score should not be used for performance decisions until validated and tightly constrained.

</details>
