# D integration and final publication acceptance

## Evidence available on November 24, 2026

| Item | Evidence |
| --- | --- |
| D generation and attempt accounting | Draft PR #43, commit `c36ad0bffb5b7e7d0465e0b7309e14d2098c400d`. Approved tests retained from #42 `aa9283d1928299d0c50ae55272477cc52c593834`. |
| Offline model bridge | All 585 team offline cases passed across two interpreters on the same clean #43 snapshot. The initialization environment ran 582 and the locked runtime ran the three PaperQA2 bridge cases. One runtime smoke check passed. |
| App-to-E handoff | Pinned #41 renderer receives the actual D record and invokes the pinned #35 panel. The replay uses synthetic text, an injected UI, and fake answer models. |
| Save and reopen | The replay checks click-only persistence, history reopen, default JSON and Markdown exports, upstream error rejection, and byte-stable history on repeated save and navigation. |
| Stale output | Resetting the real C ledger blocks the old D draft. The prepared record retains its original review tokens and blocked status. |
| Failed model attempt | The actual B Gateway surfaces one observed fake answer-model attempt and the original cause to the D caller. Whether consumers can depend on the exception type remains a B public API decision. |

## Changes during the answer attempt

The offline replay drives two mutations from inside the fake answer model. It uses the verified A, B, C, D and E component snapshots and the #41 renderer. The pinned B Gateway observes one attempt in each case.

| Mutation | Observed behaviour | Public entrypoint acceptance |
| --- | --- | --- |
| C resets the only accepted evidence | D returns `STALE_REVIEW_DURING_GENERATION`. The draft has an empty body, sent set and citation set. Before and after tokens match the real ledger. | An upstream status reaches E and an invalid generation result cannot become a released record. |
| A imports a different byte version of the document | Generation returns a draft bound to the original snapshot. The D release check returns `SNAPSHOT_SCOPE_MISMATCH`. | Recheck the current A snapshot before handing off the result. Use the measured pending record and input error controls below. |

Both probes preserve the previously saved history. The second case identifies the current handoff boundary. The final writer still needs its own compare-and-commit check because the corpus or ledger can change after a successful preflight.

## Changes after generation and before Save

The same component snapshots ran two additional cases with real A and C state changes. The current app and E panel accepted an explicit Save of a previously prepared blocked record in both cases when the caller supplied no input error. The actual D release check returned `REVIEW_REVISION_STALE` after C reset and `SNAPSHOT_SCOPE_MISMATCH` after A reimport. The records archived by the control remained `blocked`.

The offline preflight prototype calls the existing D release check before handing a pending record to E. It removes a stale `pending_record` and supplies the existing `pending_input_error` input. E disabled Save and wrote zero records in both cases. A current draft with the sole reason `PUBLICATION_COMMIT_UNAVAILABLE` remained eligible for explicit archival as a blocked result. Existing errors took precedence. An injected input read failure also disabled Save and kept the original error text out of the UI. Previously saved history was byte stable.

This is a proposed app policy for **pending stale records**. The app and E owners can use the replay as a fixture for their contract review. The prototype executes outside the public runtime and has no atomic write guarantee. [Probe source](历史会话/20261124_D_Save_Handoff_Probe.py) · [Measured output and component blobs](历史会话/20261124_D_Save_Handoff_Probe_Result.json).

## Smallest remaining shared integration

Use one synthetic corpus and one question throughout. The application should call the existing A/C services and D generation port to build an E pending record at runtime. E renders it and saves a snapshot only on explicit user action. An upstream error disables save and the UI shows a neutral message. Verify the real app entrypoint in a clean environment and record the head used for every component.

The release decision currently stays `blocked / PUBLICATION_COMMIT_UNAVAILABLE`. A, C, E and the app owner need to select a shared compare-and-commit boundary before the positive release case can be implemented. The boundary must cover mutation of the live corpus and review ledger as well as the durable write. The app submits an immutable candidate bound to the snapshot ID, review revision and review digest. D retains the final decision. The historical record preserves the tokens used when it was written.

| Acceptance case for the subsequent test proposal | Observable outcome |
| --- | --- |
| Tokens and source identity still match inside the commit boundary | One durable record is written with the approved decision and exact bound tokens. Reopening returns that same record. |
| Snapshot or ledger mutates after preflight and before commit | Commit rejects the stale expectation. No released record is written. |
| Same revision but different digest or different question | Commit rejects the candidate. The active ledger is not overwritten. |
| Ledger or source read fails, or the durable write fails | D supplies a blocked result. No partial, released record becomes visible. |
| Repeated submit or rerender | History has one consistent record. Prior exports and record bytes remain stable. |
| Unknown citation or B `INVALID_SENT_EVIDENCE` | D blocks before committing. The invalid IDs remain internal diagnostics. |

The team must decide the consistency mechanism and affected owners before freezing test paths or shared interfaces. A process-local lock is only viable if every relevant mutation passes through the same process and uses that lock. Test the chosen mechanism with deterministic barriers rather than timing or sleeps.

## Other remaining acceptance

- Confirm ADR-001 scope for the blocked-only change in #32, obtain an independent review of #43, and decide how the existing B and D dependency commits will enter the common baseline.
- The pinned B/D bridge forwards a 9,000-token trigger, but the controlled probe saw unchanged evidence reach `aquery` at both 9,000 and 9,001. At 12,001 the bridge refused before `aquery`. The team still needs the approved compression strategy and the constraint reinjection check for INV-07.
- Adopt the approved #22 regression diagnostics contract with the CI owner. The 582/3 split uses the identical test inventory and no generated package metadata in the source snapshot. Keep the single runner result separate. That runner recorded four team offline failures and a passing runtime smoke. See the full evidence for the dependency and metadata causes and the bounded upstream sample. [Regression evidence](历史会话/20261124_PR43_Local_Full_Regression_Diagnostics.json).
- Run the fixed semantic evaluation only after the responsible team members authorize the provider, dataset and budget. Attach the resulting evidence to the actual reviewed head.

## Proposed INV-07 test cases

The verifier should capture serialized evidence and the actual final prompt after the selected compression strategy. Use the approved B model tokenizer boundary with a fake, deterministic token counter for the scenario matrix. Compare the prompt before and after compression and record invocations separately for compression and for generation.

| Input or event | Expected behaviour |
| --- | --- |
| 8,999 measured tokens | Send the authorized content if the current provider permits that input and output size. |
| Trigger at 9,000 and above | Compress or trim only approved evidence, preserve stable source identity and citation bindings, and reconstruct the prompt with trusted system and authorization constraints. Count the reconstructed final prompt again. |
| Unapproved evidence or injected text appears in compression output | Reject before the answer-model call. |
| Compression removes all allowed content, or the full prompt still exceeds the cap or model window | Refuse with zero answer-model calls, an empty sent set, and no automatic provider changes. |
| Model declares a smaller window than the project cap | Honour the smaller window with the answer token allowance included in the selected policy. |

The B and D owners need to agree on a deterministic trimming or compression boundary and whether any summarization would require a separately approved model call. The existing smoke cap case and accounting of answer-model attempts remain the controls.
