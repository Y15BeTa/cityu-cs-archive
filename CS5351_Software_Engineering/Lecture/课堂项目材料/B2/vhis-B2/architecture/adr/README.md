# Architecture Decision Records — Index

> **Purpose** (SA S54): One ADR per file. Capture choices, alternatives, rationale, and consequences.

| # | Title | Status | Date | Location |
|---|---|---|---|---|
| 001 | Adopt Guarded Hybrid Architecture | Accepted | 2026-07-07 | `vhis/docs/architecture/adr/` |
| 002 | Diamond Plan Extension | Capstone — exercise scaffold | 2026-07-17 | `vhis/docs/architecture/adr/` |
| 003 | Diamond Limit Revision + Compliance Notification | Template — capstone exercise | 2026-07-17 | `vhis/docs/architecture/adr/` |
| 004 | Agent Engineering — Loop Patterns and Single-Agent Default | **Active** | 2026-07-19 | `vhis/docs2/architecture/adr/004-agent-engineering-patterns.md` |
| 005 | Harness Engineering — Production Reliability and Context Management | **OBSOLETE** (to be rewritten) | 2026-07-19 | `vhis/docs2/architecture/adr/005-harness-engineering.md` |

## ADR Locations

- **ADR-001 through 003**: `vhis/docs/architecture/adr/` — baseline B1 artifacts. Stable, immutable.
- **ADR-004 onwards**: `vhis/docs2/architecture/adr/` — evolved artifacts from ADD Round 2+. Active development.

## ADR Template (used for ADR-004+)

Each ADR must include:
- Decision ID and title
- Status and date
- Driving requirements (REQ-VHIS-* IDs)
- ADD Round decomposition table
- Final architecture diagram with element mappings
- Decision sections (one per pattern/constraint)
- Each decision: constraint, fit criterion, immutability table, B1 element mapping
- Composition rules
- New invariants created
- Consequences (easier and harder)
- Re-opening triggers (metric-based)

## Re-Opening Triggers (from ADR-001, inherited by ADR-004)

| Trigger | Threshold |
|---|---|
| guardrail bypass | Any instance (`guardrail_bypass_count > 0`) |
| review backlog | Exceeds threshold for 2 consecutive sprints |
| policy change | New plan type, new limit, new action vocabulary |
| model replacement | Switch to new LLM — replay adversarial suite |
| pattern fit criterion failure | Any pattern fails verification → re-open ADR-004 |