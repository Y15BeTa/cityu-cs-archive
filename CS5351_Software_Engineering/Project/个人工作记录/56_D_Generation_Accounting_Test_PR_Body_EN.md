## What this tests

D carries B's configured provider and model and the observed answer-model attempt count through the generation adapter. The cases distinguish an explicit zero, an unknown count and absent accounting. They also check diagnostics when D rejects an unknown citation or invalid sent evidence, and verify that a gateway exception and its cause propagate after one call.

The new commit adds two files and appends one disclosure. The PR targets `main` so the verifier can use the same target as the future implementation PR. GitHub also shows the earlier cumulative D tests, fixtures and design records inherited from the approved PR #28.

## Validation

- The candidate builds on the approved D test commit `5709a962618907c3cd73a4490e137235cd3e1cd5` from PR #28. The two prepared files were copied byte for byte and a factual AI-use entry was appended.
- On the clean test base, pytest collected all 11 new cases and all 585 offline cases. The new file passed Ruff. The local schema and AI-use-log gates passed.
- Prior behavior verification with the local D generation candidate and B #34 measured 7 expected failures at the missing D accounting field and 4 passing controls. No PaperTrace product model was invoked during those checks.
- Real B exception accounting still depends on confirmation of a public error contract. The current exception case checks propagation and preservation of the cause.

Please independently review and approve the precise test commit. Keep this test PR open for the implementation to build on.
