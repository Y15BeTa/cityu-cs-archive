# Architecture Decision Records — B1 Baseline

> **Purpose** (SA S54): One ADR per file. Capture choices, alternatives, rationale, and consequences.

| # | Title | Status | Date |
|---|---|---|---|
| 001 | Adopt Guarded Hybrid Architecture | Accepted | 2026-07-07 |
| 002 | Diamond Plan Extension | Capstone — exercise scaffold | 2026-07-17 |
| 003 | Diamond Limit Revision + Compliance Notification | Template — capstone exercise | 2026-07-17 |

**ADR-002**: Reserved for Candidate A (Raw Single-Agent) — permanently rejected, not filed.
**ADR-003**: Reserved for Candidate C (Orchestrated Review-Rich) — deferred, not filed. May be filed when reconsideration triggers (see Option Ledger).

**ADR-004 and beyond**: See `vhis/docs2/architecture/adr/` — evolved artifacts from ADD Round 2+.

## ADR Template

Each ADR must include:
- Decision ID and title
- Status and date
- Driving requirements (REQ-VHIS-* IDs)
- Context (what decisions this builds on)
- Decision (specific constraints with enforcement)
- Consequences (easier and harder)
- Re-opening triggers (metric-based)

## Re-Opening Triggers (from ADR-001)

| Trigger | Threshold |
|---|---|
| guardrail bypass | Any instance (`guardrail_bypass_count > 0`) |
| review backlog | Exceeds threshold for 2 consecutive sprints |
| policy change | New plan type, new limit, new action vocabulary |
| model replacement | Switch to new LLM — replay adversarial suite |

When a trigger fires, create the next numbered ADR evaluating whether ADR-001 remains valid.