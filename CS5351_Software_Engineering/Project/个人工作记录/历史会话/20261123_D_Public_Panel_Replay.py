"""Offline replay of a D-produced record through the #41 and E panels."""
import json
from dataclasses import replace
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace

from pytest_socket import disable_socket

disable_socket(allow_unix_socket=True)

from papertrace.answer.b_gateway_adapter import BGatewayGenerationAdapter
from papertrace.answer.c_adapter import CReviewProjectionAdapter
from papertrace.answer.generation import AnswerGenerationService
from papertrace.answer.release import ReleaseGate
from papertrace.app import AppPorts, render_app
from papertrace.library import view as library_view
from papertrace.library.service import CorpusService
from papertrace.reports import HistoryStore, ResearchRecord
from papertrace.reports.view import render_reports_panel
from papertrace.retrieval.gateway import Gateway, PaperQA2Adapter

work = Path(sys.argv[1]).resolve()
work.mkdir()
gen = runpy.run_path('test/offline/test_answer_generation.py')
release = runpy.run_path('test/offline/test_answer_release.py')
now = gen['REQUESTED_AT']
question_id, question = gen['QUESTION_ID'], gen['QUESTION_TEXT']
source = work / 'synthetic.txt'
source.write_text('PaperTrace synthetic fixture\nThe cell stores twelve units.\n', encoding='utf-8')

def synthetic_ingest(request):
    return {
        'status': 'ready', 'stage': 'representation', 'representation_ref': 'synthetic-txt',
        'document_id': request['document_id'], 'version_sha256': request['version_sha256'],
    }

library = CorpusService(storage_root=work / 'library', allowed_root=work,
                        selected_files=(source,), ingest=synthetic_ingest,
                        policy_ref='offline-test')
library.import_files((source,))
snapshot = library.current_snapshot()
assert len(snapshot.documents) == 1
assert library.freshness()[0] == snapshot.snapshot_id
(doc,) = snapshot.documents
assert library.read_source(snapshot_id=snapshot.snapshot_id, document_id=doc.document_id,
                           version_sha256=doc.version_sha256) == source.read_bytes()
evidence = gen['build_evidence'](snapshot, doc, source)
evidence_id = evidence.evidence_id
ledger = release['make_real_ledger'](work / 'ledger', snapshot, (evidence,))
projection_port = CReviewProjectionAdapter(ledger=ledger)
assert ledger.projection(question_id).revision == 0
recorder = gen['_BridgeRecorder']()
answer_fault = None
class AnswerModel(gen['_FakeModel']):
    def model_copy(self, *, deep=False):
        copy = AnswerModel(provider=self.provider, model=self.model,
                           token_count=256, recorder=recorder)
        copy.max_tokens = self.max_tokens
        return copy

    async def call_single(self):
        if answer_fault is not None:
            raise answer_fault
        return 'Twelve units (b1).'

class DocsWithObservableAttempt(gen['_FakeDocs']):
    async def aquery(self, session, *, llm_model, **kwargs):
        await super().aquery(session, **kwargs)
        return SimpleNamespace(raw_answer=await llm_model.call_single())

model = AnswerModel(provider=gen['PROVIDER'], model=gen['MODEL'], token_count=256,
                    recorder=recorder)

def docs_factory(*, name):
    return DocsWithObservableAttempt(name=name, raw_answer='', recorder=recorder)

bridge = PaperQA2Adapter(source_reader=library.read_source, settings=gen['_FakeSettings'](recorder),
                         answer_llm_model=model, summary_llm_model=model, embedding_model=object(),
                         docs_factory=docs_factory, temporary_directory=work)
gateway = Gateway(adapter=bridge, source_reader=library.read_source, model_factory=bridge,
                  clock=lambda: now)
service = AnswerGenerationService(projections=projection_port,
                                  generation=BGatewayGenerationAdapter(gateway=gateway))
request = gen['build_generation_request'](snapshot=snapshot, evidence=(evidence,),
                                          selected=(evidence_id,))
assert service.run(request).draft.status == 'abstained'
assert not recorder.queries
release['commit'](ledger, evidence_id, action='accept', expected_revision=0,
                  question_id=question_id)
projection = ledger.projection(question_id)
outcome = service.run(request)
draft = outcome.draft
assert draft.status == 'draft'
assert draft.citation_evidence_ids == (evidence_id,)
assert draft.review_revision == 1 and draft.review_digest == projection.digest
assert len(recorder.queries) == 1
assert outcome.result is not None and outcome.result.accounting is not None
assert outcome.result.accounting.answer_model_attempts == 1

class Current:
    def read_current(self, question_id):
        return library.current_snapshot(), ledger.projection(question_id), (evidence,)

gate = ReleaseGate(current=Current(), clock=lambda: now)
decision = gate.check(draft=draft)
assert decision.status == 'blocked'
assert decision.reason_codes == ('PUBLICATION_COMMIT_UNAVAILABLE',)
record = ResearchRecord.model_validate(dict(
    record_schema_version=1, record_id='00000000-0000-4000-8000-000000000201',
    saved_at=now, question=question, snapshot=snapshot, evidence=(evidence,),
    review_events=[dict(command_id=e.command_id, decision=e.decision) for e in projection.events],
    review_revision=projection.revision, review_digest=projection.digest,
    draft=draft, release=decision, run_metadata={'synthetic': True},
))
class ScriptedUI:
    def __init__(self, *, click=False):
        self.click = click
        self.disabled = []
        self.downloads = {}
        self.display = []

    def write(self, value):
        self.display.append(value)

    caption = error = info = json = subheader = success = warning = write

    def button(self, _label, *, disabled, key):
        self.disabled.append(disabled)
        return self.click and not disabled

    def selectbox(self, _label, options, *, index, **_):
        assert options == [record.record_id]
        return options[index]

    def download_button(self, _label, data, filename, **_):
        self.downloads[filename] = data


store = HistoryStore(work / 'history')
ports = AppPorts(library_view=library_view, library_service=library,
                 reports_panel=render_reports_panel, history_store=store,
                 pending_record=record)
# An upstream error must keep E from saving even if a pending record exists.
error = 'private synthetic failure text'
blocked_ui = ScriptedUI(click=True)
render_app(blocked_ui, ports=replace(ports, pending_input_error=error), selected_section='reports')
assert blocked_ui.disabled == [True]
assert error not in str(blocked_ui.display)
assert not store.list_records()

ready_ui = ScriptedUI()
state = render_app(ready_ui, ports=ports, selected_section='reports')
assert state.reports_invoked and state.snapshot_id == snapshot.snapshot_id
assert ready_ui.disabled == [False] and not store.list_records()
render_app(ScriptedUI(click=True), ports=ports, selected_section='reports')
assert HistoryStore(work / 'history').load(record.record_id) == record

def history_files():
    return {str(path.relative_to(work)): path.read_bytes()
            for path in (work / 'history').rglob('*') if path.is_file()}

saved = history_files()
assert saved
history_ui = ScriptedUI()
render_app(history_ui, ports=ports, selected_section='reports')
json_path, markdown_path = f'{record.record_id}.json', f'{record.record_id}.md'
assert set(history_ui.downloads) == {json_path, markdown_path}
export = json.loads(history_ui.downloads[json_path])
assert export['release']['reason_codes'] == ['PUBLICATION_COMMIT_UNAVAILABLE']
assert export['review_revision'] == projection.revision
assert export['review_digest'] == projection.digest
assert all('excerpt' not in item for item in export['evidence'])
assert evidence.excerpt not in history_ui.downloads[markdown_path]
render_app(ScriptedUI(click=True), ports=ports, selected_section='library')
render_app(ScriptedUI(click=True), ports=ports, selected_section='reports')
assert history_files() == saved and len(store.list_records()) == 1

# Test the pinned B runtime error through the real gateway without relying on a private
# B exception import. The delivered object, accounting and original cause all survive.
answer_fault = RuntimeError('synthetic answer attempt failed')
try:
    service.run(request)
except RuntimeError as wrapped:
    accounting = wrapped.accounting
    assert (accounting.provider, accounting.model) == (gen['PROVIDER'], gen['MODEL'])
    assert accounting.answer_model_attempts == 1
    assert wrapped.__cause__ is answer_fault and wrapped.cause is answer_fault
else:
    raise AssertionError('answer attempt failure did not reach D caller')
assert len(recorder.queries) == 2

release['commit'](ledger, evidence_id, action='reset', expected_revision=1, question_id=question_id)
assert gate.check(draft=draft).reason_codes == ('REVIEW_REVISION_STALE',)
assert service.run(request).draft.status == 'abstained'
assert len(recorder.queries) == 2 and history_files() == saved
print(json.dumps(dict(
    public_render_app=True, real_reports_panel=True, fake_ui_and_answer_model=True,
    snapshot_id_passed=True, abstention_before_review=True, simulated_answer_attempts=1,
    failed_attempt_accounting_preserved=1, failed_attempt_cause_preserved=True,
    click_required_for_save=True, upstream_error_disables_save=True, reopened_record_matches=True,
    exports_omit_original_excerpt=True, stored_review_tokens_match=True,
    duplicate_save_and_navigation_preserve_history=True, reset_blocks_old_draft=True,
    release='blocked / PUBLICATION_COMMIT_UNAVAILABLE', product_model_calls=0,
), indent=2))
