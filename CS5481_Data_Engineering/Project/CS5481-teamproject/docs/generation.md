# M4 generation: provisional interface v1

Status: local implementation, not yet agreed with M3/M5; 2 synthetic-evidence live smoke cases and 5 frozen Wikivoyage excerpt cases completed. No actual-retrieval or final-corpus evaluation.
Python 3.10+; standard library only. No shared configuration or other modules changed.

## Contract

`from src.generate import answer`

`answer(question, retrieved_chunks)` returns a dictionary with `answer` (str),
`citations` (list of `{doc_id, chunk_id}`), `claims` (list), `status`, and `attempts`.
Statuses: `answered`, `insufficient_evidence`, `error`; errors also have `error_code`.
Each input chunk must have nonempty string `doc_id`, `chunk_id`, `text`.
IDs currently allow ASCII letters, numbers, underscore, period and hyphen only.
Duplicate document/chunk pairs are rejected. Extra retrieval fields are ignored.
Confirm these assumptions with M3 before integration, including A/B ID conventions.

An empty list produces a local refusal without an API call. Nonempty evidence
requires the model to decide sufficiency. Each generated claim needs at least one
valid reference. The module renders `[doc_id:chunk_id]` markers from validated refs.
Unknown IDs, uncited claims, malformed JSON and truncated API completions fail closed.
This validates structure and identifier membership, NOT semantic entailment.
M5 must check whether each source supports the claim and whether claims are atomic.
A refusal may be wrong too: it is not a correctness guarantee.

## Generic service configuration

Set `LLM_API_URL` to the FULL HTTPS Chat Completions endpoint,
`LLM_MODEL` to a supported model, and `LLM_API_KEY` locally via environment variables.
Do not send keys in chat or commit them. Nothing defaults to a paid endpoint.
The adapter sends messages, temperature=0, max_tokens=512 and stream=false.
A service/model must support these fields and the choices/message response shape;
other APIs need an adapter. API timeout is 30 seconds per attempt.
It rejects redirects and non-stop finish reasons. No API errors are automatically
retried. Default retry_limit=2 allows at most 3 calls on invalid model JSON/citations;
use retry_limit=0 for one call. Retries can incur service charges.

Prompt is pinned to `prompts/answer_v1.txt`. Shared config.yaml is not loaded yet;
provider/model selection, context limits and configuration wiring need integration.
Do not run full corpus batches before checking model context limits and cost.

Protocol reference: https://developers.openai.com/api/docs/guides/structured-outputs
The adapter requests JSON in the prompt and validates locally; it does not assume
that every compatible service supports provider-specific structured output options.

## Offline verification

Run `python3 -m unittest discover -s tests -p 'test_generation.py' -v` from repo root.
These are injected synthetic responses, not real LLM or retrieval quality results.
`examples/generation_cases.jsonl` contains saved examples labelled simulated.
Tests do not rewrite this file. It must not be used as real performance evidence in the report.

Remaining: agree interface; run at least 3 real-corpus supported
questions and 2 out-of-corpus questions; M5 checks semantic support; connect M3 entry;
write report/slides/speech from actual evidence. No completion of these is claimed.

## DeepSeek with macOS Keychain

The user selected the official DeepSeek platform. The local launcher
`scripts/run_deepseek.py` reads one explicitly named generic password from Keychain.
Personal item identifiers live in ignored `.env.deepseek.json`, not in shared config.
This profile contains `keychain_service` and `keychain_account` strings, never the key.
Other members create their own local profile and Keychain item.

- `python3 scripts/run_deepseek.py --check`: checks Keychain access, no API call.
- `python3 scripts/run_deepseek.py --input PATH`: reads a JSON object containing
  `question` and `retrieved_chunks`; performs at most one generation request.

The launcher pins the endpoint to `https://api.deepseek.com/chat/completions` and
model to `deepseek-flash`; credentials cannot be redirected by changing a profile URL.
The DeepSeek adapter disables thinking and requests JSON output. It omits temperature
because Flash non-thinking temperature is provider-fixed; do not report temperature=0
for this path. Prompt and local validation still apply. No web tools are enabled.

Official protocol/model references (checked 2026-11-17):
https://api-docs.deepseek.com/ and https://api-docs.deepseek.com/api/create-chat-completion/ .
Keychain read verification succeeded locally. Two live API smoke calls subsequently passed (see below).
Run all offline checks with `python3 -m unittest discover -s tests -v`.

## Live smoke results: 2026-11-17

`examples/generation_live_smoke.jsonl` records two real DeepSeek API responses
on synthetic museum evidence, with no vector retrieval. Each used one call, no retry.
The supported question returned two factual claims whose sole cited chunk supports
both. It also included a supported but unasked entrance detail. The price question
returned insufficient_evidence because the supplied chunk has no admission price.
Both contract checks passed; manually checked semantic support for this tiny fixture.
This is NOT accuracy or Hit@k measurement and does not satisfy the full task acceptance.
Exact token use/cost and resolved backend model revision were not captured.

`scripts/smoke_deepseek.py` runs these two paid smoke requests; it refuses to overwrite
an existing result before making calls. Results are separate from simulated test cases.

## Real-source development validation

Five live calls over three fixed Wikivoyage excerpts have now completed: three
supported answers and two appropriate refusals. See `generation_validation_v1.md`
for source attribution, question/results/review files and limits. This supersedes
the earlier pending real-source checks for this tiny manually supplied fixture only.
M1-corpus validation, M3 retrieval integration, independent review and formal
evaluation are still outstanding.

## Handoff

See `m4_handoff_v1.md` for dependency/setup instructions, direct Python and CLI calls,
input/output examples, error semantics, 4 candidate QAs and pending integration checks.
