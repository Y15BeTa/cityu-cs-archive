# Module D answer panel test preparation

Base is D #50 at `8f0866675157b3e8fdce264ba3cd6e65e8e3892f`. The goal is a standalone Streamlit preview built on the real `AnswerGenerationService` and `ReleaseGate`, using synthetic trusted state and a counting double at D's B-generation port. The shared app entrypoint is a later integration step. Map the tests to FR-D-01/02/03 and INV-01/03/04.

| Case | What the test must observe |
| --- | --- |
| Open and rerun | No generation boundary call and no application data writes. |
| Explicit Generate | One action causes exactly one boundary call and displays the validated draft and canonical citation IDs. An ordinary rerun does not call generation again. |
| No approved evidence | An attempted generation shows the refusal reason and reaches the boundary zero times. |
| Release blocked | The real release gate returns `PUBLICATION_COMMIT_UNAVAILABLE`. The draft and citations remain visible and the panel has no publication control. |
| Repeated sent IDs | D rejects the draft, suppresses raw output and shows the validated count from `outcome.accounting`. Include an observed positive count and distinguish observed zero, unknown count, and absent accounting. |
| Stale panel state | Changing question, snapshot, or review revision or digest clears the old result from the visible panel without calling generation. |

Keep offline tests independent of an installed Streamlit runtime. Drive the renderer through a small test UI and exercise the real D services. Use the existing local Streamlit AppTest environment for a separate click replay after implementation. Treat UI state as display scope. The services retain authority for evidence and publication checks.

Append tests to `test/offline/test_answer.py` without changing prior tests. Add `docs/team/designs/module-D/20261125-d-answer-panel-test-plan.md`. These are the two editable paths in test preparation. Keep fixtures synthetic and inline. Use lazy imports of the future panel entrypoints so pytest collects cleanly and the new tests reach an implementation-missing RED. Use the existing source only to confirm interfaces and fixtures. Check collection, the 33 existing cases, the new test failure reasons, scoped Ruff, and `git diff --check`. Keep source and shared settings outside the test proposal.

The supervising student approves this exact plan before opening a new `papertrace-build-D` test session. The initial development-model authorization covered one planning submission. The test session requires separate approval to use the configured development model. After the test proposal has an exact commit and a genuine non-author GitHub Approve, implementation can use `src/papertrace/answer/view.py` and `src/papertrace/answer/preview.py` on the approved test head. The implementation PR should identify `Test approval PR: #N`. Record targeted and offline suites, Ruff, mypy, schema, AI-use-log verification, and the real Streamlit button replay. Product model call budget is zero.
