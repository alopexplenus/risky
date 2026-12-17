# Example: Self hosted CI runners

Input: [`cases/02-self-hosted-ci-runners.md`](../cases/02-self-hosted-ci-runners.md)

> We are a 60-person software company and plan to move our CI from GitHub-hosted runners to self-hosted runners on our own Kubernetes cluster.
>
> - Goal: cut CI costs by roughly 40% and get faster builds through bigger machines and warm caches.
> - About 120 repositories, mostly TypeScript and Go; a few public open-source repositories.
> - The platform team has two engineers.
>
> What risks should we consider before migrating?

- **Model:** `gpt-5.4-mini` · **escalation:** `gpt-5.4` (max 2/run) · **generated:** 2026-12-17
- **Heavier model used for:** none

---

## Summary

Overall risk is high: the move could reduce costs and improve build times, but only if the company can safely operate self-hosted Kubernetes runners with strong isolation, tight credential control, and disciplined capacity management. The biggest priorities are protecting secrets and untrusted PRs, validating runner scalability against real CI demand, and proving that caches and operations actually deliver the expected performance and savings. With only two platform engineers, rollout should be phased and reversible.

## Key Risks

- **R1. Untrusted jobs can expose secrets** (critical; Security & Compliance, Technical, Adoption & Change Management): Self-hosted runners will execute arbitrary CI and pull-request code on company-owned infrastructure, creating a serious chance of secret theft, credential misuse, or cluster pivoting. Public open-source repositories increase this exposure because untrusted external contributors can trigger builds.
- **R2. Shared runner isolation is insufficient** (high; Security & Compliance, Technical): If jobs, caches, workspaces, and credentials are reused across repositories or trust levels, a compromised build can contaminate later builds or spread laterally across projects. The risk is amplified by warm caches and shared Kubernetes resources.
- **R3. Runner capacity and scaling may miss demand** (high; Technical, Adoption & Change Management): Autoscaling, provisioning, and teardown on Kubernetes can be hard to get right, especially with uneven load across 120 repositories and potential traffic spikes from public repos. If the cluster is sized for average demand, queue times rise; if sized for peak demand, cost savings shrink.
- **R4. Operational burden exceeds team capacity** (high; Technical, Adoption & Change Management): Running CI infrastructure, storage, monitoring, upgrades, and incident response on Kubernetes shifts meaningful ongoing work to a two-engineer platform team. If automation and ownership are not tightly constrained, toil and outages can offset cost savings and hurt developer experience.
- **R5. Build caches may not improve speed** (medium; Technical): Warm caches can help TypeScript and Go builds, but only if cache keys, invalidation, and storage are designed well. Poor cache design can cause stale dependencies, flaky builds, or negligible speed gains despite added complexity.
- **R6. CI behavior may lose developer trust** (medium; Adoption & Change Management, Technical): If self-hosted runners behave differently from GitHub-hosted runners, teams may see more flakes, inconsistent durations, or repo-specific quirks. Across many repositories, even small parity gaps can reduce confidence and slow adoption.
- **R7. Audit and compliance visibility may weaken** (medium; Security & Compliance, Technical): Self-hosted runners require stronger logging, artifact retention, and access auditing to support investigations and compliance expectations. Without this, it becomes difficult to reconstruct incidents or prove control effectiveness after a compromise.

## Recommended Mitigations

- Separate public/open-source repositories from private repos using distinct runner groups, namespaces, or clusters, and never share sensitive secrets across them. _(addresses R1, R2)_
- Use short-lived, least-privilege credentials and narrowly scoped Kubernetes RBAC for every runner and workflow. _(addresses R1, R2, R7)_
- Block secrets on forked pull requests and require explicit approval for any workflow that can access credentials or deploy artifacts. _(addresses R1, R2)_
- Adopt a mature runner autoscaling/controller solution and load test bursty CI traffic before migrating critical repositories. _(addresses R3, R4)_
- Measure current and target CI demand by repository, branch, and time-of-day, then set per-repo and global concurrency limits. _(addresses R3)_
- Pilot with a small set of repositories and keep a rollback path to GitHub-hosted runners until SLOs are met. _(addresses R4, R6)_
- Design cache strategies separately for Node and Go with deterministic invalidation and per-repo hit-rate monitoring. _(addresses R5, R6)_
- Centralize immutable logs for runner lifecycle events, job execution, secret access, and Kubernetes admin actions. _(addresses R7)_

_Risk → mitigation map (node colour = severity)_

```mermaid
flowchart LR
    R1["R1: Untrusted jobs can expose secrets"]:::critical
    R2["R2: Shared runner isolation is insufficient"]:::high
    R3["R3: Runner capacity and scaling may miss demand"]:::high
    R4["R4: Operational burden exceeds team capacity"]:::high
    R5["R5: Build caches may not improve speed"]:::medium
    R6["R6: CI behavior may lose developer trust"]:::medium
    R7["R7: Audit and compliance visibility may weaken"]:::medium
    M1("Separate public/open-source repositories from private repos using dis…")
    R1 --> M1
    R2 --> M1
    M2("Use short-lived, least-privilege credentials and narrowly scoped Kube…")
    R1 --> M2
    R2 --> M2
    R7 --> M2
    M3("Block secrets on forked pull requests and require explicit approval f…")
    R1 --> M3
    R2 --> M3
    M4("Adopt a mature runner autoscaling/controller solution and load test b…")
    R3 --> M4
    R4 --> M4
    M5("Measure current and target CI demand by repository, branch, and time-…")
    R3 --> M5
    M6("Pilot with a small set of repositories and keep a rollback path to Gi…")
    R4 --> M6
    R6 --> M6
    M7("Design cache strategies separately for Node and Go with deterministic…")
    R5 --> M7
    R6 --> M7
    M8("Centralize immutable logs for runner lifecycle events, job execution,…")
    R7 --> M8
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
    classDef medium fill:#fff3cd,stroke:#b8860b,color:#000
```

## Open Questions

- What is the current CI profile by repository: average and peak concurrency, job duration, and monthly runner spend?
- How many repositories are public/open-source, and do they require hard isolation from private CI workloads?
- What runner platform and Kubernetes isolation model will be used, including pod permissions, network controls, and credential handling?
- How are caches and dependency managers currently configured, and what hit rates are needed to realize the expected speedup?
- What are the target SLOs for queue time, build duration, and failure rate, and which repositories are most sensitive to regressions?
- What assumptions underlie the projected cost reduction, including node pricing, utilization, cache efficiency, and platform maintenance time?

---

<details>
<summary>Plan and specialist outputs</summary>

### Plan

Refined question: A 60-person software company is considering migrating CI from GitHub-hosted runners to self-hosted runners on its own Kubernetes cluster to reduce CI costs and improve build speed through larger machines and warm caches. The environment includes about 120 repositories, mostly TypeScript and Go, including a few public open-source repositories, and the platform team has two engineers.

- **Technical:** Assess the migration’s technical risks: runner provisioning and teardown on Kubernetes, build concurrency and queue times across ~120 repos, cache design and cache invalidation for TypeScript and Go, workload isolation, reliability and autoscaling, failure modes, network/storage bottlenecks, impact on developer experience, and whether the expected 40% cost reduction and faster builds are realistic given the platform team size.
- **Security & Compliance:** Assess security and compliance risks of self-hosted CI runners: secrets handling, token scope, least-privilege access, isolation between jobs/repositories, supply-chain exposure from running arbitrary code in pull requests, cluster hardening, auditability, backup/retention, and any additional risks introduced by public open-source repositories running on the same infrastructure.
- **Adoption & Change Management:** Assess adoption and organisational risks: impact on developer trust in CI results, changes to workflows and support burden, required training for engineers, expected operational load on the two-person platform team, rollout strategy across many repositories, stakeholder buy-in, and how to measure whether the migration actually improves speed and productivity.

### Technical specialist

- **TECH-1 Kubernetes runner lifecycle and autoscaling complexity** (likelihood high, impact high): Running CI on self-hosted runners in Kubernetes adds a control plane problem: pods must be provisioned quickly, registered correctly, and torn down reliably after each job. With only two platform engineers, misconfigurations or controller bugs can lead to stuck runners, orphaned pods, or slow scale-up that erodes the expected build-speed gains.
- **TECH-2 Concurrency and queue-time mismatch across ~120 repos** (likelihood high, impact high): A 60-person organization with 120 repositories can produce highly uneven CI demand, especially if a few repos dominate usage or if public open-source repos introduce unbounded external traffic. If the cluster is sized for average load, teams may see long queue times during spikes; if sized for peak load, the expected cost savings may shrink materially.
- **TECH-3 Cache design may not deliver the expected speedup** (likelihood high, impact medium): Warm caches can help TypeScript and Go builds, but only if the cache keys, eviction policy, and storage backend are aligned with dependency churn and branch behavior. Poor cache invalidation can cause stale or incorrect dependencies, while overly conservative invalidation can make the cache ineffective and add storage/network overhead.
- **TECH-4 Workload isolation and public repository exposure** (likelihood medium, impact high): A shared Kubernetes runner pool increases the blast radius of a compromised or malformed CI job. Public open-source repositories are especially important because untrusted pull requests can execute arbitrary build steps, which raises the need for strong isolation between jobs, namespaces, and secrets handling.
- **TECH-5 Reliability and cost assumptions may be optimistic for a two-engineer platform team** (likelihood medium, impact high): The stated 40% cost reduction and faster builds are plausible only if the team can operate runner infrastructure, storage, monitoring, and incident response without chronic toil. With two engineers, the operational overhead of tuning autoscaling, debugging flaky jobs, and maintaining cache/storage systems may offset a meaningful share of the savings and degrade developer experience if the platform becomes unstable.

_Technical: risk → mitigation map_

```mermaid
flowchart LR
    TECH_1["TECH-1: Kubernetes runner lifecycle and autoscaling complexity"]:::critical
    TECH_2["TECH-2: Concurrency and queue-time mismatch across ~120 repos"]:::critical
    TECH_3["TECH-3: Cache design may not deliver the expected speedup"]:::high
    TECH_4["TECH-4: Workload isolation and public repository exposure"]:::high
    TECH_5["TECH-5: Reliability and cost assumptions may be optimistic for a two-…"]:::high
    M1("Use a mature runner autoscaling/controller solution rather than bespo…")
    TECH_1 --> M1
    M2("Define hard timeouts and cleanup jobs for failed/aborted runners to p…")
    TECH_1 --> M2
    M3("Load test provisioning/teardown under bursty CI traffic before migrat…")
    TECH_1 --> M3
    M4("Measure current runner consumption by repo, branch, and time-of-day b…")
    TECH_2 --> M4
    M5("Set per-repo and global concurrency limits/quotas to prevent noisy-ne…")
    TECH_2 --> M5
    M6("Phase migration by moving high-volume repos first and validating queu…")
    TECH_2 --> M6
    M7("Design separate cache strategies for npm/yarn/pnpm and Go module/buil…")
    TECH_3 --> M7
    M8("Make cache invalidation deterministic on lockfile, toolchain, and dep…")
    TECH_3 --> M8
    M9("Measure cache hit rate and restore/save latency per repo to verify th…")
    TECH_3 --> M9
    M10("Isolate public/open-source CI into separate node pools or clusters fr…")
    TECH_4 --> M10
    M11("Use strict pod security, network policies, and ephemeral credentials…")
    TECH_4 --> M11
    M12("Avoid mounting long-lived credentials or shared writable volumes into…")
    TECH_4 --> M12
    M13("Pilot on a subset of repositories and compare real cost, queue time,…")
    TECH_5 --> M13
    M14("Track SLOs for job start latency, job success rate, and mean time to…")
    TECH_5 --> M14
    M15("Keep a rollback path to GitHub-hosted runners for critical repos unti…")
    TECH_5 --> M15
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
```

Open questions:
- What is the current CI profile by repository: average/peak concurrent jobs, job duration, and monthly runner spend?
- What Kubernetes environment is available today: cluster size, autoscaling model, node types, and storage/network performance characteristics?
- What runner platform is planned (for example, a specific autoscaling controller) and what is the expected operational ownership model?
- How are caches currently handled in GitHub-hosted CI, and what dependency managers/toolchain versions are used across the TypeScript and Go repos?
- How many of the ~120 repositories are public/open-source, and what isolation requirements apply to untrusted pull requests?
- Are there hard latency targets for CI queue time and build duration, and which repositories are most sensitive to regressions?
- What assumptions underlie the projected 40% cost reduction: node pricing, utilization target, cache hit rate, and engineering maintenance time?

### Security & Compliance specialist

- **SEC-1 Untrusted pull request code can exfiltrate secrets or pivot into the cluster** (likelihood high, impact high): Self-hosted runners will execute arbitrary repository and PR code on company-owned Kubernetes nodes, which materially increases the chance that a malicious or compromised build can read CI secrets, GitHub tokens, cloud credentials, or service-account tokens and use them to access internal systems. This is especially sensitive if public open-source repositories share the same runner fleet or namespace with private repositories.
- **SEC-2 Over-privileged GitHub and cloud credentials on runners** (likelihood high, impact high): If runner pods or their service accounts have broad GitHub permissions, registry access, or Kubernetes/cloud credentials, a single compromised job can read or modify many repositories and CI artifacts, or laterally move into the cluster. With 120 repositories and a small platform team, there is a strong risk of scope creep in token and RBAC design.
- **SEC-3 Insufficient isolation between jobs, repositories, and trust levels** (likelihood medium, impact high): Warm caches and larger shared machines improve speed, but they also create cross-job and cross-repository contamination risks if workspace data, Docker layer caches, package caches, or node/pod volumes are reused without strict isolation. A compromised job could tamper with cached dependencies or artifacts consumed by later builds, including from other repositories.
- **SEC-4 Public repository workflows increase supply-chain and reputational exposure** (likelihood high, impact medium): Open-source repositories running on the same infrastructure can receive untrusted external contributions, issue-triggered automation, and broader exposure of workflow definitions. If those repos share runner labels, caches, or secrets with internal projects, an attacker may target the public repo as the easiest path to sensitive internal CI assets.
- **SEC-5 Weak auditability and retention can hinder incident response and compliance** (likelihood medium, impact medium): Self-hosted runners often require custom logging, artifact retention, and access logging to prove who executed what, which secrets were exposed, and what code ran during a build. Without strong audit trails, it becomes difficult to investigate abuse, meet retention obligations, or demonstrate control effectiveness under GDPR or similar governance expectations.

_Security & Compliance: risk → mitigation map_

```mermaid
flowchart LR
    SEC_1["SEC-1: Untrusted pull request code can exfiltrate secrets or pivot in…"]:::critical
    SEC_2["SEC-2: Over-privileged GitHub and cloud credentials on runners"]:::critical
    SEC_3["SEC-3: Insufficient isolation between jobs, repositories, and trust l…"]:::high
    SEC_4["SEC-4: Public repository workflows increase supply-chain and reputati…"]:::high
    SEC_5["SEC-5: Weak auditability and retention can hinder incident response a…"]:::medium
    M1("Use separate runner pools or separate clusters for public/open-source…")
    SEC_1 --> M1
    M2("Do not expose secrets to workflows triggered from forked pull request…")
    SEC_1 --> M2
    M3("Run runners with short-lived, repository-scoped credentials and disab…")
    SEC_1 --> M3
    M4("Use least-privilege GitHub App installation tokens or short-lived OID…")
    SEC_2 --> M4
    M5("Bind runner service accounts to narrowly scoped Kubernetes RBAC and a…")
    SEC_2 --> M5
    M6("Separate credentials for build, deploy, and maintenance tasks, and ro…")
    SEC_2 --> M6
    M7("Use ephemeral runners/pods and immutable workspaces; wipe local state…")
    SEC_3 --> M7
    M8("Partition caches by repository, branch trust level, and workflow type…")
    SEC_3 --> M8
    M9("Avoid sharing privileged build nodes across unrelated repos; use dedi…")
    SEC_3 --> M9
    M10("Isolate public/open-source repositories in separate runner groups, na…")
    SEC_4 --> M10
    M11("Require code review and protected branches for workflows and any chan…")
    SEC_4 --> M11
    M12("Treat public repos as hostile by default: minimize secrets, disable p…")
    SEC_4 --> M12
    M13("Centralize immutable logs for runner lifecycle events, job execution,…")
    SEC_5 --> M13
    M14("Define retention periods for logs, artifacts, and caches, and ensure…")
    SEC_5 --> M14
    M15("Test incident-response procedures for runner compromise, including re…")
    SEC_5 --> M15
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
    classDef medium fill:#fff3cd,stroke:#b8860b,color:#000
```

Open questions:
- Will runners be shared across private repositories and public/open-source repositories, or will there be hard separation by cluster/namespace/runner group?
- What secrets are currently used in CI (cloud credentials, package registries, deployment keys), and can they be replaced with short-lived OIDC or per-job credentials?
- What level of access will runner pods have in Kubernetes (service account permissions, host networking, privileged containers, mounted Docker socket, access to node metadata)?
- How will workflows triggered by pull requests from forks be handled, especially for jobs that can access secrets or deploy artifacts?
- What logging, artifact retention, and audit controls are required for your regulatory or customer commitments, and who will own incident response for a compromised runner?

### Adoption & Change Management specialist

- **ADOPT-1 Reduced developer trust in CI reliability and parity** (likelihood high, impact high): Moving from GitHub-hosted runners to self-hosted Kubernetes runners can create skepticism if jobs behave differently, fail intermittently, or produce inconsistent results because of machine size, caching behavior, or cluster-specific quirks. That trust issue is especially sensitive for a mixed estate of 120 repos and a few public open-source projects, where contributors will quickly notice if CI is less predictable.
- **ADOPT-2 Workflow disruption across many repositories** (likelihood high, impact high): A migration across roughly 120 repositories will likely require changes to CI config, labels, secrets handling, caching paths, resource requests, and possibly concurrency assumptions. Even if the underlying pipeline logic stays the same, small differences can force repo-by-repo adjustments that slow teams down and create uneven adoption.
- **ADOPT-3 Support burden exceeds two-person platform capacity** (likelihood high, impact high): Self-hosted runners on Kubernetes shift operational responsibility to the platform team: capacity management, node and image maintenance, cache hygiene, autoscaling, outages, and troubleshooting failed jobs. With only two engineers, this can become a bottleneck if the new platform is not deliberately constrained and automated.
- **ADOPT-4 Insufficient training and unclear ownership for engineers** (likelihood medium, impact medium): Developers and repo maintainers will need to understand new runner labels, cache behavior, failure modes, and how to distinguish application failures from runner/platform failures. Without targeted training, teams may misdiagnose problems, create inconsistent configurations, or avoid using the new setup altogether.
- **ADOPT-5 Weak measurement of value could undermine stakeholder buy-in** (likelihood medium, impact high): The company wants lower CI cost and faster builds, but if the migration is not measured against a baseline, stakeholders may not see whether it actually improved developer productivity or just shifted effort onto the platform team. Public repo maintainers and engineering leaders may also question the change if savings are not clearly demonstrated.

_Adoption & Change Management: risk → mitigation map_

```mermaid
flowchart LR
    ADOPT_1["ADOPT-1: Reduced developer trust in CI reliability and parity"]:::critical
    ADOPT_2["ADOPT-2: Workflow disruption across many repositories"]:::critical
    ADOPT_3["ADOPT-3: Support burden exceeds two-person platform capacity"]:::critical
    ADOPT_4["ADOPT-4: Insufficient training and unclear ownership for engineers"]:::medium
    ADOPT_5["ADOPT-5: Weak measurement of value could undermine stakeholder buy-in"]:::high
    M1("Run a parallel period where a representative set of pipelines execute…")
    ADOPT_1 --> M1
    M2("Define and communicate acceptance criteria for parity (same toolchain…")
    ADOPT_1 --> M2
    M3("Publish a clear incident path and ownership model so developers know…")
    ADOPT_1 --> M3
    M4("Create a standardized runner interface and reference CI template that…")
    ADOPT_2 --> M4
    M5("Migrate in waves by repository type or team, starting with a small pi…")
    ADOPT_2 --> M5
    M6("Provide a self-service migration checklist and office hours so teams…")
    ADOPT_2 --> M6
    M7("Limit initial scope to a few high-value repositories and cap supporte…")
    ADOPT_3 --> M7
    M8("Automate provisioning, scaling, upgrades, and alerting as much as pos…")
    ADOPT_3 --> M8
    M9("Set up a lightweight support model with clear SLAs and an escalation…")
    ADOPT_3 --> M9
    M10("Provide short, role-based training: maintainers, developers, and plat…")
    ADOPT_4 --> M10
    M11("Document common failure patterns, debugging steps, and when to escala…")
    ADOPT_4 --> M11
    M12("Nominate a few early-adopter maintainers as champions to spread knowl…")
    ADOPT_4 --> M12
    M13("Baseline current CI cost, queue time, end-to-end build duration, fail…")
    ADOPT_5 --> M13
    M14("Track post-migration metrics by repository and workflow type, and rev…")
    ADOPT_5 --> M14
    M15("Define success thresholds up front, including both hard metrics (cost…")
    ADOPT_5 --> M15
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
    classDef medium fill:#fff3cd,stroke:#b8860b,color:#000
```

Open questions:
- How many CI jobs are currently run per day, and which repositories or workflows consume the most time and cost?
- What level of parity is required for public open-source repositories, especially around reliability, transparency, and contributor experience?
- Do the two platform engineers already own Kubernetes operations, or would this migration add a new operational domain for them?
- What existing CI metrics are available today for baseline comparison: queue time, build duration, flake rate, rerun rate, and developer satisfaction?
- Which teams or repositories are best suited for a pilot, and is there executive sponsorship to enforce a phased rollout?
- Are there constraints on training time or documentation adoption across the engineering org that might affect rollout speed?

### Synthesizer: overlaps and conflicts resolved

- Merged overlapping technical and security concerns about public repositories, untrusted pull requests, and shared runner isolation into two risks: secret exposure and insufficient isolation.
- Merged operational and adoption findings about limited platform capacity into a single risk centered on ongoing support burden and scaling complexity.
- Preferred the more cautious assessment for all likelihood/impact judgments where specialists differed in wording: assume the rollout is high-risk until pilot data proves otherwise.

</details>
