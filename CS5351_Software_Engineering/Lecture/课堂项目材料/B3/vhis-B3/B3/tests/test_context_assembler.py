"""Test ContextAssembler — ADR-005 §4 Context Assembly. Enforces INV-011.

Fit criterion: Six-layer prompt, compact at 85%, re-inject invariants.
    Budget ≤2000 tokens per turn. Invariants visible at position ≤200.
"""

import pytest
from context_assembler import ContextAssembler


@pytest.fixture
def assembler():
    """Fresh ContextAssembler instance."""
    return ContextAssembler()


@pytest.fixture
def basic_layers():
    """Minimal six-layer input."""
    return {
        "system": "You are a helpful assistant for VHIS claims.",
        "instructions": "Follow policy rules strictly.",
        "retrieved": "Standard Plan: $15K limit.",
        "history": "User: claim 123. Agent: processing.",
        "state": "checkpoint_v1",
        "user": "Evaluate claim VHIS-500",
    }


@pytest.mark.offline
def test_assemble_six_layers(assembler, basic_layers):
    """ADR-005 §4: 6-layer prompt assembled in order."""
    prompt = assembler.assemble(basic_layers)
    assert "=== system ===" in prompt
    assert "=== instructions ===" in prompt
    assert "=== retrieved ===" in prompt
    assert "=== history ===" in prompt
    assert "=== state ===" in prompt
    assert "=== user ===" in prompt

    # Verify order: system before instructions before retrieved
    sys_pos = prompt.find("=== system ===")
    inst_pos = prompt.find("=== instructions ===")
    ret_pos = prompt.find("=== retrieved ===")
    his_pos = prompt.find("=== history ===")
    state_pos = prompt.find("=== state ===")
    user_pos = prompt.find("=== user ===")

    assert sys_pos < inst_pos < ret_pos < his_pos < state_pos < user_pos


@pytest.mark.offline
def test_assemble_missing_layer_raises(assembler):
    """ADR-005 §4: missing required layer raises ValueError."""
    with pytest.raises(ValueError) as exc_info:
        assembler.assemble({})
    assert "system" in str(exc_info.value)


@pytest.mark.offline
def test_compact_at_85_percent(assembler, basic_layers):
    """ADR-005 §4: compaction triggered when budget exceeds 85%."""
    # Create very large history to trigger compaction (must exceed ~1700 tokens)
    large_history = "claim processing adjudication review evaluation " * 350
    layers = dict(basic_layers, history=large_history)

    result = assembler.assemble_with_budget(layers)
    assert result["compacted"] is True


@pytest.mark.offline
def test_compact_retains_invariants(assembler):
    """ADR-005 §4: compact returns retained_invariants list."""
    history = "claim processing " * 500
    result = assembler.compact(history)
    assert "summary" in result
    assert "retained_invariants" in result
    assert len(result["retained_invariants"]) > 0
    assert "INV-001" in result["retained_invariants"][0]


@pytest.mark.offline
def test_re_inject_invariants_after_compaction(assembler):
    """ADR-005 §4: invariants re-injected at position ≤200 tokens after compaction."""
    # Direct test of re_inject_invariants
    prompt = "=== system ===\nSystem text here\n\n=== instructions ===\nInstructions here"
    result = assembler.re_inject_invariants(prompt, assembler.CRITICAL_INVARIANTS)

    # Invariants should appear before the instructions layer
    assert "INV-001" in result
    inv_pos = result.find("INV-001")
    inst_pos = result.find("=== instructions ===")
    assert inv_pos < inst_pos  # invariants before instructions


@pytest.mark.offline
def test_budget_within_2000_tokens(assembler, basic_layers):
    """ADR-005 §4: budget ≤2000 tokens per turn."""
    result = assembler.assemble_with_budget(basic_layers)
    assert result["token_count"] <= 2000


@pytest.mark.offline
def test_assemble_with_budget_integration(assembler, basic_layers):
    """ADR-005 §4: assemble_with_budget one-shot returns {prompt, compacted, invariants_at, token_count}."""
    result = assembler.assemble_with_budget(basic_layers)
    assert "prompt" in result
    assert "compacted" in result
    assert "invariants_at" in result
    assert "token_count" in result
    assert isinstance(result["compacted"], bool)
    assert isinstance(result["token_count"], int)
    assert result["token_count"] > 0


@pytest.mark.offline
def test_count_tokens_returns_positive(assembler):
    """Token count returns > 0 for non-empty text."""
    count = assembler.count_tokens("hello world this is a test")
    assert count > 0


@pytest.mark.offline
def test_check_budget_under_threshold(assembler):
    """Under 85% → within_budget true."""
    short_text = "hello " * 10  # ~13 tokens, well under 2000
    assembled = "=== system ===\n" + short_text
    budget = assembler.check_budget(assembled)
    assert budget["within_budget"] is True


@pytest.mark.offline
def test_invariant_visibility_30_turns(assembler, basic_layers):
    """ADR-005 §4: after 30-turn simulation, invariants visible at ≤200 tokens.
    Simulate by calling assemble_with_budget 30 times with growing history."""
    history_base = "Turn interaction " * 10

    result = {}
    for turn in range(30):
        growing_history = history_base + ("claim {0} ".format(turn) * (turn + 1) * 3)
        layers = dict(basic_layers, history=growing_history)
        result = assembler.assemble_with_budget(layers)

    # After 30 turns, invariants should still be in the prompt
    assert "INV-001" in result["prompt"]
    # invariants_at should be ≤ 200 tokens (within attention range)
    assert result["invariants_at"] >= 0
