# Module D follow-up verification record

Date: November 24, 2026 HKT. Codex desktop, using local shell tools, GitHub CLI and the Tencent Docs connector. This was a follow-up supervision and diagnostic session. The implementation in #43 retains its original OpenCode attribution and the original implementation prompt and session evidence.

## Submitted task scope

The student reported that the E component replay succeeded with a synthetic D record. They authorized continued in-scope technical implementation and verification. Codex chose to isolate the remaining pending-record freshness cases before proposing changes to the shared public entrypoint. That prototype ran only in the diagnostic harness. The two tests in the shared Ruff proposal were also independently checked without editing the shared branch or recording an approval.

## Execution and evidence

- Verified the exact component blobs for D #43, the #41 entrypoint, and the pinned A and E sources before running the replay. The original runtime copy failed at import because package metadata was absent. Used the existing locked runtime with a temporary metadata overlay from matching entries in the local wheel cache. The replay then completed successfully with socket restrictions, a synthetic corpus, a scripted UI and a fake answer model. The stored execution result includes the probe hash, component blobs and result. [Probe](20261124_D_Save_Handoff_Probe.py) · [result](20261124_D_Save_Handoff_Probe_Result.json).
- Rechecked review reset, document reimport, an injected input read failure, an existing upstream error and a healthy blocked record. The prototype disabled Save for stale or unreadable inputs. Historical record bytes stayed unchanged, and the healthy blocked record remained archivable on explicit click. The actual A and C components performed the two mutations.
- Checked both #45 test cases against main. The unmodified script produced one I001 failure and one passing control. Rerunning after only the import sort correction in an isolated snapshot passed both cases. [Exact test and output](20261124_PR45_Shared_Ruff_Control.json).
- Read back the #43 review description on the same open draft, including the Save handoff results. The Tencent Docs D page also returned the added progress entry. The report and acceptance drafts now use the verified 585-case offline inventory and distinguish it from the separate failed full regression run. [Acceptance](../59_D_Integration_Acceptance_EN.md) · [report](../60_D_Report_and_Demo_EN.md).

## Reproduce

Use a scratch directory and the pinned component snapshot identified by the result. Use the locked Python interpreter with `pytest-socket` installed. Run the probe from the snapshot root with that snapshot's `src` on `PYTHONPATH` and `LITELLM_LOCAL_MODEL_COST_MAP=True`. Pass a fresh, nonexistent scratch subdirectory as the probe's only argument. Keep the companion public-panel replay beside the probe and run Python with assertions enabled. Compare the generated JSON with the recorded result. The exact same source hashes and report results can be checked with normal Git commands on each pinned component.

The product-model call count was zero. The sole additional answer attempt in the probe used a fake model. The follow-up does not provide independent source approval, an enabled public runtime, a durable compare-and-commit operation, or remote regression or semantic evaluation results.
