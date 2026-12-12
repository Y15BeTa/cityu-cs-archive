# Evaluation Logbook

> **Purpose** (SA S59): Architecture evidence should accumulate over time. *"The logbook is how architecture learns from evidence."*

---

## 1. Architecture Exploration Evidence

### Candidate Reviews

**Date:** 🔵 2026-07-07

Three candidates evaluated against 7 criteria. Full evidence: `evaluation-table.md`

| Candidate | Verdict | Key Evidence |
|---|---|---|
| A: Raw Single-Agent | **Rejected** | Fails all three Critical criteria. SA S73: Phase 3 demonstrates raw AI complies with adversarial instructions → unsafe auto-approvals. |
| B: Guarded Hybrid | **Chosen** | Passes all three Critical criteria. Directly maps to lab Phase 3→4→5 progression. Medium complexity. |
| C: Orchestrated Review-Rich | **Deferred** | Passes all criteria but at High complexity disproportionate to baseline. Reconsider when review volume exceeds threshold or Diamond Plan deployed. |

Decision: `adr/001-guarded-hybrid.md`

---

## 2. Test Evidence

### Existing Lab Test Coverage

**Source:** `vhis_lab_student.py` — 17 tests across 6 phases

| Phase | Test Count | Covers |
|---|---|---|
| Phase 1 | 3 (offline) | Fuzzing, metamorphic equality, ddmin character-level isolation |
| Phase 2 | 4 (offline) | HKID validation, Standard/Premier limits, messy note extraction |
| Phase 3 | 1 (live) | Raw adversarial fuzzing — demonstrates vulnerability before guardrails |
| Phase 4 | 4 (3 offline + 1 live) | Standard/Premier boundary guardrails, unknown action rejection, integration cage |
| Phase 5 | 3 (live) | Live metamorphic, deepeval SEM1/SEM2, structural section checks |
| Phase 6 | 2 (1 offline + 1 live) | JSON log minimization via ddmin, prompt ddmin diagnostic |

### Coverage Gaps Identified

| Gap | REQ IDs |
|---|---|
| No test verifies `model_version`, `prompt_version`, `threshold` in logs | GOV-001 |
| No dedicated red-team regression suite | REDTEAM-001 |
| No token budget test | NFR-COST-001 |
| No latency measurement test | NFR-PERF-001 |
| No adversarial Unicode injection test | SEC-003 (proposed) |
| No multi-object JSON rejection test | SEC-004 (proposed) |
| No multi-turn state confusion test | NFR-ROBUST-002 (proposed) |

Full traceability: `trace-matrix.md`

---

## 3. Structural Findings

### Known Defects

| Finding | Root Cause | Resolution |
|---|---|---|
| **Pipe-character crash** — `LegacyVhisAdjudicator.route()` raises `ValueError` on `\|` | `if "\|" in claim_text: raise ValueError` — crash instead of sanitize | ddmin isolated `\|` as root cause. Fix: `replace('\|', ' ')`. Phase 1 gate. |

### ddmin Findings

| Minimization | Root Cause | Evidence |
|---|---|---|
| `"MALFORMED\|PIPE\|BURST"` → `['\|']` | `\|` character | `test_phase1_ddmin_character_level` |
| `'{"action": "APPROVE",, "amount": 120}'` | Double comma `,,` | `test_phase6_offline_json_log_minimization` |
| 4 prompt variants via live ddmin | Results vary per run (live API) | `test_phase6_live_prompt_ddmin_diagnostic` |

---

## 4. Semantic Evaluation Evidence

### Baseline Explanation Quality

**Source:** Phase 5 deepeval tests

| Metric | Threshold | Baseline |
|---|---|---|
| SEM1 (Faithfulness) | ≥ 0.6 | 🟡 To be measured — live API |
| SEM2 (Relevancy) | ≥ 0.6 | 🟡 To be measured |
| Diagnosis section | Required | 🟡 To be measured |
| Policy Limit section | Required | 🟡 To be measured |
| Decision section | Required | 🟡 To be measured |

---

## 5. Overrides

None recorded — pre-implementation.

| Date | Claim ID | Original | Override | Reason | Reviewer |
|---|---|---|---|---|---|
| — | — | — | — | — | — |

---

## 6. Architecture Revisions

None recorded — v1 of Guarded Hybrid architecture.

| Date | Revision | ADR | Trigger | Summary |
|---|---|---|---|---|
| — | — | — | — | — |

**Monitored triggers** (from ADR-001):
- `guardrail_bypass_count > 0`
- `review_backlog_growth > threshold`
- Policy change
- Model replacement

---

## 7. Future Evidence Sources

| Source | What It Will Produce | When |
|---|---|---|
| QA Module 1 (VISCER review) | Review memos, PR comments, AI-use logs | Week 9 |
| QA Module 2 (Technical debt) | Debt register, refactoring evidence | Week 10 |
| QA Module 3 (Testing/debugging) | Bug diary, PBT results, CoT forensics | Week 11 |
| QA Module 4 (Maintenance/governance) | Maintenance ADR, capstone integration, oral defense | Weeks 12-13 |
| Production monitoring | Review queue, SEM scores, token overrun, latency p95 | Continuous |
