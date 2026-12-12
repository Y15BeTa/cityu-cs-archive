## Proposed release checks

Add 29 offline tests for D's deterministic release checks. The proposal covers draft
eligibility, a single captured read, current snapshot and review tokens, evidence
provenance and membership, citations, and failure propagation. A draft remains blocked
pending a publication transaction even if all checks pass.

This proposal builds on the approved PR #20 test head `f26e4fc2768de44da556b204295c2dfa2b94f10c`.
Its delta from that head consists of `test/offline/test_answer_release.py`, its design
record, and two appended disclosures. The comparison with `main` also includes the
previously reviewed cumulative test files. The proposal contains test and plan changes.

## Local verification

- All 29 new cases reached the explicit missing-release-module prerequisite.
- On the source-free candidate, 456 cases collected with 361 passed, 93 failed and 2
  skipped. The paired baseline had 361 passed, 64 failed and 2 skipped. Every one of the
  original 427 cases kept the same outcome.
- Configured Ruff for the new file, local schema, and AI-use log checks passed.

Please review the test design and approve the exact PR head if it meets the plan.
Keep the proposal open. The subsequent implementation starts after an independent student
approves this test commit. That implementation will verify the behavior assertions.
