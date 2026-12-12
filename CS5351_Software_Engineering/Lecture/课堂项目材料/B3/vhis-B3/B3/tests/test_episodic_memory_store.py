"""Tests for EpisodicMemoryStore — ADR-004 §4 Reflexion. INV-007.

Fit criterion:
    FOR every iteration where Evaluator returns failure:
      EXISTS a Memory entry written with {lesson, iteration, timestamp}
      AND on the next iteration: Actor retrieves relevant Memory entries
      AND Memory is stored persistently (survives process restart)
      AND Memory retrieval path is separate from decision path
      AND Permission gate enforces INV-007: memory read-only in decision context
"""

import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "B1", "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import pytest


@pytest.mark.offline
def test_save_and_retrieve():
    """ADR-004 §4: Save a lesson and retrieve it by keyword."""
    from episodic_memory_store import EpisodicMemoryStore

    EpisodicMemoryStore.clear()

    EpisodicMemoryStore.save(
        lesson="overlimit must route to REVIEW",
        iteration=1,
        timestamp=time.time(),
        pattern="ReAct",
        context={"plan_type": "STANDARD", "amount": 20000.0},
    )

    lessons = EpisodicMemoryStore.retrieve("overlimit", max_results=3)
    assert len(lessons) == 1, f"Expected 1 lesson, got {len(lessons)}"
    assert lessons[0]["lesson"] == "overlimit must route to REVIEW"
    assert lessons[0]["iteration"] == 1
    assert lessons[0]["pattern"] == "ReAct"
    assert lessons[0]["context"]["plan_type"] == "STANDARD"


@pytest.mark.offline
def test_retrieve_read_only_inv007():
    """INV-007: retrieve() returns deep copies — mutation safe."""
    from episodic_memory_store import EpisodicMemoryStore

    EpisodicMemoryStore.clear()

    EpisodicMemoryStore.save(
        lesson="lesson text",
        iteration=1,
        timestamp=time.time(),
        pattern="Reflexion",
    )

    lessons = EpisodicMemoryStore.retrieve("lesson", max_results=3)
    original = lessons[0]["lesson"]

    # Mutate the returned copy
    lessons[0]["lesson"] = "MUTATED"

    # Re-retrieve — original should be unchanged
    lessons2 = EpisodicMemoryStore.retrieve("lesson", max_results=3)
    assert lessons2[0]["lesson"] == original, (
        "INV-007: retrieve returned mutable reference"
    )


@pytest.mark.offline
def test_prune_by_count():
    """ADR-004 §4: prune removes oldest entries beyond max_entries."""
    from episodic_memory_store import EpisodicMemoryStore

    EpisodicMemoryStore.clear()

    for i in range(10):
        EpisodicMemoryStore.save(
            lesson=f"lesson_{i}",
            iteration=i,
            timestamp=time.time(),
        )

    assert EpisodicMemoryStore.count() == 10

    pruned = EpisodicMemoryStore.prune(max_entries=5, ttl_days=999)
    assert pruned == 5, f"Expected 5 pruned, got {pruned}"
    assert EpisodicMemoryStore.count() == 5


@pytest.mark.offline
def test_clear():
    """ADR-004 §4: clear removes all entries."""
    from episodic_memory_store import EpisodicMemoryStore

    EpisodicMemoryStore.clear()
    assert EpisodicMemoryStore.count() == 0

    EpisodicMemoryStore.save("test", 1, time.time())
    assert EpisodicMemoryStore.count() == 1

    EpisodicMemoryStore.clear()
    assert EpisodicMemoryStore.count() == 0


@pytest.mark.offline
def test_no_decision_methods_inv007():
    """INV-007: EpisodicMemoryStore has no decision-mutating methods."""
    from episodic_memory_store import EpisodicMemoryStore

    forbidden = ["set_decision", "override", "write_decision", "mutate"]
    for method in forbidden:
        assert not hasattr(EpisodicMemoryStore, method), (
            f"INV-007: forbidden method '{method}' exists on EpisodicMemoryStore"
        )

    allowed = {"save", "retrieve", "prune", "clear", "count", "get_entries"}
    public = {
        m for m in dir(EpisodicMemoryStore)
        if not m.startswith("_") and callable(getattr(EpisodicMemoryStore, m, None))
    }
    unexpected = public - allowed
    assert len(unexpected) == 0, (
        f"INV-007: unexpected public methods: {unexpected}"
    )
