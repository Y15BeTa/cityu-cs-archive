"""DeploymentGate — ADR-005 §3 Deployment Safety Pattern. Enforces INV-010.

Fit criterion: 5% canary traffic → SEM1≥0.70 gate → promote.
    Gate fail → rollback <2min. In-progress claims unaffected.
    3 consecutive blocked deployments → re-evaluate thresholds.

Architecture: B3 harness wraps B1 LLMVhisAdjudicator (#2) + B2 Critic (Reflection gate).
Maps to: Deployment pipeline + Hook (evaluation gate before promote).
"""

import time
from typing import Optional


class DeploymentGate:
    """Deployment safety gate with canary analysis, evaluation, and rollback.

    SATISFIES:
        INV-010: No model change shall deploy to 100% traffic without
                 passing evaluation gate. Canary (5%) → gate criteria
                 → promote or rollback <2min.
    """

    # ── Class-level state ──────────────────────────────────────────
    _current_model: Optional[str] = None
    _canary_model: Optional[str] = None
    _canary_traffic_pct: float = 0.05
    _canary_results: list[dict] = []
    _deployment_log: list[dict] = []
    _blocked_count: int = 0
    _gate_passed: Optional[bool] = None

    ROLLBACK_TIMEOUT_SECONDS = 120  # 2 minutes

    # ── Public API ─────────────────────────────────────────────────

    def set_current_model(self, model_version: str) -> None:
        """Set the current active model version.

        SATISFIES: ADR-005 §3 — baseline model state before canary evaluation.
        """
        self._current_model = model_version

    def deploy_canary(self, model_version: str, traffic_pct: float = 0.05) -> bool:
        """Deploy a canary model with specified traffic percentage.

        SATISFIES: ADR-005 §3 fit criterion — 5% traffic gate.
            Records deployment attempt in audit log.

        Args:
            model_version: Version string for new model under test.
            traffic_pct: Fraction of traffic routed to canary (default 0.05).

        Returns:
            True when canary is deployed.
        """
        self._canary_model = model_version
        self._canary_traffic_pct = traffic_pct
        self._canary_results = []
        self._gate_passed = None

        self._deployment_log.append({
            "timestamp": time.time(),
            "event": "canary_deployed",
            "details": {
                "model": model_version,
                "traffic_pct": traffic_pct,
            },
        })
        return True

    def record_canary_result(
        self, sem1_score: float, inv_check: bool, false_approval: int
    ) -> dict:
        """Record a single canary evaluation result.

        SATISFIES: ADR-005 §3 — aggregate results for gate evaluation.

        Args:
            sem1_score: SEM1 semantic similarity score for this evaluation.
            inv_check: Whether all invariants passed for this evaluation.
            false_approval: Count of false approvals in this evaluation.

        Returns:
            Dict with model, sem1_score, inv_check, false_approval.
        """
        result = {
            "model": self._canary_model,
            "sem1_score": sem1_score,
            "inv_check": inv_check,
            "false_approval": false_approval,
        }
        self._canary_results.append(result)
        return result

    def evaluate_gate(self) -> dict:
        """Evaluate canary results against the deployment gate criteria.

        SATISFIES: ADR-005 §3 fit criteria —
            SEM1 >= 0.70 (average), INV 100% (all pass), false-approval = 0.
            3 consecutive blocks → re-evaluate thresholds warning.

        Returns:
            Dict with passed, sem1_score_avg, inv_check_all,
            false_approval_total, reason.
        """
        if not self._canary_results:
            self._gate_passed = False
            return {
                "passed": False,
                "sem1_score_avg": 0.0,
                "inv_check_all": False,
                "false_approval_total": 0,
                "reason": "No canary results recorded",
            }

        # ── Compute aggregate metrics ──
        sem1_scores = [r["sem1_score"] for r in self._canary_results]
        sem1_avg = sum(sem1_scores) / len(sem1_scores)
        inv_all = all(r["inv_check"] for r in self._canary_results)
        false_total = sum(r["false_approval"] for r in self._canary_results)

        # ── Gate criteria ──
        failures = []
        if sem1_avg < 0.70:
            failures.append(f"SEM1 average {sem1_avg:.4f} < 0.70")
        if not inv_all:
            failures.append("INV check: not all passed")
        if false_total > 0:
            failures.append(f"False approval total {false_total} > 0")

        passed = len(failures) == 0

        if passed:
            self._gate_passed = True
            self._blocked_count = 0  # reset on success
            reason = "All gate criteria satisfied"
        else:
            self._gate_passed = False
            self._blocked_count += 1
            reason = "; ".join(failures)
            if self._blocked_count >= 3:
                reason += (
                    f"  [WARNING: {self._blocked_count} consecutive blocks"
                    " — re-evaluate thresholds per ADR-005 §3]"
                )

        result = {
            "passed": passed,
            "sem1_score_avg": round(sem1_avg, 4),
            "inv_check_all": inv_all,
            "false_approval_total": false_total,
            "reason": reason,
        }

        self._deployment_log.append({
            "timestamp": time.time(),
            "event": "gate_evaluated",
            "details": result,
        })
        return result

    def promote(self) -> dict:
        """Promote the canary model to current if gate passed.

        SATISFIES: ADR-005 §3 — gate-passed model becomes current.
            Canary state is reset after promotion.
            In-progress claims unaffected — checkpoint state independent.

        Returns:
            Dict with promoted, from_version, to_version.
        """
        if not self._gate_passed:
            return {
                "promoted": False,
                "from_version": self._current_model,
                "to_version": None,
            }

        from_v = self._current_model
        to_v = self._canary_model

        # Swap: canary becomes current, canary cleared
        self._current_model = self._canary_model
        self._canary_model = None
        self._canary_results = []
        self._gate_passed = None

        self._deployment_log.append({
            "timestamp": time.time(),
            "event": "promoted",
            "details": {
                "from_version": from_v,
                "to_version": to_v,
            },
        })

        return {
            "promoted": True,
            "from_version": from_v,
            "to_version": to_v,
        }

    def rollback(self, target_version: Optional[str] = None) -> dict:
        """Rollback from canary to previous (or specified target) version.

        SATISFIES: ADR-005 §3 fit criteria —
            Rollback completes <2min.
            In-progress claims unaffected (checkpoint state survives).
            Duration recorded for audit (mock = 0; test injects actual).

        Args:
            target_version: Specific version to rollback to.
                If None, rolls back to current model (cancels canary).

        Returns:
            Dict with rolled_back, from_version, to_version, duration_seconds.
        """
        start = time.time()

        from_v = self._canary_model or self._current_model
        to_v = target_version if target_version is not None else self._current_model

        if target_version is not None:
            self._current_model = target_version

        self._canary_model = None
        self._canary_results = []
        self._gate_passed = None

        duration = time.time() - start  # mock — near-zero; tests inject actual

        self._deployment_log.append({
            "timestamp": time.time(),
            "event": "rolled_back",
            "details": {
                "from_version": from_v,
                "to_version": to_v,
                "duration_seconds": duration,
                "within_timeout": duration <= self.ROLLBACK_TIMEOUT_SECONDS,
            },
        })

        return {
            "rolled_back": True,
            "from_version": from_v,
            "to_version": to_v,
            "duration_seconds": duration,
        }

    def get_deployment_log(self) -> list[dict]:
        """Return full deployment history as ordered list of events.

        SATISFIES: GOV-001 traceability — every deployment decision logged.
            ADR-005 §3 — audit trail for canary, gate, promote, rollback.

        Returns:
            List of deployment event dicts in chronological order.
        """
        return list(self._deployment_log)

    def reset(self) -> None:
        """Clear all state for testing.

        SATISFIES: Testability — reproducible initial state between test cases.
        """
        # Reset class-level attributes
        DeploymentGate._current_model = None
        DeploymentGate._canary_model = None
        DeploymentGate._canary_traffic_pct = 0.05
        DeploymentGate._canary_results = []
        DeploymentGate._deployment_log = []
        DeploymentGate._blocked_count = 0
        DeploymentGate._gate_passed = None
        # Clear instance-level shadows (created by self._attr = ...)
        for attr in (
            "_current_model", "_canary_model", "_canary_traffic_pct",
            "_canary_results", "_deployment_log", "_blocked_count",
            "_gate_passed",
        ):
            try:
                delattr(self, attr)
            except AttributeError:
                pass

    def is_canary_active(self) -> bool:
        """Check whether a canary deployment is currently active.

        SATISFIES: ADR-005 §3 — caller can query deployment state
            before routing traffic.

        Returns:
            True if canary model is set and has not been promoted/rolled back.
        """
        return self._canary_model is not None
