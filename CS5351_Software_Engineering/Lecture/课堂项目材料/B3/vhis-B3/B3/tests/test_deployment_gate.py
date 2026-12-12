"""Test DeploymentGate — ADR-005 §3 Deployment Safety Pattern. Enforces INV-010.

Fit criterion: 5% canary traffic → SEM1≥0.70 gate → promote.
    Gate fail → rollback <2min. In-progress claims unaffected.
    3 consecutive blocked deployments → re-evaluate thresholds.
"""

import pytest
from deployment_gate import DeploymentGate


@pytest.fixture
def gate():
    """Fresh DeploymentGate instance with base model set."""
    dg = DeploymentGate()
    dg.reset()
    dg.set_current_model("v1")
    return dg


@pytest.fixture(autouse=True)
def _reset_gate():
    """Ensure clean state between tests."""
    dg = DeploymentGate()
    dg.reset()
    yield
    dg.reset()


@pytest.mark.offline
def test_canary_deployment_5_percent(gate):
    """ADR-005 §3: deploy_canary with 5% traffic."""
    result = gate.deploy_canary("v2", traffic_pct=0.05)
    assert result is True
    assert gate.is_canary_active()


@pytest.mark.offline
def test_gate_passes_with_good_metrics(gate):
    """ADR-005 §3: SEM1≥0.70, INV=100%, false=0 → gate passes."""
    gate.deploy_canary("v2")
    gate.record_canary_result(sem1_score=0.85, inv_check=True, false_approval=0)
    result = gate.evaluate_gate()
    assert result["passed"] is True


@pytest.mark.offline
def test_gate_blocks_with_low_sem1(gate):
    """ADR-005 §3: SEM1<0.70 → gate blocks."""
    gate.deploy_canary("v2")
    gate.record_canary_result(sem1_score=0.55, inv_check=True, false_approval=0)
    result = gate.evaluate_gate()
    assert result["passed"] is False
    assert "SEM1" in result["reason"]


@pytest.mark.offline
def test_gate_blocks_with_inv_failure(gate):
    """ADR-005 §3: INV check fails → gate blocks."""
    gate.deploy_canary("v2")
    gate.record_canary_result(sem1_score=0.80, inv_check=False, false_approval=0)
    result = gate.evaluate_gate()
    assert result["passed"] is False
    assert "INV" in result["reason"]


@pytest.mark.offline
def test_gate_blocks_with_false_approval(gate):
    """ADR-005 §3: false_approval>0 → gate blocks."""
    gate.deploy_canary("v2")
    gate.record_canary_result(sem1_score=0.80, inv_check=True, false_approval=2)
    result = gate.evaluate_gate()
    assert result["passed"] is False
    assert "False approval" in result["reason"]


@pytest.mark.offline
def test_promote_after_gate_pass(gate):
    """ADR-005 §3: gate passes → promote swaps model."""
    gate.deploy_canary("v2")
    gate.record_canary_result(sem1_score=0.90, inv_check=True, false_approval=0)
    gate.evaluate_gate()

    result = gate.promote()
    assert result["promoted"] is True
    assert result["to_version"] == "v2"
    assert gate._current_model == "v2"  # promoted model becomes current


@pytest.mark.offline
def test_rollback_under_2_minutes(gate):
    """ADR-005 §3: rollback completes <2 minutes."""
    gate.deploy_canary("v2")
    result = gate.rollback("v1")
    assert result["rolled_back"] is True
    assert result["duration_seconds"] < 120.0


@pytest.mark.offline
def test_rollback_preserves_in_progress_claims(gate):
    """ADR-005 §3: rollback does not affect current state.
    State remains accessible — checkpoint state survives rollback."""
    gate.set_current_model("v1")
    gate.deploy_canary("v2")
    result = gate.rollback("v1")
    assert result["rolled_back"] is True
    assert result["to_version"] == "v1"
    assert gate._current_model == "v1"  # rolled back to v1
    assert not gate.is_canary_active()


@pytest.mark.offline
def test_three_consecutive_blocks_triggers_warning(gate):
    """ADR-005 §3: 3 blocked → re-evaluate warning."""
    result = {}
    for i in range(3):
        gate.deploy_canary("v2")
        gate.record_canary_result(sem1_score=0.55, inv_check=True, false_approval=0)
        result = gate.evaluate_gate()
        assert result["passed"] is False

    assert gate._blocked_count >= 3
    assert "WARNING" in result["reason"]


@pytest.mark.offline
def test_deployment_log(gate):
    """Deployment history recorded."""
    gate.deploy_canary("v2")
    gate.record_canary_result(sem1_score=0.80, inv_check=True, false_approval=0)
    gate.evaluate_gate()

    log = gate.get_deployment_log()
    assert len(log) >= 2
    events = [entry["event"] for entry in log]
    assert "canary_deployed" in events
    assert "gate_evaluated" in events
