# D release check test proposal

Prepared 2026-11-23 11:57 HKT. Published 2026-11-23 12:00 HKT. The test proposal is open and awaiting independent review. The GitHub destination is
`537Lab/PaperTrace`, branch `codex/d-release-test-proposal` targeting `main`, with title
`test(D): propose deterministic release checks`. GitHub showed no existing proposal
for this slice and no branch with that name during preflight.

The candidate starts from PR #20 test head `f26e4fc2768de44da556b204295c2dfa2b94f10c`. At preflight, `main`
was `6235c33d460b48d1ff11a10624d1bcd5919ea4f0`. The diff against `main` contains 11
test, fixture, plan and log paths because the new proposal carries the approved test history.
The patch against PR #20 contains three paths.

- `docs/ai-use-log.yaml`
- `docs/team/designs/module-D/20261123-d-release-gate-plan.md`
- `test/offline/test_answer_release.py`

Candidate Git tree `e03bc8c3a7f1653acd8d8bdd07392939088f1311`. Patch SHA256 `433dc29880c2e727154f0330d4279b32eef0de903bbd463caa3dd4a2bdecd580`.
The isolated source-free checkout collected 456 cases. The 29 new failures all reached
its missing release module prerequisite. The other 427 outcomes matched the paired run
node for node. New-file Ruff, schema, AI-use log and test-only file allowlist checks passed.
All 19 inherited log entries were preserved, and two disclosures were appended. The
original test workspace and its local setup were preserved. Behavior validation needs
the later implementation. The proposed tests need independent student approval of the
GitHub commit.

[Patch](46_D_Release_Test_Publication_Candidate.patch) · [GitHub PR body](46_D_Release_Test_PR_Body_EN.md) · [Source verification and OpenCode disclosure](历史会话/20261123_OpenCode_D_Release_Tests_Submission_EN.md).

## Published proposal

The student confirmed publication. [PR #24](https://github.com/537Lab/PaperTrace/pull/24) targets `main` and GitHub reports
head `f0b251fad52061a0d60e0674f078b2e63d1c81fb`. The remote commit tree matches the candidate and the parent matches the
PR #20 test head. The 11-path PR comparison and submitted body were verified. At the
first GitHub readback, schema and AI-use log had passed. The other checks were underway.

The next step is an independent student's GitHub Approve on this exact test commit.

> D 发布检查测试 PR #24 已提交。麻烦未参与编写的同学审核并 Approve 提交 `f0b251fad52061a0d60e0674f078b2e63d1c81fb`。测试 PR 请保持开放，不合并，谢谢！
> https://github.com/537Lab/PaperTrace/pull/24
