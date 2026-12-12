# Module D generation implementation — local review draft

Test approval PR: #28
Architecture decision: docs/architecture/adr/001-architecture.md

D prepares one controlled generation call after checking evidence approval and selection. It rechecks the review token after the call and rejects drafts with inconsistent evidence or unresolved citations. The B adapter uses the public `Gateway.generate` interface. It preserves unknown citation diagnostics and converts B's `INVALID_SENT_EVIDENCE` result into a failed D draft while retaining the reported IDs in the internal result. The output of this slice is an `AnswerDraft` and diagnostics. A separate release check determines the publication status.

The local candidate is based on the exact approved test commit `5709a962618907c3cd73a4490e137235cd3e1cd5`. GitHub reviews `6017166103` and `6017181331` approved that test commit on November 23, 2026. PRs #28 and #22 remain open. PR #22 covers the separate shared diagnostic contract.

Only `src/papertrace/answer/generation.py` and `src/papertrace/answer/b_gateway_adapter.py` are new implementation files. Approved tracked content and the index match the test head. For local verification, six D source files were restored byte for byte from `ab2df44c575536f9ef5991bc0dfb6bf42b34168c` and four B source files from `425a971fbd08f7bd6e0708650c0519c8368aceda`. The latter is a pinned PR #25 dependency for the offline run. The exported candidate patch contains only the two new D files.

| Local check | Measured result |
| --- | --- |
| Approved generation suite | 95 core and 20 gateway cases passed. All three PaperQA2 bridge cases stopped at `ModuleNotFoundError: lmi` before the behavior assertions. |
| Entire offline suite | 540 passed, 32 failed, 2 skipped. |
| Matched run excluding the generation suite | 425 passed, 29 failed, 2 skipped. All 456 existing outcomes match. The 29 failures stop at the absent release module, which is maintained in a separate candidate. |
| Targeted Ruff, mypy, schema, whitespace | Passed. Mypy checked 17 source files. Full Ruff reported the pre-existing `scripts/paperqa_smoke.py:37` I001. |

Recorded source SHA256 values are `f48734277e6ede44e1e26e53aaff38e82968e393855d4fd67b26ac8883205d8e` for `generation.py` and `3278f3703f5be606d07972bb1938c6e9a2645300bc1c97e2ad3ae4a45c568956` for `b_gateway_adapter.py`. The patch SHA256 is `25d95693c51e18e9b77312545332b403133acf55e5b57ea05b25939e564e0d7f`.

OpenCode used the `papertrace-build-D` role and reported `deepseek/deepseek-flash` in its session metadata. The first coordinator attempt stalled during reads. The retry `ses_df8f83a8dffejc8nnDXt8R9s55` wrote the coordinator and was aborted after the polling window. The supervisor identified two diagnostic assertion failures. The focused session `ses_df8ec36c6ffeYhaVOHLjBMgL6b` fixed both and wrote the adapter. Its final readback was idle after a completed assistant reply. The supervisor verified the approved tests, the pinned dependency bytes, and the patch scope. Actual prompts, session records, and API receipts are in the private project archive. The verification used offline tests with sockets disabled. An implementation commit, independent implementation review, workflow verification, full upstream regression and live semantic evaluation are pending.

PR #21 records the existing limited ADR-001 approval for the B-to-D generation boundary. The source record on the #28 test base does not contain that approved status. Carry the reviewed ADR text and confirmed dependency ancestry into the implementation candidate with their attribution. Add the corresponding factual AI-use entry before opening the implementation PR. Run the three bridge cases in a project environment that includes the lockfile's `fhlmi` dependency. The separate B accounting contract and D-to-E publication transaction remain follow-up work.

## Combined D verification on November 23, 2026

An isolated local checkout combined the approved PR #28 test head `5709a962618907c3cd73a4490e137235cd3e1cd5`, the D answer files from PR #32 at `6a98c9c7b2069c8329237c15e82bdbf60097c5c7`, the two-file generation patch above, and the same four B files from PR #25 at `425a971fbd08f7bd6e0708650c0519c8368aceda`. The patch applied cleanly, both resulting source files matched the local authoring copies byte for byte, and all five D test files matched the approved #28 tree.

The five suites ran together with network sockets disabled. The run recorded **215 passed and 3 failed**. The 215 passes include 56 base and token cases, 15 C-to-D cases, 29 release checks, and 115 generation cases. The three PaperQA2 bridge cases stopped on `ModuleNotFoundError: lmi` before execution of their behavior assertions. The existing lockfile pins `fhlmi==1.10.0`. Targeted Ruff passed for the D source and all five suites.

The B version used here is still under review. The local results can accompany implementation review preparation. Bridge behavior remains unverified until the three cases run in the locked environment and the B dependency is confirmed for delivery.
