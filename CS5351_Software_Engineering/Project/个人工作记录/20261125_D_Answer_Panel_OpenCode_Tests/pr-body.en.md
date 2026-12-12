Proposes offline acceptance for the standalone Module D answer panel. The cases cover explicit generation, zero calls on open/rerun or without approved evidence, a blocked release that preserves the draft and citations, accounting retained after a repeated-sent rejection, stale display clearing, and optional Streamlit imports.

- Review commit `563dcd3bd7cb6c0d34801b03c10689cb585668a4` on D #50 `8f0866675157b3e8fdce264ba3cd6e65e8e3892f`.
- The test file is append only. The other two changes are the design and an append-only AI-use disclosure for the supervised OpenCode session.
- 46 collected. All 33 existing cases passed. The 13 new cases failed at the intended missing-panel assertions. Direct fixture replay exercised the real generation and release services.
- Scoped Ruff, mypy, schema, AI-use-log and diff checks passed locally. In the full offline run, 586 cases passed, 2 skipped and 16 failed. In addition to the 13 expected failures, 3 PaperQA2 bridge cases also failed on the unchanged #50 baseline due to missing `lmi` in this runner. Full Ruff retained the baseline I001 in `scripts/paperqa_smoke.py`.

Please have a student who did not prepare the tests review and approve the exact commit. Keep this test PR open while the implementation proceeds from the approved commit. No product model calls were made.
