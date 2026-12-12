# PR #74 exact-head implementation review

Approve the narrow Gate 5 team pytest import-path implementation at exact commit d0811a9510331034e2497dc029a21f35f4591303. Codex-assisted independent review under Y15BeTa; this reviewer did not author the submitted implementation.

The implementation commit changes only papertrace.pytest.ini (pythonpath = src -> src test/offline) and appends the truthful Codex disclosure. src stays first; importlib mode, socket isolation, upstream configuration, workflows, gate rules, product code and existing assertions remain unchanged. The approved #71 test and plan retain their exact Git blobs. The synchronization merge retains #71 8498888208baf92bef7293ac80a4b5f383ec996e as first parent and main b9f79a92 as second parent; implementation is after the independent test approval 6051898779. All 64 main AI entries and all 46 #71 entries are preserved semantically, the main raw byte prefix is intact, and all 66 resulting entry IDs are unique.

Independent exact LF snapshot verification:
- 30 focused cases PASS under --import-mode=importlib.
- All 666 team cases collected without errors. A disposable composition using the unchanged exact #53 8070044c and #58 913e42e2 test blobs collected 85 cases across the three affected files; those 85 were not executed as part of that collection check.
- Complete configured Ruff, Linux-target mypy (22 source files), schema (27 requirements), and AST architecture PASS.
- Invoked the actual Gate 5 run_suite for the complete team-offline origin, preserving all 666 nodes with no deselection or collection errors: 642 PASS, 2 SKIP because OpenCode is unavailable, 22 setup ERROR because litellm is unavailable. The runner correctly returns FAIL. The failures are retained; this approval is not a green full-regression claim or a waiver. No upstream full-suite or live/provider evaluation was performed.

At review time, the exact-head remote test-approval/static-analysis/schema/semantic-evaluation/ai-use-log checks succeeded and regression was still running. The semantic check for a runner-path change is not a real product evaluation.

Keep #71 and #74 open and unmerged from this review. #74 currently conflicts with newer main (7c6592a9 at inspection); the author must preserve the approved tests and both disclosure histories when synchronizing, provide the resulting new exact SHA for review, and satisfy the applicable protected-branch checks. No merge or bypass is authorized by this approval.

## Readback

APPROVED by Y15BeTa, review 6052366488, at 2026-11-25T05:36:06Z. Both #71 and #74 read back OPEN and unmerged. No project files were edited by this review; all replays used temporary exact snapshots. No dependency installation, model call, protected-branch change, merge or teammate message was performed.

## Reproduction details

The snapshot came from the exact GitHub tarball and retains Git LF bytes. The actual full_regression.run_suite selected all 666 offline nodes, with no deselection, collection errors or configuration errors. Its return code was 1 and status FAIL; stdout reports 642 passed, 2 skipped and 22 setup errors in 118.85 seconds. The setup errors all report missing litellm. The two skips report an unavailable OpenCode executable. The ordinary existing local Python was used without installing dependencies. No full upstream execution was attempted; remote supported-runtime regression remained running at the pre-review query. The review treats missing runtime and OpenCode evidence as limitations and does not rename the full suite green. The pinned #53/#58 diagnostic only added their two exact test blobs to a separate copy.

Private evidence: `20261125_PR74_Review_Evidence.json`. The user request and available API/command receipts are retained there; no OpenCode implementation contribution is attributed to this review.
