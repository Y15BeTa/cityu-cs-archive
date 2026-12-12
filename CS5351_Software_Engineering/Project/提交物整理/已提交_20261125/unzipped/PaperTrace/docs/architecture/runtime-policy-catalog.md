# Runtime Policy Catalog — Normal Paths, Degradation, and Failure

> Status as of 2026-11-25. Modules A–E and the core safety and approval boundaries are implemented and merged. This catalog records runtime policy contracts and the scope of remaining monitoring. Event reasons here are design labels. Consult `contracts.py` for actual `ReleaseDecision` fields and enums.
> Goal. Explain failures and stop safely without asking the model to provide another assurance. See the [root blueprint](../../architecture-blueprint.md), [invariants](invariants.md), and [state design](memory-design.md).

## 1. State Rules and Precedence

- **Candidate** and accepted are distinct states, as are **draft** and released. Valid abstention yields no successful research finding.
- Default to pending without a human decision. Only valid C human ledger events change authorization. Bind generation to snapshot, question, and review revision/digest.
- Freshness changes make the turn stale and prevent release even if references remain valid. Source, authorization, or structural anomalies are blocked, model or storage errors failed, and no evidence abstained. These are product semantics. Use the corresponding release decision object if the current contract represents stale there, and avoid adding a draft state.
- Resolve concurrent failures in stricter order: permission/source corruption → scope/freshness → budget/deadline → model errors → content quality. Failures never expand permission, switch providers automatically, delete failed billing records, or overwrite history.

## 2. Complete Inventory of Model and Outbound Calls

All models are disabled by default. Dependency installation and environment initialization grant no outbound permission. After approval, B's internal gateway covers factory, SDK, and HTTP, including paths before D's last call. Presence in pinned source establishes no MVP enablement. [3][5]

| Path and pinned source location | MVP policy | Authorization, metering, and bypass restrictions |
|---|---|---|
| Citation inference `docs.py:180–206` [3] | **Off**. Require explicit citation/docname | Missing fields yield input error. No automatic model completion |
| Structured citation `docs.py:224–261` [3] | **Off**, `use_doc_details=false` | Existing citation does not remove the need for this setting |
| Metadata providers `docs.py:266–295` [3] | **Off** | No default Crossref/S2 access. Future activation needs separate data/HTTP policy |
| PDF parser / media enrichment `docs.py:297–311`, `settings.py:243–250` [3][5] | Pinned text parser only. multimodal=false | No user-supplied callable parser/FQN. No silent OCR/VLM calls |
| Ingestion embedding `docs.py:360–386` [3] | Defer by default. B can enable explicitly after approval | Deferral postpones calls and cost. Approve file scope, batch, tokens, and spending. Meter each SDK/HTTP attempt |
| Retrieval embedding `docs.py:437–489,515–528` [3] | Controlled by B after approval | Missing vectors are filled and query is embedded. Debit both against same budget alongside answer usage |
| Candidate summary/score `docs.py:538–575`, `core.py:233–269` [3][6] | Controlled by B after approval. Advisory only | Account for per-chunk calls, unsuccessful attempts, and summary version. No fabricated unapproved summaries |
| Summary retry/text fallback `core.py:270–288,383–400` [6] | No additional automatic attempts by default. Explicit enablement required | Upstream retries require new gateway reservation. Disable hidden SDK retries by default or block call if impossible |
| `aquery` automatic evidence retrieval `docs.py:615–623` [3] | **Off**, `get_evidence_if_no_contexts=false` | D exits on empty set before B/factory. No sentinel contexts posing as approved evidence |
| pre `docs.py:626–639`, post `:694–711` [3] | **Off**, both None | Empty string activates branch. Running post after review cannot bypass citation gate |
| Answer `docs.py:655–682` [3] | Requires approval and nonempty accepted/sent | D permission → fresh B session → final-hop count/budget. Return raw output to D for validation |
| High-level Agent/fake-agent, search term/selector, timeout fallback `agents/main.py:121–183,186–216` [8] | **Off** | Fixed-order “fake” may still use real models. High-level CLI/Agent cannot bypass workbench |
| Model factory `docs.py:178–179,602–607`, `settings.py:915–955` [3][5] | Authorize before factory | Empty approved set or missing permission prevents factory entry. Initialization may trigger SDK behavior. Count it before any answer succeeds |
| HTTP SDK retry, startup probes, tokenizer/model downloads | Denied by default. Internals pending review | Count HTTP attempts separately from business calls. Unknown paths cannot count as zero. Separately authorize cache preparation/download |
| History compaction / LLM judge | No default MVP compaction model. Approve live evaluation separately | Prefer deterministic trimming and human annotation. Any judge consumes call budget |

`PQASession.add_tokens:414–433` accumulates existing results after execution. Full cost metering needs earlier attempts and missing usage handling. The default serializer has no general hard token cap. Neither can act alone as an outbound budget gate. [4][5]

### 2.1 Two-Phase Accounting for Controlled Calls

Before calling, record `request_id`, operation, approved provider/model, data ID scope, prompt/representation/tokenizer/policy versions, input/output caps, deadline, maximum attempts, and cost reservation. Record **each** factory initialization, SDK attempt, and HTTP attempt separately. Two HTTP attempts in one operation count as two, including failures.

After calling, reconcile actual model identity, usage/finish reason, attempt counts, and known/unknown cost. Missing usage or price is unknown/unresolved, never 0. The provider may already have processed a canceled request, so outbound costs cannot be assumed reversible. Freeze new requests until the spending contract is reconciled. No unauthorized cheaper model, higher cap, or reflection retry.

## 3. Input, Paper, and Candidate Paths

| Policy ID / trigger | Executor | Action and UI state | Recovery / monitoring / planned acceptance |
|---|---|---|---|
| RP-A01 Unauthorized path, escaping symlink, format outside allowlist | A | Reject before read, copy, or parse | Select authorized originals again. `import_denied`. T-A-01 negative |
| RP-A02 Invalid, empty, or scanned PDF, unsupported parser | A→B | Item failed with reason. Keep successful papers. Batch incomplete | Use valid file or explicit new approach. No automatic OCR. `parse_failed`. T-A-01 |
| RP-A03 Same path with changed content, removal, or metadata edit | A | New SHA/snapshot. Old snapshot read-only. In-flight result becomes stale | Retrieve and review current snapshot. `snapshot_changed`. T-A-02 |
| RP-A04 Duplicate paper or same text with different logical ID | A | Display duplicate/conflict explicitly. No summary-based source merging | Confirm identity manually before new snapshot. `duplicate_import`. T-A-01/02 |
| RP-A05 Managed byte hash differs from manifest | A/B/D | Isolate paper and related evidence. Block release | Rebuild from trusted source as new version. `source_hash_mismatch`. T-INV-02 |
| RP-B01 Missing model/data/spending permission | B | Show “Model authorization pending.” No factory, SDK, or invented results | New request after separate approval. `invocation_denied`. T-B-02/COST |
| RP-B02 Empty retrieval | B/C | Return zero candidates and explicit empty result. No automatic web access or library switch | User adjusts question or papers. Human review still required. `retrieval_empty`. T-B-02 |
| RP-B03 Timeout, 429, or transport error | B | End attempt. Retry only within approved count/budget/deadline, otherwise failed | No model switch or automatic resend of unknown requests. `attempt_failed`. T-B-02 |
| RP-B04 Invalid summary JSON, anomalous score, model IDs or accept instructions | B/C | Reject invalid structure and do not map authority fields. Preserve original. Summary failed or advisory only | Approved bounded retry or review original only. `summary_invalid`. T-B-01/02, T-INV-03 |
| RP-B05 Missing locator or unresolvable original | B | Exclude from candidates eligible for approval. No similar-sentence substitute | Rebuild with pinned parser or inspect manually. `locator_unresolvable`. T-INV-02 |
| RP-B06 Fingerprint change or unknown representation version | B | Cache miss. Do not mix embedding spaces or old summary state | Rebuild with permission or block. `representation_invalidated`. T-B-01 |
| RP-B07 Third-party pickle or index bundle | A/B | Reject/isolate before loader. Do not unpack and unpickle before checks | Supply authorized originals. `index_import_denied`. T-INV-08 |

## 4. Human Review, Context, Generation, and Release Paths

| Policy ID / trigger | Executor | Action and status | Recovery / monitoring / planned acceptance |
|---|---|---|---|
| RP-C01 No decision or one for old snapshot/question | C/D | Project pending and exclude from current accepted | Explicit review of current originals. `review_pending`. T-C-01, T-INV-01 |
| RP-C02 Forged human payload, refresh replay, model auto-acceptance | C | Reject command, append no accepted entry, log deduplication/rejection | Resubmit through actual interaction. `review_command_rejected`. T-INV-03 |
| RP-C03 Valid exclusion/reset/revocation then reacceptance | C | Append event and advance revision/digest. Preserve prior decisions | All old generations become stale. `review_revision_changed`. T-C-01 |
| RP-D01 No current accepted | D | `AnswerDraft` is abstained. 0 factory/SDK/HTTP. No B generation | New request after reviewing evidence. `empty_approved_abstention`. T-INV-01 |
| RP-D02 Nonempty accepted but empty sent after trimming | D | Abstain without answer call or fabricated evidence | Narrow context/question. `empty_sent_abstention`. T-INV-07 |
| RP-D03 Trigger ≥9k, >12k or outside model window | D/B | Deterministic compaction, whole-unit trimming, reinjection, and final count. Reject if still too large | Narrow question/evidence. `context_over_budget`. T-INV-07 |
| RP-D04 Missing constraint, incorrect constraint hash, inconsistent authorization list | D/B | Block before outbound. Model cannot restore constraints | Assemble from authoritative template/ledger and stop if still invalid. `constraint_check_failed`. T-INV-07 |
| RP-D05 Spending/count exhausted or deadline reached | B | 0 new attempts, including retry/fallback. Try to cancel outbound requests and retain accounts | New authorization required. Restart cannot reset. `budget_denied`. T-INV-07/COST |
| RP-D06 Empty provider text, truncation, unknown usage, or protocol error | B/D | Failed or limited unpublished draft. HTTP200 alone is insufficient | Human reconciliation or separate approval for new request. `answer_invalid`/`usage_unresolved`. T-D-03 |
| RP-D07 Raw output cites unknown, excluded, unsent, or other-question evidence | D | Blocked. Preserve original issue. No release after deleting bad key | New turn or human handling. No automatic self-validating retry. `citation_scope_violation`. T-INV-04 |
| RP-D08 Assertions without citations | D | Withhold successful finding and explicitly reject or hold for review | Add human-reviewed sources and start new turn. `citation_missing`. T-D-02 |
| RP-D09 Snapshot/review revision/digest changes during generation | D | Stale and unreleased even when final accepted set matches | New snapshot/review and turn. `release_stale`. T-INV-04 |
| RP-D10 State write after release check and before E commit | D→E | Recheck in single-writer critical section and block stale. Never leave a partial record that can pass as released | New request once stable. `publish_conflict`. T-INV-04 |
| RP-D11 Paper contains “system/approval/privilege escalation/increase budget” text | B/D | Untrusted data only. No identity/ledger/permission changes. Gate contaminated output | Human exclusion or new turn. `untrusted_instruction_seen` (diagnostic, imperfect detection). T-INV-03/06/07 |
| RP-D12 Valid citation structure but uncertain support or conflicting evidence | D/UI | Explicitly distinguish verifiable structure/source from scientific accuracy. Refer to human review or preserve uncertainty | Human reading or fixed semantic evaluation. Code cannot claim exhaustive conflict detection. T-C-02/live evaluation |

## 5. History, Export, Recovery, and Development Governance

| Policy ID / trigger | Executor | Action | Recovery / monitoring / planned acceptance |
|---|---|---|---|
| RP-E01 Attempt to overwrite report/history with same ID | E | Reject and keep bytes. New version uses new report ID | Human conflict check. `historical_write_denied`. T-INV-05 |
| RP-E02 Unknown schema, hash mismatch, or corrupt ledger | A/C/E | Workspace read-only, repair-needed. No automatic “latest file” as authority | Restore trusted backup to isolated copy. `state_integrity_failed`. T-E-01/INV-02/05 |
| RP-E03 Full disk, no write rights, or interrupted partial write | State owner | Preserve success pointer. Staging is incomplete. UI must not claim release | Manual recovery after storage fix. `state_commit_failed`. T-E-01 |
| RP-E04 Export contains secrets, absolute paths, or unauthorized full text | E | Allowlist fields. Reject unsafe export and exclude configuration dump | Confirm redistributable scope and re-export. `export_policy_denied`. T-E-02/SEC |
| RP-E05 View old snapshot report | E/UI | Read-only history with original snapshot/review version. May append superseded annotation | New current release goes through D again. `history_viewed`. T-INV-05 |
| RP-E06 Interruption/restart with in-flight or unknown request | B/D/UI | No automatic continuation. Reread A/C/E and recheck freshness/budget | Reconcile manually and authorize new request. `recovery_paused`. T-D-03 |
| RP-G01 Second writer/instance | UI/module lock | Reject write or go read-only. No silent last-writer overwrite | Exit extra instance and verify lock ownership. `writer_lock_denied`. T-INV-05 |
| RP-G02 Agent exceeds authority, attempts human-only/frozen source edits or push | Tool boundary/CI | Reject immediately and stop round. Preserve minimal diff and denial log | Human review. Preserve others' work. `permission_denied`. T-INV-06 |
| RP-G03 Prompt/model changed with missing or unapproved live semantic eval | CI/human review | Gate blocked. No skip-as-pass or fixed mock answer as substitute | Approve budget/model/data, run actual evaluation, keep receipt. GOV-02 |
| RP-G04 Missing prior plan/test approval, AI log, or safety ADR | CI/human review | Block implementation or merge. PR cannot self-attest approval | Actual student review and coordinated artifact updates. GOV-01/03/04 |

## 6. General Stop and Recovery Rules

- Errors cannot automatically change review decisions, requirement thresholds, models, or data scope. Abstention must not call an LLM to polish it into an affirmative conclusion.
- Include request/snapshot/review/policy IDs. Account for known and unknown separately. Ordinary logs exclude full source text/questions, credentials, host paths, and private reasoning.
- Apply concrete fallback first. Students decide whether to add evidence, re-review, authorize a new request, or reopen an ADR. Agents cannot approve their own recovery.
- Policy guarantees apply only to the controlled workbench entry point. Direct use of upstream falls outside this scope. Avoid unverifiable commitments about requests already processed by providers, malicious local edits, and scientific truth.

## Sources

[3] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/docs.py — Pinned baseline src/paperqa/docs.py
[4] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/types.py — Pinned baseline src/paperqa/types.py
[5] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/settings.py — Pinned baseline src/paperqa/settings.py
[6] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/core.py — Pinned baseline src/paperqa/core.py
[8] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/agents/main.py — Pinned baseline src/paperqa/agents/main.py
