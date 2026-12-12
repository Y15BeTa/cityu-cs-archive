# Candidate Evaluation Table

> **Purpose** (SA S61): *"This artifact turns opinion into evidence — no evaluation table means no accountable architecture decision."*
>
> Stage 3 of the architecture exploration loop (SA M4 S39). Full rationale: `adr/001-guarded-hybrid.md`

## Evaluation Criteria

| Criterion | What It Measures | Source |
|---|---|---|
| **Invariant protection** | Can the architecture guarantee that safety invariants are never violated? | *(SA S45)* |
| **Authority separation** | Is there a clear boundary between AI suggestion and final decision? | *(SA S45)* |
| **Explanation isolation** | Is explanation quality evaluated independently of the decision path? | *(SA S45)* |
| **Availability design** | Does the architecture handle component failure without dropping claims? | *(SA S45)* |
| **State / review continuity** | Can a paused review resume at the same state? | *(SA S45)* |
| **Implementation complexity** | How much code, coordination, and verification does the architecture require? | *(SA S45)* |
| **Fit to current VHIS lab** | Does the architecture map to the lab's Phase 1-6 progression? | *(SA S45)* |

## Candidate Comparison

*(All 21 scores: verbatim SA S46)*

| Criterion | A: Raw Single-Agent | B: Guarded Hybrid | C: Orchestrated Review-Rich |
|---|---|---|---|
| **Invariant protection** | Weak | **Strong** | Strong |
| **Authority separation** | Weak | **Strong** | Strong |
| **Explanation isolation** | Weak | **Strong** | Strong |
| **Availability design** | Weak | Medium | Strong |
| **State / review continuity** | Weak | Medium | Strong |
| **Implementation complexity** | Low | **Medium** | High |
| **Fit to current VHIS lab** | Poor | **Best fit** | Advanced / future-state |

## Weighting

*(SA S45: "the current case weights the first three most heavily because plan-limit safety and authoritative policy control are non-negotiable.")*

| Criterion | Weight | Reason |
|---|---|---|
| Invariant protection | **Critical** | INV-001, INV-002, INV-005 — no auto-approval above limit, no malformed JSON escape, no injection bypass |
| Authority separation | **Critical** | ARCH-001 — AI not final authority |
| Explanation isolation | **Critical** | INV-004 — explanation must never override decision |
| Availability design | High | Required for production but not blocking for baseline |
| State / review continuity | High | Required for multi-session review |
| Implementation complexity | Medium | Lower is better, but not at cost of any Critical criterion |
| Fit to lab | Medium | Must map to Phase 3→4→5 progression |

🟡 `[SA S45 lists 9 criteria but SA S46 evaluates 7. Missing: "cost and context discipline" and "observability and traceability." The deck implies but doesn't explain this omission]`

## Weighted Assessment

🟡 `[Synthesized — SA S46 provides raw scores; SA S45 provides weighting. Combined assessment not in the deck]`

| Criterion | Weight | A | B | C |
|---|---|---|---|---|
| Invariant protection | Critical | ❌ | ✅ | ✅ |
| Authority separation | Critical | ❌ | ✅ | ✅ |
| Explanation isolation | Critical | ❌ | ✅ | ✅ |
| Availability design | High | ❌ | ⚠️ | ✅ |
| State / review continuity | High | ❌ | ⚠️ | ✅ |
| Implementation complexity | Medium | ✅ | ⚠️ | ❌ |
| Fit to lab | Medium | ❌ | ✅ | ⚠️ |

**A** fails all three Critical criteria — disqualified regardless of other scores.
**B** passes all three Critical criteria with the least implementation complexity.
**C** passes all criteria but at High complexity disproportionate to current needs.

## Decision

**Chosen: Candidate B — Guarded Hybrid**

> SA S46: *"this table shows why Candidate B is the current baseline rather than Candidate A or C."*
