# INV-07 offline audit

Verified 2026-11-25 13:42 HKT. Target is PaperTrace `main` at `7c6592a9f119712083bd8939cd58df2d3e9a07a1`, containing the B and D merges. Tool is Codex. A separate supervised OpenCode implementation session and the independent test review have yet to take place.

Scope requested by the student: assess whether the INV-07 compaction and budget slice is necessary for D, determine which part D can execute, and advance the work. The course project PDF pp. 3, 5 and 7 specifies a deterministic safety boundary, an ADR describing context assembly, the cap and compaction threshold with critical-constraint reinjection, and full application source and tests. PaperTrace assigns INV-07 to D as a Must in `docs/req/requirements.yaml`. `docs/architecture/invariants.md` assigns the context plan and budget to D and the last outbound check to B. PR #43 records provider authorization, budget, attempt limits and deadline as a separate follow-up. No numeric limit is attributed to the course itself.

D already validates and forwards the caps. The B bridge selects and serializes the evidence, counts the constructed prompt and refuses input above the configured hard cap. The B generation service validates and copies `compress_at_tokens`, with no read of that field during generation. The existing `max_sources` path supports restricting evidence by count. The observed threshold behavior is at the actual B `call_single` boundary with a stubbed model and controlled token counts.

| Scenario | Expected candidate behavior | Observed on main |
|---|---|---|
| Two approved records, 8,999 tokens | Both sent | One model entry with both |
| Two approved records, 9,000 tokens, one fits at 7,000 | Remove one whole record and retain canonical system text | One model entry with both |
| Two approved records, 12,001 tokens, one fits at 7,000 | Try compaction, then send the remaining record | Zero entries and `INPUT_BUDGET_EXCEEDED` |
| One approved record, 12,000 tokens | Accept the final payload at the hard cap | One model entry with the sole record |
| One approved record, 12,001 tokens | Refuse the irreducible payload | Zero entries and `INPUT_BUDGET_EXCEEDED` |

The two compaction expectations are proposed tests for deterministic whole-record trimming with the current evidence contract. The counts are controlled by the offline double. Exact tokenizer behavior, provider framing, money and deadline enforcement remain outside this run. Provider calls observed by the test fence: zero.

Replay on a disposable clean copy with the project's runtime dependencies and generated `paperqa.version` available. The audit used an existing locked runtime and reused the generated version metadata from the local D replay. Run the baseline before applying the diagnostic patch. The patch targets one existing test fixture for replay. For a formal proposal, preserve the approved tests and add independent cases following the project's test approval process.

```sh
LITELLM_LOCAL_MODEL_COST_MAP=True python -m pytest -c papertrace.pytest.ini -q --tb=line \
  test/offline/test_answer_generation.py test/offline/test_retrieval.py \
  test/offline/test_b_evaluation_boundary.py
```

Baseline after correcting environment setup: 211 passed. With [the replay patch](INV07_Offline_Probe.patch) applied to the disposable copy:

```sh
LITELLM_LOCAL_MODEL_COST_MAP=True python -m pytest -c papertrace.pytest.ini -q --tb=short \
  test/offline/test_b_evaluation_boundary.py -k inv07
```

Probe: 3 passed, 2 expected failures and 15 deselected. The assertions reported the untrimmed IDs `('ev-a', 'ev-b')` at 9,000 and `INPUT_BUDGET_EXCEEDED` with zero entries in the reducible over-cap case.

Proposed implementation scope for B and D review: keep D's policy and approved selection, apply the threshold to the assembled answer request in B, deterministically drop whole approved records in the agreed priority order, rebuild the request from the versioned system and remaining evidence, and recount with the approved tokenizer before invoking the model. Preserve fixed and canonical ID mapping for retained evidence and keep zero calls on an empty selection or an irreducibly oversized request. In evaluation mode, carry the observed retained IDs through the report and validate them against the case contract. Keep the agreed expected IDs in the versioned dataset and resolve any conflict before treating the case as passed. Add a positive test with retained IDs, byte-identical system and one observed attempt, plus negative tests for missing constraints and removed citations. Use separate evidence for provider authorization, amount, attempt limits and deadline. The executable implementation follows a new independently approved test proposal and supervised OpenCode adoption.

## Standalone test candidate

Prepared 2026-11-25 13:47 HKT using Codex. [Standalone test](test_inv07_answer_compaction.py) reuses the existing QUAL-02 fixture. Its SHA-256 is `ca55a96cc631ebb3f2f1e53a9b1ee4051a534b858099a4bf23a8699e7d996827`. To replay, add this file under `test/offline/` in a disposable clean checkout at the audited commit and run the command below with the repository's existing runtime. The original diagnostic fixture patch is unnecessary for this replay.

```sh
LITELLM_LOCAL_MODEL_COST_MAP=True python -m pytest -c papertrace.pytest.ini -q --import-mode=importlib --tb=short \
  test/offline/test_b_evaluation_boundary.py test/offline/test_inv07_answer_compaction.py
```

Ruff passed for the candidate. In importlib mode, 15 existing cases and 3 new controls passed. The 2 new compaction cases reproduced the known gaps. The test checks that the outbound system is byte-identical to the versioned prompt, sent IDs match the recorded evidence, the final outbound context passed through the counter, and an irreducible prompt causes zero attempts. The offline double controls token counts. This draft requires review before it becomes the formal approved test proposal.

For an English submission note if the current candidate remains unchanged: “The answer path enforces the input cap and blocks over-budget requests before model invocation. The configured compaction threshold is not applied at the answer boundary on the verified candidate. We reproduced the gap offline with controlled token counts.”
