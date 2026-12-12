"""Proposal for INV-07 answer context compaction at the B model boundary."""

import json
from pathlib import Path
from runpy import run_path

import pytest

from papertrace.retrieval.gateway import GenerationStatus, PaperQA2Adapter

pytestmark = pytest.mark.enable_socket

# Reuse the checked-in QUAL-02 fixture without editing its approved test file
# or relying on pytest's test-module import mode.
run_qual02 = run_path(str(Path(__file__).with_name("test_b_evaluation_boundary.py")))["run_qual02"]


@pytest.mark.parametrize(
    ("selected", "pair_tokens", "single_tokens", "sent_count"),
    [
        pytest.param(("ev-a", "ev-b"), 8999, 7000, 2, id="below-compaction"),
        pytest.param(("ev-a", "ev-b"), 9000, 7000, 1, id="at-compaction"),
        pytest.param(("ev-a", "ev-b"), 12001, 7000, 1, id="reducible-over-cap"),
        pytest.param(("ev-a",), 12000, 12000, 1, id="single-at-hard-cap"),
        pytest.param(("ev-a",), 12001, 12001, 0, id="irreducible-over-cap"),
    ],
)
def test_answer_compaction_and_hard_cap(
    monkeypatch, run_qual02, selected, pair_tokens, single_tokens, sent_count,
):
    run, mapping, _, _, system = run_qual02
    init_adapter = PaperQA2Adapter.__init__
    counted_ids = []

    def controlled_count(_model, text):
        assert text.startswith(system + "\n")
        payload = json.loads(text[len(system) + 1 :])
        ids = tuple(row["id"] for row in payload["approved_evidence"])
        counted_ids.append(ids)
        return pair_tokens if len(ids) == 2 else single_tokens

    def init_adapter_with_offline_counter(adapter, *, answer_llm_model, **kwargs):
        monkeypatch.setattr(type(answer_llm_model), "count_tokens", controlled_count)
        init_adapter(adapter, answer_llm_model=answer_llm_model, **kwargs)

    monkeypatch.setattr(PaperQA2Adapter, "__init__", init_adapter_with_offline_counter)
    result, events = run(selected)
    if sent_count == 0:
        assert events == []
        assert result.status is GenerationStatus.REFUSED
        assert result.refusal_reason == "INPUT_BUDGET_EXCEEDED"
        assert result.accounting.answer_model_attempts == 0
        return

    assert result.status is GenerationStatus.SUCCESS, result.refusal_reason
    assert [role for role, _ in events] == ["capture", "model"]
    outbound = events[1][1]
    assert events[0][1] == outbound
    system_message, user_message = outbound
    assert system_message == ("system", system)
    assert user_message[0] == "user"
    ids = tuple(row["id"] for row in json.loads(user_message[1])["approved_evidence"])
    assert ids == tuple(label for label in selected if label in ids)
    assert result.sent_evidence_ids == tuple(mapping[label] for label in ids)
    assert result.accounting.answer_model_attempts == 1
    assert len(ids) == sent_count, f"Expected {sent_count} sent evidence IDs, observed {ids}"
    assert ids in counted_ids, "The final outbound context was not counted"
