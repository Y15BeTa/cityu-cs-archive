"""Reproduce review and snapshot changes at the fake answer-model boundary."""
import contextlib
import io
import json
from pathlib import Path
import runpy
import sys
from unittest.mock import patch


with contextlib.redirect_stdout(io.StringIO()) as control_output:
    control = runpy.run_path(str(Path(__file__).with_name("20261123_D_Public_Panel_Replay.py")))
assert json.loads(control_output.getvalue())["reset_blocks_old_draft"]

ledger = control["ledger"]
library = control["library"]
question_id = control["question_id"]
evidence_id = control["evidence_id"]
service = control["service"]
request = control["request"]
gate = control["gate"]
recorder = control["recorder"]
source = control["source"]
commit = control["release"]["commit"]


def decide(action):
    current = ledger.projection(question_id)
    return commit(ledger, evidence_id, action=action, expected_revision=current.revision,
                  question_id=question_id)


def run_during_answer(callback):
    async def answer(_model):
        callback()
        return "Twelve units (b1)."

    queries_before = len(recorder.queries)
    with patch.object(control["AnswerModel"], "call_single", answer):
        outcome = service.run(request)
    assert len(recorder.queries) == queries_before + 1
    assert outcome.result.accounting.answer_model_attempts == 1
    return outcome


before_reset = decide("accept")
reset_outcome = run_during_answer(lambda: decide("reset"))
reset_projection = ledger.projection(question_id)
assert reset_outcome.reason == "STALE_REVIEW_DURING_GENERATION"
assert reset_outcome.draft.status == "failed"
assert not reset_outcome.draft.body
assert not reset_outcome.draft.sent_evidence_ids
assert not reset_outcome.draft.citation_evidence_ids
assert (reset_outcome.revision_before, reset_outcome.digest_before) == (
    before_reset.revision, before_reset.digest,
)
assert (reset_outcome.revision_after, reset_outcome.digest_after) == (
    reset_projection.revision, reset_projection.digest,
)
assert gate.check(draft=reset_outcome.draft).reason_codes == ("DRAFT_NOT_RELEASABLE",)

before_reimport = decide("accept")
original_snapshot = library.current_snapshot()


def reimport_source():
    source.write_text("Synthetic replacement. The cell stores eight units.\n", encoding="utf-8")
    library.import_files((source,))
    assert library.current_snapshot().snapshot_id != original_snapshot.snapshot_id


reimport_outcome = run_during_answer(reimport_source)
assert reimport_outcome.draft.snapshot_id == original_snapshot.snapshot_id
assert ledger.projection(question_id).digest == before_reimport.digest
release = gate.check(draft=reimport_outcome.draft)
assert release.status == "blocked"
assert control["history_files"]() == control["saved"]
assert len(control["store"].list_records()) == 1

print(json.dumps({
    "review_reset_during_generation": {
        "answer_attempts": 1,
        "draft_status": reset_outcome.draft.status,
        "generation_reason": reset_outcome.reason,
        "release_reason": "DRAFT_NOT_RELEASABLE",
        "answer_body_and_citations_empty": True,
        "before_and_after_tokens_from_real_ledger": True,
    },
    "corpus_reimport_during_generation": {
        "answer_attempts": 1,
        "draft_status": reimport_outcome.draft.status,
        "generation_reason": reimport_outcome.reason,
        "release_status": release.status,
        "release_reasons": release.reason_codes,
        "real_snapshot_identity_changed": True,
    },
    "previous_history_unchanged": True,
    "product_model_calls": 0,
}, indent=2))
