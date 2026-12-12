"""Offline integration probe using pinned component sources and synthetic text."""
import json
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
from papertrace.library.service import CorpusService
from papertrace.reports import HistoryStore, ResearchRecord, export_json, export_markdown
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
class AnswerModel(gen['_FakeModel']):
    def model_copy(self, *, deep=False):
        copy = AnswerModel(provider=self.provider, model=self.model,
                           token_count=256, recorder=recorder)
        copy.max_tokens = self.max_tokens
        return copy

    async def call_single(self):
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
store = HistoryStore(work / 'history')
archive = store.save(record)
archived = archive.read_bytes()
reopened = HistoryStore(work / 'history').load(record.record_id)
assert reopened == record
export = json.loads(export_json(reopened))
assert export['release']['reason_codes'] == ['PUBLICATION_COMMIT_UNAVAILABLE']
assert export['review_digest'] == projection.digest
assert all('excerpt' not in item for item in export['evidence'])
assert evidence.excerpt not in export_markdown(reopened)
release['commit'](ledger, evidence_id, action='reset', expected_revision=1, question_id=question_id)
assert gate.check(draft=draft).reason_codes == ('REVIEW_REVISION_STALE',)
assert service.run(request).draft.status == 'abstained'
assert len(recorder.queries) == 1
assert archive.read_bytes() == archived
print(json.dumps(dict(snapshot_matches=True, zero_approval_abstains=True,
                      simulated_answer_attempts=1, review_revision=1, draft=draft.status,
                      release_status=decision.status, release_reason=decision.reason_codes[0],
                      review_reset_blocks_old_draft=True, saved_and_reopened=True,
                      default_json_markdown_export_without_excerpts=True,
                      persisted_archive_unchanged_after_reset=True, product_model_calls=0),
                 indent=2))
