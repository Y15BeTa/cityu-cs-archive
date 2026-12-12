# PR #71 exact-head test proposal review

Approved the test-only proposal at exact commit 8498888208baf92bef7293ac80a4b5f383ec996e (Codex-assisted independent review; reviewer did not author these tests).

Verified the three-file scope: one subprocess regression, its plan, and an append-only AI-use disclosure. Existing tests, runner configuration, workflow, gate rules, upstream and product source are unchanged. The subprocess reproduces Gate 5 importlib collection with the actual team config and asserts successful collection plus the expected control-test node.

Independent exact-snapshot replay: the new regression is RED for the stated ModuleNotFoundError: test_gate_evidence; Ruff passes. In a separate disposable copy, adding only test/offline to the existing pythonpath makes all 30 focused tests pass. Adding the exact test blobs from #53 (8070044c) and #58 (913e42e2) to that disposable copy collects 85 cases across the three affected files. This verifies the proposed narrow import-path remedy, not execution of those 85 cases or full prior regression.

Keep #71 OPEN and unmerged. The later implementation must start from this approved head, retain these tests and src in pythonpath, preserve --import-mode=importlib and socket isolation, and receive its own source/config review. No live/provider evaluation was run or approved here.

Review ID: 6051898779. Read back APPROVED by Y15BeTa; OPEN and unmerged.

Evidence: `20261125_PR71_Review_Evidence.json`. No project source, test, runner configuration or workflow was edited by the reviewer. The path change was only an isolated experiment. The original proposal snapshot remains intact. Full upstream regression and live evaluation were not run.
