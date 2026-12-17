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
- **Heavier model used for:** `specialist_security` (planner requested heavier model: The initiative involves invasive employee surveillance, personal data collection, and potential legal exposure under German/EU employment and privacy rules.); `specialist_adoption` (planner requested heavier model: The topic is already generating strong internal conflict and threatened employee departures, making stakeholder backlash a high-stakes adoption risk.)

---

## Summary

Overall risk is high. The biggest issues are legal/compliance exposure in Germany with an active works council dispute, plus the likelihood that screenshots and AI focus scores will be seen as intrusive and unfair. Even if deployed technically, the tool is likely to produce misleading scores, invite manager misuse and gaming, and damage trust and adoption.

## Key Risks

- **R1. Unlawful employee monitoring** (critical; Security & Compliance, Adoption & Change Management): For a Germany-based workforce, continuous app tracking, screenshots, and individual AI focus scores are likely to require a strong necessity/proportionality case, robust transparency, and works council co-determination. Proceeding without that basis creates high GDPR and labor-law exposure.
- **R2. Intrusive data collection and confidentiality** (high; Security & Compliance): Periodic screenshots and detailed telemetry may capture private communications, third-party personal data, and sensitive business information far beyond what is needed for productivity assessment. This raises high minimization, retention, and confidentiality risk.
- **R3. Focus scores will misrepresent productivity** (high; Technical, Adoption & Change Management): Active-application time and screenshots are weak proxies for real output, especially in collaborative, meeting-heavy, support, or thinking-intensive roles. The AI score is likely to produce false positives, false negatives, and systematic bias across work styles.
- **R4. Manager misuse of individual scores** (high; Security & Compliance, Adoption & Change Management): Weekly named scores shown to team leads invite overreliance in performance conversations and may be used punitively or inconsistently. That creates fairness concerns and increases legal and employee-relations exposure.
- **R5. Employee trust and works council backlash** (high; Adoption & Change Management, Security & Compliance): In a mostly Germany-based workforce already in dispute, the tool will likely be experienced as surveillance rather than support. Resistance could slow, block, or undermine adoption and damage morale, collaboration, and retention.
- **R6. Metric gaming and signal degradation** (medium; Technical, Adoption & Change Management): Once employees understand the measurement, they can optimize visible activity rather than meaningful work, which will erode the validity of the score over time. Weekly reporting makes the system a clear target for gaming.
- **R7. Telemetry reliability and coverage gaps** (medium; Technical): Screenshots and app tracking can be incomplete or noisy across multi-monitor, VDI, locked-screen, and privacy-preserving setups. Missing or inconsistent data will make scores unstable and difficult to defend.

## Recommended Mitigations

- Run a feature-by-feature DPIA and lawful-basis review, and do not proceed until a German labor-law and works-council-compliant agreement is in place. _(addresses R1, R2, R4, R5)_
- Disable screenshots by default or strictly redact and minimize them, with short retention and working-hours-only collection. _(addresses R2, R1)_
- Replace the single individual focus score with role-specific, outcome-based indicators or team-level trends, and validate them against real business results before any rollout. _(addresses R3, R4, R5)_
- Prohibit use of scores as the sole or primary input to performance, promotion, compensation, or disciplinary decisions, and require documented human review. _(addresses R4, R1)_
- Engage the works council early in design, run a volunteer pilot, and use a joint governance forum to decide whether to proceed, modify, or stop. _(addresses R1, R5, R3)_
- Test scoring fairness across roles, tools, and working patterns, and exclude contexts where screen activity is not a credible proxy for contribution. _(addresses R3, R6)_
- Add strong access controls, immutable audit logs, and clear employee notices covering purpose, recipients, rights, and escalation paths. _(addresses R1, R2, R4)_
- Pilot on company-managed devices only, instrument completeness and gaming signals, and treat missing or ambiguous telemetry as unknown rather than inferred. _(addresses R6, R7, R3)_

_Risk → mitigation map (node colour = severity)_

```mermaid
flowchart LR
    R1["R1: Unlawful employee monitoring"]:::critical
    R2["R2: Intrusive data collection and confidentiality"]:::high
    R3["R3: Focus scores will misrepresent productivity"]:::high
    R4["R4: Manager misuse of individual scores"]:::high
    R5["R5: Employee trust and works council backlash"]:::high
    R6["R6: Metric gaming and signal degradation"]:::medium
    R7["R7: Telemetry reliability and coverage gaps"]:::medium
    M1("Run a feature-by-feature DPIA and lawful-basis review, and do not pro…")
    R1 --> M1
    R2 --> M1
    R4 --> M1
    R5 --> M1
    M2("Disable screenshots by default or strictly redact and minimize them,…")
    R2 --> M2
    R1 --> M2
    M3("Replace the single individual focus score with role-specific, outcome…")
    R3 --> M3
    R4 --> M3
    R5 --> M3
    M4("Prohibit use of scores as the sole or primary input to performance, p…")
    R4 --> M4
    R1 --> M4
    M5("Engage the works council early in design, run a volunteer pilot, and…")
    R1 --> M5
    R5 --> M5
    R3 --> M5
    M6("Test scoring fairness across roles, tools, and working patterns, and…")
    R3 --> M6
    R6 --> M6
    M7("Add strong access controls, immutable audit logs, and clear employee…")
    R1 --> M7
    R2 --> M7
    R4 --> M7
    M8("Pilot on company-managed devices only, instrument completeness and ga…")
    R6 --> M8
    R7 --> M8
    R3 --> M8
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
    classDef medium fill:#fff3cd,stroke:#b8860b,color:#000
```

## Open Questions

- What exact business problem is management trying to solve, and what outcome metric would demonstrate success?
- Will the tool be limited to company-managed devices, or also used on BYOD/private devices?
- Will any individual output be used in performance reviews, disciplinary processes, promotions, compensation, or termination decisions?
- Which roles and work patterns are in scope, and are any clearly unsuitable for screen-based productivity measurement?
- What is the current status of works council consultation, and is a formal workplace agreement planned before any pilot or rollout?
- Where will data be hosted, which vendor or subprocessors will access it, and will any data be used to train the vendor's models?
- What retention periods, manager access scopes, and employee appeal mechanisms are proposed?
- What evidence threshold will the company accept to prove the tool improves productivity rather than merely visible activity?

---

<details>
<summary>Plan and specialist outputs</summary>

### Plan

Refined question: Management is considering a remote-employee productivity monitoring tool that records active application time, captures periodic screenshots, and uses AI to generate per-person focus scores shown weekly to team leads. The company has about 800 employees, mostly in Germany, and there is an active internal dispute with a works council involved.

- **Technical:** Assess the technical risks of the monitoring tool, including the reliability and validity of active-application tracking, periodic screenshots, and AI-based 'focus' scoring; false positives/false negatives; bias across roles, working styles, and tools; data integration and completeness; scalability for ~800 employees; system reliability; and the likelihood that the score will be misleading or gamed.
- **Security & Compliance:** Assess privacy, data protection, and governance risks for employee monitoring in Germany, including GDPR compliance, lawful basis, proportionality/minimization, transparency, retention, access control, auditability, cross-border/vendor risk, employee confidentiality, and works council/employee representation obligations. Also consider the sensitivity of screenshots and behavioral data and whether individual scores create legal exposure. **Heavier model requested:** The initiative involves invasive employee surveillance, personal data collection, and potential legal exposure under German/EU employment and privacy rules.
- **Adoption & Change Management:** Assess people and change-management risks: employee trust, morale, perceived surveillance, potential attrition, manager usage of weekly individual scores, fairness perceptions, impact on remote-work culture, likely resistance from the works council and staff, training needs, and whether the tool will improve or undermine productivity and collaboration. **Heavier model requested:** The topic is already generating strong internal conflict and threatened employee departures, making stakeholder backlash a high-stakes adoption risk.

### Technical specialist

- **TECH-1 Focus score may be a poor proxy for productivity** (likelihood high, impact high): Active-application time, screenshots, and an AI-generated weekly score can easily diverge from real output, especially for roles involving meetings, collaboration, support, review, or deep thinking away from the keyboard. This creates a high risk that the score will be misleading to team leads and will systematically produce false positives and false negatives.
- **TECH-2 Bias across roles, working styles, and tools** (likelihood high, impact high): The combination of application tracking and screenshots will favor keyboard-heavy, single-application work and penalize employees who spend time in meetings, whiteboards, documentation, phone calls, design tools, or secure environments where screenshots are blank or restricted. The AI layer may amplify these differences if it infers "focus" from superficial visual cues rather than actual work context.
- **TECH-3 Screenshot and app telemetry will be incomplete or noisy** (likelihood high, impact medium): Periodic screenshots and active-window tracking can miss work that happens outside monitored apps, misclassify split-screen or remote-desktop sessions, and produce gaps from screen locks, multiple monitors, virtual machines, or privacy-preserving configurations. This reduces data completeness and can make the AI score unstable or inconsistent employee to employee.
- **TECH-4 Gaming and adaptation will degrade validity over time** (likelihood high, impact medium): Once employees know the signals, they can optimize for the metric rather than the work: keeping high-visibility apps open, avoiding useful but score-lowering tools, or timing activity to screenshots. This is especially likely when a weekly score is shown to team leads, because the system creates a clear target for metric gaming.
- **TECH-5 Scalability and reliability risk in weekly score generation pipeline** (likelihood medium, impact medium): For about 800 employees, the system must collect high-frequency telemetry, store and process screenshots, run AI inference, and publish weekly summaries reliably. Failures in ingestion, OCR/vision processing, or model services can lead to missing weeks, delayed scores, or inconsistent outputs that team leads may treat as authoritative.

_Technical: risk → mitigation map_

```mermaid
flowchart LR
    TECH_1["TECH-1: Focus score may be a poor proxy for productivity"]:::critical
    TECH_2["TECH-2: Bias across roles, working styles, and tools"]:::critical
    TECH_3["TECH-3: Screenshot and app telemetry will be incomplete or noisy"]:::high
    TECH_4["TECH-4: Gaming and adaptation will degrade validity over time"]:::high
    TECH_5["TECH-5: Scalability and reliability risk in weekly score generation p…"]:::medium
    M1("Define role-specific productivity signals before any rollout and avoi…")
    TECH_1 --> M1
    M2("Validate the score against outcome-based measures for each job family…")
    TECH_1 --> M2
    M3("Expose component metrics and confidence intervals so leads can see un…")
    TECH_1 --> M3
    M4("Segment scoring by role and work pattern, with separate baselines for…")
    TECH_2 --> M4
    M5("Test for systematic score differences across teams, tools, schedules,…")
    TECH_2 --> M5
    M6("Exclude or specially handle applications and contexts that are known…")
    TECH_2 --> M6
    M7("Instrument and monitor data completeness explicitly, including missin…")
    TECH_3 --> M7
    M8("Require a pilot across the real fleet to quantify coverage on laptops…")
    TECH_3 --> M8
    M9("Treat missing or ambiguous telemetry as unknown rather than imputing…")
    TECH_3 --> M9
    M10("Use multiple weakly correlated signals and rotate or conceal some mea…")
    TECH_4 --> M10
    M11("Continuously monitor for suspicious patterns such as mouse jiggling,…")
    TECH_4 --> M11
    M12("Recalibrate models regularly and compare scores to downstream outcome…")
    TECH_4 --> M12
    M13("Design for graceful degradation so raw telemetry and simple summaries…")
    TECH_5 --> M13
    M14("Set service-level objectives for ingestion latency, completeness, and…")
    TECH_5 --> M14
    M15("Load-test end-to-end processing at full population size and a few mul…")
    TECH_5 --> M15
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
    classDef medium fill:#fff3cd,stroke:#b8860b,color:#000
```

Open questions:
- What specific employee roles and work patterns are in scope, and are there known exceptions such as field work, customer support, or meeting-heavy functions?
- What data sources will the tool integrate with beyond app usage and screenshots, and what is the expected completeness/quality of each source on the current device fleet?
- What is the intended definition of "focus" and what external outcome will it be validated against before any rollout?
- Will screenshots be taken on all devices and operating systems, including multi-monitor, VDI, and locked-screen scenarios, and how will missing/blocked captures be handled?
- What volume and retention requirements apply for screenshots and telemetry, and is there an estimate for storage and AI processing cost at 800 employees with the proposed sampling rate?

### Security & Compliance specialist

- **SEC-1 Unlawful or weak legal basis for employee monitoring** (likelihood high, impact high): For a Germany-based workforce, continuous application tracking, screenshots, and AI-derived per-person focus scores are likely to be viewed as intrusive employee monitoring that requires strict necessity and proportionality under GDPR and German employee data protection rules. Reliance on employee consent would likely be invalid in an employment context, and the active works council dispute materially increases legal and enforcement exposure if deployment proceeds without a defensible basis and co-determination process.
- **SEC-2 Disproportionate collection of sensitive employee and third-party data** (likelihood high, impact high): Periodic screenshots and detailed behavioral telemetry can capture special-category data, private communications, trade secrets, customer information, and data about third parties unrelated to the monitoring purpose. This creates high confidentiality and minimization risk because the tool may collect far more personal and business-sensitive data than needed to assess productivity.
- **SEC-3 Individual AI focus scores may trigger legal and labor-law exposure** (likelihood high, impact high): Weekly per-person focus scores shown to team leads create a meaningful risk of profiling employees and influencing performance management or disciplinary decisions in a way that may be inaccurate, non-transparent, or unfair. If the score is used to evaluate individuals, it may raise GDPR Article 22-adjacent concerns, transparency obligations, and labor-law disputes over automated or opaque assessment of workers.
- **SEC-4 Insufficient transparency, access restriction, and auditability** (likelihood medium, impact high): Because managers would receive weekly individual scores and the system may store screenshots and detailed logs, weak role design or poor audit trails could lead to overbroad internal surveillance, misuse, and inability to demonstrate compliance to regulators or the works council. In an employee-monitoring context, lack of precise notices, access logging, and review controls is particularly difficult to defend.
- **SEC-5 Vendor and cross-border transfer risk** (likelihood medium, impact high): If the monitoring vendor or its sub-processors host data outside the EEA or use collected employee data to train models or improve services, the company may face unlawful international transfers, excessive processor use, and loss of control over highly sensitive workforce data. Screenshot content and behavioral profiles materially raise the severity of any vendor-side breach or misuse.

_Security & Compliance: risk → mitigation map_

```mermaid
flowchart LR
    SEC_1["SEC-1: Unlawful or weak legal basis for employee monitoring"]:::critical
    SEC_2["SEC-2: Disproportionate collection of sensitive employee and third-pa…"]:::critical
    SEC_3["SEC-3: Individual AI focus scores may trigger legal and labor-law exp…"]:::critical
    SEC_4["SEC-4: Insufficient transparency, access restriction, and auditability"]:::high
    SEC_5["SEC-5: Vendor and cross-border transfer risk"]:::high
    M1("Perform and document a DPIA and legal basis assessment specifically f…")
    SEC_1 --> M1
    M2("Do not rely on employee consent as the primary basis; validate an alt…")
    SEC_1 --> M2
    M3("Engage the works council before rollout and conclude the required co-…")
    SEC_1 --> M3
    M4("Disable screenshots by default or replace them with less intrusive ag…")
    SEC_2 --> M4
    M5("Limit collection to the minimum data fields, shortest sampling freque…")
    SEC_2 --> M5
    M6("Define and enforce short retention periods with automatic deletion, e…")
    SEC_2 --> M6
    M7("Prohibit use of AI scores as the sole or primary basis for performanc…")
    SEC_3 --> M7
    M8("Provide clear explanations to employees and managers on what inputs a…")
    SEC_3 --> M8
    M9("Consider restricting outputs to team-level trends or heavily contextu…")
    SEC_3 --> M9
    M10("Implement strict role-based access so only a small, authorized group…")
    SEC_4 --> M10
    M11("Maintain immutable audit logs for access, exports, score changes, and…")
    SEC_4 --> M11
    M12("Provide granular privacy notices and internal policies explaining pur…")
    SEC_4 --> M12
    M13("Complete a processor due diligence review covering hosting locations,…")
    SEC_5 --> M13
    M14("Require a robust DPA with clear processor instructions, prohibition o…")
    SEC_5 --> M14
    M15("Prefer EEA-only hosting and support, and verify technical measures su…")
    SEC_5 --> M15
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
```

Open questions:
- Will the tool be deployed on company-managed devices only, or also on BYOD/private devices? This materially affects proportionality and confidentiality assessment.
- What exact business purpose is claimed for each feature: time tracking, screenshots, and AI focus scores? Necessity must be assessed feature by feature rather than for the tool as a whole.
- Will any output be used in performance reviews, disciplinary processes, promotions, compensation, or termination decisions? If yes, the legal exposure for individual scoring increases significantly.
- What is the current status of works council consultation, and is a Betriebsvereinbarung/workplace agreement planned before any pilot or rollout?
- Where will data be hosted, which vendor/subprocessors will access it, and will any data be used to train or improve the vendor's AI models?
- What retention periods, manager access scopes, and employee transparency/appeal mechanisms are currently proposed?
- Assumption: most employees are in Germany and therefore German labor law and works council co-determination obligations are central to the assessment.

### Adoption & Change Management specialist

- **ADOPT-1 Employee trust collapse from perceived surveillance** (likelihood high, impact high): For a mostly Germany-based workforce, periodic screenshots and weekly individual focus scores are likely to be experienced as intrusive monitoring rather than support, especially during an active dispute. This can quickly damage trust in leadership, reduce morale, and trigger disengagement or voluntary attrition among remote employees.
- **ADOPT-2 Strong resistance from works council and staff slows or blocks adoption** (likelihood high, impact high): Because a works council is already actively involved in an internal dispute, this initiative is likely to become a flashpoint for broader labour-relations conflict. Even if technically deployable, organisational resistance could prevent consistent use, create workarounds, and consume leadership attention.
- **ADOPT-3 Weekly individual AI scores may be misused by managers** (likelihood high, impact high): Showing per-person focus scores weekly to team leads invites overreliance on a simplified metric for performance conversations, especially under delivery pressure. Managers may use the scores inconsistently or punitively, creating fairness concerns and harming psychological safety and collaboration.
- **ADOPT-4 Perceived unfairness for different roles and work styles** (likelihood high, impact high): Active application time and screenshots are poor proxies for value in many knowledge-work roles, collaborative work, thinking time, mentoring, and cross-functional coordination. Employees whose work is less screen-active or more interrupt-driven may feel unfairly judged, undermining acceptance and team cohesion.
- **ADOPT-5 Productivity gains may be offset by reduced collaboration and remote-work culture damage** (likelihood medium, impact high): Employees who feel watched often optimise for looking active rather than doing the most valuable work, which can suppress experimentation, informal collaboration, and necessary offline thinking. In a remote environment, that dynamic can undermine the autonomy and trust that make distributed work effective.

_Adoption & Change Management: risk → mitigation map_

```mermaid
flowchart LR
    ADOPT_1["ADOPT-1: Employee trust collapse from perceived surveillance"]:::critical
    ADOPT_2["ADOPT-2: Strong resistance from works council and staff slows or bloc…"]:::critical
    ADOPT_3["ADOPT-3: Weekly individual AI scores may be misused by managers"]:::critical
    ADOPT_4["ADOPT-4: Perceived unfairness for different roles and work styles"]:::critical
    ADOPT_5["ADOPT-5: Productivity gains may be offset by reduced collaboration an…"]:::high
    M1("Do not position the tool as individual surveillance; if pursued at al…")
    ADOPT_1 --> M1
    M2("Run a formal employee and works-council consultation before rollout,…")
    ADOPT_1 --> M2
    M3("Pilot with a small volunteer group and measure trust, morale, and ret…")
    ADOPT_1 --> M3
    M4("Engage the works council at design stage, not after selection, and co…")
    ADOPT_2 --> M4
    M5("Prepare alternative options that address productivity concerns with l…")
    ADOPT_2 --> M5
    M6("Establish a joint governance forum with employee representation to re…")
    ADOPT_2 --> M6
    M7("Prohibit use of focus scores for performance ratings, disciplinary ac…")
    ADOPT_3 --> M7
    M8("Train managers on the limits of the metric, appropriate interpretatio…")
    ADOPT_3 --> M8
    M9("Require HR or a governance body to review manager usage patterns and…")
    ADOPT_3 --> M9
    M10("Map which job families, tasks, and working patterns the tool would sy…")
    ADOPT_4 --> M10
    M11("If any pilot proceeds, exclude roles where screen activity is not a c…")
    ADOPT_4 --> M11
    M12("Communicate explicitly that low visible activity or lower scores do n…")
    ADOPT_4 --> M12
    M13("Define upfront how success will be measured beyond screen activity, i…")
    ADOPT_5 --> M13
    M14("Time-box any pilot with stop/go criteria that include negative effect…")
    ADOPT_5 --> M14
    M15("Consider lower-intrusion interventions first, such as manager capabil…")
    ADOPT_5 --> M15
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
```

Open questions:
- What specific business problem is management trying to solve: low output, missed deadlines, customer impact, uneven manager oversight, or something else?
- Assumption: the proposed weekly focus scores would be visible at named individual level to team leads; please confirm whether any aggregation or anonymisation is planned.
- What is the current trust baseline in employee surveys, especially for leadership, remote work, and change fatigue?
- Has the works council been engaged on principles and acceptable boundaries already, or only informed of a preferred solution?
- Which employee groups would be in scope, and are there role types where active application time is clearly not a meaningful indicator of contribution?
- How does management intend managers to use the weekly scores in practice, and what decisions would explicitly be out of bounds?
- What evidence would the organisation accept that the tool is improving productivity rather than merely increasing visible activity?
- What training and communications capacity exists for managers and employees, including support for difficult conversations and handling resistance during any pilot?

### Synthesizer: overlaps and conflicts resolved

- Merged the technical, security, and adoption findings about the individual focus score being misleading, biased, and prone to manager misuse into one primary risk focused on invalid assessment and downstream decisions.
- Prioritized the more cautious legal assessment: because the workforce is mostly in Germany and a works council dispute is active, lack of co-determination and a defensible necessity basis is treated as a critical blocker rather than a moderate compliance concern.
- Treated screenshots as a high-risk collection method by default; recommendations that rely on screenshots for monitoring are not favored unless they are demonstrably necessary and heavily minimized.
- Combined employee trust collapse and works council resistance into a single adoption risk, since both stem from the same surveillance perception and are likely to reinforce each other.

</details>
