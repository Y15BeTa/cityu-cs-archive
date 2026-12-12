# CS5351 Quiz 1 Appendix: Architectural Litmus Test, ADD Guide, and Tactic/Pattern Catalogue

## Purpose and use

This appendix is provided with the case study for answering the questions.

---

# Appendix A: Architectural-Significance Litmus Test

## A.1 Five dimensions

Assess each candidate requirement or concern against these dimensions:

1. **Structure**: Does it require or change major components, connectors, interfaces, deployment units, paths, wrappers, checkpoints, or trust boundaries?
2. **Quality Attribute**: Does it materially affect security, performance, availability, modifiability, testability, usability, fairness, explainability, or another measurable quality?
3. **Governance**: Does it change who decides, approves, checks, may act, may access information, or remains accountable?
4. **State**: Does it introduce or change authoritative state, persistent records, workflow state, checkpoints, caches, queues, versions, or retention?
5. **Evidence**: Does it require logs, provenance, tests, monitoring, replay, evaluation scores, or auditable proof?


## A.2 Student litmus worksheet 

| Concern / requirement | Structure | Quality attribute | Governance | State | Evidence | Total | Verdict | Justification |
|---|---:|---:|---:|---:|---:|---:|---|---|
| Example: AI must not be the final authority | ✓ | ✓ | ✓ |  | ✓ | 4 | ASR | Forces an advisory AI interface, deterministic decision authority, and bypass evidence |
| Student entry |  |  |  |  |  |  |  |  |

---

# Appendix B: ADD

When applying ADD, students must identify appropriate tactic(s) for an architectural driver and instantiate the roles of the tactic(s) as instantiated components of the application being architected.

---

# Appendix C: How to Read the Tactic Catalogue in this Appendix

Each entry contains:

- **Intent**: the problem controlled by the tactic or pattern;
- **Roles**: responsibilities that must be assigned to instantiated components;
- **Collaboration**: how roles exchange control, data, state and evidence;
- **Mermaid diagram**: a generic reference structure;
- **Use when / avoid when**: selection guidance;
- **Student responsibility prompt**: what must be instantiated in the answer.

Students must rename and instantiate the roles for the case study based on the terminologies understandable by the stakeholders.

---

# Appendix D: Availability and Integrity Tactics

## D.1 Transaction / Atomic Commit

**Intent:** Ensure a multi-step state change either completes as one valid unit or has no effect. Useful when concurrent actions could violate capacity, ordering, or consistency invariants.

**Roles**

- `RequestCoordinator`: begins and coordinates the transaction.
- `AuthoritativeStateStore`: owns the state being changed.
- `InvariantChecker`: validates conditions immediately before commit.
- `CommitManager`: commits or rolls back atomically.
- `AuditLog`: records commit, rejection, and relevant versions.

```mermaid
sequenceDiagram
    participant RC as RequestCoordinator
    participant SS as AuthoritativeStateStore
    participant IC as InvariantChecker
    participant CM as CommitManager
    participant AL as AuditLog

    RC->>CM: begin(transaction)
    CM->>SS: read current authoritative state
    SS-->>CM: state snapshot + version
    CM->>IC: validate proposed change against snapshot
    IC-->>CM: pass or fail
    alt pass
        CM->>SS: atomic compare-and-commit
        SS-->>CM: committed new version
        CM->>AL: record commit + versions
        CM-->>RC: success
    else fail or version changed
        CM->>SS: rollback / no change
        CM->>AL: record rejection or conflict
        CM-->>RC: retry or safe fallback
    end
```

**Collaboration:** The coordinator never writes authoritative state directly. The checker evaluates invariants against a versioned snapshot. The commit manager performs the only state transition. A version conflict must cause retry or safe fallback, not silent overwrite.

**Use when:** two requests may compete for one seat; waitlist order must not be skipped; partial updates are unacceptable.

**Avoid when:** the operation is read-only or no shared invariant spans the steps.

**Student prompt:** Identify the transaction boundary, authoritative state, invariant, conflict response, and component permitted to commit.

---

## D.2 Checkpoint and Safe Fallback

**Intent:** Preserve progress and move to a safe state when a dependency or processing stage fails.

**Roles**

- `WorkflowController`: advances the workflow.
- `CheckpointStore`: persists validated progress.
- `DependencyAdapter`: invokes an external or failure-prone dependency.
- `TimeoutDetector`: detects failure or deadline expiry.
- `FallbackRouter`: selects retry, degraded service, or human review.

```mermaid
flowchart LR
    WC[WorkflowController] --> CS[CheckpointStore]
    WC --> DA[DependencyAdapter]
    DA --> EXT[External Dependency]
    DA --> TD[TimeoutDetector]
    TD -->|success| WC
    TD -->|timeout or failure| FR[FallbackRouter]
    FR -->|bounded retry| DA
    FR -->|safe fallback| HR[Human Review / Degraded Path]
    FR --> CS
```

**Collaboration:** Validated state is checkpointed before the risky call. The timeout detector reports failure to the fallback router. Retry must be bounded. If reliable data cannot be obtained, the fallback is chosen without manufacturing a result.

**Use when:** external systems are slow or unavailable; the process must never silently disappear.

**Avoid when:** retry could duplicate a non-idempotent action or a checkpoint would store unvalidated data.

**Student prompt:** Define what is checkpointed, timeout threshold, retry limit, and safe fallback outcome.

---

## D.3 Process Monitor / Watchdog

**Intent:** Detect a stalled, failed, or unhealthy component and trigger recovery or quarantine.

**Roles**

- `MonitoredService`: performs work and exposes health signals.
- `Watchdog`: evaluates heartbeat, timeout, error-rate, or queue-depth signals.
- `RecoveryController`: restarts, isolates, reroutes, or degrades service.
- `AlertChannel`: informs operators.
- `EvidenceStore`: records detection and recovery actions.

```mermaid
flowchart LR
    MS[MonitoredService] -->|heartbeat and metrics| WD[Watchdog]
    WD -->|healthy| MS
    WD -->|unhealthy| RC[RecoveryController]
    RC -->|restart or isolate| MS
    RC -->|reroute| FB[Fallback Service / Human Path]
    WD --> AC[AlertChannel]
    WD --> ES[EvidenceStore]
    RC --> ES
```

**Collaboration:** The watchdog must be operationally independent enough to detect failure of the monitored service. Recovery actions are policy-bounded and recorded.

**Use when:** a stalled service could block requests or create repeated retries.

**Avoid when:** the watchdog becomes a new unmonitored single point of failure without proportionate benefit.

**Student prompt:** Name the health signal, decision threshold, recovery authority, and required evidence.

---

## D.4 Active Redundancy

**Intent:** Maintain availability by operating multiple equivalent instances and switching or distributing requests when one fails.

**Roles**

- `LoadRouter`: distributes work.
- `ServiceInstanceA/B`: execute equivalent behavior.
- `HealthChecker`: detects unhealthy instances.
- `StateSynchronizer`: keeps required state consistent.
- `FailurePolicy`: removes, restores, or replaces instances.

```mermaid
flowchart LR
    C[Client / Upstream Component] --> LR[LoadRouter]
    LR --> A[Service Instance A]
    LR --> B[Service Instance B]
    HC[HealthChecker] --> A
    HC --> B
    HC --> FP[FailurePolicy]
    FP --> LR
    A <--> SS[StateSynchronizer]
    B <--> SS
```

**Collaboration:** The router uses health information to avoid failed instances. If instances need shared state, the synchronizer must define consistency. Deterministic services should produce equivalent results from equivalent input.

**Use when:** interruption is unacceptable and instances can be made equivalent.

**Avoid when:** state synchronization complexity exceeds the availability benefit, especially in a small pilot.

**Student prompt:** Explain state ownership, consistency, failover, and why redundancy is justified over simple fallback.

---

# Appendix E: Modifiability Tactics and Structural Patterns

## E.1 Information Hiding

**Intent:** Localize volatile knowledge so changes do not ripple across the system.

**Roles**

- `KnowledgeOwner`: exclusively owns the volatile rules, schema, provider details, or policy.
- `StableInterface`: exposes operations without exposing internal representation.
- `Clients`: depend only on the stable interface.
- `ChangeValidator`: verifies changes before activation.

```mermaid
flowchart LR
    C1[Client A] --> SI[Stable Interface]
    C2[Client B] --> SI
    C3[Client C] --> SI
    SI --> KO[Knowledge Owner]
    CV[Change Validator] --> KO
    KO -. internal representation hidden .-> H[Rules / Schema / Provider Detail]
```

**Collaboration:** Clients request decisions or data through the stable interface. Only the knowledge owner interprets the volatile representation. Changes are validated while client interfaces remain stable.

**Use when:** rules, prompts, models, external APIs, or formats are expected to change.

**Avoid when:** the hidden module becomes an ungoverned authority or an oversized catch-all.

**Student prompt:** State exactly what knowledge is hidden, who owns it, and what clients are forbidden to know.

---

## E.2 Intermediary / Adapter

**Intent:** Shield the architecture from an external system or incompatible interface.

**Roles**

- `DomainClient`: asks in domain terms.
- `Adapter`: translates requests, responses, errors, versions, and rate constraints.
- `ExternalSystem`: provides the legacy or third-party capability.
- `Cache`: optionally reduces repeated calls.
- `RateLimiter`: protects the external dependency.

```mermaid
flowchart LR
    DC[Domain Client] --> AD[Adapter / Intermediary]
    AD --> CA[Cache]
    CA -->|miss| RL[Rate Limiter]
    RL --> ES[External System]
    ES --> AD
    AD -->|domain response or typed failure| DC
```

**Collaboration:** The client never calls the external system directly. The adapter translates and normalizes failures. Cache and rate limiting are subordinate mechanisms, not alternate authorities.

**Use when:** integrating a legacy SIS, model provider, email service, identity system, or changing API.

**Avoid when:** the adapter contains business decision logic that belongs to the domain authority component.

**Student prompt:** Define translation, timeout, caching, rate limit, read/write permissions, and typed failure behavior.

---

## E.3 Configuration / Deferred Binding

**Intent:** Change approved policies, thresholds, prompts, or providers without modifying core code.

**Roles**

- `ConfigurationRegistry`: stores versioned configuration.
- `ApprovalGate`: authorizes a new version.
- `Validator`: performs schema, semantic, and regression checks.
- `RuntimeBinder`: loads one approved version.
- `Consumer`: uses the bound configuration and records its version.

```mermaid
flowchart LR
    AU[Authorized Editor] --> CR[Configuration Registry]
    CR --> V[Validator]
    V --> AG[Approval Gate]
    AG -->|approved version| RB[Runtime Binder]
    RB --> CO[Consumer Component]
    CO --> ES[Evidence Store]
    CR --> ES
```

**Collaboration:** Configuration changes are versioned, validated and approved before binding. The consumer records the exact version used for each consequential action.

**Use when:** rules, thresholds, prompts, or routing policies change more often than code.

**Avoid when:** configuration allows bypass of invariants or unreviewed runtime mutation.

**Student prompt:** Identify configurable items, approval authority, validation gates, binding time, rollback, and provenance.

---

## E.4 Microkernel

**Intent:** Keep a small authoritative core stable while moving variable policies or services behind controlled extension interfaces.

**Roles**

- `CoreKernel`: owns minimal non-negotiable semantics and authority.
- `ExtensionInterface`: defines permitted extension operations.
- `PolicyModules`: contain replaceable rules or capabilities.
- `ExtensionRegistry`: discovers approved modules and versions.
- `BoundaryValidator`: prevents extensions from exceeding authority.

```mermaid
flowchart TB
    CL[Clients] --> CK[Core Kernel]
    CK --> EI[Extension Interface]
    EI --> P1[Policy Module A]
    EI --> P2[Policy Module B]
    EI --> P3[Policy Module C]
    ER[Extension Registry] --> EI
    BV[Boundary Validator] --> EI
    CK --> EV[Evidence Store]
    ER --> EV
```

**Collaboration:** Clients enter through the core. The core invokes extensions only through the constrained interface. Extensions provide variable knowledge but cannot bypass kernel invariants or commit authoritative outcomes unless explicitly permitted.

**Use when:** the stable decision mechanism is small but policy variants change frequently.

**Avoid when:** extension points weaken authority or the core contains nearly all behavior, making the pattern ceremonial.

**Student prompt:** Define the minimal kernel, extension contract, ownership of final authority, and module approval/versioning.

---

## E.5 Dependency Injection / Plug-in

**Intent:** Replace collaborators at deployment or test time while keeping the consumer independent of concrete implementations.

**Roles**

- `Consumer`: depends on an abstract contract.
- `ProviderContract`: defines required behavior and evidence.
- `ProviderA/B`: concrete implementations.
- `CompositionRoot`: selects and injects the provider.
- `ConformanceTest`: checks each provider against the contract.

```mermaid
flowchart LR
    CR[Composition Root] -->|injects| C[Consumer]
    C --> PC[Provider Contract]
    PA[Provider A] -. implements .-> PC
    PB[Provider B] -. implements .-> PC
    CT[Conformance Test] --> PA
    CT --> PB
```

**Collaboration:** The composition root selects an approved implementation. The consumer sees only the contract. Every implementation passes the same conformance and safety tests.

**Use when:** model providers, stores, adapters, or evaluators may change.

**Avoid when:** provider behavior is too different to fit one truthful contract.

**Student prompt:** Specify the contract, selection authority, conformance criteria, and forbidden provider capabilities.

---

# Appendix F: Performance and Cost Tactics

## F.1 Cache with Authoritative Source

**Intent:** Reduce latency and load by reusing data while preserving a clearly authoritative source and freshness policy.

**Roles**

- `Requester`: asks for data.
- `CacheController`: checks cached value and freshness.
- `CacheStore`: holds copies, never the ultimate authority unless explicitly designed so.
- `AuthoritativeSource`: owns current truth.
- `InvalidationPolicy`: expires or refreshes data.

```mermaid
sequenceDiagram
    participant R as Requester
    participant CC as CacheController
    participant CS as CacheStore
    participant AS as AuthoritativeSource
    participant IP as InvalidationPolicy

    R->>CC: get(key)
    CC->>CS: read(key)
    CS-->>CC: value + version + timestamp or miss
    CC->>IP: isFresh(metadata)?
    alt fresh
        CC-->>R: cached value + provenance
    else stale or miss
        CC->>AS: read authoritative value
        AS-->>CC: value + version
        CC->>CS: update copy
        CC-->>R: authoritative value + provenance
    end
```

**Collaboration:** The controller returns cached data only under an explicit freshness rule. Every value carries version or timestamp evidence. Safety-critical stale data must cause refresh or safe fallback.

**Use when:** repeated reads dominate and bounded staleness is acceptable.

**Avoid when:** a stale value can violate an invariant and reliable invalidation is impossible.

**Student prompt:** Define source of truth, cached fields, freshness bound, invalidation trigger, and stale-data fallback.

---

## F.2 Rate Limiter / Resource Arbitration

**Intent:** Bound request rate to protect a constrained dependency and ensure fair resource use.

**Roles**

- `RequestIngress`: receives calls.
- `RateLimiter`: counts or budgets requests.
- `SchedulingPolicy`: orders accepted work.
- `ProtectedResource`: performs bounded work.
- `OverflowHandler`: queues, rejects, delays, or routes to fallback.
- `Monitor`: records saturation and drops.

```mermaid
flowchart LR
    RI[Request Ingress] --> RL[Rate Limiter]
    RL -->|within budget| SP[Scheduling Policy]
    SP --> PR[Protected Resource]
    RL -->|budget exceeded| OH[Overflow Handler]
    OH --> Q[Bounded Queue]
    OH --> FB[Fallback / Later Review]
    RL --> M[Monitor]
    SP --> M
```

**Collaboration:** The limiter enforces a configured budget before the resource is called. The scheduler applies fairness or priority. Overflow behavior must be explicit and bounded.

**Use when:** an SIS, model endpoint, database, or evaluator has limited capacity.

**Avoid when:** unbounded queues merely hide overload and worsen latency.

**Student prompt:** State rate, burst allowance, scheduling/priority rule, maximum queue, and overflow response.

---

## F.3 Controlled Concurrency

**Intent:** Improve response time or throughput by overlapping independent work without introducing races or violating ordering.

**Roles**

- `TaskPlanner`: identifies independent tasks.
- `WorkerPool`: executes bounded parallel work.
- `ConcurrencyLimiter`: caps simultaneous work.
- `Aggregator`: joins results.
- `ConsistencyGuard`: rejects conflicting or incomplete combinations.

```mermaid
flowchart LR
    TP[Task Planner] --> CL[Concurrency Limiter]
    CL --> W1[Worker 1]
    CL --> W2[Worker 2]
    CL --> W3[Worker 3]
    W1 --> AG[Aggregator]
    W2 --> AG
    W3 --> AG
    AG --> CG[Consistency Guard]
    CG --> OUT[Combined Result or Safe Failure]
```

**Collaboration:** Only independent tasks run concurrently. The aggregator waits according to an explicit completion rule. The consistency guard checks versions, completeness and contradictions before release.

**Use when:** independent reads or evaluations dominate latency.

**Avoid when:** operations contend for the same seat, queue position, or authoritative state without transaction protection.

**Student prompt:** Identify parallelizable tasks, concurrency cap, join rule, shared-state risks, and timeout behavior.

---

## F.4 Token-Budget Router

**Intent:** Bound AI cost and latency by selecting a processing path according to an explicit token or cost budget.

**Roles**

- `TokenEstimator`: estimates input/output budget.
- `BudgetPolicy`: owns thresholds and permitted paths.
- `Router`: selects direct, summarized, extended, or human path.
- `Summarizer`: reduces context without removing protected evidence.
- `ModelCaller`: invokes the model within the assigned budget.
- `CostMonitor`: records actual usage and quality evidence.

```mermaid
flowchart TD
    IN[Request Context] --> TE[Token Estimator]
    TE --> BP[Budget Policy]
    BP --> RT[Router]
    RT -->|short path| MC[Model Caller]
    RT -->|summarize| SM[Summarizer]
    SM --> MC
    RT -->|approved extended path| EMC[Extended Model Call]
    RT -->|unsafe to truncate| HR[Human Review]
    MC --> CM[Cost Monitor]
    EMC --> CM
    SM --> CM
```

**Collaboration:** The estimator does not decide correctness. The policy defines limits. The router must not summarize away protected evidence. Actual cost and quality are monitored to validate the trade-off.

**Use when:** requests vary greatly in length and extra context has measurable cost.

**Avoid when:** budget enforcement silently removes evidence required for a correct or lawful decision.

**Student prompt:** Define average cap, long-path ceiling, summarization guard, approval rule, fallback, and quality-versus-cost evidence.

---

# Appendix G: Security and Privacy Tactics

## G.1 Authentication and Authorization (RBAC / Need-to-Know)

**Intent:** Verify identity and permit only role-appropriate actions and data access.

**Roles**

- `IdentityProvider`: authenticates the actor.
- `PolicyDecisionPoint`: evaluates role, purpose, sensitivity and action.
- `PolicyEnforcementPoint`: blocks or permits the request.
- `ProtectedService`: exposes the protected capability.
- `AuditTrail`: records actor, action, object, decision and time.

```mermaid
sequenceDiagram
    participant U as Actor
    participant IdP as IdentityProvider
    participant PEP as PolicyEnforcementPoint
    participant PDP as PolicyDecisionPoint
    participant PS as ProtectedService
    participant AT as AuditTrail

    U->>IdP: authenticate
    IdP-->>U: identity token
    U->>PEP: request(action, object, token)
    PEP->>PDP: authorize(identity, role, purpose, sensitivity, action)
    PDP-->>PEP: permit or deny + reason
    alt permit
        PEP->>PS: invoke permitted operation
        PS-->>PEP: result
        PEP-->>U: result
    else deny
        PEP-->>U: denied
    end
    PEP->>AT: log actor + action + object + decision + time
```

**Collaboration:** Authentication establishes identity; authorization establishes permission. Enforcement must occur before protected access. The protected service must not accept bypass calls.

**Use when:** requests contain sensitive information or actions have different authorities.

**Avoid when:** broad roles replace genuine need-to-know distinctions.

**Student prompt:** Define actors, roles, resources, actions, sensitivity rules, enforcement location, and audit fields.

---

## G.2 Sanitise, Validate, Enforce

**Intent:** Prevent untrusted input or probabilistic output from bypassing policy. This is a layered tactic rather than reliance on a single prompt instruction.

**Roles**

- `InputSanitizer`: neutralizes or isolates control-like content before model use.
- `Interpreter`: extracts evidence but has no decision authority.
- `OutputValidator`: validates structure, types and allowed values.
- `DeterministicPolicyEnforcer`: checks authoritative rules and owns the permitted outcome set. It performs any authoritative lookup a rule requires so that the state checked is the state ruled on.
- `QuarantineRouter`: handles suspicious or invalid cases.
- `SecurityLog`: records attempts and escapes.

```mermaid
flowchart LR
    U[Untrusted Input] --> IS[Input Sanitizer]
    IS --> AI[Advisory Interpreter]
    AI --> OV[Output Validator]
    OV -->|valid evidence| DPE[Deterministic Policy Enforcer]
    OV -->|invalid or suspicious| QR[Quarantine Router]
    DPE -->|permitted outcome| O[Outcome Gate]
    DPE -->|uncertain or forbidden| QR
    IS --> SL[Security Log]
    OV --> SL
    DPE --> SL
    QR --> HR[Human Review]
```

**Collaboration:** Sanitization reduces attack content, validation constrains output form, and deterministic enforcement prevents model text from becoming authority. No layer substitutes for the others. Any authoritative lookup a rule needs is performed by the enforcer itself at the moment of ruling — not by a separate component beforehand — so there is no window between reading and deciding.

**Use when:** an AI processes user-controlled text or may attempt actions.

**Avoid when:** “sanitize” is only a prompt sentence or policy enforcement is performed by the same probabilistic component.

**Student prompt:** Specify each layer, bypass prevention, suspicious-input behavior, and zero-escape evidence.

---

## G.3 Audit Trail and Tamper-Evident Evidence

**Intent:** Preserve trustworthy evidence of consequential actions, versions, access and decisions.

**Roles**

- `EventProducers`: emit structured events.
- `EvidenceGateway`: validates mandatory fields and timestamps.
- `AppendOnlyStore`: preserves immutable or tamper-evident events.
- `RetentionPolicy`: controls legal retention and purge tiers.
- `AuditReader`: queries without mutating evidence.
- `IntegrityVerifier`: detects alteration or gaps.

```mermaid
flowchart LR
    EP1[Decision Component] --> EG[Evidence Gateway]
    EP2[Access Control] --> EG
    EP3[Model / Prompt Runtime] --> EG
    EG --> AOS[Append-Only Evidence Store]
    RP[Retention Policy] --> AOS
    AR[Audit Reader] --> AOS
    IV[Integrity Verifier] --> AOS
    IV --> AL[Integrity Alert]
```

**Collaboration:** Producers emit events but cannot rewrite history. The gateway rejects incomplete evidence. Retention distinguishes raw data from derived records. Audit readers are read-only.

**Use when:** decisions must be replayed, defended, investigated, or retained.

**Avoid when:** logs can be silently edited by the same component being audited.

**Student prompt:** Define mandatory event fields, immutability mechanism, reader permissions, retention tiers, and integrity checks.

---

## G.4 Quarantine

**Intent:** Isolate suspicious, invalid, inconsistent, or unsafe work so it cannot affect authoritative state.

**Roles**

- `Detector`: identifies policy violation or uncertainty.
- `QuarantineStore`: isolates the item and evidence.
- `ReviewQueue`: presents the case to an authorized reviewer.
- `ReleaseAuthority`: approves release, correction, or discard.
- `RegressionBank`: receives confirmed attack/failure examples.

```mermaid
flowchart LR
    IN[Input / Candidate Outcome] --> D[Detector]
    D -->|safe| P[Normal Processing]
    D -->|suspicious or invalid| QS[Quarantine Store]
    QS --> RQ[Review Queue]
    RQ --> RA[Release Authority]
    RA -->|corrected and approved| P
    RA -->|reject| X[Discard / Deny Action]
    RA --> RB[Regression Bank]
```

**Collaboration:** The detector can isolate but does not necessarily adjudicate. The release authority is explicit. Confirmed failures become regression evidence.

**Use when:** unsafe processing must stop without losing evidence.

**Avoid when:** quarantine becomes an unbounded queue with no owner or SLA.

**Student prompt:** Define detection rule, isolated data, reviewer, release authority, SLA, and learning loop.

---

## G.5 Retention Tiering / Data Minimisation

**Intent:** Retain each data class only as long as justified while preserving required derived evidence.

**Roles**

- `DataClassifier`: labels raw, sensitive, derived, and audit data.
- `RetentionPolicy`: assigns period and permitted purpose per class.
- `OperationalStore`: holds short-lived processing data.
- `RecordStore`: holds required consequential records.
- `PurgeController`: deletes eligible data and records purge evidence.

```mermaid
flowchart TD
    IN[Incoming Data] --> DC[Data Classifier]
    DC -->|raw / transient| OS[Operational Store]
    DC -->|derived consequential record| RS[Record Store]
    DC -->|sensitive| AC[Restricted Access Boundary]
    RP[Retention Policy] --> OS
    RP --> RS
    PC[Purge Controller] --> OS
    PC --> RS
    PC --> PE[Purge Evidence]
```

**Collaboration:** Classification occurs before storage. Raw and derived records may have different retention periods. Purging is policy-driven and auditable.

**Use when:** privacy minimisation and long-term accountability coexist.

**Avoid when:** all data is copied into one store with one retention period.

**Student prompt:** Create a data-class table with purpose, store, access, retention, purge trigger, and retained evidence.

---

# Appendix H: Testability, Explainability and Evidence Patterns

## H.1 Record / Playback

**Intent:** Reproduce variable or external interactions deterministically for testing, audit and regression.

**Roles**

- `Recorder`: captures inputs, outputs, versions, timestamps and dependency responses.
- `TraceStore`: preserves replayable traces.
- `PlaybackDriver`: replays the exact trace.
- `SystemUnderTest`: executes against recorded collaborators.
- `Comparator`: compares actual and expected outcomes.

```mermaid
flowchart LR
    LIVE[Live Interaction] --> REC[Recorder]
    REC --> TS[Trace Store]
    TS --> PD[Playback Driver]
    PD --> SUT[System Under Test]
    SUT --> CMP[Comparator]
    EXP[Expected Outcome / Invariant] --> CMP
    CMP --> REPORT[Regression Report]
```

**Collaboration:** Recording captures sufficient context for temporal integrity. Playback replaces unstable collaborators. The comparator evaluates deterministic outcomes and thresholds.

**Use when:** AI output, SIS responses, or historical decisions must be replayed.

**Avoid when:** traces omit versions or contain future information unavailable at the original decision time.

**Student prompt:** Define trace fields, redaction, version pinning, replay boundary, and comparison criteria.

---

## H.2 Built-In Monitor and Assertions

**Intent:** Observe internal safety and quality conditions at runtime and trigger explicit responses.

**Roles**

- `InstrumentedComponent`: emits structured metrics and assertion results.
- `MetricCollector`: aggregates measurements.
- `AssertionEngine`: evaluates zero-tolerance conditions.
- `ThresholdEvaluator`: evaluates bounded NFRs.
- `Alert/Fallback Controller`: responds according to severity.

```mermaid
flowchart LR
    IC[Instrumented Component] --> MC[Metric Collector]
    IC --> AE[Assertion Engine]
    MC --> TE[Threshold Evaluator]
    AE -->|invariant violated| AFC[Alert / Fallback Controller]
    TE -->|threshold exceeded| AFC
    AFC --> HR[Human / Operations]
    AFC --> FB[Safe Fallback]
    MC --> DS[Dashboard / Evidence Store]
```

**Collaboration:** Invariants and NFRs are evaluated differently. An invariant violation triggers immediate containment; a threshold breach may trigger alert, scaling, or ADR review.

**Use when:** fit criteria must remain visible after deployment.

**Avoid when:** metrics are collected without ownership, thresholds or response policy.

**Student prompt:** Map each metric to a requirement, threshold, owner, alert, fallback and ADR re-open trigger.

---

## H.3 Multi-Critic Evaluation

**Intent:** Reduce self-approval by having independent evaluators assess different quality dimensions of generated output.

**Roles**

- `Generator`: produces a candidate explanation or interpretation.
- `CriticA`: evaluates one dimension, such as faithfulness.
- `CriticB`: evaluates another dimension, such as relevance or completeness.
- `DecisionCombiner`: applies deterministic thresholds and combination rules.
- `Fallback`: requests regeneration, uses a deterministic template, or routes to review.

```mermaid
flowchart LR
    G[Generator] --> CA[Critic A: Faithfulness]
    G --> CB[Critic B: Relevance / Completeness]
    SRC[Authoritative Evidence] --> CA
    SRC --> CB
    CA --> DC[Deterministic Decision Combiner]
    CB --> DC
    DC -->|all thresholds pass| OUT[Release Output]
    DC -->|any threshold fails| FB[Fallback / Review]
```

**Collaboration:** Critics receive the same authoritative evidence but evaluate distinct dimensions. The generator cannot approve its own output. A deterministic combiner owns release policy.

**Use when:** generated explanations must be checked independently.

**Avoid when:** all critics are identical prompts with correlated failure and no deterministic release rule.

**Student prompt:** Define critic independence, dimensions, thresholds, combination rule, and failure path.

---

## H.4 Separate Decision and Explanation Paths

**Intent:** Ensure generated explanations cannot change or override an authoritative decision.

**Roles**

- `DecisionAuthority`: produces the authoritative outcome and reason codes.
- `DecisionRecord`: freezes outcome, evidence and versions.
- `ExplanationGenerator`: converts reason codes to user-facing language.
- `ExplanationEvaluator`: checks the explanation against the frozen record.
- `PresentationGate`: releases only a checked explanation paired with the unchanged decision.

```mermaid
flowchart LR
    E[Validated Evidence] --> DA[Decision Authority]
    DA --> DR[Immutable Decision Record]
    DR --> PG[Presentation Gate]
    DR --> EG[Explanation Generator]
    EG --> EE[Explanation Evaluator]
    DR --> EE
    EE -->|pass| PG
    EE -->|fail| DT[Deterministic Template / Human Review]
    DT --> PG
    PG --> OUT[Decision + Explanation]
    EG -. no feedback path .-> DA
```

**Collaboration:** The decision is committed before explanation generation. The evaluator checks against the immutable record. There is no connector from explanation components back to decision authority.

**Use when:** explanation is probabilistic but the decision must remain deterministic.

**Avoid when:** generated text is parsed back into policy input or can overwrite reason codes.

**Student prompt:** Show the absence of a feedback path and define the fallback explanation.

---

# Appendix I: Usability and Workflow Tactics

## I.1 Progress Feedback

**Intent:** Show current workflow state, expected next step and responsibility without exposing internal sensitive details.

**Roles**

- `WorkflowState`: owns current status.
- `StatusProjector`: converts internal state to user-safe status.
- `UI`: presents progress and next action.
- `NotificationService`: optionally sends asynchronous updates.
- `AccessFilter`: prevents disclosure of restricted details.

```mermaid
flowchart LR
    WS[Workflow State] --> SP[Status Projector]
    SP --> AF[Access Filter]
    AF --> UI[User Interface]
    AF --> NS[Notification Service]
    AC[Authorized Action] --> WS
```

**Collaboration:** Only workflow authority updates state. The projector and access filter create a safe view. UI and notifications never change the authoritative outcome.

**Use when:** requests may wait for clarification or human review.

**Avoid when:** progress views expose medical, financial, audit, or reviewer-only information.

**Student prompt:** Define statuses, transition owner, visible fields, restricted fields, and stale-status handling.

---

## I.2 Multiple Views

**Intent:** Present the same authoritative case state differently for students, reviewers, auditors and operators.

**Roles**

- `AuthoritativeCaseRecord`: owns shared truth.
- `StudentViewProjector`: exposes reason, next step and appeal.
- `ReviewerViewProjector`: exposes evidence and review controls.
- `AuditViewProjector`: exposes provenance and version history.
- `AccessControl`: authorizes each view.

```mermaid
flowchart TB
    ACR[Authoritative Case Record] --> SV[Student View Projector]
    ACR --> RV[Reviewer View Projector]
    ACR --> AV[Audit View Projector]
    AC[Access Control] --> SV
    AC --> RV
    AC --> AV
    SV --> SUI[Student UI]
    RV --> RUI[Reviewer UI]
    AV --> AUI[Audit UI]
```

**Collaboration:** All views derive from one authoritative record. Projectors may format or omit fields but must not create conflicting truth. Access control is evaluated before rendering.

**Use when:** stakeholders need different information and actions.

**Avoid when:** each view keeps its own editable copy of the outcome.

**Student prompt:** Define authoritative fields, view-specific fields, permitted actions, and synchronization guarantees.

---

# Appendix J: Integration and Control-Flow Patterns

## J.1 Pipe-and-Filter

**Intent:** Process data through ordered stages, each with a narrow responsibility and explicit contract.

**Roles**

- `Source`: supplies input.
- `Filters`: transform, validate, enrich or enforce one responsibility each.
- `Pipes`: carry typed data and errors.
- `TerminalGate`: commits or releases the result.
- `EvidenceSink`: records stage boundaries and versions.

```mermaid
flowchart LR
    S[Source] --> F1[Filter 1: Normalize]
    F1 --> F2[Filter 2: Interpret]
    F2 --> F3[Filter 3: Validate / Resolve]
    F3 --> F4[Filter 4: Enforce Policy]
    F4 --> TG[Terminal Gate]
    F1 -. event .-> ES[Evidence Sink]
    F2 -. event .-> ES
    F3 -. event .-> ES
    F4 -. event .-> ES
    TG -. event .-> ES
```

**Collaboration:** Each filter accepts and emits a defined type. Filters cannot skip later authority gates. Failures follow explicit side paths rather than being silently coerced into valid output.

**Use when:** ordered checks and transformations have clear boundaries.

**Avoid when:** filters share hidden mutable state or arbitrary feedback loops destroy comprehensibility.

**Student prompt:** Define stage order, type contracts, failure paths, authority location, and forbidden bypasses.

---

## J.2 Router

**Intent:** Select one processing path according to explicit, testable routing rules.

**Roles**

- `Router`: evaluates routing facts only.
- `RoutingPolicy`: owns versioned routing rules.
- `Destinations`: implement distinct workflows.
- `Default/Fallback`: handles unmatched or ambiguous cases.
- `RouteLog`: records selected path and policy version.

```mermaid
flowchart TD
    IN[Typed Request] --> RT[Router]
    RP[Versioned Routing Policy] --> RT
    RT -->|clear automatic case| A[Automated Path]
    RT -->|ambiguous| C[Clarification Path]
    RT -->|human judgement| H[Human Review Path]
    RT -->|invalid / suspicious| Q[Quarantine Path]
    RT --> RL[Route Log]
```

**Collaboration:** The router selects but does not perform destination responsibilities. Ambiguous or unmatched cases go to an explicit fallback. Routing policy is versioned.

**Use when:** automatic, clarification, human-review and quarantine paths are materially different.

**Avoid when:** routing logic becomes the hidden business decision engine.

**Student prompt:** List routing facts, policy owner, destinations, default route, and route evidence.

---

## J.3 Splitter and Aggregator

**Intent:** Divide a composite request into independent tasks, process them separately, and combine results under a defined rule.

**Roles**

- `Splitter`: creates correlated sub-requests.
- `Workers`: perform specialized tasks.
- `CorrelationStore`: tracks identity, versions and completion.
- `Aggregator`: combines results.
- `Completeness/ConsistencyChecker`: validates the combination.

```mermaid
flowchart LR
    IN[Composite Request] --> SP[Splitter]
    SP --> W1[Worker A]
    SP --> W2[Worker B]
    SP --> W3[Worker C]
    SP --> CS[Correlation Store]
    W1 --> AG[Aggregator]
    W2 --> AG
    W3 --> AG
    CS --> AG
    AG --> CC[Completeness / Consistency Checker]
    CC -->|valid| OUT[Combined Result]
    CC -->|incomplete or conflicting| FB[Fallback / Review]
```

**Collaboration:** Sub-requests retain a common correlation ID and compatible version context. The aggregator follows an explicit all/any/quorum/deadline rule. The checker prevents incomplete or contradictory evidence from being treated as complete.

**Use when:** tasks are separable and may run concurrently.

**Avoid when:** splitting destroys context or workers make incompatible authoritative decisions.

**Student prompt:** Define split boundaries, correlation, aggregation rule, conflict handling, timeout and authority.

---

## J.4 Human Review Checkpoint

**Intent:** Transfer authority to an authorized person for cases outside deterministic automation bounds.

**Roles**

- `CheckpointRouter`: identifies review-required cases.
- `ReviewQueue`: orders cases and preserves evidence.
- `ReviewerWorkspace`: presents evidence and permitted actions.
- `HumanDecisionMaker`: owns the designated judgement.
- `DecisionRecorder`: records decision, rationale and provenance.
- `Appeal/FeedbackLoop`: captures corrections and rule implications.

```mermaid
flowchart LR
    AR[Automation Result / Uncertainty] --> CR[Checkpoint Router]
    CR --> RQ[Review Queue]
    RQ --> RW[Reviewer Workspace]
    EV[Supporting Evidence] --> RW
    RW --> HDM[Authorized Human Decision Maker]
    HDM --> DR[Decision Recorder]
    DR --> OUT[Committed Outcome]
    DR --> FL[Appeal / Feedback Loop]
    FL --> RR[Versioned Rule Review]
```

**Collaboration:** The checkpoint preserves evidence and identifies the human authority. The human decision is recorded, not substituted by an AI recommendation. Corrections enter a governed feedback process.

**Use when:** equivalence, petition, contested decisions or uncertainty requires judgement.

**Avoid when:** “human review” is a rubber stamp with no evidence, time, authority or route to correction.

**Student prompt:** Name the reviewer, queue rule, evidence, decision scope, SLA, override limits and feedback path.

---

## J.5 Event-Sourced Evidence Log

**Intent:** Represent important state changes as immutable events so history can be replayed and audited.

**Roles**

- `CommandHandler`: validates a requested action.
- `EventWriter`: appends accepted events.
- `EventStore`: preserves the immutable sequence.
- `ProjectionBuilder`: derives current or view-specific state.
- `ReplayEngine`: reconstructs historical state using the correct versions.
- `SnapshotStore`: optionally accelerates replay.

```mermaid
flowchart LR
    CMD[Command] --> CH[Command Handler]
    CH -->|accepted event| EW[Event Writer]
    EW --> ES[Append-Only Event Store]
    ES --> PB[Projection Builder]
    PB --> VIEW[Current / Role-Specific View]
    ES --> RE[Replay Engine]
    SS[Snapshot Store] --> RE
    RE --> HIST[Historical State / Audit]
```

**Collaboration:** Commands are not state. Accepted events are immutable facts. Projections can be rebuilt. Replay must use versions and timestamps valid at the event time.

**Use when:** auditability, replay and correction history are central.

**Avoid when:** event complexity is unjustified or sensitive raw payloads would be retained unnecessarily.

**Student prompt:** Define event schema, aggregate identity, ordering, snapshots, replay versions, corrections and privacy controls.

---

# Appendix K: AI-Oriented Patterns Offered as Alternatives

These alternatives are intentionally included so students must decide whether the additional complexity is justified.

## K.1 RAG (Retrieval-Augmented Generation)

**Intent:** Ground generated output in retrieved, versioned sources instead of relying only on model memory.

**Roles**

- `QueryBuilder`: transforms the task into a retrieval request.
- `Retriever`: finds candidate sources.
- `SourceRegistry`: owns approved, versioned documents.
- `Reranker/Filter`: selects relevant and permitted evidence.
- `Generator`: produces output from the supplied evidence.
- `Citation/SupportChecker`: verifies that claims are supported.

```mermaid
flowchart LR
    IN[Task / Request] --> QB[Query Builder]
    QB --> RET[Retriever]
    SR[Approved Versioned Source Registry] --> RET
    RET --> RF[Reranker / Permission Filter]
    RF --> GEN[Generator]
    IN --> GEN
    GEN --> CSC[Citation / Support Checker]
    RF --> CSC
    CSC -->|supported| OUT[Grounded Output]
    CSC -->|unsupported| FB[Fallback / Review]
```

**Collaboration:** Retrieval supplies evidence but does not grant decision authority. The support checker compares generated claims with retrieved evidence. Source versions are recorded.

**Use when:** the task requires summarizing or explaining a large changing knowledge base.

**Avoid when:** deterministic rules already provide the required answer or retrieval could introduce stale/unapproved material into an authoritative decision.

**Student prompt:** Explain whether RAG adds value beyond the rule registry and who validates source authority, freshness and support.

---

## K.2 ReAct-Style Agent Loop

**Intent:** Let an agent alternate reasoning and tool use to complete a multi-step task under bounded permissions.

**Roles**

- `AgentController`: proposes the next bounded action.
- `ToolBoundary`: exposes only permitted tools and validates arguments.
- `Tools`: perform specific reads or actions.
- `ObservationStore`: returns and records tool results.
- `PolicyGuard`: checks every proposed action.
- `TerminationController`: enforces iteration, cost and time limits.

```mermaid
flowchart TD
    T[Task] --> AC[Agent Controller]
    AC --> PG[Policy Guard]
    PG -->|permitted| TB[Tool Boundary]
    PG -->|forbidden| FB[Reject / Human Review]
    TB --> TL[Approved Tool]
    TL --> OS[Observation Store]
    OS --> AC
    AC --> TC[Termination Controller]
    TC -->|continue within bounds| AC
    TC -->|complete| OUT[Candidate Result]
    TC -->|limit reached| FB
```

**Collaboration:** The controller proposes but does not bypass the policy guard. Tools are capability-limited. Every loop is bounded and observable.

**Use when:** a task genuinely requires adaptive multi-step tool selection.

**Avoid when:** a fixed pipeline is sufficient, deterministic authority is critical, or agent flexibility creates unnecessary verification burden.

**Student prompt:** Justify why an agent loop is necessary, define tools and permissions, and show how the agent is prevented from committing the final authoritative outcome.

---

## K.3 Supervisor with Specialist Workers

**Intent:** Coordinate specialist components for different subtasks while keeping authority and integration explicit.

**Roles**

- `Supervisor`: decomposes and assigns tasks.
- `SpecialistWorkers`: return bounded evidence or recommendations.
- `SharedContextStore`: preserves approved context and versions.
- `ResultValidator`: checks worker outputs.
- `AuthoritativeDecisionComponent`: owns the final outcome.

```mermaid
flowchart TD
    IN[Request] --> SUP[Supervisor]
    SUP --> W1[Specialist: Interpretation]
    SUP --> W2[Specialist: Rules Evidence]
    SUP --> W3[Specialist: Explanation]
    SCS[Shared Context Store] --> SUP
    SCS --> W1
    SCS --> W2
    SCS --> W3
    W1 --> RV[Result Validator]
    W2 --> RV
    W3 --> RV
    RV --> ADC[Authoritative Decision Component]
    ADC --> OUT[Outcome]
```

**Collaboration:** Workers have narrow contracts and return evidence, not unrestricted actions. The validator checks outputs. The authoritative component remains separate.

**Use when:** subtasks require materially different capabilities and independent scaling.

**Avoid when:** a small sequential pipeline is easier to verify and operate.

**Student prompt:** Compare the specialist architecture with pipe-and-filter and justify the added coordination and verification burden.

---

# Appendix L: Selection Matrix and Responsibility Worksheet

## L.1 Selection matrix

| Concern | Plausible tactics / patterns | Typical trade-off or warning |
|---|---|---|
| Shared capacity or queue integrity | Transaction, Router, Event log | Transactions protect invariants; event logs add replay complexity |
| Slow or fragile external SIS | Adapter, Cache, Rate Limiter, Checkpoint/Fallback, Controlled Concurrency | Cache freshness and concurrency races must be controlled |
| AI prompt injection | Sanitise-Validate-Enforce, Authorization, Quarantine, Audit Trail | Prompt instructions alone are insufficient |
| Changing rules | Information Hiding, Configuration, Microkernel, Plug-in | Extension/configuration must not bypass invariants |
| Explanation faithfulness | Separate Paths, Multi-Critic, Deterministic Template, Human Review | Multiple similar critics may share the same failure |
| Auditability | Audit Trail, Record/Playback, Event Sourcing, Built-In Monitor | Do not retain unnecessary raw sensitive content |
| Token cost | Token Router, Summarization, Cache, Model/Provider Plug-in | Cost controls must not discard decision-critical evidence |
| Human judgement | Human Review Checkpoint, Multiple Views, Progress Feedback | Avoid rubber-stamp oversight and ownerless queues |
| Complex adaptive work | Supervisor Workers, RAG, ReAct | Use only if fixed deterministic flow is insufficient |

## L.2 Component responsibility worksheet

Use one row per instantiated component.

| Component | Decides | Checks | Remembers | Acts | Interface | Evidence emitted | Must never do |
|---|---|---|---|---|---|---|---|
| Student entry |  |  |  |  |  |  |  |

## L.3 Tactic/pattern decision worksheet

| Driver / ASR | Quality concern | Selected tactic | Selected pattern | Assigned components | Collaboration summary | Rejected alternative | Reason for rejection | Verification evidence |
|---|---|---|---|---|---|---|---|---|
| Student entry |  |  |  |  |  |  |  |  |

---

# Appendix M: Requirement Type Categories and ID Prefixes

This appendix lists every requirement type taught in the lecture. Each type has a fixed ID prefix, a definition, and a decision rule. Use this table when classifying requirements from the EnrolAssist story.

## M.1 Requirement type catalogue

| Type | ID prefix | Definition | Decision rule | 
|---|---|---|---|
| **Functional** | `REQ-FR-*` | What the system does — behaviour, data transformation, reaction to events | Ask: "does the system do something?" If yes and it's not a quality level, it is FR. | RE-03-01 |
| **Invariant** | `REQ-INV-*` | A non-negotiable rule that must hold regardless of AI behaviour; zero-tolerance (0 escapes) enforced in deterministic code | Ask: "is any single violation catastrophic?" If yes and there is no acceptable slack threshold, it is an invariant, not an NFR. Contrast FR with zero-tolerance guard vs NFR with threshold.  
| **Architectural constraint** | `ARCH-EA-*` | A restriction on how the system is built or structured; binds design decisions | Ask: "does this constrain the structure, pipeline, deployment, or authority boundary rather than specify behaviour or quality?" If yes, it is an architectural constraint — **unless it is zero-tolerance**, in which case it is an invariant.  
| **Security** | `REQ-SEC-*` | NFR that protects against attacks, unauthorised access, data breaches, or untrusted input | Ask: "does this control identity, access, integrity, confidentiality, or injection resistance?" If yes, it is security.  
| **Governance** | `REQ-GOV-*` | NFR that controls who decides, who approves, what is recorded, who may act | Ask: "does this specify accountability, audit, versioning, retention, or oversight?" If yes, it is governance.  
| **Performance** | `REQ-PER-*` | NFR that constrains speed, throughput, latency, or resource utilisation | Ask: "does this measure how fast or how much?" If yes, it is performance. 
| **Cost** | `REQ-COST-*` | NFR that constrains financial or token budget | Ask: "does this constrain money, tokens, or compute budget?" If yes, it is cost. 
| **Quality (faithfulness, usability, correctness boundary)** | `REQ-QUAL-*` | NFR that specifies a measurable quality attribute not covered by security/governance/performance/cost — e.g. faithfulness, relevance, readability | Ask: "does this measure how good a specific output is (correctness, faithfulness, readability)?" If yes, it is quality (NFR). Must have a measurable threshold.  
| **Not-clearly-definable** | `REQ-UNCLEAR-*` | A requirement whose fit criterion cannot yet be made verifiable or measurable; must be refined with a proxy or a panel-based assessment plan | Ask: "can I write a metric + threshold + verification today?" If no useful threshold exists and a proxy needs to be invented, flag as Unclear. |  

---

# Appendix N: Elicitation Technique Catalogue

For each session in the given case study, you must name  the primary elicitaiton technique embedded in how the analyst worked (apart from interview). Justify the choice against the session's viewpoint, and state one rejected alternative.


## O.1 The catalogue

| Technique | What it is | Best when | Weak when |
|---|---|---|---|
| **Structured interview** | Fixed question set asked identically to every interviewee | You need comparable answers across many people; the domain is already understood | The domain is new, or you need to follow an unexpected answer |
| **Semi-structured interview** | Prepared topics plus follow-up probes on whatever the interviewee reveals | The domain is new or the interviewee may hold unstated nuance; you need to chase an answer down | You have no time to probe, or the same question must be asked to hundreds |
| **Unstructured interview** | Open conversation, no prepared script | Early exploration, building rapport, finding out what you don't know | You need coverage of specific topics or comparability |
| **Task analysis** | Watch/step through the user performing the real work, in order | An existing workflow exists and can be observed or demonstrated | The process is new, or cannot be demonstrated |
| **Scenario-based analysis** | Present concrete cases (including "what if…") and ask what should happen | Requirements are easier to state as reactions to cases than as abstract rules; also surfaces misuse cases | The stakeholder needs to describe the whole process rather than individual cases |
| **Form analysis** | Read the existing forms, templates, and documents the work flows through | Work is document-driven; the fields define the data requirements | Documents are outdated or not representative |
| **Existing-system analysis** | Study the current/legacy system, its interfaces, its logs, its past incidents | There is a system (or an incident history) to learn from | No prior system, or the prior system's design is itself the problem |
| **Facilitated workshop** | Structured group session with an agenda and a facilitator driving to a conclusion | Many stakeholders with interdependent or conflicting views must converge | Views are independent and can be gathered separately; or one voice would dominate |
| **Focus group** | Group discussion among peers, lightly moderated | You want the range of opinion within one stakeholder group | You need decisions, or the group is heterogeneous in authority |
| **Questionnaire** | Written questions to a large population | Many respondents, and you need statistical coverage | You need depth, probing, or explanation of *why* |
| **Brainstorming** | Divergent idea generation, no criticism, then convergence | You need many candidate requirements or solutions fast | You need commitment or precise specification |
| **Prototyping** | Build a throwaway artefact and let stakeholders react to it | Requirements are hard to articulate but easy to recognise | The cost of building the prototype exceeds the insight gained |
| **Ethnography / observation** | Immersive observation of users in their own environment | Tacit knowledge dominates and users cannot describe what they do | Time is short, or the work is document-driven |
| **Domain analysis** | Study comparable systems and the domain literature | There are peer systems or a mature domain body of knowledge | The application is genuinely novel |
| **User stories** | Lightweight "As a … I want … so that …" formulations | Agile delivery with an engaged product owner | You need non-functional or governance requirements with precision |
| **Document analysis** | Study policy, regulation, and manuals | Requirements are constrained by written policy or law | No authoritative documents exist, or they are stale |
