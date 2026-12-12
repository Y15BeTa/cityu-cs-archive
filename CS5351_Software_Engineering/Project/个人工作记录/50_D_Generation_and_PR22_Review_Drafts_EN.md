# PaperTrace test proposals for independent review

## D generation collaborator test proposal

Target repository and base are `537Lab/PaperTrace`, `main`. The local candidate branch is
`codex/d-generation-test-proposal`. The exact commit is
`5709a962618907c3cd73a4490e137235cd3e1cd5`. Its direct parent is PR #24's independently
approved test head `f0b251fad52061a0d60e0674f078b2e63d1c81fb`.

Plan: docs/team/designs/module-D/20261123-d-generation-collaborator-plan.md

The 118 new cases describe the D generation service, its B adapter, and failure behavior for
unknown citations, out-of-selection sent evidence, and stale review data. This test version keeps
the inherited test files intact. It adds the test file, plan and AI-use disclosures.

The file collected 118 cases on the test branch. One passed, 114 reached a missing module or
adapter prerequisite, and three stopped at the `lmi` import. All 456 previous offline outcomes
matched the paired run. Configured Ruff, schema and AI-use disclosure checks passed.

Using B PR #25 at `425a971f` in an isolated assembled checkout, the invalid-sent test passed
its checks for B's new enum and diagnostic field and reached the absent D adapter. B PR #27
accounting is a provisional follow-up recorded in the plan. Please review the 118-case test
proposal at the exact commit above, then leave the test PR open for implementation.

## PR #22 revision and re-review request

Local candidate `b15cb10e1f6f77a697fcf510c13a43c9ca8136d8` directly follows the previously
reviewed head `6567515bd9cf77751e296c925201d4981f742614`. The remote destination is PR #22's
`codex/shared-regression-test-proposal` branch.

Review `6015807713` requested host-path privacy negatives while retaining the existing regression
verdict and identity fields. The revision extends the test and plan with failing test text,
collection errors, and packaging faults containing synthetic POSIX, Windows drive and UNC
markers. The tests check the final manifest and retained events or documented event omission.

The revised diagnostics file collected 76 cases, with 39 passes and 37 missing-collector
prerequisite failures. All 427 original offline outcomes matched. The five new cases reached the
missing collector prerequisite. Configured Ruff, schema and AI-use disclosure checks passed.
Collector behavior and native Windows verification remain pending. Please independently review
the exact new commit and keep PR #22 open.
