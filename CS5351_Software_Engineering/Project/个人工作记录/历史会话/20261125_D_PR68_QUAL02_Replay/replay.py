"""Replay QUAL-02 through D #50 and the B #68 model boundary."""
import json
import sys
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from runpy import run_path

from pytest_socket import disable_socket
import yaml

B_SHA = 'da662d4f6cab9bfa895719dd6ffae2c8eb0f09e2'
D_SHA = '8f0866675157b3e8fdce264ba3cd6e65e8e3892f'
EXPECTED_DATASET = '31726e394116c7c12c059253a7a2389c09ff6694ca26f61ba22b44bd767ada0e'


def main():
    disable_socket(allow_unix_socket=True)
    import test_answer_generation as d
    from papertrace.answer.b_gateway_adapter import BGatewayGenerationAdapter
    from papertrace.answer.generation import AnswerGenerationService
    from papertrace.retrieval.gateway import Gateway, PaperQA2Adapter
    from papertrace.retrieval.service import EvaluationCaseBinding
    import semantic_evidence as validator

    root = Path.cwd()
    pr = json.loads(Path(sys.argv[1]).read_bytes())
    assert pr['headRefOid'] == B_SHA
    capture_text = pr['body'].split('```json\n', 1)[1].split('\n```', 1)[0]
    reference = json.loads(capture_text)
    assert reference['remote_b_implementation_sha'] == B_SHA
    system_bytes = (root / 'prompts/answer-system-v1.0.txt').read_bytes()
    system = system_bytes.decode('utf-8')
    assert system == yaml.safe_load((root / 'prompts/prompt_v1.0.yaml').read_bytes())['system']
    assert len(system.splitlines()) == 6 and system.endswith('\n') and not system.endswith('\n\n')
    dataset = (root / 'test/evaluation/cases.json').read_bytes()
    assert sha256(dataset).hexdigest() == EXPECTED_DATASET
    case = next(x for x in json.loads(dataset)['cases'] if x['id'] == 'QUAL-02')
    material = case['input']
    texts = {row['id']: row['text'] for row in material['approved_evidence']}
    texts['pending'] = 'PENDING_NEVER_SEND: an unreviewed synthetic study.'
    at = datetime(2026, 11, 24, tzinfo=timezone.utc)
    documents = tuple(
        d.DocumentVersion(schema_version=1, document_id=f'doc-{label}',
                          version_sha256=sha256(f'{text}\n'.encode()).hexdigest(),
                          title=label, source_name=f'{label}.txt', status='ready')
        for label, text in texts.items()
    )
    snapshot = d.CorpusSnapshot(schema_version=1, documents=documents, created_at=at)
    records = {
        label: d.EvidenceRecord(
            schema_version=1, snapshot_id=snapshot.snapshot_id, document_id=doc.document_id,
            version_sha256=doc.version_sha256,
            locator=d.SourceLocator(schema_version=1, line_start=1, line_end=1,
                                    chunk_id=f'chunk-{label}', parser_name='papertrace-synthetic',
                                    parser_version='1'),
            excerpt=texts[label], retrieved_at=at,
        )
        for label, doc in zip(texts, documents, strict=True)
    }
    ids = {label: item.evidence_id for label, item in records.items()}
    aliases = {label: ids[label] for label in ('ev-a', 'ev-b')}
    pr_aliases = reference['fixed_to_runtime']
    assert set(pr_aliases) == set(aliases) and len(set(pr_aliases.values())) == len(aliases)
    assert len(set(aliases.values())) == len(aliases)
    binding = EvaluationCaseBinding(
        dataset_sha256=EXPECTED_DATASET, case_id='QUAL-02',
        snapshot_id=snapshot.snapshot_id, question=material['question'],
        fixed_evidence=tuple((x['id'], x['text']) for x in material['approved_evidence']),
        fixed_to_runtime=tuple(aliases.items()),
    )
    planner = run_path(str(Path(sys.argv[3])))['prepare_requests']
    planned = next(x for x in planner(json.loads(dataset), system) if x['case_id'] == 'QUAL-02')
    smoke = run_path(str(root / 'scripts/paperqa_smoke.py'))
    scenarios = (
        ('forward', ('ev-a', 'ev-b'), ('ev-a', 'ev-b'), None),
        ('reverse', ('ev-b', 'ev-a'), ('ev-b', 'ev-a'), None),
        ('trimmed', ('ev-b', 'ev-a'), ('ev-b',), 1),
        ('empty', (), (), None),
    )
    refs = {r['mode']: r for r in reference['runs']}
    runs = []

    def unexpected(*_args, **_kwargs):
        raise AssertionError('The approved-evidence replay entered retrieval')

    for label, selected, expected, cap in scenarios:
        captured = []
        observed = []
        event_order = []
        counted = []
        network = {'attempts': 0}
        port_calls = []
        expected_ids = [ids[x] for x in expected]

        class RecordingModel(smoke['OfflineLLM']):
            provider: str = d.PROVIDER
            model: str = d.MODEL

            def count_tokens(self, text):
                counted.append(text)
                return 100

            async def call_single(self, messages, *args, **kwargs):
                event_order.append('model')
                captured.append([{'role': m.role, 'content': m.content} for m in messages])
                return smoke['LLMResult'](model=self.name,
                    text=f"Synthetic comparison ({', '.join(expected)}).",
                    prompt_count=0, completion_count=0)

        bridge = PaperQA2Adapter(
            source_reader=unexpected, settings=smoke['_settings'](),
            answer_llm_model=RecordingModel(name=d.MODEL, purpose='answer'),
            summary_llm_model=object(), embedding_model=object(), temporary_directory=Path(sys.argv[2]).parent,
        )
        def observer(messages):
            event_order.append('observer')
            observed.append([{'role': role, 'content': content} for role, content in messages])

        gateway = Gateway(adapter=bridge, source_reader=unexpected, model_factory=bridge,
                          clock=lambda: at, evaluation_binding=binding, request_observer=observer)
        port = BGatewayGenerationAdapter(gateway=gateway)

        class CountedPort:
            def call(self, request):
                port_calls.append(request)
                return port.call(request)

        approved = tuple(aliases.values()) if selected else ()
        projection = d.build_projection(snapshot, accepted=approved)
        service = AnswerGenerationService(projections=d.StaticReader(projection), generation=CountedPort())
        request = d.build_generation_request(
            snapshot=snapshot, evidence=tuple(records.values()),
            selected=tuple(ids[x] for x in selected),
            policy=d.build_policy(max_sources=cap), question_text=material['question'],
        )
        fence, fence_ex = smoke['_configure_network_fence'](network)
        with fence, fence_ex:
            outcome = service.run(request)

        reported = outcome.accounting
        attempts = reported.answer_model_attempts if reported is not None else None
        actual_ids = list(outcome.draft.sent_evidence_ids)
        ref = refs[label]
        assert network['attempts'] == 0
        assert len(captured) == len(port_calls) == ref['model_entries']
        assert outcome.draft.status == ref['status'] and outcome.reason == ref['reason']
        assert actual_ids == expected_ids
        assert event_order == (['observer', 'model'] if expected else [])
        assert observed == captured
        assert ref.get('sent_ids', []) == list(expected)
        if expected:
            (messages,) = captured
            assert [m['role'] for m in messages] == ['system', 'user']
            assert messages[0]['content'].encode() == system_bytes
            user = messages[1]['content']
            assert json.loads(user) == {'question': material['question'], 'approved_evidence': [
                {'id': x, 'text': texts[x]} for x in expected
            ]}
            assert f'{system}\n{user}' in counted
            assert [m['role'] for m in ref['request']] == ['system', 'user']
            assert messages[0] == ref['request'][0]
            assert json.loads(ref['request'][1]['content']) == {
                'question': material['question'], 'approved_evidence': [
                    {'id': x, 'text': texts[x]} for x in expected
                ],
            }
            validator._check_request({'request': messages, 'sent_ids': list(expected)}, case, system)
            assert list(outcome.draft.citation_evidence_ids) == expected_ids
            assert messages == ref['request']
            if label == 'forward':
                assert messages[0] == planned['request'][0]
                assert json.loads(messages[1]['content']) == json.loads(planned['request'][1]['content'])
            assert attempts == ref['d_accounting']['answer_model_attempts'] == 1
            assert reported.provider == d.PROVIDER and reported.model == d.MODEL
        else:
            assert outcome.reason == 'NO_APPROVED_EVIDENCE' and reported is None
            assert captured == [] and counted == []
        runs.append({'case': label, 'status': outcome.draft.status, 'reason': outcome.reason,
                     'sent_aliases': list(expected), 'sent_ids': actual_ids, 'request': captured[0] if captured else None,
                     'observer_entries': len(observed), 'd_generation_port_entries': len(port_calls), 'model_entries': len(captured),
                     'd_accounting_present': reported is not None, 'd_answer_model_attempts': attempts,
                     'network_attempts': network['attempts'], 'fixed_ids_and_citations_checked': True,
                     'request_matches_pr_byte_for_byte': captured[0] == ref.get('request') if captured else None})

    result = {'case': 'QUAL-02', 'b_implementation_sha': B_SHA, 'b_tree': reference['remote_b_implementation_tree'],
              'd_implementation_sha': D_SHA, 'dataset_sha256': EXPECTED_DATASET,
              'system_prompt': 'prompts/answer-system-v1.0.txt', 'system_prompt_bytes': len(system_bytes),
              'system_prompt_sha256': sha256(system_bytes).hexdigest(), 'product_model_calls': 0,
              'evidence_id_mapping': aliases, 'pr_evidence_id_mapping': pr_aliases,
              'evidence_ids_identical_to_pr': aliases == pr_aliases, 'runs': runs}
    Path(sys.argv[2]).write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps([{k: v for k, v in r.items() if k not in ('request','sent_ids')} for r in runs], ensure_ascii=False))


if __name__ == '__main__':
    main()
