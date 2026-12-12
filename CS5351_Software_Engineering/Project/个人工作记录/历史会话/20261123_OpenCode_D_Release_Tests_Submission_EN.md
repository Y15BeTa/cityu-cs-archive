# Module D release checks test preparation

Date 2026-11-23 HKT. The student authorized local test preparation. The exact test
commit still requires approval from a student who did not implement the tests.

- OpenCode role `papertrace-build-D`, model `deepseek/deepseek-flash`, variant `max`
- Session `ses_df9a70bd3ffeWsVKHeOK4d6i2x`, prompt message `msg_206592ac7001bMSxndtjQ8K9P2`, final assistant message `msg_206739248001qUTxSV3T3LGvBU`
- Sent prompt `44_OpenCode_D_Release_Gate_Test_Preparation_EN.txt`, SHA256 `9337ae42cdc314e0b20a18c386cf9a6472eaef95c5146d04561ab3bb96d94928`
- Base `ab2df44c575536f9ef5991bc0dfb6bf42b34168c`
- Test `test/offline/test_answer_release.py`, SHA256 `96c744a2190afdb9e3bd90d68d171e8b65704fe882598237b1a2e422ac05e3f9`
- Updated design `docs/team/designs/module-D/20261123-d-release-gate-plan.md`, SHA256 `5152499492be3744bc98ce48b0d02f5f012c2b2d5c9111e3bac27b6ffc5584c3`

The supervisor matched the submitted prompt byte for byte against the OpenCode API
message and verified the idle state. The API reports `read`, `edit` and `write` tool records. The original API response is retained
in the private session archive. The runtime model identity is application-reported.

The proposal tests one captured current bundle, snapshot and review-token checks,
evidence provenance and membership, citation checks, real C-ledger changes and propagated
read errors. A failed draft cannot reach the current-data port. Five successful checks
still yield `blocked / PUBLICATION_COMMIT_UNAVAILABLE` pending a publication transaction.

The assembled and source-free bases each collected 456 offline cases. All 29 new cases
failed at the explicit missing `papertrace.answer.release` prerequisite on both bases.
The assembled run yielded 421 passed, 33 failed and 2 skipped, compared with 421 passed,
4 failed and 2 skipped in the paired baseline. All 427 original node outcomes matched.
Configured Ruff passed for the test on both bases. Full Ruff reported the existing
`scripts/paperqa_smoke.py:37` I001. Earlier checks on unchanged source returned 95
passing legacy D/C tests, passing mypy for 11 files and a passing local schema gate.
A temporary, external fixture probe reached the proposed `check` boundary in 26 cases.
Release behavior remains unmeasured.

The supervisor added the measured results to the design and verified the worktree
against the preflight snapshot. The work remains local at test preparation. Full
upstream regression, remote CI and real product model evaluation were not run.
