# PaperTrace | 10-minute demo

**Presenter** YU XXXX (D), CS5351 Group 7 · **Repository** 537Lab/PaperTrace  
Read the blockquotes. Timecodes are final-cut boundaries. Trim load and provider wait time, then hold on the indicated evidence. Narration is paced for approximately 140 words per minute.

| Final cut | Seconds | Criterion |
| --- | ---: | --- |
| 00:00–04:30 | 270 | Product demo, including 45 seconds of direct comparison |
| 04:30–07:00 | 150 | Original software engineering ideas |
| 07:00–10:00 | 180 | Traceability and agent governance |
| Total | 600 | |

## 00:00–00:45 (45s) | Vanilla PaperQA2 versus PaperTrace

**Screen.** Show the identical corpus and question. At 00:07 play the genuine upstream answer and citations, captioned “Vanilla PaperQA2 · c692d0df.” At 00:22 switch to the PaperTrace empty-review refusal. Hold both outcomes and the PaperTrace generation-attempt count together. Use commands A and B.

> Here is the same synthetic corpus and the same research question in two versions. On the left, vanilla PaperQA2 at our pinned baseline retrieves passages and produces a cited answer. On the right, PaperTrace uses PaperQA2 for retrieval and puts a human review step between finding a passage and allowing it into an answer request. Watch what happens when we ask before reviewing anything. PaperTrace stops with an explicit refusal, and the generation attempt count stays at zero. After I accept a passage, we can try the same question again and inspect which evidence was actually sent. A reader can follow the result back to a source version and to the decision that authorized its use.

## 00:45–01:40 (55s) | A imports, B retrieves

**Screen.** Select both synthetic files in Library. Run import and show per-file outcomes, snapshot ID and document versions. In Retrieval, submit the shared question and open the Alpha passage. Point at the source, version and line locator.

> I start in Module A with two synthetic text files. Each reports an observation for a different sample group. I explicitly select both for import. A records what happened to each file and gives the selected corpus a snapshot identifier. The document identifier tells us which source we are dealing with, and the content version tells us which bytes it contained. If the file changes, a later import can create a new version while the earlier snapshot still identifies the original material. Next I send the question to Module B. Its PaperQA2 adapter finds candidate passages, and PaperTrace checks that the evidence can be tied back to the admitted source version and a locator. Here is the passage about group Alpha. I can inspect the original line before making a review decision.

## 01:40–02:35 (55s) | C review and D zero-call refusal

**Screen.** Show revision zero and an empty approved set. Request an answer and show the observed generation-attempt delta. Return to Review, accept Alpha, enter “Directly states the Alpha observation” and submit. Leave Beta pending. Show the revision advance.

> Retrieval gives me candidates. Review gives me a separate decision to make. At revision zero, neither passage has been accepted. When I request an answer, D reads the review state for this question and this snapshot. The empty set stops the request before the generation port. The zero on screen is the observed count for this generation request. Earlier retrieval activity belongs to a different step. Now I inspect the line about group Alpha and accept it because it directly states the observation the question asks for. The other passage remains pending. Watch the review revision move forward when I submit my decision. The question and the snapshot stay the same, and the approved set changes by one item. The next answer request can proceed using that approved passage.

## 02:35–03:35 (60s) | D generation, release and accounting

**Screen.** Show CS5351/DeepSeek-V4-Flash, approved and sent IDs, then parsed citations and actual disposition. At 03:11 cut to a separate offline insert on PR #50, with duplicate sent IDs, RESULT_SHAPE_INVALID and one attempt retained. Show a separate absent or invalid accounting case labeled `outcome.accounting=None`. Use command C.

> On this authorized run, D sends the scoped request through B to CS5351 DeepSeek V4 Flash. The approved evidence bounds what we can send. The sent set records what the model actually received, and the citations have to resolve within that set. D also checks that the snapshot and review state are current when it evaluates the result. The screen shows the disposition for this run. Now look at a separate offline control. The gateway returns a malformed result with duplicate sent identifiers. D rejects the draft, while separately validated accounting can still record the one attempt. If that accounting is missing or invalid, the internal outcome can carry no accounting object. That field tells us the attempt metadata is unavailable or unusable. The earlier zero came from observing a request that stopped before generation.

## 03:35–04:30 (55s) | E history and redacted export

**Screen.** In Reports, show the package and actual disposition. Save if enabled, reopen the same entry, then preview the default JSON or Markdown export. Highlight matching snapshot and review identifiers. If the live package cannot be saved, show the separate A/App/E archive evidence with its original status.

> Module E gives the run a durable record. When saving is available, I save explicitly and reopen the entry from history. The record carries the snapshot, review revision, evidence scopes and disposition, so I can see the conditions under which the answer was evaluated. A later library change leaves that historical identity intact. The research record and the publication state answer different questions. A blocked outcome can remain useful as history when it meets the archive rules. Its blocked status stays visible when I reopen it. Here is the default export preview. It retains identifiers and source references for inspection and leaves original evidence excerpts out of the portable file. Exporting excerpts requires a separate disclosure decision. Another reviewer can inspect the record without relying on the current contents of my library.

## 04:30–05:25 (55s) | Deterministic authority and an append-only ledger

**Screen.** Show model assistance and human/code authority as two lanes. Highlight “Cited IDs within sent IDs within approved IDs.” Show accept and reset events with increasing revision, keeping the original event visible. Label any freshness animation as design.

> Our first engineering idea is to make evidence authority explicit and replayable. Retrieval and drafting are probabilistic assistance. The program computes authorization from human decisions and checks release with deterministic rules. A fluent draft and a well formatted citation have to pass the same checks as any other model output. The review ledger is append only. An acceptance, an exclusion, or a reset adds an event. A read-only projection gives D the resulting approved set, revision, and digest. A reset advances the review state while preserving the earlier decision in history. If someone changes that state while a draft is in flight, D can detect that the answer belongs to a stale review. This gives us a precise failure case to test and a record that explains why a candidate result was held.

## 05:25–06:15 (50s) | Test approval before implementation

**Screen.** Show PR #49, review 6033407385 and approved test commit 476fbae91d6d56988bdfd89c5c3004c49b05f44a. Open PR #50, implementation 8f0866675157b3e8fdce264ba3cd6e65e8e3892f, then show matching blob IDs and independent source review 6037341203. Use command D.

> We apply a similar idea to the development process. The student approves the plan, and a different student reviews the test proposal before implementation starts. Here, pull request forty-nine records approval on a specific test commit. Pull request fifty cites that proposal. We compare the Git blobs for the approved files with the blobs carried into the implementation, so an approval still has a precise meaning after more commits are added. A timestamp establishes the order of review and implementation, and the Git object IDs establish which bytes were reviewed. The later source review is a separate decision on the implementation commit. This gives reviewers a way to detect a changed assertion or fixture after implementation begins.

## 06:15–07:00 (45s) | Dual-environment verification

**Screen.** Two lanes from command E. Highlight the socket-disabled offline suite and the locked upstream runtime smoke with local model doubles. Place separately authorized provider execution and formal evaluation under their own labels.

> Another engineering choice was to separate the lightweight offline environment from the locked PaperQA2 runtime. The offline suite uses fixtures and test doubles, with sockets disabled, so a policy test can fail without needing a provider account. The separate runtime smoke executes real PaperQA2 document ingestion, retrieval and prompt assembly with local model doubles. Its connection counter and prompt checks show what the run exercised. That catches integration failures while keeping provider behavior out of the test. Live provider use has its own approved data, model, and call budget. The formal evaluation needs a locked target, captured responses, and independent scoring. The environments give each result a specific meaning.

## 07:00–07:55 (55s) | Requirement to ADR to code to test

**Screen.** Use command F. Highlight FR-A-01 and its matrix row, ADR-001 source ownership, CorpusService, then the same-path changed-bytes test. Show the actual test result and revision.

> I will follow one requirement through the repository. F R A zero one gives the library an observable import contract. The trace matrix gives us the route into the module and its tests. Architecture decision one places selection and versioned snapshots in Module A. In the source, Corpus Service manages the import and the stored identity of the selected bytes. Now open the test for changing bytes at the same path. It exercises the difference between a stable document identifier and a changed content version. That is a behavior we can actually ask the runner to check. The test result belongs to the named revision on screen. If a later change breaks the version rule, a reviewer can follow the failing assertion back through the service and architecture decision to the requirement it protects.

## 07:55–08:45 (50s) | Human supervision of OpenCode

**Screen.** Show the redacted English transcript and session ses_dfdf508c5ffeuPGqImqbRjD3hJ. Zoom on the denied directory read, recovery instruction and later verification feedback. Match the session and approved test head on PR #17.

> This is Liu Yuewei's recorded OpenCode session for building Module A's Corpus Service from scratch. The supervising student first limited the agent to a small library initialization change. The transcript shows a directory read denied by the permission guard. The agent stopped, and the student gave a narrower recovery instruction to read specific allowed files. After checking the initial change, the student authorized the bounded source work. Later, the supervisor supplied a concrete replacement and restart case and reported a type-check issue. The agent then made a targeted correction. The session and its tool events show the interventions, and the GitHub records separately identify the test proposal and implementation under review. Together they let us inspect what the agent did and who controlled the next step.

## 08:45–10:00 (75s) | CI and native branch protection

**Screen.** 08:45 show PR #12 run 44969508670 and the failed job. 09:00 show PR #59 pre-approval run 45448627963, then the later source review. 09:19 show main protection readback and PR #17 at e69244bc, with mergeStateStatus=BLOCKED and reviewDecision=REVIEW_REQUIRED. 09:49 show the scope card and hold through 10:00. Card text: “Synthetic corpus · Captured product scope shown on each clip · Formal semantic evaluation and final combined verification pending.” Use command G. If present-day status differs, display the dated historical capture.

> Here is the enforcement evidence. This Actions run on pull request twelve is a historical failed check. Pull request fifty-nine gives us another point in the timeline. This is the run from before its independent source approval, so the gate result belongs to that point in time. The later review has its own timestamp and commit. Now look at the host-level control on main. GitHub's branch protection readback shows strict required checks, one approving review, and dismissal of stale approvals. On pull request seventeen, syncing head e six nine two four four b c triggered that policy. GitHub reported blocked, with review required. The captured status also says the branch was mergeable in Git's conflict check. The review requirement stopped the normal merge path. Four checks were required in this protection snapshot. The workflow also defines semantic evaluation and regression, which have their own evidence and completion status. The product footage shows the observed run or component checks labeled on screen. The formal eighteen-call evaluation and final combined verification are separate acceptance work. Thank you.

## Capture commands and rehearsal

### A. Vanilla baseline and shared input

From a real 537Lab/PaperTrace Git checkout, prepare a detached baseline and a disposable fixture folder. Use a compatible upstream environment with the vanilla CLI installed. Keep the baseline environment and request configuration separate from the PaperTrace candidate. Run the provider-backed baseline only within the team's approved capture budget. Configure model access privately, then record just the question, answer and citations.

```sh
git worktree add --detach ../paperqa2-demo-baseline c692d0dfeac4a0296599f7fe21a253a58b7ac12a
cd ../paperqa2-demo-baseline
git rev-parse --short HEAD
mkdir -p demo-corpus
printf '%s\n' 'Group Alpha recorded eight samples in the synthetic observation.' > demo-corpus/alpha.txt
printf '%s\n' 'Group Beta recorded five samples in the synthetic observation.' > demo-corpus/beta.txt
cd demo-corpus
PYTHONPATH=../src pqa ask 'How many samples did group Alpha record?'
```

Point the baseline configuration at these two files only. If the chosen upstream loader requires a different supported representation, use the same source representation and content in both captures after rehearsal. Keep the version, supported input format and observed output on screen. Use a previously captured genuine baseline run if the live baseline is unavailable.

### B. PaperTrace recording sequence

From the team-approved cumulative 537Lab/PaperTrace checkout, check the displayed head and launch the documented loopback UI. Stage copies of the two synthetic files in the candidate's permitted input area. The environment and runner must already be authorized for the named provider and model.

```sh
git rev-parse --short HEAD
PYTHONPATH=src .venv/bin/python -m streamlit run src/papertrace/app.py --server.address 127.0.0.1
```

Open the loopback app at `http://127.0.0.1:8501`. Follow the storyboard in this order:

1. Library → select Alpha and Beta → import → show snapshot and receipts.
2. Retrieval → enter “How many samples did group Alpha record?” → inspect Alpha's locator.
3. Review → confirm revision zero → Answer → request generation → capture refusal and observed zero generation attempts.
4. Review → select Alpha → accept → enter the reason → submit → show the new revision. Keep Beta pending.
5. Answer → request generation → capture model, approved/sent/cited IDs and observed disposition.
6. Reports → save only if enabled → reopen → preview default export → display its actual disposition.

Rehearse the complete sequence before recording. The documented launcher starts the shared shell. PR #41's shell requires configured ports, and its recorded A/App/E checks leave B/C/D business wiring open at that revision. Confirm the team's actual cumulative port wiring, observable attempt counter, live authorization, archive behavior and locked commit before using live narration. Record the terminal and UI at matching revisions. If the UI lacks a verified attempt display, insert the separately labeled offline counter capture. Avoid using an absent accounting object as a counter.

**Timed component cut when integration or live authorization is unavailable.** Keep the same edit points. Use the genuine upstream capture, the PR #17 actual PaperQA2 retrieval smoke with local model doubles, C/D offline refusal evidence and the PR #41 A/App/E archive evidence. Caption each insert with its scope and revision. Replace the opening narration sentence at 02:35 with “The approved live target is CS5351 DeepSeek V4 Flash. Here, an offline generation control shows the request boundary and the observed disposition.” If the 00:22 refusal is also an offline insert, caption it “PaperTrace offline refusal control.” For 03:35, identify the separately archived blocked record on screen. End with “This cut used real upstream code and separately scoped PaperTrace component evidence. Combined live acceptance remains pending.” Use evidence viewers can inspect. If a genuine upstream answer is unavailable, show the vanilla command and source path with “Behavior pending capture” and reserve the completed comparison for a verified upstream run.

### C. Reproduce the offline accounting insert

Use the exact PR #50 implementation checkout in the locked test environment. Locate the accounting test through the approved test commit, then run the matching file with the repo configuration.

```sh
git rev-parse --short HEAD
git show --format= --name-only 476fbae91d6d56988bdfd89c5c3004c49b05f44a -- test/offline
git grep -l 'RESULT_SHAPE_INVALID' -- test/offline
.venv/bin/python -m pytest -c papertrace.pytest.ini test/offline -vv -k 'duplicate_sent or (accounting and malformed)'
```

Record the relevant assertion beside the actual test result. Show validated attempt count one and the absent accounting case as distinct observations. Use the #50 exact-head source review for an independent reference.

### D. Show the approved Git objects

```sh
git ls-tree -r 476fbae91d6d56988bdfd89c5c3004c49b05f44a -- test/offline
git ls-tree -r 8f0866675157b3e8fdce264ba3cd6e65e8e3892f -- test/offline
git diff --exit-code 476fbae91d6d56988bdfd89c5c3004c49b05f44a 8f0866675157b3e8fdce264ba3cd6e65e8e3892f -- test
```

Crop both listings to the same approved test file and highlight its matching blob hash. Use the two GitHub review records for chronology and identity.

### E. Capture isolated verification

Run from the team checkout with its two locked environments prepared. Use a clean credential-free recording session. Capture summaries rather than raw runtime JSON or full prompts.

```sh
.venv/bin/python -m pytest -c papertrace.pytest.ini test/offline
.venv-runtime/bin/python -m pytest -c papertrace.pytest.ini test/integration/test_paperqa_smoke.py -q
```

If the runtime environment is provisioned under another directory, use its approved Python executable off camera and display the environment label and test target only. Keep applicable offline or runtime failures visible.

### F. Capture the trace chain

Use the real Module A implementation checkout with its reviewed tests.

```sh
git rev-parse --short HEAD
rg -n -A 8 'id: FR-A-01' docs/req/requirements.yaml
rg -n 'FR-A-01|T-A-01' docs/architecture/trace-matrix.md
rg -n 'immutable snapshots|source|Module A' docs/architecture/adr/001-architecture.md
rg -n 'class CorpusService|def import' src/papertrace/library/service.py
rg -n -A 12 'def test_same_path_changed_bytes_keeps_id_changes_version' test/offline/test_library.py
.venv/bin/python -m pytest -c papertrace.pytest.ini test/offline/test_library.py::test_same_path_changed_bytes_keeps_id_changes_version -q
```

### G. Capture hosted evidence read-only

Run these from a pre-authenticated terminal with a neutral prompt. Open the exact run URLs and expand the failed job once the run, PR and head have been checked. Use the approved redacted evidence JSON files from the staging directory if the live protection readback requires additional access or the PR head has since changed.

```sh
gh run view 44969508670 -R 537Lab/PaperTrace --json databaseId,headSha,conclusion,jobs,url
gh run view 45448627963 -R 537Lab/PaperTrace --json databaseId,headSha,conclusion,jobs,url
gh pr view 59 -R 537Lab/PaperTrace --json headRefOid,reviews --jq '{headRefOid, approvals: [.reviews[] | select(.state == "APPROVED") | {submittedAt, commit}]}'
gh api repos/537Lab/PaperTrace/branches/main/protection --jq '{strict: .required_status_checks.strict, checks: .required_status_checks.contexts, requiredReviews: .required_pull_request_reviews.required_approving_review_count, dismissStale: .required_pull_request_reviews.dismiss_stale_reviews, enforceAdmins: .enforce_admins.enabled}'
gh pr view 17 -R 537Lab/PaperTrace --json number,headRefOid,mergeable,mergeStateStatus,reviewDecision
```

From the staging directory, the captured state can be displayed with:

```sh
jq '{strict: .required_status_checks.strict, checks: .required_status_checks.contexts, requiredReviews: .required_pull_request_reviews.required_approving_review_count, dismissStale: .required_pull_request_reviews.dismiss_stale_reviews}' evidence/main_branch_protection_readback_20261125.json
jq '{number,headRefOid,mergeable,mergeStateStatus,reviewDecision}' evidence/pr17_blocked_by_branch_protection_20261125.json
```

The captured required checks are test-approval, static-analysis, schema and ai-use-log. The capture shows ordinary merge enforcement with administrator enforcement disabled. The supplied historical Actions run IDs could not be independently opened during script preparation. Verify their PR associations, failing job names and timestamps before recording. If access fails, use a teammate's redacted capture of those exact runs and label it with the run ID. Keep the wording confined to the fields viewers can see.

## Pre-recording secret-redaction checklist

- [ ] Capture a single clean app window, browser tab, or terminal pane. Use a neutral terminal prompt and hide shell history, status bars, tabs, notifications, account menus and file pickers that expose personal information or absolute local paths.
- [ ] Provision credentials off camera through the approved runtime. Disable command tracing. Keep environment files, environment dumps, tokens, authentication headers, request debug logs, raw provider receipts and unredacted OpenCode exports out of the capture.
- [ ] Use only the synthetic corpus, a disposable review ledger and a synthetic reviewer label. Preview archival output before opening it on screen. Check both metadata and nested fields for sensitive details and local paths.
- [ ] Crop GitHub footage to the public PR, commit, review state and check outcome. Read logs privately first. Use the English redacted transcript and English captions for the demo.
- [ ] Scrub every cut, overlay, terminal scrollback and subtitle before export. Verify scope labels, both attempt-count cases, exact SHAs, and a final duration of 10:00.

## Evidence tabs

- [Instructor announcement 646809](https://canvas.cityu.edu.hk/courses/70607/discussion_topics/646809)
- [Pinned baseline](https://github.com/537Lab/PaperTrace/commit/c692d0dfeac4a0296599f7fe21a253a58b7ac12a)
- [PR #17, Module A and upstream retrieval smoke](https://github.com/537Lab/PaperTrace/pull/17)
- [PR #41, shared entry point and A/App/E evidence](https://github.com/537Lab/PaperTrace/pull/41)
- [PR #49, accounting test approval](https://github.com/537Lab/PaperTrace/pull/49#pullrequestreview-6033407385)
- [PR #50, accounting implementation and review](https://github.com/537Lab/PaperTrace/pull/50#pullrequestreview-6037341203)
- [PR #12, historical Actions run](https://github.com/537Lab/PaperTrace/actions/runs/44969508670)
- [PR #59, pre-approval Actions run](https://github.com/537Lab/PaperTrace/actions/runs/45448627963)
- [PR #59, subsequent review](https://github.com/537Lab/PaperTrace/pull/59)
