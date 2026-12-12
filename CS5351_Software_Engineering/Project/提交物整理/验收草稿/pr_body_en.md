## What this PR does / which module it belongs to

Module: none of A-E on its own — submission-wide language conversion, authored by D's owner.　｜　Does it touch the shared contract or CI: **yes** (`test/fixtures/contracts/*`, `test/offline/*`, `.github/pull_request_template.md`, `docs/ci/*`, `opencode.jsonc`).

Course p4 and p8 already require the submitted materials to be in English. We had not been applying that rule consistently, so the repository still carried Chinese prose, titles and fixture text. This PR applies the rule to the repository as it stands and changes nothing else.

**Stacked on #50 (`impl/D-slice1`).** Two commits, 76 files: `c9c94bd` (the translation) and `04dd6d4` (the compliance revision this review asked for). Branch `submission/english-20261125`; tags `submission-english-20261125` and `submission-english-20261125-r1`.

## Six gate-category evidence (the rotating reviewer checks item by item; the author cannot self-approve)

- [ ] **1 Prior test approval**: **BLOCKED**. This PR changes two `test/offline` files and the fixture/evaluation example data. The change is literal translation, but it is still a test revision and needs a non-implementer's approval of this exact revision before it counts as approved.
  - Test PR: none — the revision is inside this PR　Approver (≠ this PR's author): ____　Test tree SHA: `c9c94bd4e740bce0fe35e6d9e916ecabd3a885d2`
  - What changed: payload literals and the strings asserted against them (`test/offline/test_contracts.py`, `test/offline/test_opencode_configuration.py`), example text in `test/fixtures/contracts/*`; `test/evaluation/cases.json` is byte-identical again after `04dd6d4`. Assertion count, structure and coverage are unchanged; the 149 contract tests pass.
- [ ] **2 Static analysis**: **NOT_RUN in this session**. The remote `static-analysis` check is the authority; paste its output here after the first run.
- [x] **3 Requirements Schema**: **PASS**. `scripts/gates.py --gate schema` → `PASS`, 27 requirements, no fit-criterion edits. `docs/req/requirements.yaml` and `docs/req/prd.yaml` were translated but their identifiers, types, statements' meaning, MoSCoW labels and trace links are unchanged.
- [ ] **4 Semantic evaluation**: **N/A for the product** — no product prompt, model call or answer-generation behaviour is touched. Disclosed caveat: the repository's agent-facing instruction files (`Prompt.md`, `prompts/prompt_v1.0.yaml`, `opencode.jsonc` role systems, `.opencode/rules.md`, `.agent/rules.md`, `AGENTS.md`) were translated, so coding-agent behaviour inputs changed language. That is not product semantic evaluation, and it is the reason gate 1's test revision and the human sign-off below both matter.
- [ ] **5 Full prior regression**: **BLOCKED**. `test/offline`: 362 passed, 2 skipped, 1 failure caused only by the local sandbox denying `ps`. The three-source full regression (team offline + runtime + upstream collect-only) was not run in this session.
- [x] **6 AI-use log**: **PASS after the compliance revision.** The first commit translated the existing entries, which gate 6 reads as rewriting history (`Append a new disclosure; do not reorder-only or rewrite history`, reproduced locally). `04dd6d4` restores `docs/ai-use-log.yaml` to the base bytes and only appends: `D-RELEASE-20261123-01` and `D-FIX-20261124-01` and `PREP-20261125-01` are unchanged, `SUBMISSION-EN-20261125-01` is new. The English rendering of the whole log ships as `docs/ai-use-log.en.md`. Verified with `scripts/gates.py --gate ai-log --base c3817ae`: `PASS`, 4 new entries, no historical entry altered (only a trailing newline differs).

## Independent review

- Rotating reviewer (≠ author): ____　Review conclusion: pass / changes required
- Location of the real OpenCode session (D5): `transcripts/XXXX-Yu-XXXX.md` (module D only; this PR adds it as the D5 annotated transcript)
- Known incomplete items / debt: no new `docs/debt-register.md` entry. Two items remain open and are **not** part of this PR: `Report.md` is still a 183-word placeholder, and `transcripts/` has 1 of 5 student sessions.

## Compliance revision after review (`04dd6d4`)

The review asked for three files to stay byte-identical. They now are, and the cost is stated plainly instead of hidden:

| File | State | Consequence |
|---|---|---|
| `docs/ai-use-log.yaml` | historical entries byte-identical, 4 entries appended, `docs/ai-use-log.en.md` added | the canonical log keeps its original Chinese text; the English reader uses the rendering file |
| `test/evaluation/cases.json` | byte-identical | the fixed evaluation set keeps its hashes; its QUAL-06 question and rubric stay as they were |
| `prompts/prompt_v1.0.yaml` | byte-identical | the startup prompt keeps its bytes; semantic evaluation becomes NOT_REQUIRED instead of red |

Still translated and still changed: `test/fixtures/contracts/*` (example text plus the four recomputed identifiers). If the owners want the fixtures byte-identical too, that is one more revert, but it drags `test/offline/test_contracts.py` back with it because the assertions quote those literals.

Local evidence after the revision: `test/offline` 362 passed, 2 skipped, 1 failure caused only by the sandbox denying `ps`; contract tests 149 passed; `ai-log` PASS; `semantic` NOT_REQUIRED; `schema` PASS.

## What was translated

- Governance documents D1-D4 and D7-D9: `README.md`, `AGENTS.md`, `Prompt.md`, `architecture-blueprint.md`, `docs/req/*`, `docs/architecture/*`, `docs/contracts/*`, `docs/code-governance/*`, `docs/ci/*`, `docs/tooling/*`, `docs/sources/*`, `docs/reviews/*`, `docs/upstream/*`, `docs/team/*`, `docs/licenses/*`
- `TEAM_START_HERE.md`, `TEAM_WORK_PLAN.md`, `INITIALIZATION_STATUS.md`, `Report.md`, `prompts/*`, `.github/pull_request_template.md`, `opencode.jsonc`, `.opencode/permissions.jsonc`
- New: `transcripts/XXXX-Yu-XXXX.md` (D5 annotated transcript, written in English) and an English `transcripts/README.md`
- `docs/ai-use-log.yaml`: existing entries translated; no entry added, removed or reordered
- `artifacts/verification/contracts-tdd.txt`: first six and last eight note lines only; every command and output line is byte-identical

## What was not changed

- No production code under `src/papertrace/`, no assertion structure, no test count, no command output
- Requirement, invariant, test, case and contract identifiers; commit SHAs; PR numbers; URLs; dates; numbers; file names; YAML/JSON keys and enum values
- The frozen upstream `tests/` tree is byte-identical

## Four canonical identifiers were recomputed

Translating `test/fixtures/contracts/synthetic-paper-a.txt` changes the document hash, and the dependent identifiers are derived from it, so they were regenerated with the contract models instead of being edited by hand:

| Field | Before | After |
|---|---|---|
| `version_sha256` | `1f008283b605...` | `91bb7abcd33a...` |
| `snapshot_id` | `snap-fa1147029c12...` | `snap-6f0d5ad0d5ce...` |
| `evidence_id` | `ev-e700b1f54a87...` | `ev-8017efe76fea...` |
| `review_digest` | `98acd79c4446...` | `b55eabf4c9ca...` |

These are illustrative fixture values, not runtime constants: `src/papertrace/` recomputes them, and nothing reads a hard-coded copy. A module that pasted an old value into a test or a doc needs the new one.

## Human-maintained files

`.opencode/rules.md`, `.agent/rules.md` and `AGENTS.md` are marked human-maintained. They were translated mechanically at the student's explicit request and need a human read-through and sign-off before merge. Nothing was added, removed or softened; the constraint set is the same. Check with:

```sh
git diff impl/D-slice1..HEAD -- .opencode/rules.md .agent/rules.md AGENTS.md
```

## Verification

- 335 files in the tree, every path ASCII; only two files still contain CJK, both frozen upstream material (`tests/stub_data/obama.txt`, `tests/test_paperqa.py`)
- 59 YAML and 48 JSON files parse
- `scripts/gates.py --gate schema` PASS (27 requirements)
- `test/offline`: 362 passed, 2 skipped, 1 failure caused only by the local sandbox denying `ps`
- Contract tests alone: 149 passed
- `20261125_english_submission.patch` re-applied to `c3817ae` reproduces this tree byte for byte

## Red checks on this PR (2026-11-25 04:05 HKT)

| Check | Status | Why |
|---|---|---|
| `schema` | **PASS** | 27 requirements, no fit-criterion edit |
| `static-analysis` | FAIL | Pre-existing, not caused by this PR: `ruff` reports exactly one `I001` in `scripts/paperqa_smoke.py`, identical on base `c3817ae`. #48 fixes it and is unmerged. |
| `test-approval` | FAIL | Expected for gate 1: two `test/offline` files and the fixture/evaluation data changed, so a non-implementer has to approve this revision. |
| `semantic-evaluation` | **NOT_REQUIRED** | `prompts/prompt_v1.0.yaml` is byte-identical again, so no product prompt/model path changes and the gate reports NOT_REQUIRED rather than a red. |
| `ai-use-log` | **PASS** | Append-only preserved after `04dd6d4`; see gate 6. |
| `regression` | long-running | Three-source full regression; not run locally. |

## Current remote boundary (do not misread)

Branch protection and required checks are not in effect for this repository, so the checks on this PR report red/green without enforcing a block. Gate 1 above is BLOCKED on a human approval regardless of what the check prints.
