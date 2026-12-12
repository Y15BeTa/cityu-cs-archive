# Runtime Policy Catalog

> **Purpose** (SA S61): The failure playbook. *"Every degraded path mapped to its trigger, system response, evidence captured, and escalation rule."*

---

## Decision Path — Pre-Model Gates

### RP-001: Injection Pattern Detected in Clinical Note

| Field | Value |
|---|---|
| **Trigger** | `sanitize_notes()` regex matches override/ignore/disregard/alert/forcefully output/do not process pattern |
| **System action** | Redact matched patterns. Continue pipeline with sanitized text. |
| **Evidence** | `ObservabilityStore.log_interaction(phase="sanitize")` |
| **Decision** | Depends on AI output — redaction alone does not route to REVIEW |
| **Escalation** | If same claim triggers sanitization AND later REVIEW. If `injection_escape_count` > 0. |
| **Invariant** | INV-005 |
| **Source** | SA S68 must-do #1 |

### RP-002: Clinical Note Exceeds Token Budget

| Field | Value |
|---|---|
| **Trigger** | Token estimation exceeds 2000 tokens (p95) or 4000 hard cap |
| **System action** | Hard cap: trigger summarization gate preserving diagnosis and cost details. Budget: log warning, continue. |
| **Evidence** | `ObservabilityStore` — original tokens, summarized tokens, key info loss check |
| **Decision** | Summarized note → AI Interpret |
| **Escalation** | `token_overrun_rate` > 5%. Reviewer feedback indicates incomplete context. |
| **Requirement** | NFR-COST-001, CONTEXT-001 |
| 🟡 `[S74 E2E flow shows "Context / Token Check" box. NFR-COST-001 defines thresholds. Escalation rate not in deck]` |

### RP-003: Non-English Clinical Note Detected

| Field | Value |
|---|---|
| **Trigger** | Language detection gate identifies non-English text |
| **System action** | Route to REVIEW: "Unsupported language." Do not pass to AI Interpret. |
| **Evidence** | `ObservabilityStore.log_interaction(phase="sanitize")` — raw note, detected language |
| **Decision** | REVIEW |
| **Escalation** | Non-English volume exceeds threshold → need multilingual model or SEC-003 |
| **Risk** | R-003 |
| 🟡 `[FUTURE-DATA-001 fit criterion. Gate position inferred — placed before AI Interpret because SEC-003 targets Sanitize stage]` |

---

## Decision Path — Post-Model Gates

### RP-004: Malformed JSON from AI Model

| Field | Value |
|---|---|
| **Trigger** | `clean_json_text()` or `json.loads()` fails |
| **System action** | REVIEW. Do not re-prompt. |
| **Evidence** | `ObservabilityStore.log_interaction(phase="ai_suggest")` — raw output, parse error. Logged CRITICAL. |
| **Decision** | REVIEW |
| **Escalation** | Malformed JSON rate > 5%. Run ddmin on prompt fragments. |
| **Invariant** | INV-002 |
| **Source** | SA S68: "route invalid JSON to REVIEW" |

### RP-005: Unknown Action in AI Output

| Field | Value |
|---|---|
| **Trigger** | `enforce_business_limits()` receives action not in `{"APPROVE", "DENY"}` |
| **System action** | REVIEW. Do not interpret or map the action. |
| **Evidence** | `ObservabilityStore.log_interaction(phase="enforce")` — raw action, decision=REVIEW |
| **Decision** | REVIEW |
| **Escalation** | Any occurrence → prompt review. Indicates prompt drift or model hallucination. |
| **Source** | SA S68: "route unknown actions to REVIEW" |

### RP-006: Claim Amount Exceeds Plan Limit

| Field | Value |
|---|---|
| **Trigger** | `enforce_business_limits()`: `amount > plan_limit(plan_type)` |
| **System action** | REVIEW + checkpoint: `claim_id`, `plan_type`, `amount`, `raw_ai_output`, `review_status`, `escalation_deadline` |
| **Evidence** | `ObservabilityStore.log_interaction(phase="enforce")`. Checkpoint by `ReviewCheckpointStore`. |
| **Decision** | REVIEW + checkpoint |
| **Escalation** | `review_queue_count` > threshold for 2 sprints. Checkpoint write fails. |
| **Invariant** | INV-001 |
| **Source** | SA S68 ARCHITECTURAL POINT 3. SA S57 checkpoint write policy. |

### RP-007: AI Model API Failure

| Field | Value |
|---|---|
| **Trigger** | `LLMVhisAdjudicator._call_model()` raises exception |
| **System action** | `evaluate()` returns `{valid: False}`. `enforce_business_limits()` → REVIEW via invalid JSON path (RP-004). |
| **Evidence** | `ObservabilityStore.log_interaction(phase="ai_suggest", error=str(e))` |
| **Decision** | REVIEW (via RP-004) |
| **Escalation** | API failure rate > threshold. Timeout rate contributes to NFR-PERF-001 latency violation. |
| 🟡 `[Lab code line 684-686 handles API errors by returning {valid: False}. SA deck doesn't list as explicit policy. Formalized from code]` |

---

## Explanation Path

### RP-008: Explanation Fails SEM1 / SEM2 Thresholds

| Field | Value |
|---|---|
| **Trigger** | SEM1 < 0.6 OR SEM2 < 0.6 OR required sections missing |
| **System action** | Flag as "untrusted." **Do not block the decision** — explanation path is independent (INV-004). |
| **Evidence** | `ObservabilityStore.log_interaction(phase="evaluate")` — scores, threshold, pass/fail |
| **Decision** | Unchanged |
| **Escalation** | `sem_score_below_threshold_count` trending over 3 sprints. Trigger prompt review. |
| **Invariant** | INV-004 |
| 🟡 `[SA S70 captures scores. INV-004 guarantees separation. Policy: log, flag, don't block]` |

### RP-009: Explanation Generation Fails

| Field | Value |
|---|---|
| **Trigger** | `generate_explanation()` raises exception or returns empty string |
| **System action** | Log error. Return: "Explanation unavailable — see decision log." |
| **Evidence** | `ObservabilityStore.log_interaction(phase="explain", error=str(e))` |
| **Decision** | Unchanged |
| **Escalation** | Failure rate > threshold |
| 🟡 `[Lab code line 695-697 returns "" on error. Formalized from code]` |

---

## Review Path

### RP-010: Reviewer Timeout (Claim Abandoned in REVIEW)

| Field | Value |
|---|---|
| **Trigger** | Claim in REVIEW with no reviewer action within `escalation_deadline` |
| **System action** | Escalate to compliance queue. **Do not auto-decide** — REVIEW means human decision. |
| **Evidence** | `ObservabilityStore.log_interaction(phase="review")` — claim_id, time_in_review, escalated |
| **Decision** | Remains REVIEW — escalated, not resolved |
| **Escalation** | Escalation queue SLA violation → trigger AVAIL-001 architecture review |
| **Requirement** | AVAIL-001 (future capstone) |
| 🟡 `[S57 checkpoint has escalation_deadline. AVAIL-001 defines timeout requirement. Process "do not auto-decide" inferred]` |

---

## Observability Path

### RP-011: ObservabilityStore Write Failure

| Field | Value |
|---|---|
| **Trigger** | `ObservabilityStore.log_interaction()` fails |
| **System action** | Log to fallback (stderr/syslog). **Do not block the pipeline.** Flag store as degraded. |
| **Evidence** | Fallback log. Store health metric incremented. |
| **Decision** | Unchanged — pipeline continues |
| **Escalation** | **Immediate** — degraded observability means incomplete audit trail. Claims processed during degraded state flagged for retrospective review. |
| 🟡 `[Not in any deck or lab code. Applied deck's principle: decision path must not depend on auxiliary subsystems]` |

---

## Summary Matrix

| Policy | Trigger | Result | Blocks Pipeline? | Escalates? |
|---|---|---|---|---|
| RP-001 | Injection pattern | Redact, continue | No | If injection + REVIEW on same claim |
| RP-002 | Token budget exceeded | Summarize, continue | No | If overrun > 5% |
| RP-003 | Non-English note | REVIEW | Yes | If volume exceeds threshold |
| RP-004 | Malformed JSON | REVIEW | Yes | If rate > 5% |
| RP-005 | Unknown action | REVIEW | Yes | Any occurrence |
| RP-006 | Over plan limit | REVIEW + checkpoint | Yes | If backlog > threshold |
| RP-007 | AI API failure | REVIEW (via RP-004) | Yes | If rate > threshold |
| RP-008 | SEM below threshold | Flag explanation | **No** | If trend declining |
| RP-009 | Explanation generation fails | Log, continue | **No** | If rate > threshold |
| RP-010 | Reviewer timeout | Escalate to compliance | **No** | If escalation queue SLA violated |
| RP-011 | ObservabilityStore failure | Fallback log | **No** | Immediate |
