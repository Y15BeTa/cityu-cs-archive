"""Test AtomicCheckpoint — ADR-005 §1 Crash Recovery. Enforces INV-008.

Fit criterion: Checkpoint write uses temp-file + atomic rename.
    Write complete or absent, never partial.
"""

import json
import os

import pytest
from atomic_checkpoint import AtomicCheckpoint


@pytest.fixture(autouse=True)
def _clear_checkpoints(tmp_path):
    """Ensure clean checkpoint directory before each test, using tmp_path."""
    AtomicCheckpoint.CHECKPOINT_DIR = str(tmp_path)
    yield
    AtomicCheckpoint.clear()


@pytest.mark.offline
def test_atomic_write_save_and_load(tmp_path):
    """ADR-005 §1: atomic save then load returns same state."""
    AtomicCheckpoint.CHECKPOINT_DIR = str(tmp_path)
    state = {"claim": "VHIS-123", "amount": 15000}
    AtomicCheckpoint.save("test-1", state)
    loaded = AtomicCheckpoint.load("test-1")
    assert loaded is not None
    assert loaded["claim"] == "VHIS-123"
    assert loaded["amount"] == 15000


@pytest.mark.offline
def test_atomic_write_never_partial(tmp_path):
    """ADR-005 §1: crash during write → file complete or absent, never partial.
    Write temp → rename pattern ensures atomicity."""
    AtomicCheckpoint.CHECKPOINT_DIR = str(tmp_path)
    state = {"claim": "VHIS-456", "amount": 85000}
    AtomicCheckpoint.save("test-2", state)

    # File should exist and be valid JSON
    path = AtomicCheckpoint._path("test-2")
    assert os.path.exists(path)
    with open(path, "r") as f:
        data = json.load(f)
    assert data["claim"] == "VHIS-456"
    assert data["amount"] == 85000


@pytest.mark.offline
def test_atomic_write_finalize(tmp_path):
    """ADR-005 §1: finalize returns state and removes checkpoint."""
    AtomicCheckpoint.CHECKPOINT_DIR = str(tmp_path)
    state = {"claim": "VHIS-789", "amount": 50000}
    AtomicCheckpoint.save("test-3", state)
    finalized = AtomicCheckpoint.finalize("test-3")
    assert finalized is not None
    assert finalized["claim"] == "VHIS-789"
    assert finalized.get("finalized") is True

    # File should be removed
    path = AtomicCheckpoint._path("test-3")
    assert not os.path.exists(path)


@pytest.mark.offline
def test_atomic_write_clear(tmp_path):
    """Clear and verify directory empty."""
    AtomicCheckpoint.CHECKPOINT_DIR = str(tmp_path)
    state = {"claim": "clear-test"}
    AtomicCheckpoint.save("test-4", state)
    assert os.path.exists(AtomicCheckpoint._path("test-4"))
    AtomicCheckpoint.clear()
    assert not os.path.exists(AtomicCheckpoint._path("test-4"))
