# Risk List

> **Purpose** (SA S60): Surface and track assumptions that may become architectural defects. *"The risk list is where uncertainty lives in writing instead of in the architect's head."*

---

## R-001: Plan Type Inferable from Note Text

| Field | Value |
|---|---|
| **Assumption** | `infer_plan_type()` can reliably determine STANDARD vs PREMIER from clinical note text by checking for the word "Premier" (case-insensitive). |
| **Impact if wrong** | Wrong plan type → wrong limit applied. Premier claim at $85,000 classified as Standard → incorrectly routed to REVIEW. Standard claim classified as Premier → passes with excessively permissive limit. |
| **Mitigation** | REVIEW path catches over-limit claims regardless of plan type. System fails safe (REVIEW) rather than unsafe (incorrect APPROVE). |
| **Review trigger** | `infer_plan_type()` returns PREMIER when "Premier" appears in negation context. Reviewer corrections exceed threshold. |

*(SA S60 VHIS example 1)*

---

## R-002: Explanation Faithfulness Threshold Adequate

| Field | Value |
|---|---|
| **Assumption** | SEM1 ≥ 0.6 and SEM2 ≥ 0.6 are adequate thresholds for trusting AI-generated explanations. |
| **Impact if wrong** | Too low → factually incorrect explanations pass evaluation. Too high → legitimate explanations rejected, creating false REVIEW escalations. |
| **Mitigation** | Explanation is on a separate, advisory path (INV-004). Decision path operates independently. |
| **Review trigger** | `sem_score_below_threshold_count` shows increasing trend over 3 sprints. Reviewer feedback flags explanations as misleading > 3 times in a sprint. |

*(SA S60 VHIS example 2)*

---

## R-003: Unsupported Language Defaults to REVIEW

| Field | Value |
|---|---|
| **Assumption** | Clinical notes are always in English. Non-English notes will be safely caught by existing error paths. |
| **Impact if wrong** | Non-English note passes English-only `sanitize_notes()` and reaches AI model. Model may produce plausible but incorrect JSON. SEC-003 (proposed) directly addresses this: the existing Sanitize is English-only. |
| **Mitigation** | `extract_claim_amount()` raises ValueError on unrecognized formats → caught by error handling → REVIEW. Implement language detection gate before AI Interpret. |
| **Review trigger** | Any claim with non-English clinical note. SEC-003: extend `sanitize_notes()` to all Unicode scripts. |

*(SA S60 VHIS example 3)*

---

## R-004: Reviewer Capacity Sufficient for REVIEW Volume

| Field | Value |
|---|---|
| **Assumption** | The proportion of claims routed to REVIEW is low enough that human reviewers can handle the volume. |
| **Impact if wrong** | REVIEW backlog grows. Claims sit beyond acceptable SLA. System degrades from "human review of edge cases" to "human review of most claims." |
| **Mitigation** | Monitor `review_queue_count`. If approaching threshold, initiate architecture exploration for Candidate C migration. |
| **Review trigger** | `review_queue_count` exceeds threshold for 2 consecutive sprints. |

🟡 `[Surfaced from ADR-001 re-open triggers and Option Ledger migration path. Not in SA S60]`

---

## R-005: Single Reviewer Sufficient for Claim Accuracy

| Field | Value |
|---|---|
| **Assumption** | One human reviewer per claim is sufficient. FR-004 (dual-reviewer) is a capstone — baseline assumes single-reviewer adequate. |
| **Impact if wrong** | Reviewer misses an error → reaches final decision. In insurance, single-reviewer error = financial liability. |
| **Mitigation** | Policy Core prevents most dangerous errors: above-limit auto-approvals cannot happen (INV-001). Reviewer reviews only REVIEW-routed claims — already determined "unsafe" by deterministic gate. |
| **Review trigger** | Reviewer disagreement rate with AI suggestion exceeds threshold. |

🟡 `[Surfaced from FR-004 being future capstone — implies baseline accepts single-reviewer risk]`

---

## R-006: Single Model Adequate for All Clinical Note Types

| Field | Value |
|---|---|
| **Assumption** | The deployed model (`deepseek-v4-flash`) handles the full range of clinical note formats, styles, and medical terminology. |
| **Impact if wrong** | Model produces inaccurate interpretations → more REVIEWs. Or: confidently wrong interpretations pass deterministic gate. |
| **Mitigation** | `ObservabilityStore.replay_decision()` for drift detection. SEM1/SEM2 monitoring catches quality degradation. REVIEW path provides safety net. |
| **Review trigger** | SEM1 or SEM2 scores show statistically significant decline over 4 weeks. Reviewer override rate exceeds threshold. |

🟡 `[Surfaced from SA S71 replay_decision() design — implies model adequacy is monitorable]`

---

## R-007: Token Budget Constraint Does Not Degrade Decision Quality

| Field | Value |
|---|---|
| **Assumption** | 2000-token budget and 4000-token hard cap are sufficient for accurate adjudications. Summarization preserves critical claim information. |
| **Impact if wrong** | Summarization strips critical context. AI adjudicates on incomplete information. |
| **Mitigation** | Summarization gate preserves "diagnosis and cost details" (CONTEXT-001). Over-limit claims always go to REVIEW. |
| **Review trigger** | `token_overrun_rate` exceeds 5%. Reviewer feedback indicates decisions based on incomplete context. |

🟡 `[NFR-COST-001 is pedagogical — "real production systems use higher thresholds." Risk is about pedagogical constraint vs decision quality trade-off]`

---

## R-008: Known Injection Patterns Cover the Adversarial Surface

| Field | Value |
|---|---|
| **Assumption** | Current `sanitize_notes()` regex covers known injection patterns. New attacks caught by Policy Core even if Sanitize misses. |
| **Impact if wrong** | Novel injection passes Sanitize and reaches model. If model complies AND produces valid JSON within plan limits → deterministic gate may not catch it. |
| **Mitigation** | REDTEAM-001 regression bank — every new attack added permanently. Defense-in-depth: Sanitize + Policy Core = multiple gates. |
| **Review trigger** | Any adversarial payload producing `APPROVE` through full `SafeAiAdjudicator.process()`. |

🟡 `[SEC-003 and SEC-004 are proposed specifically because current Sanitize has known blind spots]`

---

## Review Schedule

🟡 `[Not in any deck — inferred from risk severity]`

| Risk ID | Review Frequency | Trigger Metric |
|---|---|---|
| R-001 (Plan type) | Every sprint | `plan_type_override_count` |
| R-002 (SEM thresholds) | Every sprint | SEM score trend |
| R-003 (Language) | Every sprint | Non-English claim count |
| R-004 (Reviewer capacity) | Monthly | Backlog trend |
| R-005 (Single reviewer) | Quarterly | Override rate |
| R-006 (Model adequacy) | On model change | Replay test suite |
| R-007 (Token budget) | Monthly | Token overrun rate |
| R-008 (Adversarial surface) | Every sprint | Regression bank escapes |
