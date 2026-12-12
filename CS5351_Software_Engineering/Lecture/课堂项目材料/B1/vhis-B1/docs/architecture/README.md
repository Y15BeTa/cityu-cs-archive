# Architecture Documentation — Index

> **Purpose** (SA S65): One artifact per file. This README serves as the checklist.

## 🚀 How to Produce These

See `../../METHODOLOGY.md` — Phase 2, Steps 4-12. Each artifact has:
- What sections/tables to fill
- Manual vs AI approach
- Where to find the source material in the SA deck

## Reading Order

1. Start: `adr/001-guarded-hybrid.md` — understand the chosen architecture
2. Trace: `trace-matrix.md` — see where each requirement is enforced
3. Guardrails: `invariants.md` — know what must never break
4. State: `memory-design.md` — understand what persists
5. Control: `../../architecture-blueprint.md` — the master constraint document
6. Governance: `permission-model.md` — agent access boundaries
7. Context: `option-ledger.md`, `evaluation-table.md`, `risk-list.md` — why this design
8. Operation: `runtime-policy-catalog.md` — failure playbook
9. Evidence: `evaluation-logbook.md` — accumulated proof

| # | File | What It Answers | Source |
|---|---|---|---|
| 1 | `adr/001-guarded-hybrid.md` | What did we choose and why? | SA S63, M5.2b |
| 2 | `invariants.md` | What must never be violated? | SA S55, S63, M5.3b |
| 3 | `trace-matrix.md` | Where is each requirement enforced? | SA S56, S63 |
| 4 | `memory-design.md` | What must survive over time? | SA S57 |
| 5 | `../architecture-blueprint.md` | What may agents do and not do? | SA S53B |

## ADVANCED Artifacts (deepen governance maturity)

| # | File | What It Answers | Source |
|---|---|---|---|
| 6 | `option-ledger.md` | What roads were not taken? | SA S58 |
| 7 | `evaluation-logbook.md` | What evidence has accumulated? | SA S59 |
| 8 | `risk-list.md` | What assumptions could become defects? | SA S60 |
| 9 | `evaluation-table.md` | How were candidates compared? | SA S46, S61 |
| 10 | `permission-model.md` | What may each agent read/write? | SA S58B |
| 11 | `runtime-policy-catalog.md` | What happens when the system degrades? | SA S61 |

## How These Artifacts Connect (SA S62)

```
Requirements → Trace Matrix ──┐
Requirements → Invariant Register ──┤
                          ├── ADR
                          │    ├── Memory / State Note
                          │    ├── Permission Model
                          │    ├── Runtime Policy Catalog
                          │    ├── Implementation Plan
                          │    │    └── Evaluation Logbook
                          │    └── Option Ledger
```

## Reading Order

1. Start: `adr/001-guarded-hybrid.md` — understand the chosen architecture
2. Trace: `trace-matrix.md` — see where each requirement is enforced
3. Guardrails: `invariants.md` — know what must never break
4. State: `memory-design.md` — understand what persists
5. Control: `../architecture-blueprint.md` — the master constraint document
6. Governance: `permission-model.md` — agent access boundaries
7. Context: `option-ledger.md`, `evaluation-table.md`, `risk-list.md` — why this design
8. Operation: `runtime-policy-catalog.md` — failure playbook
9. Evidence: `evaluation-logbook.md` — accumulated proof
