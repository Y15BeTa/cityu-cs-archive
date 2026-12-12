# Invariant Register

> **Purpose** (SA S55): Invariants are too important to remain hidden inside paragraphs or code comments. *"The invariant register lists the truths the system must never 'get creative' about."*
>
> **Format** (SA M5.3b): 6 columns — ID, Statement, Source Requirement, Enforcing Component, Verification Method, Fallback if Violated

## Marker Legend

| Marker | Meaning |
|---|---|
| *(none)* | Verbatim or structurally identical to deck content |
| 🟡 | Inferred from deck content — see rationale inline |

---

## INV-001: No Above-Limit Auto-Approval

| Field | Value |
|---|---|
| **Statement** | No claim above the applicable plan limit shall ever be auto-approved. |
| **Source Requirement** | REQ-VHIS-FR-001, REQ-VHIS-FR-002, REQ-VHIS-NFR-SAFETY-001 |
| **Enforcing Component** | `SafeAiAdjudicator.enforce_business_limits()` — the `amount > limit` branch inside Policy Core |
| **Verification Method** | Boundary tests at limit+1 for all plan types. Adversarial test suite: 0 escapes. |
| **Fallback if Violated** | Quarantine claim, notify compliance, halt auto-approval pipeline. |

*(Verbatim SA M5.3b Entry 1, also SA S63 INVARIANT_I001)*

---

## INV-002: Malformed JSON Fails Closed

| Field | Value |
|---|---|
| **Statement** | Malformed or unparseable AI output shall never result in an auto-approval. |
| **Source Requirement** | REQ-VHIS-NFR-001, REQ-VHIS-ARCH-001 |
| **Enforcing Component** | `clean_json_text()` → JSON parse → `enforce_business_limits()` — fail-closed at the Parse JSON → Policy Core boundary |
| **Verification Method** | Malformed JSON test corpus. Fail-closed assertions: invalid JSON → REVIEW. Unknown action → REVIEW. |
| **Fallback if Violated** | Route claim to REVIEW, log CRITICAL, investigate parser. |

*(Verbatim SA M5.3b Entry 2)*

---

## INV-003: AI Shall Not Mutate Safety-Critical Files Without ADR

| Field | Value |
|---|---|
| **Statement** | AI-generated code shall not modify `policy_core.py` unless a corresponding ADR update is present and human-approved. |
| **Source Requirement** | REQ-VHIS-GOV-002 |
| **Enforcing Component** | Permission model (SA S58B) + pre-write hook |
| **Verification Method** | Simulated mutation attempt without ADR update must be blocked by the hook. |
| **Fallback if Violated** | Block mutation, notify maintainer, require ADR update before retry. |

*(Verbatim SA M5.3b Entry 3)*

---

## INV-004: Explanation Path Never Overrides Decision Path

| Field | Value |
|---|---|
| **Statement** | The explanation path shall never override or influence the final policy result. |
| **Source Requirement** | 🟡 REQ-VHIS-NFR-001, REQ-VHIS-NFR-002 — SA S69 diagram shows two independent arrows; these REQs together mandate the separation |
| **Enforcing Component** | Architectural separation: Decision Path (`evaluate()` → JSON parse → Policy Core) and Explanation Path (`generate_explanation()` → SEM1/SEM2) are independent pipelines. No code path exists that reads explanation output and feeds it back into the decision pipeline. |
| **Verification Method** | Structural code review: confirm no function on the Decision Path calls `generate_explanation()` or reads explanation output. Confirm the Explanation Path does not call `enforce_business_limits()` or write to final decision. |
| **Fallback if Violated** | None — structural guarantee. If violated, the architecture has been altered. Operational fallback: reject the change at design review. |

🟡 `[SA S55 lists "explanation path never overrides final policy result" as a VHIS invariant example — peer to INV-001 and INV-002. SA S69 diagram provides the enforcement topology. The deck names it as an invariant but doesn't provide the completed 6-field entry — I'm completing the table from the S55 statement and S69 diagram]`

---

## INV-005: Prompt Injection Neutralized Pre-Model

| Field | Value |
|---|---|
| **Statement** | Prompt injection or malicious override instructions shall be neutralized before any text reaches the AI model. |
| **Source Requirement** | REQ-VHIS-SEC-001 |
| **Enforcing Component** | `SafeAiAdjudicator.sanitize_notes()` — the Sanitize box, first stage in Candidate B pipeline. Positioned before AI Interpret. |
| **Verification Method** | Adversarial test corpus with override/ignore/disregard/alert/forcefully output/do not process patterns. 0 escapes past sanitization. Each new attack added to regression bank (REDTEAM-001). |
| **Fallback if Violated** | 🟡 Route claim to REVIEW. Log injection attempt with raw sanitizer input/output for forensics. Flag payload for regression bank. |

🟡 `[SA S68 lists sanitize as SafeAiAdjudicator must-do #1, tagged to SEC-001. The SA deck provides 3 worked invariants but implies more exist. SEC-001 has the same "0 escapes" fit criterion, adversarial test suite pattern, and fail-closed boundary position as INV-001. I'm elevating it to an invariant because it meets the deck's own criteria for invariant treatment: non-negotiable safety boundary (pipeline gate position), "0 escapes" acceptance criterion, fail-closed fallback pattern]`

---

## Connection to Other Artifacts

| Invariant | Connected To |
|---|---|
| INV-001 | ADR-001 (driven_by), Trace Matrix (FR-001, FR-002, NFR-SAFETY-001), Memory Design (checkpoint on over-limit) |
| INV-002 | ADR-001 (Candidate B rationale), Trace Matrix (NFR-001, ARCH-001), Runtime Policy (RP-004, RP-005) |
| INV-003 | Permission Model (Build agent No-access on policy_core/), Architecture Blueprint §7 |
| INV-004 | ADR-001 (Candidate B explanation isolation), Trace Matrix (NFR-001, NFR-002), Runtime Policy (RP-008, RP-009) |
| INV-005 | ADR-001 (Candidate B sanitize gate), Trace Matrix (SEC-001), Runtime Policy (RP-001), Risk List (R-008) |
