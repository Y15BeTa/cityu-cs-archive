# Architecture Decision Records — Evolved (docs3)

> **Purpose**: ADRs 005+ created during ADD Round 3 (Harness Engineering).

| # | Title | Status | Date | Location |
|---|---|---|---|---|
| 005 | Harness Engineering — Production Reliability and Context Management | **Active** | 2026-07-19 | `vhis/docs3/architecture/adr/005-harness-engineering.md` |

## ADR Locations

- **ADR-001 through 003**: `vhis/docs/architecture/adr/` — B1 baseline. Stable.
- **ADR-004**: `vhis/docs2/architecture/adr/` — B2 Agent Engineering.
- **ADR-005 onwards**: `vhis/docs3/architecture/adr/` — B3 Harness Engineering.

## Re-Opening Triggers (from ADR-005)

| Trigger | Threshold |
|---|---|
| WAL write failure | Any instance (`wal_write_failure_count > 0`) |
| Circuit breaker opens >5×/day | Investigate underlying failure |
| Canary gate blocks 3 consecutive deployments | Re-evaluate gate thresholds |
| Context compaction loses invariant visibility | INV-011 violated |