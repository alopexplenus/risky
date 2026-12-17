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

Overall risk is high: the migration can improve speed and cost, but only if runner isolation, permissions, and operations are redesigned carefully. The top priorities are preventing secret or cluster exposure from untrusted jobs, proving the Kubernetes runner fleet can be operated safely by a two-engineer team, and piloting caches and capacity before broad rollout.

## Key Risks

- **R1. Untrusted jobs can expose secrets** (critical; Security & Compliance, Technical): Self-hosted runners on a shared Kubernetes cluster can let PRs, forks, or public-repo contributions access secrets or pivot into internal services if trust boundaries are weak.
- **R2. Runner compromise can spread laterally** (high; Security & Compliance, Technical): A malicious or compromised build could escape its pod or use Kubernetes/network privileges to reach adjacent workloads if runners are not strongly isolated.
- **R3. Ops burden may exceed team capacity** (high; Technical, Adoption & Change Management): Operating autoscaling, images, compatibility, monitoring, and incident response for a self-hosted runner fleet is likely to overload a two-engineer platform team.
- **R4. Capacity and cache tuning may backfire** (medium; Technical, Adoption & Change Management): Mis-sized runners or poorly designed caches can cause queueing, noisy-neighbor effects, flaky builds, or slower performance than GitHub-hosted runners.
- **R5. Policy drift across 120 repos** (medium; Security & Compliance, Adoption & Change Management): Inconsistent runner labels, permissions, reusable workflows, and migration states across many repositories can create privilege escalation paths and a prolonged dual-CI transition.

## Recommended Mitigations

- Split trusted and untrusted workloads into separate runner pools, namespaces, node pools, and network policies. _(addresses R1, R2, R5)_
- Use ephemeral single-job runners with minimal RBAC, non-root execution, locked-down egress, and aggressive workspace teardown. _(addresses R1, R2, R3)_
- Pilot a small set of representative repositories first and compare queue time, runtime, flake rate, and support load against current baselines. _(addresses R3, R4, R5)_
- Baseline CPU, memory, and concurrency from current CI and autoscale from queue depth and historical job duration. _(addresses R3, R4)_
- Standardize org-wide GitHub policies, runner groups, and reusable workflow templates with periodic access reviews. _(addresses R1, R5)_
- Centralize audit logs and define retention for GitHub, Kubernetes, and runner activity. _(addresses R1, R2, R5)_

_Risk → mitigation map (node colour = severity)_

```mermaid
flowchart LR
    R1["R1: Untrusted jobs can expose secrets"]:::critical
    R2["R2: Runner compromise can spread laterally"]:::high
    R3["R3: Ops burden may exceed team capacity"]:::high
    R4["R4: Capacity and cache tuning may backfire"]:::medium
    R5["R5: Policy drift across 120 repos"]:::medium
    M1("Split trusted and untrusted workloads into separate runner pools, nam…")
    R1 --> M1
    R2 --> M1
    R5 --> M1
    M2("Use ephemeral single-job runners with minimal RBAC, non-root executio…")
    R1 --> M2
    R2 --> M2
    R3 --> M2
    M3("Pilot a small set of representative repositories first and compare qu…")
    R3 --> M3
    R4 --> M3
    R5 --> M3
    M4("Baseline CPU, memory, and concurrency from current CI and autoscale f…")
    R3 --> M4
    R4 --> M4
    M5("Standardize org-wide GitHub policies, runner groups, and reusable wor…")
    R1 --> M5
    R5 --> M5
    M6("Centralize audit logs and define retention for GitHub, Kubernetes, an…")
    R1 --> M6
    R2 --> M6
    R5 --> M6
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
    classDef medium fill:#fff3cd,stroke:#b8860b,color:#000
```

## Open Questions

- Will forked or public-repo contributions run on the same infrastructure as trusted internal branches, and if not, what is the isolation model?
- What Kubernetes environment and operational maturity already exist for node scaling, network policy, RBAC, and incident response?
- What are the current baseline CI cost, queue time, runtime, and flake rates, and which repositories are the best pilot candidates?
- Which GitHub Actions features and workflow patterns must remain supported exactly as-is, especially secrets, service containers, caching, and reusable workflows?
- What is the acceptable rollback threshold if speed, reliability, or support burden degrades during rollout?

---

<details>
<summary>Plan and specialist outputs</summary>

### Plan

Refined question: A 60-person software company is considering migrating CI from GitHub-hosted runners to self-hosted runners on its own Kubernetes cluster to reduce costs and improve build speed through larger machines and warm caches. The environment includes about 120 repositories, mostly TypeScript and Go, with a few public open-source repositories, and a two-engineer platform team.

- **Technical:** Assess the technical risks of moving CI to self-hosted runners on Kubernetes: runner architecture and isolation model, workload sizing for TypeScript/Go builds, cache design and cache invalidation, concurrency and queueing, build reliability and failure modes, Kubernetes operational overhead, autoscaling, observability, incident recovery, compatibility with GitHub Actions features, and whether the two-engineer platform team can sustain maintenance.
- **Security & Compliance:** Assess security and compliance risks of self-hosted CI runners: secrets handling, repository and workflow privilege boundaries, risk of code execution from pull requests and forks, container/Kubernetes escape and lateral movement concerns, supply-chain exposure, access control to the cluster, audit logging, data retention, and any implications for public open-source repositories and external contributors.
- **Adoption & Change Management:** Assess adoption and organisational risks: developer workflow changes, trust in CI results, on-call and support burden for the platform team, rollout and migration strategy across 120 repositories, communication and training needs, handling of public/open-source repo contributors, and how to measure whether the migration actually delivers cost and speed benefits.

### Technical specialist

- **TECH-1 Kubernetes runner isolation and multi-tenant exposure** (likelihood high, impact high): Running GitHub Actions runners on a shared Kubernetes cluster for ~120 repos, including a few public repositories, can create cross-job data exposure or build interference if the runner isolation model, pod security, and ephemeral cleanup are not tightly designed.
- **TECH-2 Cache design may improve speed but create stale or pathological builds** (likelihood high, impact medium): Warm caches for TypeScript and Go can reduce build time, but if cache keys, eviction, and invalidation are not carefully aligned to lockfiles, toolchain versions, and branch patterns, builds may become flaky, nondeterministic, or slower due to cache thrash.
- **TECH-3 Self-hosted capacity planning and queueing are likely to be underestimated** (likelihood medium, impact high): Larger machines and more parallelism can improve throughput, but with mixed TypeScript and Go workloads the team may mis-size CPU, memory, and concurrency, causing long queues, noisy-neighbor effects, or expensive overprovisioning during peaks.
- **TECH-4 Two-engineer platform team may not sustain runner operations and failure recovery** (likelihood high, impact high): A self-hosted runner fleet on Kubernetes adds ongoing work in autoscaling, image maintenance, GitHub Actions compatibility, monitoring, incident response, and upgrade coordination, which can exceed the bandwidth of a two-engineer platform team.

_Technical: risk → mitigation map_

```mermaid
flowchart LR
    TECH_1["TECH-1: Kubernetes runner isolation and multi-tenant exposure"]:::critical
    TECH_2["TECH-2: Cache design may improve speed but create stale or pathologic…"]:::high
    TECH_3["TECH-3: Self-hosted capacity planning and queueing are likely to be u…"]:::high
    TECH_4["TECH-4: Two-engineer platform team may not sustain runner operations…"]:::critical
    M1("Use ephemeral, single-job runners with per-job pods and aggressive te…")
    TECH_1 --> M1
    M2("Separate trust zones: isolate public/open-source repositories from in…")
    TECH_1 --> M2
    M3("Design cache keys around dependency manifests, compiler/toolchain ver…")
    TECH_2 --> M3
    M4("Put size limits and TTLs on caches, and measure hit rate and restore…")
    TECH_2 --> M4
    M5("Baseline current job CPU, memory, and wall-clock profiles from GitHub…")
    TECH_3 --> M5
    M6("Use concurrency limits per repo/org and autoscaling policies tied to…")
    TECH_3 --> M6
    M7("Scope the initial rollout to a small set of low-risk repositories and…")
    TECH_4 --> M7
    M8("Reduce operational surface area by using ephemeral runner images, inf…")
    TECH_4 --> M8
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
```

Open questions:
- What is the current baseline for CI cost, queue time, and average/95th percentile build duration on GitHub-hosted runners, and which repos are the top cost or time drivers?
- Do you expect all jobs to run on ephemeral runners, or do any workflows require persistent filesystem state, long-lived services, Docker-in-Docker, privileged containers, or other special runner capabilities?
- How many concurrent CI jobs do you need at peak, and what are the typical CPU/memory profiles for the heaviest TypeScript and Go builds?
- What Kubernetes environment already exists: cluster size, node auto-scaling maturity, network policies, storage classes, ingress/egress controls, and SRE/ops ownership?
- Which GitHub Actions features must remain supported exactly as-is (for example reusable workflows, service containers, artifacts, OIDC, matrix builds, caching, self-hosted labels), and are any public repositories allowed to run on the same infrastructure as private repos?
- What reliability target do you need for CI queueing and job completion, and what is the acceptable recovery time if the runner fleet or Kubernetes cluster has an outage?

### Security & Compliance specialist

- **SEC-1 Untrusted workflow code can access cluster-bound secrets and services** (likelihood high, impact high): Moving runners onto your own Kubernetes cluster means any job that executes repository code—including pull requests and potentially forked contributions—can be used to read environment secrets, service tokens, or internal network resources if workflow permissions are not tightly separated.
- **SEC-2 Compromise of a runner could become Kubernetes or network lateral movement** (likelihood medium, impact high): Self-hosted runners increase the blast radius because a malicious build can attempt container escape, steal node credentials, or pivot into the Kubernetes cluster and adjacent internal systems if runner pods and nodes are over-privileged or poorly isolated.
- **SEC-3 Repository and workflow privilege drift across many repos** (likelihood high, impact medium): With about 120 repositories and a two-engineer platform team, it is easy for inconsistent GitHub settings, reusable workflows, and runner labels to create privilege escalation paths where a lower-trust repo can invoke higher-trust jobs or inherit broader credentials.
- **SEC-4 Reduced auditability and retention can weaken incident response and compliance evidence** (likelihood medium, impact medium): Self-hosted CI shifts responsibility for logs, artifact retention, access records, and runner lifecycle to you, so missing or short-lived logs may prevent reconstruction of secret access, workflow execution, or data exposure events, especially for public repos with external contributors.

_Security & Compliance: risk → mitigation map_

```mermaid
flowchart LR
    SEC_1["SEC-1: Untrusted workflow code can access cluster-bound secrets and s…"]:::critical
    SEC_2["SEC-2: Compromise of a runner could become Kubernetes or network late…"]:::high
    SEC_3["SEC-3: Repository and workflow privilege drift across many repos"]:::high
    SEC_4["SEC-4: Reduced auditability and retention can weaken incident respons…"]:::medium
    M1("Use strict repository/workflow permission boundaries: separate truste…")
    SEC_1 --> M1
    M2("Disable secret exposure for forked PRs by default and require manual…")
    SEC_1 --> M2
    M3("Run runners in a dedicated cluster or at minimum a dedicated namespac…")
    SEC_2 --> M3
    M4("Harden the runtime with ephemeral runners, non-root containers, secco…")
    SEC_2 --> M4
    M5("Standardize GitHub org policies, runner groups, and workflow template…")
    SEC_3 --> M5
    M6("Review reusable workflows, environment protection rules, and branch p…")
    SEC_3 --> M6
    M7("Centralize immutable audit logs for GitHub, Kubernetes, and runner ac…")
    SEC_4 --> M7
    M8("Minimize data retained on runners, ensure ephemeral workspaces are wi…")
    SEC_4 --> M8
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
    classDef medium fill:#fff3cd,stroke:#b8860b,color:#000
```

Open questions:
- Are PRs from forks allowed to run on the same runner pool as trusted branch builds, and do any such jobs receive secrets or network access?
- What Kubernetes isolation is planned for runners: dedicated cluster vs namespace, node pool separation, RBAC model, and egress controls?
- Which secrets, artifacts, or internal services are reachable from CI today, and are any classified as regulated or customer data?
- How will audit logs be collected and retained across GitHub, Kubernetes, and the runner hosts, and what retention period is required by policy or law?
- For the public open-source repositories, will external contributors be able to trigger self-hosted runners, and if so, what safeguards will prevent exposure of internal infrastructure or secrets?

### Adoption & Change Management specialist

- **ADOPT-1 Developer friction and loss of trust in CI results** (likelihood high, impact high): Moving from GitHub-hosted runners to a self-managed Kubernetes fleet will change job behavior, caching, and failure modes, so developers may see flaky or inconsistent builds and lose confidence in CI if results diverge from the current baseline.
- **ADOPT-2 Platform team overload and support bottlenecks** (likelihood high, impact high): A two-engineer platform team will own runner capacity, Kubernetes operations, cache reliability, incidents, and developer support, which can quickly become a steady on-call and troubleshooting burden once 120 repositories depend on the new system.
- **ADOPT-3 Complex migration across 120 repositories** (likelihood high, impact medium): Coordinating workflow updates, runner selection, secrets/access assumptions, and repository-specific exceptions across 120 repos creates a high risk of uneven adoption, missed edge cases, and prolonged dual-operation of old and new CI paths.
- **ADOPT-4 Weak adoption if value is not visible and measured** (likelihood medium, impact high): If the company does not instrument baseline cost and performance metrics before migration, it will be hard to prove the change reduced spend or improved build speed, making it difficult to secure developer and leadership buy-in for the new model.

_Adoption & Change Management: risk → mitigation map_

```mermaid
flowchart LR
    ADOPT_1["ADOPT-1: Developer friction and loss of trust in CI results"]:::critical
    ADOPT_2["ADOPT-2: Platform team overload and support bottlenecks"]:::critical
    ADOPT_3["ADOPT-3: Complex migration across 120 repositories"]:::high
    ADOPT_4["ADOPT-4: Weak adoption if value is not visible and measured"]:::high
    M1("Run a side-by-side pilot on a small set of representative repositorie…")
    ADOPT_1 --> M1
    M2("Standardize runner images, cache policies, and job labels, and publis…")
    ADOPT_1 --> M2
    M3("Limit the initial scope to a few high-value repositories and explicit…")
    ADOPT_2 --> M3
    M4("Automate provisioning, autoscaling, observability, and runner lifecyc…")
    ADOPT_2 --> M4
    M5("Use a phased rollout by repo cohort with a repeatable migration check…")
    ADOPT_3 --> M5
    M6("Create a temporary compatibility window where both runner types are s…")
    ADOPT_3 --> M6
    M7("Define baseline metrics now for cost per workflow minute, queue time,…")
    ADOPT_4 --> M7
    M8("Set explicit success thresholds and review after each rollout phase,…")
    ADOPT_4 --> M8
    classDef critical fill:#f8d7da,stroke:#b02a37,color:#000
    classDef high fill:#fde2c8,stroke:#d9480f,color:#000
```

Open questions:
- What are the current baseline metrics for GitHub-hosted CI cost, queue time, average workflow duration, and flake/failure rates across the main repository types?
- Which repositories are the best pilot candidates, and do any have special requirements such as larger memory/CPU, privileged jobs, or unusual toolchains?
- What level of Kubernetes and CI operations expertise does the two-engineer platform team already have, and what on-call coverage is acceptable?
- How are public/open-source repositories expected to authenticate, access caches/secrets, and use self-hosted runners without exposing internal resources or creating contributor friction?
- What migration pace is acceptable for product teams, and who will own communication, documentation, and training for developers and maintainers?
- Is there an agreed rollback plan if speed, reliability, or support load degrades during the rollout, and what decision criteria will trigger it?

### Synthesizer: overlaps and conflicts resolved

- Technical and security findings both described runner isolation risk; these were merged into a single critical risk focused on untrusted jobs and lateral movement, with the more cautious assessment retained.
- Technical and adoption findings both highlighted capacity and operational strain; these were merged into one high-severity risk because the main issue is insufficient operational headroom for a two-engineer team.
- Cache-related build instability was treated as a separate medium-severity risk rather than folding it into capacity, because it affects developer trust even if infrastructure scales well.
- Repository privilege drift and migration complexity were merged into one medium-severity risk because the same org-wide inconsistency creates both security gaps and rollout friction.
- No specialist findings directly contradicted each other; where impact and likelihood differed across domains, the higher-risk interpretation was retained.

</details>
