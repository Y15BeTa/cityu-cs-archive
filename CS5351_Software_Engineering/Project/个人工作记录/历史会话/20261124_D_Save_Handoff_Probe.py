"""Compare current archive behavior with an explicit stale-input handoff."""
import contextlib
import io
import json
import runpy
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from papertrace.answer.release import ReleaseInputError
from papertrace.review import ReviewLedgerCorrupted

with contextlib.redirect_stdout(io.StringIO()) as output:
    replay = runpy.run_path(str(Path(__file__).with_name("20261123_D_Public_Panel_Replay.py")))
assert json.loads(output.getvalue())["reset_blocks_old_draft"]

root = replay["work"]
library = replay["library"]
ledger = replay["ledger"]
question_id = replay["question_id"]
release_gate = replay["gate"]
original = replay["record"]
query_count = len(replay["recorder"].queries)


def preflight(ports):
    """Prototype the app handoff using the existing D release checks."""
    if ports.pending_record is None or ports.pending_input_error is not None:
        return ports
    try:
        decision = release_gate.check(draft=ports.pending_record.draft)
    except (OSError, ReleaseInputError, ReviewLedgerCorrupted):
        return replace(ports, pending_record=None, pending_input_error="SAVE_INPUT_UNAVAILABLE")
    if decision.reason_codes == ("PUBLICATION_COMMIT_UNAVAILABLE",):
        return ports
    return replace(ports, pending_record=None, pending_input_error=decision.reason_codes)


def check_archive(record, reason, name):
    """Run both paths in isolated stores without touching existing history."""
    assert release_gate.check(draft=record.draft).reason_codes == (reason,)
    for explicit_error in (False, True):
        suffix = "with-error" if explicit_error else "without-error"
        store = replay["HistoryStore"](root / f"{name}-{suffix}")
        ports = replace(replay["ports"], history_store=store, pending_record=record)
        if explicit_error:
            ports = preflight(ports)
            assert ports.pending_record is None and ports.pending_input_error == (reason,)
        ui = replay["ScriptedUI"](click=True)
        state = replay["render_app"](ui, ports=ports, selected_section="reports")
        assert state.reports_invoked and state.library_error is None
        assert ui.disabled == [explicit_error]
        if explicit_error:
            assert not store.list_records()
        else:
            archived = store.load(record.record_id)
            assert archived == record
            assert archived.release.status == "blocked"
    return {
        "release_check_reason": reason,
        "old_blocked_record_archived_without_error": True,
        "preflight_clears_pending_record_and_disables_save": True,
    }


assert ledger.projection(question_id).revision != original.review_revision
assert library.current_snapshot().snapshot_id == original.snapshot.snapshot_id
review_reset = check_archive(original, "REVIEW_REVISION_STALE", "review-reset")

replay["release"]["commit"](
    ledger, replay["evidence_id"], action="accept",
    expected_revision=ledger.projection(question_id).revision, question_id=question_id,
)


async def reply(_model):
    return "Twelve units (b1)."


with patch.object(replay["AnswerModel"], "call_single", reply):
    outcome = replay["service"].run(replay["request"])
assert outcome.draft.status == "draft"
assert outcome.result.accounting.answer_model_attempts == 1
projection = ledger.projection(question_id)
record_data = original.model_dump()
record_data.update(
    draft=outcome.draft, release=release_gate.check(draft=outcome.draft),
    review_revision=projection.revision, review_digest=projection.digest,
    review_events=[{"command_id": event.command_id, "decision": event.decision}
                   for event in projection.events],
)
current_record = replay["ResearchRecord"].model_validate(record_data)
assert current_record.release.reason_codes == ("PUBLICATION_COMMIT_UNAVAILABLE",)
healthy_store = replay["HistoryStore"](root / "current-preflight")
healthy_ports = replace(replay["ports"], history_store=healthy_store, pending_record=current_record)
assert preflight(healthy_ports) is healthy_ports
healthy_ui = replay["ScriptedUI"](click=True)
replay["render_app"](healthy_ui, ports=healthy_ports, selected_section="reports")
assert healthy_ui.disabled == [False]
assert healthy_store.load(current_record.record_id) == current_record
assert healthy_store.load(current_record.record_id).release.status == "blocked"

upstream_failure = replace(healthy_ports, pending_input_error="existing upstream failure")
assert preflight(upstream_failure) is upstream_failure

# Inject a narrow A/C capture read fault at the actual gate boundary. The error
# mapping belongs to this proposed app wiring. The underlying D error propagates.
fault = PermissionError("private synthetic read-failure marker")
fault_store = replay["HistoryStore"](root / "capture-failed")
fault_ports = replace(healthy_ports, history_store=fault_store)
with patch.object(replay["Current"], "read_current", side_effect=fault) as read:
    fault_ports = preflight(fault_ports)
    read.assert_called_once_with(question_id)
assert fault_ports.pending_record is None
assert fault_ports.pending_input_error == "SAVE_INPUT_UNAVAILABLE"
fault_ui = replay["ScriptedUI"](click=True)
replay["render_app"](fault_ui, ports=fault_ports, selected_section="reports")
assert fault_ui.disabled == [True] and not fault_store.list_records()
assert str(fault) not in str(fault_ui.display)

source = replay["source"]
source.write_text("Synthetic replacement. The cell stores eight units.\n", encoding="utf-8")
library.import_files((source,))
assert library.current_snapshot().snapshot_id != current_record.snapshot.snapshot_id
assert ledger.projection(question_id).digest == current_record.review_digest
snapshot_reimport = check_archive(current_record, "SNAPSHOT_SCOPE_MISMATCH", "snapshot-reimport")
assert len(replay["recorder"].queries) == query_count + 1
assert replay["history_files"]() == replay["saved"]

print(json.dumps({
    "review_reset_after_generation": review_reset,
    "snapshot_reimport_after_generation": snapshot_reimport,
    "fresh_blocked_record_can_be_archived": True,
    "existing_upstream_error_preserved": True,
    "capture_read_error_disabled_save_without_diagnostic_leak": True,
    "prior_history_unchanged": True,
    "control_and_probe_product_model_calls": 0,
    "probe_answer_model_attempts": 1,
}, indent=2))
