# ADR-002: Diamond Plan Type — Policy Scope Extension

> **Status:** Capstone — exercise scaffold (not a final decision)
> **Date:** 2026-07-17 🔵
> **Driven by:** REQ-VHIS-FR-003, REQ-VHIS-FR-004, REQ-VHIS-NFR-SAFETY-002

## Context

VHIS introduces a Diamond Plan with HK$500,000 coverage limit. Claims above HK$300,000 require dual-reviewer sign-off from two independent reviewers. This extends the existing Standard ($15K) and Premier ($100K) plan architecture.

## Decision Drivers

- New plan type must not break existing Standard/Premier claim adjudication
- Diamond's higher limit increases financial exposure — safety invariants must hold
- Dual-reviewer workflow introduces new architectural complexity
- All existing FR/NFR/INV requirements must regress cleanly

## Options Considered

| Option | Description |
|--------|-------------|
| **A: Extend dispatch chain** | Add DIAMOND case to existing `plan_limit()` + `enforce_business_limits()` dispatch |
| **B: Separate Diamond pipeline** | Create independent Diamond-only adjudication path (Candidate C variant) |
| **C: Supervisor pattern** | Route Diamond through dedicated supervisor with two reviewer workers |

## Decision

*(To be completed by students as capstone exercise. Reference solution in QA-06-28/29.)*

## Consequences

### Easier
- Diamond shares the same Guarded Hybrid safety wrapper (SafeAiAdjudicator)
- Existing invariant INV-001 extends naturally: "No claim above applicable plan limit may be auto-approved"

### Harder
- Dual-reviewer workflow requires orchestration (supervisor pattern or direct routing)
- Regression surface expands: every new plan type must re-test all existing paths

## Re-Opening Triggers

| Trigger | Condition |
|---------|-----------|
| New plan type added | Any addition beyond Standard/Premier/Diamond |
| Policy limit change | Diamond limit revision (e.g., $500K → $750K → see ADR-003) |
| Review workflow change | Single → dual reviewer or vice versa |
| Guardrail bypass detected | Any Diamond claim auto-approved above $500K |

## References

- RE deck: Slides 41A-41F (E1.3 — FR-003 Diamond Plan FR/NFR/INV exercise)
- req-registry.yaml: REQ-VHIS-FR-003, REQ-VHIS-FR-004, REQ-VHIS-NFR-SAFETY-002
- QA deck: QA-06-28/29 (Exercise M6.1 — ADR Maintenance Governance)
- ADR-001: Guarded Hybrid Architecture (parent decision)
