"""Offline D-to-E smoke probe for accounting on rejected generation."""
import json
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace
from uuid import UUID

from pytest_socket import disable_socket

disable_socket(allow_unix_socket=True)

from papertrace.app import AppPorts, render_app
from papertrace.reports.view import render_reports_panel
from papertrace.answer.b_gateway_adapter import BGatewayGenerationAdapter
from papertrace.answer.c_adapter import CReviewProjectionAdapter
from papertrace.answer.generation import AnswerGenerationService
from papertrace.answer.release import ReleaseGate
from papertrace.reports import HistoryStore, ResearchRecord, export_markdown
from papertrace.retrieval.service import GenerationAccounting, GenerationResult, GenerationStatus

root = Path(sys.argv[1])
root.mkdir()
gen = runpy.run_path('test/offline/test_answer_generation.py')
release = runpy.run_path('test/offline/test_answer_release.py')
snapshot, document, _ = gen['build_corpus']()
evidence = gen['build_evidence'](snapshot, document, gen['CORPUS_A'])
ledger = release['make_real_ledger'](root / 'ledger', snapshot, (evidence,))
question_id = gen['QUESTION_ID']
release['commit'](ledger, evidence.evidence_id, action='accept', expected_revision=0,
                  question_id=question_id)
projection = ledger.projection(question_id)
request = gen['build_generation_request'](snapshot=snapshot, evidence=(evidence,),
                                          selected=(evidence.evidence_id,))
gate = ReleaseGate(current=SimpleNamespace(read_current=lambda _: (snapshot, projection, (evidence,))),
                   clock=lambda: gen['REQUESTED_AT'])
class ScriptedUI:
    def __init__(self, *, click=False):
        self.click = click
        self.downloads = {}

    def write(self, value):
        pass

    caption = error = info = json = subheader = success = warning = write

    def button(self, _label, *, disabled, key):
        return self.click and not disabled

    def selectbox(self, _label, options, *, index, **_):
        return options[index]

    def download_button(self, _label, data, filename, **_):
        self.downloads[filename] = data


def library_overview(_service):
    return SimpleNamespace(snapshot_id=snapshot.snapshot_id, corpus_revision=1, rows=())


results = {}
for index, (label, attempts) in enumerate((('observed', 1), ('zero', 0), ('unknown', None), ('absent', None)), 1):
    response = GenerationResult(status=GenerationStatus.SUCCESS, raw_output='Rejected synthetic response (b1).',
                                sent_evidence_ids=(evidence.evidence_id, evidence.evidence_id),
                                citation_aliases=(('b1', evidence.evidence_id),),
                                accounting=None if label == 'absent' else GenerationAccounting('synthetic-provider', 'synthetic-model', attempts))
    service = AnswerGenerationService(projections=CReviewProjectionAdapter(ledger=ledger),
                                      generation=BGatewayGenerationAdapter(gateway=SimpleNamespace(generate=lambda _: response)))
    outcome = service.run(request)
    assert outcome.reason == 'RESULT_SHAPE_INVALID' and outcome.result is None
    assert outcome.draft.status == 'failed' and not outcome.draft.body
    assert not outcome.draft.sent_evidence_ids and not outcome.draft.citation_evidence_ids
    accounting = outcome.accounting.model_dump(mode='json') if outcome.accounting is not None else None
    expected = None if label == 'absent' else {'provider': 'synthetic-provider', 'model': 'synthetic-model', 'answer_model_attempts': attempts}
    assert accounting == expected
    decision = gate.check(draft=outcome.draft)
    assert decision.status == 'blocked' and decision.reason_codes == ('DRAFT_NOT_RELEASABLE',)
    record = ResearchRecord.model_validate(dict(
        record_schema_version=1, record_id=str(UUID(f'00000000-0000-4000-8000-{index:012d}')),
        saved_at=gen['REQUESTED_AT'], question=gen['QUESTION_TEXT'], snapshot=snapshot, evidence=(evidence,),
        review_events=[dict(command_id=event.command_id, decision=event.decision) for event in projection.events],
        review_revision=projection.revision, review_digest=projection.digest, draft=outcome.draft,
        release=decision, run_metadata={} if accounting is None else {'generation_accounting': accounting},
    ))
    case_root = root / label
    store = HistoryStore(case_root)
    ports = AppPorts(library_view=SimpleNamespace(library_overview=library_overview),
                     library_service=object(), reports_panel=render_reports_panel,
                     history_store=store, pending_record=record)
    state = render_app(ScriptedUI(), ports=ports, selected_section='reports')
    assert state.reports_invoked and state.snapshot_id == snapshot.snapshot_id
    assert not store.list_records()
    render_app(ScriptedUI(click=True), ports=ports, selected_section='reports')
    reopened = HistoryStore(case_root).load(record.record_id)
    assert reopened == record
    ui = ScriptedUI()
    render_app(ui, ports=ports, selected_section='reports')
    exported = json.loads(ui.downloads[f'{record.record_id}.json'])
    assert ('generation_accounting' in exported['run_metadata']) == (accounting is not None)
    assert exported['run_metadata'].get('generation_accounting') == accounting
    assert exported['draft']['status'] == 'failed' and exported['release']['status'] == 'blocked'
    assert 'excerpt' not in exported['evidence'][0]
    assert evidence.excerpt not in export_markdown(reopened)
    results[label] = {'accounting_present': accounting is not None, 'attempts_saved_and_exported': attempts, 'generation_reason': outcome.reason,
                      'draft_status': reopened.draft.status, 'release_reason': reopened.release.reason_codes[0]}
print(json.dumps(results, indent=2))
