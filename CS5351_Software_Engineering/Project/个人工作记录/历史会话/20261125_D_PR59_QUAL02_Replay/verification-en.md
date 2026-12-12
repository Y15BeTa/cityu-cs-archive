# D verification of B PR #59, 25 November 2026 HKT

Codex fetched the B draft and the reviewed D revision for offline verification. B was pinned to `d5d43d57e90724b24de6688bc919a66652811a23` with tree `b8625fe2aa36a62acbe030c904a21c7b6d49df0f`. The D answer package, answer fixtures, and targeted D tests used `8f0866675157b3e8fdce264ba3cd6e65e8e3892f`. The contracts, review source, PaperQA source, dependency lock, fixed case file, approved YAML prompt, and request validator matched across the two commits. Reproduction used an isolated archive assembly and dependencies from the existing local cache under CPython 3.14.8. The runtime needed a generated PaperQA packaging version file and the existing pytest-socket plugin. The source changes under review came directly from the pinned commits.

| Scenario | Sent case IDs in order | B port entries | Model-double entries | D `outcome.accounting.answer_model_attempts` | D outcome |
|---|---|---:|---:|---|---|
| Forward | ev-a, ev-b | 1 | 1 | 1 | draft |
| Reverse | ev-b, ev-a | 1 | 1 | 1 | draft |
| Trimmed | ev-b | 1 | 1 | 1 | draft |
| No approved evidence | empty | 0 | 0 | no accounting object | abstained, `NO_APPROVED_EVIDENCE` |

The captured `system` was identical to the committed TXT and approved YAML value, including the final newline. It contained 572 UTF-8 bytes and its SHA-256 was `4b27db3ce01ee417795f3312e024d1305de70955b5bf3e26d3192c4814154fbe`. All three captured `user` messages contained exactly `question` and `approved_evidence`. Evidence text and order matched the published capture using each run's explicit case-alias mapping. The independent fixture included a pending document and computed its own runtime IDs from its synthetic snapshot. These runtime IDs differed from the IDs shown in the PR. The PR does not identify the full fixture inputs behind its IDs. Each request passed the request validator against the replay's canonical IDs and ordered evidence, and each recorded ID matched the corresponding D sent ID. Gate 4 evaluation with an authorized binding to the frozen scoring IDs remains outside this replay. The published capture SHA-256 was verified as `ec64e5a5f3b832f4c3e60e799839e58fab37f8c63f6d603fbd6d458377afd94a`.

The B request and D generation test files completed with 125 passed and one pytest-socket warning. The replay recorded zero connect/connect_ex entries and zero product model calls. This was a targeted offline verification with a synthetic review projection and a deterministic model double.

The actual user prompt, the replay script, both captures, and the test summary are stored together. The private JSONL contains the current Codex turn from the user message through the capture point. Codex performed the replay and recorded it. OpenCode did not run in this turn. GitHub reviews and merge state were left untouched.
