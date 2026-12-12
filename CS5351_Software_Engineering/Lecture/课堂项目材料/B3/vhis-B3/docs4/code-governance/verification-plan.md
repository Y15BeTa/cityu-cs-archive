# Three-Tier Verification Plan — B3.1

> **Purpose**: Verification specification for B3.1 revision build. Three gated tiers — each must pass before the next runs. Tier 1 catches structural violations before any code runs. Tier 2 catches regressions. Tier 3 catches behavioral failures.
> **Source**: ADD-R Step 7, SA-08-11, SA-10-27 through SA-10-33. Derived from ADR-005 revision (B3.1).

## Verification Gate Rules

1. Tier 1 must pass before Tier 2 runs
2. Tier 2 must pass before Tier 3 runs
3. Any tier failure → stop the pipeline. Fix and re-run from Tier 1.
4. Only P0 violations require human review. All other violations are handled by automated verification.

---

## Tier 1 — Structural Compliance

**Runs first. Cheap, fast, deterministic. No code execution needed.**

| # | What Is Verified | Method | Pass Condition |
|---|---|---|---|
| 1.1 | B1 IMMUTABLE — no frozen files modified | `git diff --exit-code vhis/B1/src/` | Zero changes |
| 1.2 | B3 FROZEN — no frozen files modified | `git diff --exit-code vhis/B3/src/` | Zero changes |
| 1.3 | OBSOLETED element has zero imports | `grep -r "from context_assembler import\|import context_assembler" vhis/B3.1/src/` | Zero matches |
| 1.4 | OBSOLETED shared CB not imported | `grep -r "circuit_breaker" vhis/B3.1/src/decision_adjudicator.py` → must use new instance, not import B3's | New instance, not B3 import |
| 1.5 | NEW modules imported by declared callers only | `pytest-archon` import graph check: `ExplanationVerifier` imported by `ExplanationAdjudicator` only | Each NEW module has exactly one importer matching allowed caller |
| 1.6 | Module separation — one element per file | `pytest-archon` rule: single class per module | Each of 6 B3.1 modules contains exactly one primary class |
| 1.7 | Every module docstring references ADR-005 revision + transformation | `grep -r "ADR-005" vhis/B3.1/src/` | Every module references ADR-005 revision |
| 1.8 | Verifier imported before Critic in explanation loop | AST analysis of `explanation_loop.py` | `ExplanationVerifier` call appears before `ExplanationCritic` call |

### Tier 1 Fitness Functions

```python
def test_obsoleted_context_assembler_has_zero_imports():
    """OBSOLETED: Shared ContextAssembler must not be imported in B3.1."""
    import subprocess
    result = subprocess.run(
        ["grep", "-r", "context_assembler", "vhis/B3.1/src/"],
        capture_output=True, text=True
    )
    assert "from context_assembler import" not in result.stdout
    assert "import context_assembler" not in result.stdout

def test_verifier_runs_before_critic():
    """INV-004: ExplanationVerifier must execute before ExplanationCritic."""
    import ast
    with open("vhis/B3.1/src/explanation_loop.py") as f:
        tree = ast.parse(f.read())
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == "run":
            calls = [n.func.attr if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                     else n.func.id if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                     else None for n in ast.walk(node) if isinstance(n, ast.Call)]
            verifier_idx = next((i for i, c in enumerate(calls) if c and "verify" in c.lower()), -1)
            critic_idx = next((i for i, c in enumerate(calls) if c and "critic" in c.lower()), -1)
            assert verifier_idx >= 0, "Verifier call not found"
            assert critic_idx >= 0, "Critic call not found"
            assert verifier_idx < critic_idx, f"Verifier ({verifier_idx}) must precede Critic ({critic_idx})"
```

---

## Tier 2 — Regression

**Runs second. Ensures B3.1 does not break proven code.**

| # | What Is Verified | Method | Pass Condition |
|---|---|---|---|
| 2.1 | B1 baseline intact | `pytest vhis/B1/tests/ -m offline -q` | 24/24 pass (or whatever B1 count is) |
| 2.2 | B3 harness tests still pass | `pytest vhis/B3/tests/ -q` | 93/93 pass |
| 2.3 | Decision path behavior unchanged | Run `test_phase4_integration_cage_adversarial_fuzzing` (B1) + `test_thought_handler.py` (B3) | All pass. DecisionAdjudicator produces same results as original LLMVhisAdjudicator for same inputs. |
| 2.4 | No import errors from B3.1 modules | `python -c "import vhis.B3_1.src.explanation_verifier"` (and all 5 others) | Clean imports |

---

## Tier 3 — Behavioral

**Runs last. Verifies B3.1 fixes the architecture gap.**

| # | What Is Verified | Method | Pass Condition |
|---|---|---|---|
| 3.1 | Explanation faithfulness ≥ 0.60 | Run `test_NFR_002_explanation_quality_sem()` (same test that triggered revision) | Score ≥ 0.60 |
| 3.2 | Section gate rejects missing sections | Inject LLM output missing "Diagnosis:" label → call `ExplanationVerifier.verify()` | Gate fails. Fallback produced. Fallback contains Diagnosis, Policy Limit, Decision with claim-specific values from resolved facts. |
| 3.3 | Vocabulary gate rejects hallucinated terms | Inject "deductible" in LLM output. Inject "annual limit" in LLM output. Call `ExplanationVerifier.verify()`. | Gate fails on each. Fallback produced. Fallback has zero hallucinated terms. |
| 3.4 | Instantiation gate rejects placeholder text | Inject output with "Policy Limit: within limit" (no HKD amount). Call `ExplanationVerifier.verify()`. | Gate fails — no claim-specific value. Fallback contains HKD amount from resolved facts. |
| 3.5 | Template fallback always faithful | Force Verifier to fail (vocabulary gate). Verify fallback content. | Fallback contains: Diagnosis = resolved facts diagnosis, Policy Limit = resolved facts limit, Decision = resolved facts decision. Zero terms not in resolved facts. |
| 3.6 | Bounded loop termination | Force Critic to reject 3 times. Call `ExplanationLoopController.run()`. | Loop stops after 3 iterations. Returns HITL verdict. Fallback produced. |
| 3.7 | Critic provides structured feedback | Submit vague explanation. Call `ExplanationCritic.evaluate()`. | Returns `{passed: false, reason: VAGUE, feedback: "..."}` — feedback is specific, not "try again." |
| 3.8 | Decision path independence | While explanation CB is open, submit decision claim. | Decision path processes normally. Decision CB remains closed. Policy Core enforces normally. |