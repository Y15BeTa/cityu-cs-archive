# Live Tests Pending Feature Development and Separate Authorization

There are currently no business adapters, real-model tests, or provider credential injection settings here. Running an empty directory cannot produce a valid PASS. Initialization does not call models or read API keys by default. `test/offline` is strictly separate from live tests.

After implementing modules A–E, members add positive and negative live cases for the real adapters, traceable to requirement IDs, and obtain independent student review and prior approval of plans and tests. Before calls are made, approve the provider, model and version, synthetic data scope, number of calls, per-call timeout, maximum cost, and abort policy. Inject secrets from a controlled service and keep them out of the repository, transcripts, and reports. Follow `test/evaluation/README.md` to record input, prompt, source, and test hashes, actual content, usage, finish_reason, and costs. Initialization gates do not accept self-declared approval in the repository.

Full prior regression must cover upstream `tests/`, `packages/*/tests`, and all historical team suites. See `docs/ci/full-regression.md`. Passing the offline contract tests alone does not establish a PASS for PaperQA2 integration, live tests, or semantic quality.
