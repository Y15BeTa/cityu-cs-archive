# Module D invalid sent contract test preparation

Date 2026-11-23 HKT. The student authorized local test preparation. The exact test
commit still requires approval from a student who did not implement the tests.

- OpenCode role `papertrace-build-D`, model `deepseek/deepseek-flash`, variant `max`
- Session `ses_dfb9ce183fferDtbZ21vC8dAuC`, prompt message `msg_206617166001BPPmHKknFxfx9U`, final assistant message `msg_20664293e0016PQLmXiNyzC0N2`
- Sent prompt `45_OpenCode_D_B_Invalid_Sent_Contract_Tests_EN.txt`, SHA256 `29bc6a2433ef438259054386a03abd8c817021b808245450638a84588e14ee73`
- Base `3d536aa2382f3c4b803dd2b7caf0dd1fe95aed82`
- Test `test/offline/test_answer_generation.py`, SHA256 `8c66f6a4512360d3a9a7b2f4c45745561b0382d007f98f4d4091517a564dc973`
- Updated design `docs/team/designs/module-D/20261123-d-generation-collaborator-plan.md`, SHA256 `d13bbc30c0a72056beb67dd49ebd5632c02736f095f3bbbc27131cf0c76d3880`

The supervisor matched the submitted prompt byte for byte against the OpenCode API
message and verified the idle state. The API records native `read` and `edit` and lists six `shell` entries marked `executed: false`. The author reported no shell or test execution. The original API response is retained
in the private session archive. The runtime model identity is application-reported.

The confirmed B response uses `INVALID_SENT_EVIDENCE`, empty `sent_evidence_ids`,
an empty citation mapping and preserved `invalid_sent_evidence_ids` for D diagnostics.
The tests expect D to preserve the IDs internally and produce a failed
`GENERATION_REFUSED` draft. Prior tests for a successful B result with an unknown
citation and malformed success with out-of-selection sent IDs remain in place.

The assembled run collected 118 cases for the new file. Three passed. Failures were
111 missing D implementation, one missing B contract member and three missing `lmi`.
The assembled offline totals were 409 passed, 119 failed and 2 skipped across 530
cases. The paired baseline gave 406 passed, 4 failed and 2 skipped across 412 cases,
with identical outcomes for every original node. The source-free target collected 118
cases, with one pass, 114 missing-module failures and three missing `lmi` failures.
Configured Ruff passed for the changed test. The actual B-type test stopped at the
missing enum member in B16. The D-only new test stopped at the missing D generation
module. The adapter and publication behavior remain unmeasured.

The supervisor added the measured results to the design and verified the worktree
against the preflight snapshot. The work remains local at test preparation. Full
upstream regression, remote CI and real product model evaluation were not run.
