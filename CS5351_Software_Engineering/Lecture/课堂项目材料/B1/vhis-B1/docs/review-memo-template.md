# Review Memo Template

> **Purpose** (QA M1.14): Structured review memo for VISCER protocol code review.
> **When**: Every PR review. **Sections**: 6 required.

---

## Spec Assessment (Layer 1 — `requirements.yaml`)

| Check | Finding |
|---|---|
| Does every changed line map to a REQ-VHIS-* ID? | |
| Does the code satisfy the fit criterion of each mapped requirement? | |
| Are any requirements violated or unaddressed? | |
| Are edge cases from the fit criterion tested? | |

---

## Architecture Assessment (Layer 2 — `architecture_blueprint.md`)

| Check | Finding |
|---|---|
| Does the change respect the Guarded Hybrid architecture (ADR-001)? | |
| Is the AI output still passing through `enforce_business_limits()`? | |
| Are any boundaries crossed (e.g., explanation path influencing decision path)? | |
| Does the change require an ADR update? | |

---

## Test Assessment (Layer 3)

| Check | Finding |
|---|---|
| Do tests cover boundary values (±1 on limits)? | |
| Do tests cover adversarial payloads (0 escapes)? | |
| Are tests independent (not copy-paste duplicates)? | |
| Do all `@pytest.mark.offline` tests pass? | |
| Do all `@pytest.mark.live` tests pass (if applicable)? | |

---

## Metadata Assessment (Layer 4)

| Check | Finding |
|---|---|
| Is the AI-use disclosure log present and complete? | |
| Are model_version, prompt_version, threshold logged in ObservabilityStore? | |
| Is the PR within change budget (≤5 files, ≤200 lines)? | |
| Does the PR description reference REQ-VHIS-* IDs? | |

---

## Verdict

| Option | Conditions |
|---|---|
| **APPROVE** | All VISCER dimensions pass. No boundary violations. AI-use log present. |
| **REQUEST CHANGES** | Specific issues identified. Changes are fixable within budget. |
| **REJECT** | Architectural boundary violation, safety invariant breach, or hallucinated API. |

**Verdict:** ________________

---

## Rejected AI Suggestion (if applicable)

| What the AI proposed | |
|---|---|
| Why it was wrong | |
| What was chosen instead | |
| What requirement or invariant would have been violated | |

---

**Reviewer:** ________________
**Date:** ________________
**PR ID:** ________________
