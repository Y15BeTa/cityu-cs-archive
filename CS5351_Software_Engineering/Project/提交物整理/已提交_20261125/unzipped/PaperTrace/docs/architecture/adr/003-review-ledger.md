# ADR-003 — Module C Append-Only Human Review Ledger

- **Status: Accepted and implemented (Module C merged via PR #11)**.
- Decision scope. Module C uses an append-only ledger to record human acceptance, exclusion, and reset of evidence. This entry records the implementation choice. The source PR had a separate human approval requirement.
- Test approval. In GitHub PR #2, yafeili39-arch approved test commit `3339b75a6b87e3463465bf4b6a896723e02ab4f2`. That approval applies only to the test commit. This file and the separate Approve on the implementation PR remain outside its scope.
- Design record. The original design was recorded in the Module C `review-ledger.md` draft. The decisions are summarized below.

## Decision

1. Append review state only to the jsonl file for each `(snapshot_id, question_id)`. A reset appends `pending` and retains earlier events.
2. Callers may not supply a prebuilt `ReviewDecision`. The service populates `actor_kind=human`, `revision`, and `decided_at` itself.
3. The comparison view is read-only. A comparison requires at least two independent papers.
4. Reject reads on corruption, partial lines, duplicate revisions, or digest mismatches. Automatic repair is prohibited.
5. This module is limited to review. It must neither call models, change shared contracts, nor decide whether an answer may be released.

## Implementation closeout

PR #11 merged Module C into `main`. The implementation review is recorded separately from the test-commit approval on PR #2.
