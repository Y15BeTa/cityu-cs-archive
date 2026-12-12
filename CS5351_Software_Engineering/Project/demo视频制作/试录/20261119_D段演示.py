"""D 段演示：资格门与生成前拒答（不调用任何模型）。"""

import importlib.util
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("dtest", Path("test/offline/test_answer.py"))
m = importlib.util.module_from_spec(spec)
sys.modules["dtest"] = m
spec.loader.exec_module(m)

snapshot, doc_a, doc_b = m.build_corpus()
ev_a = m.build_evidence(snapshot, doc_a, m.CORPUS_A)
ev_b = m.build_evidence(snapshot, doc_b, m.CORPUS_B)
request = m.build_request(snapshot, (ev_a, ev_b))
Service = m.answer("AnswerService")
CorpusSnapshot = m.CorpusSnapshot


def run(label, projection):
    draft = Service(projections=m.StubProjectionReader(projection)).prepare(request)
    print(f"[{label}]")
    print("  status         :", draft.status)
    print("  refusal_reason :", draft.refusal_reason)
    print("  approved       :", len(draft.approved_evidence_ids), "evidence")
    print("  sent           :", draft.sent_evidence_ids)
    print("  cited          :", draft.citation_evidence_ids)
    print("  review_revision:", draft.review_revision)
    print()


run("1 没有人工审核记录", m.build_projection(snapshot))
run("2 人审把所有证据都排除了", m.build_projection(snapshot, revision=2, accepted=()))
run(
    "3 有一条获准证据（资格通过，但本轮生成未开放）",
    m.build_projection(snapshot, revision=1, accepted=(ev_a.evidence_id,)),
)

other = CorpusSnapshot(schema_version=1, documents=(doc_a,), created_at=m.REQUESTED_AT)
try:
    Service(
        projections=m.StubProjectionReader(m.build_projection(snapshot, snapshot_id=other.snapshot_id))
    ).prepare(request)
except Exception as exc:
    print("[4 审核投影属于另一个文库快照]")
    print("  raised:", type(exc).__name__, "-", exc)