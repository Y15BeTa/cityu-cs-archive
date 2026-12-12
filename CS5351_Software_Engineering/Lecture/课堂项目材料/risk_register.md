# Risk Register — VHIS Adjudication (vhis_lab_student.py)

> Companion notes for the CS5351 lab. Read-only analysis; no source files modified.

## RISK-001: `infer_plan_type()` cannot reliably detect the Premier plan type

- **Location:** `vhis_lab_student.py:194-201` (`infer_plan_type`), used at
  `vhis_lab_student.py:237` (`EvolvedVhisAdjudicator.route`) and
  `vhis_lab_student.py:746` (`SafeAiAdjudicator.process`).
- **Severity:** Medium / High
- **Description:** The plan type is derived from free-text by substring search —
  `return "PREMIER" if "PREMIER" in text.upper() else "STANDARD"`
  (`vhis_lab_student.py:201`). It is not read from a structured field and is not
  anchored to the plan line in the note.
- **Failure modes:**
  1. **False negative (under-detect):** any Premier claim whose note does not
     contain the literal `"PREMIER"` substring is silently classified
     `'STANDARD'` (`vhis_lab_student.py:201`), lowering the cap to
     `STANDARD_LIMIT` (15000.0, `vhis_lab_student.py:60`) via
     `plan_limit():211`. A legitimate Premier claim is wrongly routed to REVIEW.
  2. **False positive (over-detect):** any note mentioning `"PREMIER"`
     anywhere (a hospital name, a doctor's title, a diagnosis) regardless of
     context is classified `'PREMIER'`, raising the cap to
     `PREMIER_LIMIT` (100000.0, `vhis_lab_student.py:175`). A claim that should
     exceed the Standard cap may be auto-approved — undermining FR-001/FR-002.
  3. **Text mismatch in the AI path:** `process()` infers the plan from the
     **raw** `doctor_notes` (`vhis_lab_student.py:746`) while the LLM receives
     the **sanitized** text (`vhis_lab_student.py:748`). The plan inference and
     the notes the LLM actually sees can diverge.
- **Impact:** Wrong applicable limit selection, which directly affects whether
  FR-001 ("approve only when amount <= applicable plan limit") and FR-002
  ("route exceeding claims to REVIEW") are satisfied for the *correct* plan.
- **Suggested mitigation (not applied):** extract plan type from a structured
  plan field (e.g. `Plan:` line) rather than a global substring; validate
  against an allowlist; derive the plan from the same normalized text used by
  the LLM.