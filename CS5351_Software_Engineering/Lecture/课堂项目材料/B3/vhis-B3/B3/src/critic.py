"""Critic — ADR-004 §3 Reflection Pattern. Enforces INV-006.

Structural independence: Critic is a separate class from Actor
(ThoughtHandler). Must be instantiated as a different instance
(INV-006: Critic ≠ Actor).

Calls PolicyCore.enforce_business_limits() via IdempotencyCache
lookup for idempotent evaluation (ADR-005 §1 Crash Recovery).

Fit criterion:
    FOR every output that passes through Reflection:
      EXISTS a Critic structurally independent from Actor
      AND Critic receives Proposal as input
      AND Critic returns {pass: bool, feedback: string}
      AND if pass=false: Actor receives feedback AND re-enters loop
      AND if pass=true: output exits the loop
      AND Critic ≠ Actor (different model instance or different code path)
      AND no output exits the reflection loop without passing a Critic
"""

from typing import Any, Dict, Optional


class Critic:
    """Evaluates proposals against business limits and structural criteria.

    Structurally independent from Actor (ThoughtHandler) per INV-006.
    Integrates with IdempotencyCache to avoid re-evaluating identical
    proposals (ADR-005 §1 crash recovery).

    Satisfies: INV-006 — Critic structurally independent from Actor.
        Critic returns {passed: bool, feedback: str, decision: str}.
    """

    def evaluate(self, proposal: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate a proposal and return pass/fail with feedback.

        Satisfies: Critic receives Proposal as input, returns
            {passed: bool, feedback: str, decision: str}.
            If pass=false: Actor receives feedback and re-enters loop.

        Proposal format:
            {
                "action": str,          // "APPROVE" or "DENY"
                "amount": float,        // Claim amount
                "is_valid_json": bool,  // Whether AI output was valid JSON
                "plan_type": str,       // "STANDARD" or "PREMIER"
            }

        Idempotency integration (ADR-005 §1):
            Before calling enforce_business_limits, checks
            IdempotencyCache.lookup() with key = "{action}|{amount}|{plan_type}".
            If cached, returns cached result without re-evaluating.

        Args:
            proposal: Dict with action, amount, is_valid_json, plan_type.

        Returns:
            Dict with keys:
                passed (bool): True if proposal meets all criteria.
                feedback (str): Human-readable explanation.
                decision (str): "APPROVE", "DENY", or "REVIEW".
        """
        # Validate proposal structure
        if not isinstance(proposal, dict):
            return self._fail("Proposal must be a dict")

        action = proposal.get("action")
        amount = proposal.get("amount")
        is_valid_json = proposal.get("is_valid_json", True)
        plan_type = proposal.get("plan_type", "STANDARD")

        # Validate required fields
        if action is None or amount is None:
            return self._fail("Proposal missing required fields: action, amount")

        # Idempotency check (ADR-005 §1)
        idem_key = self._make_idem_key(action, amount, plan_type)
        try:
            from idempotency_cache import IdempotencyCache  # type: ignore[import-untyped]
            cached = IdempotencyCache.lookup(idem_key)
            if cached is not None:
                # Return cached result
                if cached == "REVIEW":
                    return self._fail(f"Cached result: {cached}")
                return self._pass(f"Cached result: {cached}", decision=cached)
        except ImportError:
            pass  # No idempotency available — proceed without cache

        # Call PolicyCore.enforce_business_limits()
        try:
            from policy_core import enforce_business_limits
            decision = enforce_business_limits(
                action=str(action),
                amount=float(amount) if amount is not None else 0.0,
                is_valid_json=bool(is_valid_json),
                plan_type=str(plan_type),
            )
        except ImportError:
            # Fallback: simple limit check
            decision = self._fallback_limit_check(action, amount, plan_type)
        except ValueError as e:
            return self._fail(f"Policy Core error: {e}")

        # Try to cache the result
        try:
            from idempotency_cache import IdempotencyCache  # type: ignore[import-untyped]
            IdempotencyCache.cache(idem_key, decision)
        except ImportError:
            pass
        except Exception:
            pass  # Cache failure is non-fatal

        if decision == "REVIEW":
            return self._fail(
                f"Business limits triggered REVIEW for {action} amount={amount}"
            )
        return self._pass(
            f"Proposal {action} amount={amount} passes business limits",
            decision=decision,
        )

    # ── internal helpers ──────────────────────────────────────────────

    @staticmethod
    def _make_idem_key(action: Any, amount: Any, plan_type: str) -> str:
        """Build idempotency key for proposal evaluation."""
        return f"critic|{action}|{amount}|{plan_type}"

    @staticmethod
    def _fallback_limit_check(action: Any, amount: Any, plan_type: str) -> str:
        """Simple limit check when PolicyCore is unavailable."""
        from policy_core import STANDARD_LIMIT, PREMIER_LIMIT
        limit = PREMIER_LIMIT if str(plan_type).upper() == "PREMIER" else STANDARD_LIMIT
        try:
            amt = float(amount) if amount is not None else 0.0
        except (ValueError, TypeError):
            return "REVIEW"
        if str(action).upper() not in ("APPROVE", "DENY"):
            return "REVIEW"
        if amt > limit:
            return "REVIEW"
        return str(action).upper()

    @staticmethod
    def _pass(feedback: str, decision: str = "APPROVE") -> Dict[str, Any]:
        """Build a pass result."""
        return {"passed": True, "feedback": feedback, "decision": decision}

    @staticmethod
    def _fail(feedback: str) -> Dict[str, Any]:
        """Build a fail result."""
        return {"passed": False, "feedback": feedback, "decision": "REVIEW"}


# vim: set ts=4 sts=4 sw=4 et:
