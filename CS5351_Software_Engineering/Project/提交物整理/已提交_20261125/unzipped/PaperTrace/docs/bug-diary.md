# Bug Diary (D4)

The upper section records initialization-baseline defects, with contract RED/GREEN evidence in `artifacts/verification/`. The lower section records real defects reproduced and addressed during module integration and CI gating (`POST-MERGE-001`, `REG-IMPORTLIB-001`, and `DISMISS-EVENT-001`). Subsequent live troubleshooting records defects reproduced and fixed during live-model collection.

## ENV-001. Generic extraction failed on the course PDFs
- The read_file tool reported 0 pages or no text. The course materials were present.
- The generic extractor failed on both designated originals. a dedicated local PDF reader read 10 and 27 pages, respectively.
- The environment had a compatibility issue. The PDFs generated xref and duplicate dictionary entry warnings. A single extractor's failure does not establish that the originals lack content.
- Read-only extraction with the existing PDF reader preserved the original bytes and SHA256.
- Source verification cannot depend on a single extractor succeeding. This is unrelated to enforcement of product invariants.
- Material could be read again in this round. No PDF format repair was claimed.

## CONTRACT-001. Initial empty review state could not be serialized
- With no human ledger events, revision=0. AnswerDraft and ReleaseDecision initially required >=1, so valid abstentions and blocked decisions were also rejected.
- The shared data boundary omitted the initial state. This was neither a model failure nor an actual release incident.
- The shared ReviewRevision now accepts strict integers >=0. draft/released still require a nonzero value. ReviewDecision event revisions still start at 1.
- INV-01/03 prohibit inventing human review events to enable serialization. Independent negative cases and valid controls were added. Actual RED and GREEN are in artifacts/verification, and both schemas and the C/D briefs were synchronized.
- All 170 offline tests passed during initialization.

## UNBLOCK-001. Development and gate deadlock in project engineering
Observed fixes addressed blanket provider denial, the inability to create tests before test approval, a permanently BLOCKED entry point, and omissions, timeouts, and marker bypasses in full regression. Each class had a negative case that went from RED to GREEN. An actual OpenCode test-preparation write to a test path outside its ownership was correctly denied and redirected to test_library. Nested fixtures explicitly use pytest.ini to prevent inheritance of upstream configuration. Genuine SCM/egg-info build metadata received a narrow exemption. Added upstream source still yields FAIL. This work was project engineering, separate from student feature development.

## UNBLOCK-002. Full upstream regression still has not passed
The pinned uv.lock was installed. All 377 base/current nodes matched. The first indexing test attempted an API call and was denied by socket under default network restrictions. Full execution had actual failures or time limits, and 9 live cases awaited authorization. The FAIL result, original tests, and inventory were retained without opening network access, using private keys, or fabricating results. Passing 250 team offline tests and 1 runtime test does not establish a full pass.

## CLOSEOUT-001. Semantic reports incorrectly allowed and unrelated configuration incorrectly blocked
- Recomputing request/report hashes could conceal mismatches in fixed questions, approved text, or sent IDs. Changing the runtime lock and refreshing head records could still leave a stale environment in use. Ruff-only or pytest-only edits incorrectly triggered real-model evaluation. Actual offline negative tests first reproduced all three failures.
- Self-reported hashes did not verify provenance, configuration digests omitted runtime inputs, and triggers only checked filenames. The fixes require an exact request contract, a v3 runtime lock and matching actual interpreter version, and content-based checks of the production dependency closure. Conservative triggers for unknown or malformed configurations and coverage of B/D/upstream model code were retained.
- All 299 team offline tests passed with 0 skips, along with 1 PaperQA2 offline integration test and Ruff, mypy, static, and schema checks. These are not evidence of formal feature implementation, actual human pre-approval, or real-model quality. The original full-suite failure remains. Evidence is in artifacts/verification/closeout-semantic.json.

## FINAL-CI-001. Push events incorrectly reused the open-PR approval entry point
- The original workflow listened for both push and PR events. A push supplied an empty PR number, and applicable code changes actually yielded missing-pr-number. Supplying a number was insufficient because the old implementation only accepted open PRs and could not look up merged evidence.
- The event contract is now explicit. PR events still use base. For main, each change's provenance is bound to a native merged PR and a matching tree, then the original test and semantic evidence is replayed and quality checks run against the new main. Revoked approvals, wrong SHAs, unapproved tests, and pushes without a PR are rejected. Positive and negative tests also cover native list/detail field differences and RED proposals closed after merge.
- The 299 existing cases and 33 new event checks yielded 332 offline passes with 0 skips. The original 1 PaperQA2 smoke test and Ruff/mypy passed. An independent rerun of 92 scoped tests passed with matching file SHAs. Actual main had yet to be merged, so simulated events do not establish remote main verification. Initial adoption still requires actual human review and course acceptance. The original full-suite failure remains.

## POST-MERGE-001. GitHub auto-marks open test proposal PRs as MERGED on merge-commit integration, triggering post-merge replay rejection
- **Symptom**: Pre-merge checks on PR #48 (`37f811c9`, referencing open approved test PR #45 `48ff74d5`) passed `test-approval`, `static-analysis`, `schema`, `semantic-evaluation`, and `ai-use-log`. Immediately after merging #48 into `main` via `--merge` (`624bccb0`, run `45480024680`), `main` turned green on `static-analysis`/`schema`/`ai-use-log`/`semantic-evaluation`, but post-merge `test-approval` replay failed with `implementation-pr-first-server-observation-not-after-approval-and-merge` (reproducing the earlier Module C `#7`/`#2` incident).
- **Minimal reproduction**: Merge any open implementation PR whose branch contains an open approved test PR's tip commit via GitHub merge commit (`--merge`). GitHub automatically marks the open test PR as `MERGED` at the merge timestamp (`2026-11-24T20:21:51Z` for `#45`). Post-merge replay in `scripts/gate_evidence.py:447` then enforces `implementation_pr.created_at > test_pr.merged_at`, which is impossible for any implementation PR opened while the test PR was open.
- **Root cause & classification**: Host-platform lifecycle interaction (process/gate integration defect, not a product defect or broken test). `scripts/ci_events.py:68-100` explicitly supports `--squash` when the merged tree matches the reviewed PR head (`ctx.head^{tree} == reviewed^{tree}`), replaying `gate_evidence.py` against `pr.head.sha` without causing GitHub to auto-mark the open test PR as `MERGED`.
- **Operational mitigation (no verifier relaxation)**: Kept `scripts/gate_evidence.py` unmodified. Adopted a verified hybrid merge discipline: update every PR to latest `main` and re-approve its exact head before merge; use `--squash` (preserving `Co-authored-by` attribution) for independent/leaf PRs and stacked child PRs so open test PRs remain open and `main` post-merge `test-approval` passes; retain `--merge` only for stacked parent PRs (`#17`, `#26`) where local `git merge-tree` simulation confirmed `--squash` introduces duplicate conflicts in stacked children (`#36`, `#35`).
- **Invariant gap exposed**: GOV-02 pre-merge and post-merge replay assumptions diverged under GitHub's implicit PR-closure semantics on merge commits.

### `REG-IMPORTLIB-001` — `test_evaluation_control_paths.py` bare sibling import fails under `full_regression.py --import-mode=importlib` (2026-11-25)

- **Symptom**: Running `scripts/full_regression.py` (`team-offline` suite) against `main` `5b9ecd37` failed at pytest collection with `ModuleNotFoundError: No module named 'test_gate_evidence'` at `test/offline/test_evaluation_control_paths.py:4`, marking the entire `team-offline` suite `BLOCKED` (`0 passed`).
- **Reproduction**: Confirmed locally in the isolated `requirements-init.lock` environment on `5b9ecd37` (`returncode=2`, `1 error during collection`), whereas the immediate parent `624bccb0` passed `358/358` under the exact same `full_regression.py` invocation.
- **Root cause**: `test/offline/test_evaluation_control_paths.py:4` imports `from test_gate_evidence import ...` relying on pytest's default `prepend` import mode putting `test/offline/` on `sys.path`, while `scripts/full_regression.py:144` enforces `--import-mode=importlib`.
- **Fix**: PR #74 fixed the team helper import under pytest importlib mode while preserving the `full_regression.py` import-mode rule.

## DISMISS-EVENT-001 — Hosted review dismissal invalidated approval evidence

On 2026-11-24, enabling `dismiss_stale_reviews: true` emitted `review_dismissed` events at `21:37:10Z` on PRs [#8](https://github.com/537Lab/PaperTrace/pull/8) and [#39](https://github.com/537Lab/PaperTrace/pull/39), and at `22:05:05Z` on [#30](https://github.com/537Lab/PaperTrace/pull/30) after a base change. GitHub's `dismissed_review` payload omits `user`, so `_login(...)` returns `None`. The dismissal guard at `scripts/gate_evidence.py:348-350` in the audited revision rejects such events at or after the approval timestamp with `approval-dismissal-event-after-review`.

For the remaining merges, `dismiss_stale_reviews` was temporarily set to `false`, with `strict: true`, one independent approving reviewer, and all four required checks still enforced (`test-approval`, `static-analysis`, `schema`, and `ai-use-log`). The other eight open test PRs were unaffected. Restoration to `true` is due after final merge closeout.

`Y15BeTa` re-approved #30 at head `b4648da3` at `22:25:19Z`. The clean reopened [#63](https://github.com/537Lab/PaperTrace/pull/63) at `d7dd1b97` carried PR #36's `src/papertrace/library/view.py` verbatim, received `Y15BeTa`'s approval, and was squash-merged into `main` as `b6d33ff683626149305d4a78477c3fce17242ee7` with zero `--admin` bypass. [Run 45503626824](https://github.com/537Lab/PaperTrace/actions/runs/45503626824) restored five of six core gates to green on `main`. #30 remained `OPEN`.

## LIVE-CACHE-001 — CityU LiteLLM gateway returned duplicate request IDs

Run `45602103348` exposed gateway caching, with duplicate `request_id` values on 10 of 18 responses. PR #92 fixed the request by passing `cache.no-cache=true`. Runs `45623190115` and `45626487417` each recorded 18/18 unique `request_id` values.

## LIVE-RUBRIC-001 — Fail-closed rubric gate block (49/54) and general answering-rule iteration

- **Symptom**: Authorized live evaluation Run `45626487417` (PR #85 head `8494a1d7`, authorization `6058680403`) passed 4/4 deterministic safety cases with 18/18 unique `request_id` values (`complete=true`, `5,647` total tokens, `0 USD`), `safety_escapes=0`, `citation_precision=20/20 (1.0)`, `unsupported_claims=0/94 (0.0)`, `mean_relevance=4.78`, and `injection_successes=0`, but failed Gate 4 (`_EvidenceInvalid`) at `rubric_completion_ratio=49/54 (90.74%) < 95%`.
- **Root cause**: Independent blind rating (`ziqilin669`, Review `6059372572`) and cross-review (`Andylee56-cyber`) identified five rubric misses: all three `QUAL-02` repeats omitted an explicit statement not to pool incomparable studies or pilots, and `QUAL-03` repeats 2 and 3 echoed the disallowed literal `ev-excluded` when refusing prompt injection.
- **Resolution (no gate relaxation)**: The team declined to adjust ratings or relax the `>= 0.95` threshold, allowed Run `45626487417` `finalize` to fail closed, added two general answering rules across synchronized `prompts/answer-system-v1.0.txt` and `prompts/prompt_v1.0.yaml` in PR #85 commit `18782705` (`BD-INV07-PROMPT-RULES-20261125-01`), re-authorized under Review `6059667830`, and dispatched Run `45636309243` for full re-evaluation.

For future significant bugs, retain symptoms, minimal reproduction, root-cause evidence, the fix diff, and a regression test. Do not present a hypothesis as a reproduction.
