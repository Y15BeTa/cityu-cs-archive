# Gate 1 — Prior Test Approval (Verifier Implemented)

`scripts/gate_evidence.py` is invoked by the trusted base's `gates.py --gate test-approval`. Missing genuine evidence yields BLOCKED. Contradictory evidence, self-approval, dismissed approval, or a wrong SHA yields FAIL. Local `approved:true` has no effect.

## Student Workflow

1. The supervising student approves the Plan and confirms module scope and offline tools once. Use OpenCode **only to generate module tests, synthetic fixtures, and design plans**. Business source implementation is prohibited at this point.
2. Push the material as a test proposal PR. It may remain open and RED. **Do not merge red tests to obtain approval.** Put the plan under `docs/team/designs/module-X/` or on a standalone PR body line `Plan: <specific plan description>`. Append a truthful AI-use log for every PR.
3. Another person who did not implement the tests reviews the specific tests and uses GitHub `Approve` against the proposal's current head. Test changes require fresh approval.
4. Branch from the test head. Write business code only after approval and open an implementation PR. Include this standalone line in its description:
   ```text
   Test approval PR: #123
   ```
   Substitute the real number. Keep the test and plan blobs identical. Unrelated tests already merged by other students may be present. Once the implementation PR merges, close the unmerged test proposal to avoid merging the old branch again.
5. A test PR that is already entirely green may also merge first, with implementation starting from updated main. Merging the test PR is optional.

## Automated Checks and Limits

The read-only GitHub API verifies the same private repository, actual PR files, authors and commit participants, reviewer write/maintain/admin permissions, currently valid APPROVED reviews, SHAs, and dismissals. GitHub server approval, PR creation, and merge timestamps establish the order of publication. As a supplementary check, API commit dates must match local Git objects and must be at or after approval. **Git dates can be forged and cannot establish when code was first written on their own.** An independent student must review the actual OpenCode process. Bots, authors, and co-implementers cannot substitute for student approval. No custom account service or mandatory allowlist is required.

Security-sensitive paths also require `Architecture decision: docs/architecture/adr/002-development-readiness.md` in the implementation PR body, with the actual applicable ADR substituted, and an independent human APPROVE on the current head. Ordinary module details do not each require a new ADR. The same non-implementer may approve the tests and perform final review.

An **unchanged base verifier** must check changes to gates or workflows. Candidate code cannot validate itself. The engineering fix that first introduces the verifier lacks traceable prior student approval and remains BLOCKED pending human adoption. Do not backdate approval or fabricate a bootstrap PASS.

For local verification, use exact 40-character SHAs and a real PR number.

```sh
.venv/bin/python scripts/gates.py --gate test-approval --scope full --base <baseSHA> --head <headSHA> --pr-number <implementation-PR-number>
```

Token-free offline API fixtures exercise positive and negative verifier cases only. They carry no student approval.

## Post-Merge Main Checks Replay Prior Approval

PR events check the open PR. On main push, `ci_events.py` follows actual commit associations to find the unique merged PR and binds the event before SHA, merge SHA, original base and head, and matching file tree. It submits the original head to the same approval verifier for rechecking. A green check name alone is insufficient, and a missing PR number in the environment does not bypass verification. Dismissed reviews, wrong SHAs, unapproved tests, unreviewed merge resolutions, and pushes without provenance are still rejected. Static, Schema, full regression, and disclosure checks examine the actual new main. Semantic reports remain bound to the approved original PR head.

After implementation merges, an old RED test proposal that is still open may be closed. Replay accepts only a `closed_at` at or after the implementation `merged_at`, with original approval and test blobs still matching. Closing the proposal or dismissing approval before merge invalidates it. Maintainers should wait for the main check receipt before closing the test proposal to reduce API timing ambiguity.

Initial adoption uses only the [one-time human steps](minimal-gates.md#pr-1-one-time-initial-adoption-bootstrap). Ordinary prior approval still applies to module work. The new main check preserves the initial fix's genuine evidence gaps without returning `missing-pr-number`.
