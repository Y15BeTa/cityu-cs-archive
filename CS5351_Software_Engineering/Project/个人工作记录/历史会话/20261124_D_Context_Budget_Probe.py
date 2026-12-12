import json, runpy, sys
from pathlib import Path
from pytest_socket import disable_socket

disable_socket(allow_unix_socket=True)
g = runpy.run_path("test/offline/test_answer_generation.py")
root = Path(sys.argv[1])
snapshot, doc, _ = g["build_corpus"]()
record = g["build_evidence"](snapshot, doc, g["CORPUS_A"])
projection = g["build_projection"](snapshot, accepted=(record.evidence_id,))
request = g["build_generation_request"](snapshot=snapshot, evidence=(record,), selected=(record.evidence_id,))
observations = []
for tokens in (8999, 9000, 9001, 12000, 12001):
    work = root / str(tokens)
    work.mkdir()
    service, recorder, docs, proxy = g["build_l2b_service"](snapshot=snapshot, projection=projection, raw_answer="Twelve units (b1).", token_count=tokens, tmp_path=work)
    outcome = service.run(request)
    observations.append({"synthetic_token_count":tokens,"configured_trigger":proxy.policies[0].compress_at_tokens,"prompt_token_counts":len(recorder.counted),"serialization_calls":len(recorder.serialized),"aquery_entries":len(recorder.queries),"unchanged_excerpt_in_aquery":bool(recorder.queries and recorder.queries[0]["texts"] == (record.excerpt,)),"refusal":outcome.result.refusal_reason})
assert [x["aquery_entries"] for x in observations] == [1, 1, 1, 1, 0]
assert all(x["unchanged_excerpt_in_aquery"] for x in observations[:-1])
assert all(x["configured_trigger"] == 9000 for x in observations)
assert all(x["prompt_token_counts"] == 1 and x["serialization_calls"] == 1 for x in observations)
assert observations[-1]["refusal"] == "INPUT_BUDGET_EXCEEDED"
print(json.dumps(observations, indent=2))
