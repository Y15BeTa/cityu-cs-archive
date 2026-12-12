# ADR-003: Revise Diamond Limit to HK$750K + Add Compliance Notification

> **Status:** Template — capstone exercise (to be filed on first ADR-002 re-open trigger)
> **Date:** 2026-07-17 🔵
> **Driven by:** REQ-VHIS-FR-003-NOTIFY, policy scope change

## Context

A policy change revises the Diamond Plan coverage limit from HK$500,000 to HK$750,000 and introduces a compliance notification requirement: the compliance officer must be notified of the limit revision within 1 business day. This is the first re-opening of ADR-002 (Diamond Plan).

## Decision Drivers

- Increase Diamond limit from $500K to $750K
- Add compliance notification workflow (separate from claims adjudication)
- Notification failure must not block claim processing
- Notification must be independent — its failure cannot cascade to the claims pipeline

## Options Considered

| Option | Description |
|--------|-------------|
| **A: Inline notification** | Add compliance notify call directly in `adjudicate_claim()` |
| **B: Separate notifier worker** | ComplianceNotifier as independent worker, event-driven from claim finalization |
| **C: External integration** | Webhook to external compliance system |

## Decision

*(To be completed by students as capstone exercise. Reference solution in QA-06-30/31.)*

## Key Design Constraint

> **"Fail can't block claims"** — The compliance notification path must be architecturally fire-and-forget. If the notification fails, claims must still be adjudicated. This is the "availability over consistency" tradeoff for the notification subsystem.

## Consequences

### Easier
- Separating notification from adjudication keeps the claims path unchanged
- Event-driven architecture allows retry without blocking

### Harder
- "At least once" delivery semantics for compliance notification
- Monitoring: notification success rate becomes a new SLO

## Re-Opening Triggers (metric-based)

| Trigger | Threshold |
|---------|-----------|
| Notification failure rate | > 5% over rolling window |
| Compliance officer not notified | Any instance within SLA window |
| Claim volume | > 500 Diamond claims/month (scaling concern) |
| Regulatory change | New notification target or retention requirement |

## References

- REQ-VHIS-FR-003-NOTIFY: compliance notification requirement
- ADR-001: Guarded Hybrid Architecture
- ADR-002: Diamond Plan Extension (superseded by this ADR)
- QA deck: QA-06-30/31 (Exercise M6.2 — Regression Suite + Compliance)
- req-registry.yaml: `REQ-VHIS-FR-003-NOTIFY` (conceptual governance)
