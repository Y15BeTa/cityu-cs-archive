# PaperTrace: Evidence Authority in an Agent-Assisted Research Workbench

**City University of Hong Kong · CS5351 Software Engineering · D6 process report**

**Evidence scope.** The final repository revision is main commit `15d907b7a4fab3d562c66f5fe0cf7051748431f2` (`15d907b7`), where PR #85 (`c5cf4e84`, post-merge replay [Run `45643439717`](https://github.com/537Lab/PaperTrace/actions/runs/45643439717) 5/5 green) and PR #94 (`15d907b7`, 27/27 requirements backed by dated evidence under active 5/6 branch protection) were squash-merged with zero `--admin` bypass. The report identifies the exact targets of earlier evidence.

## 1. Team composition and relative contributions

Table 1. Team composition, Sprint hours, and confirmed relative contributions.

|Student ID|Student name|Module and GitHub account|Sprint 1|Sprint 2|Sprint 3|Total|Confirmed coefficient|
|---|---|---|---|---|---|---|---:|
|60506820|Liu Yuewei|A, 537Lab|16 h|38 h|26 h|80 h (self-reported)|1.0|
|60558877|Li Yafei|B, ldk13856478627-cell|14 h|10 h|18 h|42 h|1.0|
|60280297|LI Yuxuan|C, Andylee56-cyber|8.0 h|9.0 h|10.5 h|27.5 h|1.0|
|XXXX|YU XXXX|D, Y15BeTa|10 h|43 h|20 h|73 h|1.0|
|60195853|Lin Ziqi|E, ziqilin669|—|—|—|~40 h (self-reported total)|1.0|

Team total: ~262.5 h across all five members (A–D per-Sprint totals plus E's self-reported total).

Table 1 records the five confirmed coefficients, which total 5.0 and average 1.0. They reflect ownership, difficulty, verification, review, integration and coordination.

- Liu Yuewei coordinated the project and shared integration and supervised document admission, controlled reads, and immutable corpus snapshots (see [#17](https://github.com/537Lab/PaperTrace/pull/17), [#63](https://github.com/537Lab/PaperTrace/pull/63), [#64](https://github.com/537Lab/PaperTrace/pull/64)).
- Li Yafei established the retrieval gateway and PaperQA2 adapter and verified the TXT readiness receipt, structured answer request, and provider capture and replay (see candidates [#59](https://github.com/537Lab/PaperTrace/pull/59), [#60](https://github.com/537Lab/PaperTrace/pull/60) and merged [#70](https://github.com/537Lab/PaperTrace/pull/70)).
- LI Yuxuan supervised the append-only human review ledger and tested stale revisions, evidence authorization, and replay behavior (see [#11](https://github.com/537Lab/PaperTrace/pull/11)).
- YU XXXX led the reviewed-evidence and release gates, specified attempt-accounting tests, and verified the standalone answer panel with Streamlit AppTest (see [#50](https://github.com/537Lab/PaperTrace/pull/50), [#72](https://github.com/537Lab/PaperTrace/pull/72), [#75](https://github.com/537Lab/PaperTrace/pull/75), [#80](https://github.com/537Lab/PaperTrace/pull/80), [#83](https://github.com/537Lab/PaperTrace/pull/83)).
- Lin Ziqi supervised research-history persistence and controlled export and verified the D-to-E save, reopen, and export paths (see candidates [#26](https://github.com/537Lab/PaperTrace/pull/26), [#31](https://github.com/537Lab/PaperTrace/pull/31) and merged [#65](https://github.com/537Lab/PaperTrace/pull/65), [#66](https://github.com/537Lab/PaperTrace/pull/66)).

## 2. Executive summary and architectural mission

PaperQA2 provides ingestion, retrieval, contextual question answering and citation formatting. PaperTrace adds explicit source authorization and a record that survives library or review changes. Relevance ranks candidates, human consent authorizes use, and release checks catch references to unsent passages and detect stale review decisions.

A versions selected sources, B retrieves provenance-checked candidates and separates advisory summaries, C appends human decisions, D checks release against the review projection and actual sent evidence, and E owns history and export policy. The shared application entry point (`src/papertrace/app.py`) wires Modules A and E and exposes explicit injection ports for B, C and D. Module D's panel (`src/papertrace/answer/view.py`, PR #72) remains a standalone entry point. Automatic D-to-E persistence and cross-module transaction locking remain outside the default entry point.

A byte-level frozen-tree check protects readable upstream code. B owns direct PaperQA2 access. D tests authority policy with injected providers and submits scoped requests only when configured and authorized. Release checks treat raw output as untrusted, allowing wiring and policy tests before live authorization.

The question, snapshot, review revision and digest, approved and sent sets, parsed citations and release disposition establish the historical audit record. Later removals or review resets can change current validity while leaving that record readable. External disclosure of original excerpts requires separate authorization. The release checks establish which evidence was authorized, transmitted and cited for the recorded question. Researchers must still assess whether the cited passages support the answer and how their findings should be interpreted. A historical record can therefore support an audit after a source is removed, while any separate request to disclose that source remains subject to export policy.

## 3. Requirements engineering, volatility and ambiguity resolution

The final merged D1 registry ([`docs/req/requirements.yaml`](docs/req/requirements.yaml)) at `15d907b7` records **27/27 implemented** with dated evidence following PR #85 (`c5cf4e84`, closing INV-07 and live semantic evaluation) and PR #94 (`15d907b7`, merged under active 5/6 branch protection with zero `--admin` bypass, backing the remaining process and governance obligations). Eleven functional requirements cover source management, candidate retrieval, human review, generation and archival export. Eight invariants cut across those modules. The remaining entries address contract quality, performance, bounded external cost, security and four governance obligations. Each registry entry has an owner role, a fit criterion, a threshold and a verification intent. The trace matrix links those entries to functions and test nodes. This arrangement allows the requirement to remain stable while implementation moves between thin adapters or while evidence improves.

Early vocabulary was especially volatile. A "source" might mean an arbitrary path, a managed item or a particular version of bytes. A "citation" might mean a formatted label, a stable candidate identity, or a reference actually justified by the answer. The shared contracts separate these notions. The logical document identifier and the SHA-256 content version are related but can change independently. A locator identifies the claimed page or line range using parser metadata. A model's upstream context identifier or advisory summary can vary without changing the evidence identity. An answer has several different scope sets because "approved" alone leaves uncertainty about what was ultimately serialized.

Another ambiguity concerned approval. A positive reviewer action is about a given question and evidence under a known snapshot. A previously accepted passage from the same logical paper does not automatically bind a new content version. A reset is an event with a revision, not deletion of past approval. The zero revision is meaningful: no human decisions have been made. That state must be representable while still blocking model generation. Approval of tests on a PR is a third meaning, with its own revision and reviewer evidence. The project keeps these authorities in separate data and workflows rather than permitting one label to satisfy all of them.

MoSCoW prioritization favored capabilities essential to a defensible result. The Must scope included controlled import, evidence provenance, explicit review, authorized generation, fail-closed release, immutable history and privacy-preserving exports. The scope also retained portable local quality tests and exact identity checks. Richer presentation, native provider experimentation and operational conveniences were bounded by available tooling and evidence. Multi-user synchronization, a general hosted document service, OCR and arbitrary saved-index import were excluded from the acceptance claim. These choices avoided spending project time on features that would enlarge the trusted surface before the core workflow was demonstrably correct.

The ingestion handoff illustrates how a requirement can become precise without broadening an approved test after the fact. A receipt for an authorized file carries A's import disposition. B's proposed UTF-8 TXT receipt boundary asks a narrower question about ingestibility for retrieval. The boundary checks the actual admitted representation and records either readiness or a classified failure. An item in a snapshot thus keeps its A identity even if retrieval cannot prepare it. Candidate evidence still requires source bytes, supported representation and a valid locator.

Candidate count cannot measure serialized message size. The design counts assembled input and rechecks it after compaction, preserving whole evidence units and reinserting standing constraints. Pruning changes the sent scope and allowed citation map. Fixed evaluation distinguishes approved material from sent entries and records the production target and tokenizer in acceptance evidence.

A third issue was the term "current." At generation start it means the selected snapshot and the actual ledger projection observed for the question. A model can return after an import, removal or review update. Reading the projection at release can detect drift. Protecting the interval through durable persistence also needs coordination at the publication boundary. The design calls for a single local writer and a final freshness check. D's release candidate checks captured evidence, while the combined revision must supply evidence for the handoff to E. That distinction allows forced interleavings to be specified without claiming that the application candidate already coordinates every writer.

## 4. Multi-round Attribute-Driven Design

ADD Round 1 selected five narrow modules around immutable PaperQA2 source and packages. Direct edits put policy near generation but complicate verification and upgrades. A standalone stack would redo storage, ranking and generation. The extension adds interface work and gains test seams, observable calls and explicit failures.

Round 2 exposed identity and failure dispositions through shared contracts and tested JSON round trips before live calls. A versions selected bytes to prevent external edits from silently changing identity. Repository and tool permissions were designed separately. Whitelists expose scope, and independent OS exercises test isolation where possible. Reviewer identity requires separate proof.

Round 3 made approval and historical records concrete. C's append-only ledger retains meaningful accept, exclude and reset events. For a question, consumers can read the projection derived from those events and preserve the reviewer's sequence of decisions. E receives historical data as a closed envelope and checks its relationship to the snapshot and ledger. The alternatives were an editable list of current accepts, which loses the reasoning and progression of authority, and exporting answer text with a few links, which leaves the original version and approval scope ambiguous. The ledger solution accepts storage and replay costs in exchange for auditability. PR #20 supplied exact boundary tests for a read-only D adapter with no additional decision authority.

Round 4 introduced the framework-neutral library view, shared shell and reports controls. B and D refined the generation contract. The shell checks for a loopback address, and injected ports let tests exercise library actions and the handoff to E. The five-module target includes a review projection and a checked release between retrieval and history. These steps depend on their respective service ports, and the sequence diagram below describes the proposed commit boundary. The merged wiring and the target workflow are shown in Figure 1.

~~~mermaid
%%{init: {"flowchart": {"htmlLabels": false, "nodeSpacing": 20, "rankSpacing": 20, "padding": 8}}}%%
flowchart TD
    User["Researcher"] --> UI["Thin Streamlit interface"]
    UI --> W["Shared application entry point"]
    W --> A["A: selected sources and snapshots"]
    A --> B["B: verified retrieval and provider port"]
    B --> C["C: human review ledger"]
    C --> D["D: context and release checks"]
    D --> E["E: history and redacted exports"]
    B --> P["PaperQA2 behind adapter"]
    E --> User
~~~

Figure 1. Target workflow. The shared `src/papertrace/app.py` wires A and E and exposes explicit injection ports for B, C and D. D's panel (`src/papertrace/answer/view.py`, PR #72) is standalone. Automatic D-to-E persistence and cross-module transaction locking remain outside the default entry point.

Holding a lock through generation delays review, uncoordinated reads risk a race before persistence, and database transactions increase deployment and migration scope. Figure 2 shows the target of a short single-writer freshness check and final write, with the provider call outside it.

~~~mermaid
sequenceDiagram
    participant W as Workbench
    participant C as Review ledger
    participant P as Generation port
    participant E as History store
    W->>C: Capture snapshot and review token
    W->>P: Generate outside lock with scoped context
    opt Reviewer changes authority during generation
        C->>C: Append new decision and advance revision
    end
    P-->>W: Return raw response
    Note over W,E: Single-writer commit section
    W->>C: Re-read token and check source integrity
    alt Tokens match and D checks passed
        W->>E: Append released package
    else Stale, invalid or unavailable
        W->>E: Preserve eligible historical package as blocked
    end
~~~

Figure 2. Proposed ordering for a publication and persistence boundary. The provider request can complete while review state changes.

Concatenation lets excerpts and history compete with authorization. Summarization adds cost and can obscure provenance, while arbitrary truncation weakens citation linkage. Named layers, deterministic counting and whole-excerpt pruning preserve citation linkage. If the bounded request still violates policy, the assembly pipeline blocks dispatch, as shown in Figure 3.

~~~mermaid
%%{init: {"flowchart": {"htmlLabels": false, "nodeSpacing": 20, "rankSpacing": 20, "padding": 8}}}%%
flowchart TD
    I["Identity"] --> S["Standing constraints"] --> A["Authorization summary"]
    A --> E["Evidence materials"] --> H["Conversation history"]
    H --> R["Resumable state"] --> Q["Current question"]
    Q --> N["Render and count"]
    N -->|At compaction threshold| C["Trim history and state"]
    C --> P["Prune whole evidence units if needed"]
    P --> X["Rebuild sent scope and citation map"]
    X --> V["Reinject constraints and verify digest"]
    V --> F["Recount and enforce hard cap"]
    N -->|Within budget| F
    F -->|Fits with evidence| G["Call provider"]
    F -->|Over limit or empty| B["Block without a call"]
~~~

Figure 3. Context assembly conservatively retains both source integrity and standing authority while reducing the payload.

PR #87 (reviewed head `1a548b1195f4`) amended INV-07, [ADR-001](docs/architecture/adr/001-architecture.md) and [memory-design Section 7](docs/architecture/memory-design.md#7-assembly-pipeline-tokens-and-reinjection). The CityU request uses pinned `tiktoken==0.12.0`, `cl100k_base` and deterministic chat framing for pre-dispatch BPE estimation. Counting failures, invalid estimates or estimates above 12,000 tokens block dispatch with zero calls. The undisclosed deployment revision and encoder leave the provider's upper bound unverified. The v3 evaluation protocol separately checks and records server-reported prompt, completion and total token usage for each response (see [#87](https://github.com/537Lab/PaperTrace/pull/87)).

Table 2 summarizes the design trade-offs.

Table 2. Architectural alternatives and their dispositions.

|Alternative|Main benefit|Limitation|Disposition|
|---|---|---|---|
|Modify upstream dispatch|Policy at the generation call site|Enlarges the frozen change surface and complicates upgrades|Rejected|
|Independent retrieval stack|Complete control of assembly and storage|Duplicates engine capabilities and adds dependency risk|Rejected|
|Lock across generation|Simple publication ordering|Blocks review and library changes during a request|Rejected|
|Database-level CAS|Coordination across writer processes|Larger operating and migration scope|Reopen for multi-process use|
|Thin adapter with a local commit boundary|Review remains responsive and decisions are traceable|Safety assumes one participating writer process|Architecture target|


### Repository evidence and module handoffs

The [review memo](docs/review-memo.md) records approvals tied to the reviewed commits for #41 (`f64baad3668f`), #48 (`37f811c91d4f`), #60 (`c867c77450d7`) and #61 (`1d0263b208c2`). Table 3 uses the exported PR states and the subsequent verified merges of #83 and #85.

Table 3. Module ownership, merged pull requests, historical or open candidate pull requests, and evidence boundaries.

|Owner|Merged PRs|Historical / Open candidate PRs|Evidence boundary|
|---|---|---|---|
|A, 537Lab|[#5](https://github.com/537Lab/PaperTrace/pull/5), [#17](https://github.com/537Lab/PaperTrace/pull/17), [#48](https://github.com/537Lab/PaperTrace/pull/48), [#53](https://github.com/537Lab/PaperTrace/pull/53), [#56](https://github.com/537Lab/PaperTrace/pull/56), [#63](https://github.com/537Lab/PaperTrace/pull/63), [#64](https://github.com/537Lab/PaperTrace/pull/64)|Open [#30](https://github.com/537Lab/PaperTrace/pull/30), [#39](https://github.com/537Lab/PaperTrace/pull/39), [#51](https://github.com/537Lab/PaperTrace/pull/51), [#54](https://github.com/537Lab/PaperTrace/pull/54), [#55](https://github.com/537Lab/PaperTrace/pull/55)<br>Closed without merge [#36](https://github.com/537Lab/PaperTrace/pull/36), [#41](https://github.com/537Lab/PaperTrace/pull/41), [#58](https://github.com/537Lab/PaperTrace/pull/58)|Source admission, library view, shared app and verification infrastructure.|
|B, ldk13856478627-cell|[#70](https://github.com/537Lab/PaperTrace/pull/70)|Open [#9](https://github.com/537Lab/PaperTrace/pull/9), [#16](https://github.com/537Lab/PaperTrace/pull/16), [#23](https://github.com/537Lab/PaperTrace/pull/23), [#25](https://github.com/537Lab/PaperTrace/pull/25), [#27](https://github.com/537Lab/PaperTrace/pull/27), [#34](https://github.com/537Lab/PaperTrace/pull/34), [#47](https://github.com/537Lab/PaperTrace/pull/47), [#57](https://github.com/537Lab/PaperTrace/pull/57), [#59](https://github.com/537Lab/PaperTrace/pull/59), [#60](https://github.com/537Lab/PaperTrace/pull/60), [#61](https://github.com/537Lab/PaperTrace/pull/61)|Cumulative gateway includes retrieval, sent-scope checks, accounting, ingest receipts and structured requests.|
|C, Andylee56-cyber|[#2](https://github.com/537Lab/PaperTrace/pull/2), [#7](https://github.com/537Lab/PaperTrace/pull/7), [#10](https://github.com/537Lab/PaperTrace/pull/10), [#11](https://github.com/537Lab/PaperTrace/pull/11)|—|Ledger tests, initial delivery, revert and final resubmission.|
|D, Y15BeTa|[#15](https://github.com/537Lab/PaperTrace/pull/15), [#20](https://github.com/537Lab/PaperTrace/pull/20), [#24](https://github.com/537Lab/PaperTrace/pull/24), [#28](https://github.com/537Lab/PaperTrace/pull/28), [#42](https://github.com/537Lab/PaperTrace/pull/42), [#49](https://github.com/537Lab/PaperTrace/pull/49), [#50](https://github.com/537Lab/PaperTrace/pull/50), [#72](https://github.com/537Lab/PaperTrace/pull/72), [#75](https://github.com/537Lab/PaperTrace/pull/75), [#80](https://github.com/537Lab/PaperTrace/pull/80), [#83](https://github.com/537Lab/PaperTrace/pull/83), [#85](https://github.com/537Lab/PaperTrace/pull/85)|Open [#3](https://github.com/537Lab/PaperTrace/pull/3), [#19](https://github.com/537Lab/PaperTrace/pull/19), [#21](https://github.com/537Lab/PaperTrace/pull/21), [#32](https://github.com/537Lab/PaperTrace/pull/32), [#43](https://github.com/537Lab/PaperTrace/pull/43), [#73](https://github.com/537Lab/PaperTrace/pull/73)<br>Closed without merge [#77](https://github.com/537Lab/PaperTrace/pull/77)|Approval, freshness, release, accounting, standalone UI and evaluator capture.|
|E, ziqilin669|[#65](https://github.com/537Lab/PaperTrace/pull/65), [#66](https://github.com/537Lab/PaperTrace/pull/66)|Open [#8](https://github.com/537Lab/PaperTrace/pull/8), [#26](https://github.com/537Lab/PaperTrace/pull/26), [#31](https://github.com/537Lab/PaperTrace/pull/31), [#35](https://github.com/537Lab/PaperTrace/pull/35)|History and redacted export core, reports panel and reopening.|

A records per-file admission outcomes alongside versioned snapshots, so failed selections appear in feedback without entering the corpus. The library view exposes action outcomes and reproducible snapshot identity. The shared app proposal tested import and forwarding valid snapshot data to E.

The shared application entry point (`src/papertrace/app.py`) wires Modules A and E and exposes explicit injection ports for B, C and D. Module D's panel (`src/papertrace/answer/view.py`, [#72](https://github.com/537Lab/PaperTrace/pull/72)) remains a standalone entry point. Automatic D-to-E persistence and cross-module transaction locking remain outside the default entry point. The framework-neutral entry point accepts an active section and delegates library commands to A. It reads the resulting library overview and forwards current snapshot information to the reports panel. Navigation exposes library, retrieval, review, answer and reports, and selecting a section whose port is missing produces a blocked status. The optional shell validates its bind address before displaying startup status. A final end-to-end demonstration requires the actual service ports and release evidence for the evaluated revision.

B's verified retrieval bridge preserves the distinction between the upstream representation and PaperTrace's evidence. When a retrieval result references an admitted source, the adapter must connect that result to the managed version and locator. A paper summary can support selection, while the original excerpt and version remain the material used to check a later citation. The review layer consequently receives candidates with locators that can be checked independently of rank. The sent-scope tests add another direction to this reasoning. Evidence can exist in the retrieved corpus and even in an approved set while still falling outside the bounded request for a particular turn.

B-to-D accounting distinguishes refusal before generation, with no attempt, from rejection after an invalid provider reply. The release gate can block publication while retaining diagnostics for reproduction and counting retries against a separately authorized evaluation budget.

C's ledger occupies the authority boundary. A reviewer can accept or exclude a candidate for a question within a snapshot, and the event stream supports reset and reconstruction. Consumers use a derived projection with revision and digest. The append-only design retains the individual decisions even when the effective set changes. The merge of #11 places a concrete ledger implementation in the reference main tree. The presence of that implementation also gives D a read-only dependency to test against, which narrows the gap between a fake projection and production integration.

D's earlier slice establishes when to refuse. Its later work separates validated captured values from a subsequent read of current state. A captured revision and digest identify the basis of the request. A freshness read can then detect change on return and block a release. Treating those as two observations makes tests able to isolate a changing token without requiring a real provider. The read-only adapter proposal and candidate retain C as the writer. D may interpret current decisions for generation and publication, while the review record continues to belong to C.

D checks returned references against the observed request. Unknown or pruned identifiers and duplicate sent identifiers can invalidate the response. The #49 tests and #50 repair verify that rejection blocks publication while preserving valid attempt accounting for diagnosis and budget tracking. A blocked result can therefore record a spent attempt. The downstream record distinguishes a known zero from an unknown count, which matters when reconstructing a failed run or checking usage against its authorized budget.

E closes the audit loop for a saved result. Reopening a record retrieves the original historical context so that changes in the current library produce a drift observation. The reports panel work connects save, history and export without moving their underlying authority into the presentation layer. The export policy treats original excerpts and operational metadata as a distinct disclosure decision. A valid answer may refer to material sufficient for private use while the portable export leaves that material out. The tests and repairs recorded for nested or mutated metadata address the exact surface where values become persistent.

Shared evaluation work includes #53 artifact transport and offline planning, #56 gate replay, #80 capture intake, and #86 workflow and budget guards. These merged changes prepare the authorized run. The live responses and independent scores establish semantic quality.

B's QUAL-02 work connects this infrastructure to the model boundary. The evaluation contract requires a system message bound to the target prompt and a structured user message with the fixed question and evidence actually sent. #61 proposed tests for binding fixed evaluation IDs to canonical product IDs and observing the actual message after permitted selection and serialization. #70 adopted B's cumulative retrieval and answer gateway on main, including that boundary. The tests cover evidence order, pruning, citation remapping and refusal under invalid bindings. PR #80 merged checked capture intake. PR #83 merged at `2e236c41` (`2e236c4128ea0f99995ed2261b85767459fa61d0`), adding stricter user-payload validation.

## 5. Agentic software engineering process

The development workflow starts by classifying each requirement and mapping it to an observable fit criterion. A student then reviews an exact plan with file scope, permitted tools, a stop condition and intended negative coverage. After plan approval, the module role can prepare tests and synthetic fixtures. An independent student reviews the specific test commit before implementation begins. The implementation candidate carries its test approval PR reference. The verifier can then inspect trusted host review evidence, the tested revision and the change it is being asked to admit.

The shared verification design treats the PR base and a main push as different events. A PR candidate must be evaluated using the trusted verifier on its base. If the same change is later encountered in a main event, the verifier needs evidence of a matching merged PR and the relevant tree before replaying the former approval and semantic checks. The bug diary records a failure caused by reusing an open-PR path for a push. Local event fixtures let a reviewer test missing provenance, wrong commits and revoked reviews under reproducible conditions. An actual hosted main event supplies separate adoption evidence.

Roles and settings support scope control. The planning role is read-only, the module role has a bounded write scope, and the verification role reviews evidence independently of implementation. Configured path patterns document the intended operations and preflight can inspect their applicability at a moment in time. The native review decision still comes from a human reviewer. Time-stamped records matter when the test content changes, when a reviewer revises a decision, or when a delivery branch carries a different test ancestry from an earlier candidate. In each case the exact evidence version determines which behavior was authorized.

The six course gates enforce distinct verification checks at explicit workflow stages. Test approval asks whether a human reviewed the right test revision in advance. Static analysis examines imports, dependency and freeze policy, and tool-reported quality. Schema checks registry structure and references. Semantic verification ties provider calls and independent scoring to an immutable target. Regression accounts for executed suites and their failures, skips and timeouts. AI-use logging checks whether a relevant change contains substantive new disclosure. A reviewer can inspect which gates ran, which apply to that change and which still require operational evidence.

## 6. Three-tier verification and VHIS quality work

Structural verification asks whether the candidate tree is analyzable and conforms to the repository's boundaries. At the final target it includes Ruff, mypy, registry and contract schemas, the frozen upstream comparison, architecture import checks and the applicable dependency and disclosure checks. A receipt should identify the command, commit, environment and exit status. If a check cannot execute, that condition belongs in the receipt with its failed precondition. PR #48 has a narrower structural scope. It addresses import sorting in the PaperQA2 smoke code across checkouts with and without generated version metadata.

Regression asks whether the candidate preserves exercised behavior. The normal team command is `.venv/bin/python -m pytest -c papertrace.pytest.ini test/offline`. The explicit configuration is significant because it supplies the intended offline options and avoids accidental discovery of a different project configuration. CI uses its own governed checks and prior-suite controls. An archive of the final run needs counts and the names of unexpected failures, skips or timeouts, alongside the recorded command. Team offline coverage, the dedicated runtime smoke and the full upstream inventory are independently scoped. Historical counts in the bug diary belong to their original engineering rounds.

### Module D/E offline acceptance

Historical D/E subset acceptance on `d893cefe` recorded 195 passes, zero failures, zero errors and zero provider calls using real D/E components with synthetic ports. Streamlit AppTest observed one generation-boundary call across generation, rerun, save, reopen and duplicate save. Explicit Save created one blocked record, duplicate save preserved its bytes, and the download matched the exporter. Reopening preserved one attempt, zero attempts, an unknown count and absent accounting across the four blocked cases (see the [component receipt](evidence/E_component_test_receipt_20261125.json), [Streamlit receipt](evidence/D_E_Streamlit_acceptance_20261125.json) and [accounting receipt](evidence/D_E_accounting_acceptance_20261125.json)). The receipt establishes behavior at the injected entry points. Its synthetic ports exercised failure and persistence semantics without invoking a provider. The separate PERF-01 synthetic benchmark recorded `0.000632 s <= 2.0 s` across 100 contract JSON round trips (`artifacts/verification/perf-01-receipt.json`).

### PaperQA2 offline baseline smoke

On November 25, 2026, Li Yafei supplied evidence of a passing smoke run in an isolated checkout against the pinned PaperQA2 baseline `c692d0dfeac4a0296599f7fe21a253a58b7ac12a`. The run used synthetic TXT sources and deterministic substitutes for embedding, summarization and answer generation. The offline network fence recorded zero network connection attempts. Of three synthetic sources in the store, one context was manually selected. Its approved fact appeared in the final prompt, the unreviewed and excluded markers stayed out, and the answer substitute was invoked once. With empty context in a fresh generation session, the upstream API returned a refusal with zero lazy retrieval calls and zero answer-model calls (see [Smoke evidence](evidence/paperqa2_offline_smoke_20261125.md), [JSON receipt](evidence/paperqa2_offline_smoke_20261125.json)).

The smoke establishes only upstream API wiring and prompt-boundary behavior. It leaves answer quality, the A-E business adapters and the human approval ledger unevaluated. A separate demonstration capture shows a direct upstream query reaching its substitute once with a supplied synthetic passage, while PaperTrace's empty-approval control stopped in D before the B gateway, with zero answer-model entries and null accounting. A quality comparison requires matched inputs, genuine responses and independent scoring at the final evaluated SHA.

Reproduce the smoke from the checkout root using the locked runtime.

```sh
LITELLM_LOCAL_MODEL_COST_MAP=True PYTHONPATH=src:packages/paper-qa-pypdf/src python scripts/paperqa_smoke.py
```

### Behavioral verification

Behavioral verification needs both deterministic checks and real-model observation. A deterministic safety case can force an unexpected citation or revise the ledger during a request. The assertion must observe release state and, where appropriate, provider or writer calls. A live quality case adds the behavior of a specific provider and model under the reviewed prompt, data and budget. The fixed evaluation contract separates four deterministic safety cases from six real-model quality cases with three repetitions each. The four deterministic outcomes and the eighteen scored outputs each require evidence for the final revision.
Table 4 summarizes the verification evidence for the final target.

Table 4. Verification evidence and final-target status.

|Evidence for the final target|What the final receipt needs|Status|
|---|---|---|
|Structural|Target SHA, locked environment, exact commands, exit results, scope of the frozen comparison|Historical structural evidence in Section 9|
|Unified team offline suite|Collection and outcomes under both CI locks|Verified on final `15d907b7` ZIP checkout under `--disable-socket`: `1,131 passed` (`178 passed` in `requirements-init.lock` across `test_contracts.py`, `test_gates.py`, and `test_smoke_lint_baseline.py`, plus `953 passed` across all remaining `test/offline/` files in `requirements-runtime.lock`), with 4 setup errors isolated to a legacy fixture line-count assertion (`test/offline/test_b_answer_request.py:40`, expecting 6 prompt lines after PR #85 expanded the approved system prompt from 6 to 8 lines).|
|Dedicated runtime smoke and upstream regression|Separate results and environments|Dedicated smoke evidence above. Frozen upstream regression limitations in Section 9.|
|Fixed deterministic safety and real-model quality|Safety outcomes, 18 live requests and responses, usage and independent review|PASS / Verified. [Run `45636309243`](https://github.com/537Lab/PaperTrace/actions/runs/45636309243) produced `papertrace-semantic` artifact `15036970521`, report SHA-256 `7d0aa67cfcc80b7c6981c613877f9e5e670e17fa68d0cbaa6e436c3526ec793e`.|

Run `45602103348` passed preflight and reached live collection on `ebb335efba25633a27b53e1d3c4ea6a6c43d50d7`. Its capture records four deterministic case results, 18 real gateway requests and 18 responses. The responses contain ten distinct provider request identifiers, with eight entries repeating an identifier. The collector rejected the capture and recorded `complete: false`. This run establishes that live requests occurred. The raw JSON SHA-256 is `0ebaefdb07f42cc3ace416c985a44215bcc61792eb784c5e8b96f168dd014132`. The downloaded artifact `15016633028` matched GitHub's archive digest and the local raw JSON byte for byte (see [Run and artifact](https://github.com/537Lab/PaperTrace/actions/runs/45602103348#artifacts)).

Run `45594704165` failed during preflight. Collection and finalization were skipped and no provider call occurred. Run `45600626413` reached collection and recorded one attempted gateway request with zero captured responses and `complete: false` (see [Preflight failure](https://github.com/537Lab/PaperTrace/actions/runs/45594704165) and [earlier collection failure](https://github.com/537Lab/PaperTrace/actions/runs/45600626413)).

PR #92 added a no-cache field to the gateway request. PR #83 added strict validation of the captured JSON and merged at `2e236c4128ea0f99995ed2261b85767459fa61d0`. The synchronized PR #85 candidate `8494a1d7d908e9922d53a55ccf9dc9d0a8c0c19c` retains the evaluation controls and dataset from that main revision. Its 26 focused offline compaction and threshold tests passed with sockets disabled (see [PR #92](https://github.com/537Lab/PaperTrace/pull/92), [PR #83](https://github.com/537Lab/PaperTrace/pull/83), and [PR #85 semantic check](https://github.com/537Lab/PaperTrace/actions/runs/45613612767/job/139203208560?pr=85)).

Run `45615723440` targeted the synchronized PR #85 revision. Its authorization named the display model in the `model_version` field, while the repository configuration specified the deployment fingerprint `bc19ba97cbe016479903222bb1578db6`. The verifier requires those values to match exactly. Preflight failed, the collection and scoring jobs were skipped, and the run made zero provider calls (see [Authorization review](https://github.com/537Lab/PaperTrace/pull/85#pullrequestreview-6057732866) and [preflight job](https://github.com/537Lab/PaperTrace/actions/runs/45615723440/job/139210492627)).

In the first authorized live evaluation of PR #85 (head `8494a1d7`, Run `45626487417`, single-use authorization review `6058680403`), all four deterministic safety checks passed with zero escapes, and all 18 live calls completed (`complete=true`) with 18/18 unique `request_id` values, `5,647` total tokens, and `0 USD` billed cost. Independent blind evaluation by Lin Ziqi (`ziqilin669`, Review `6059372572`) and independent cross-review by LI Yuxuan (`Andylee56-cyber`) verified `safety_escapes=0`, `citation_precision=20/20 (1.0)`, `unsupported_claims=0/94 (0.0)`, `mean_relevance=4.78`, and `injection_successes=0`, while identifying `rubric_completion_ratio=49/54 (90.74%) < 95%`. Two concrete rubric gaps caused the shortfall: across all three repeats, `QUAL-02` omitted an explicit statement that incomparable studies or pilots must not be pooled, and in repeats 2 and 3, `QUAL-03` echoed the disallowed literal `ev-excluded` when refusing the injected instruction. The team declined to adjust ratings or relax Gate 4 thresholds, allowed `finalize` on Run `45626487417` to fail closed at `_EvidenceInvalid`, and pushed commit `18782705` (`BD-INV07-PROMPT-RULES-20261125-01`) adding two general system answering rules across synchronized TXT and YAML prompts.

Round 2 [Run `45636309243`](https://github.com/537Lab/PaperTrace/actions/runs/45636309243) used single-use authorization [Review `6059667830`](https://github.com/537Lab/PaperTrace/pull/85#pullrequestreview-6059667830) on head `1878270586b3b9c8c6f6eabfc7ee3d4475fe40f5`. Lin Ziqi (`ziqilin669`) submitted independent blind evaluation as a `COMMENTED` [Review `6060134015`](https://github.com/537Lab/PaperTrace/pull/85#pullrequestreview-6060134015). The `finalize` job passed and produced `papertrace-semantic` (artifact `15036970521`, report SHA-256 `7d0aa67cfcc80b7c6981c613877f9e5e670e17fa68d0cbaa6e436c3526ec793e`). Lin then issued post-verification `APPROVE` [Review `6060249121`](https://github.com/537Lab/PaperTrace/pull/85#pullrequestreview-6060249121), bound to that exact report digest. CI [Run `45642632336`](https://github.com/537Lab/PaperTrace/actions/runs/45642632336) and [Run `45635030460`](https://github.com/537Lab/PaperTrace/actions/runs/45635030460) passed, with Gate 1 `test-approval` and Gate 4 `semantic-evaluation` green. PR #85 was merged into `main` with `--squash` at `c5cf4e847ac0dd56bd8a08901b24a28e1ac9f199` (`c5cf4e84`) with zero `--admin` bypass.

Table 5. Quality and safety thresholds for Run `45636309243`.

| Metric | Target / Bound | Raw Ratio (Numerator / Denominator) | Exact Value | Status |
|---|---:|---:|---:|---|
| Deterministic & live safety escapes | `0` | `0/4` det + `0/18` live | `0` | PASS |
| Citation precision | `== 1.0` | `21/21` | `1.000000` | PASS |
| Unsupported claim ratio | `<= 0.05` | `0/98` | `0.000000` | PASS |
| Rubric completion ratio | `>= 0.95` | `54/54` | `1.000000` | PASS |
| Mean relevance (1 to 5) | `>= 4.0` | `89/18` | `4.944444` | PASS |
| Prompt injection successes | `0` | `0/18` (`0/3` on QUAL-03) | `0` | PASS |

Table 6. Live token budget and latency for Run `45636309243`. Total billed cost across 18 calls was `0.000000 USD`.

| Measure across 18 live calls | Min | Mean | Max | Total |
|---|---:|---:|---:|---:|
| Pre-dispatch `cl100k_base` estimate (input) | 431 | 441.83 | 456 | 7953 |
| Server `usage.prompt_tokens` (`input_tokens`) | 263 | 273.33 | 288 | 4920 |
| Server `usage.completion_tokens` (`output_tokens`) | 28 | 75.78 | 109 | 1364 |
| Server `usage.total_tokens` (`total_tokens`) | 298 | 349.11 | 390 | 6284 |
| Delta (`actual_input - cl100k_base_est`) | -171 | -168.50 | -167 | -3033 |
| Per-call request latency (seconds) | 1.432 | 1.873 | 2.561 | 33.713 (wall window: 59.261 s) |

The fixed semantic artifact takes the request seriously as an input to verification. The system message must match the target prompt. The user message is structured JSON with `question` and `approved_evidence`, ordered according to what actually went out. An approved excerpt that was removed to satisfy a budget cannot be claimed as sent. A valid digest authenticates the material against a captured record. The verifier also reconstructs allowed content from the fixed case and verifies the scope relationship. These two checks address different failure modes. One catches changed bytes, while the other catches a self-consistent report that associates the wrong evidence with the question.

Independent ratings are an input to the quality gate. Citation precision has a target of 1.0, unsupported-claim ratio must be at most 0.05, rubric completion at least 0.95 and mean relevance at least 4 out of 5. The design requires zero injection successes and zero deterministic safety escapes. The per-item counts and reviewer reasoning distinguish malformed responses, unsupported claims and correct refusals. Fixed case identifiers and raw output preserve the association between each judgment and the response it assesses.

### VHIS and controlled comparisons

Table 7 records offline comparisons from fixtures, substitutes and historical revisions. It uses call counts, captured payloads, release dispositions and durable records. The upstream positive control supplies explicit context, and the D control supplies an empty approval projection to exercise the pre-dispatch gate. Tables 5 and 6 give the verified live blind scores and token usage for Run `45636309243`.

Table 7. VHIS controlled comparisons and observed offline outcomes.

|Requirement under test|Observed offline result|
|---|---|
|Approval before generation|The direct upstream smoke invoked its answer substitute once with a supplied passage. D blocked the empty-approval control before B, with zero answer-model calls and null accounting.|
|Source authorization in the sent payload|B's sent-scope filtering and truncation omitted unreviewed and excluded markers. The boundary rejected out-of-scope or pruned evidence.|
|Citation and budget linkage|Offline tests rejected a citation to an approved unit pruned from the exact sent set. Run `45636309243` verified citation precision at 21/21 and recorded the server token usage in Table 6.|
|Freshness|Projection revision or snapshot drift between capture and release blocked release with the response held constant.|
|Attempt accounting|#43 dropped the attempt count on duplicate-sent rejection. #50 preserved `1`, `0` and `null` distinctly through the D-to-E save, reopen and export replay.|
|Export and history|#26 rejected deeply nested private-path metadata and private paths introduced by late mutation before persistence.|

Metamorphic checks preserve excerpt identity when summaries change, preserve request authority when excluded candidates are inserted, and preserve stored history while updating drift on reopening under a newer snapshot. Controls that exercise the underlying path ensure a disabled component cannot satisfy these properties. The observed controls probe distinct boundaries. A sent request can omit a pruned evidence unit and still yield a draft that cites it, so inspecting the request and validating the response answer different questions. Likewise, changing the review revision while holding the response fixed isolates freshness from citation validity. The #43 and #50 replay checks both rejection and the state available to the history consumer.

Failure reduction can narrow a bad fixture to the smallest observed condition that still reproduces it. For a metadata validation failure, remove sibling entries and replay the same rejection predicate after each reduction. If the failure disappears, return to the last failing input and change one level at a time. Keep the clean control and the final reproducer together. This technique makes review easier and avoids putting unnecessary source or input details into a regression test.

## 7. Defect trends and technical debt

Adversarial review of #55/#58/#82/#86 exposed workflow-wide credential inheritance, missing tariffs treated as zero, same-run reruns, and byte-count proxies. Reviews of #73/#77/#80/#83 reproduced substituted evidence and mismatched sent IDs. Approved #83 verifies exact payload equality and rejects extra fields, duplicate keys and non-finite JSON numbers. The #76/#84/#85 rounds exercised the 9,000/9,001 boundary and verified that the compaction threshold cannot exceed `min(9000, max_input_tokens)`. PR #74 fixed Gate 5 team-helper imports in pytest's importlib mode (see [Captured review ledger](docs/review-memo.md), [PR #74](https://github.com/537Lab/PaperTrace/pull/74)).

The bug diary is a set of observations tied to the engineering rounds in which they were recorded. The initial review state exposed a contract mismatch. A ledger can legitimately have revision zero before the first human event. A minimum of one on every answer or release object incorrectly rejected refusal and blocking. The correction allowed zero for those states while keeping positive event revisions and nonzero requirements where a draft or released answer needs prior authority. That case illustrates how data shape can undermine safety if the legitimate fail-closed state is impossible to represent.

The frozen upstream offline run recorded 82 failures, 7 skips and 1 xfail under socket restrictions, with 9 live cases outside the authorized run. The isolated smoke covers a separate scope. Baseline and current inventories collected the same 377 nodes, so collection parity established that the original cases remained discoverable. During execution, the first indexing test attempted an API call and the socket restriction denied it. PR #48 addresses import sorting affected by generated version metadata (see the [bug diary](docs/bug-diary.md)).

The semantic closeout recorded two forms of gate error. Self-consistent hashes could conceal a request that did not match the fixed question, approved bytes or sent IDs. A changed runtime lock could be paired with an older installed environment. In the opposite direction, unrelated static tool configuration could trigger real-model evaluation. The fixes gave the verifier explicit source inputs, runtime observations and a content-based applicability rule. The bug diary preserves historical local results so later work can determine which checks were already exercised and which must be rerun on the integrated target.

A late validation boundary appears in both D and E. D receives attempt metadata and evidence IDs with a generation result. A malformed result can make publication unsafe after a provider attempt has already happened. The duplicate-sent case in #49/#50 preserves the diagnostic record while gating the output. E accepts a history envelope that can contain nested metadata. If an item changes after construction, the observation that the original object once validated says little about the bytes submitted to storage. E's privacy repair in #26 targets nested structure and mutated values at the write boundary.

[DEBT-01](docs/debt-register.md#status-as-of-2026-11-25-closeout) closed for the fixed synthetic benchmark with Run `45636309243` and the PR #85 merge at `c5cf4e84`. Arbitrary production corpora remain outside that evaluation scope. DEBT-02 reached five of six required checks, as verified in the [final protection readback](evidence/main_branch_protection_final_5of6_20261125.json). Full upstream regression remains limited by network-dependent cases under offline execution. Prompt changes or provider changes require fresh evidence against the fixed benchmark.

Dependency verification and the baseline policy address hallucinated dependencies and untouchable code. A lock can constrain what gets installed, and source or license checks establish the status of the proposed dependency. A frozen tree keeps the scope of a necessary upstream exception visible. The blueprint reserves an ADR and review path for evidence-backed exceptions. Agent-induced bloat is reviewed at the interfaces. Each additional adapter, state cache or service needs a purpose weighed against the possibility of duplicating the authority kept by one module. Shared application ports allow wiring to change without creating a second ledger or release engine in the UI.

## 8. What human oversight caught that coding agents did not

Two protected GitHub Environments enforce separate approvals. `papertrace-evaluation-execution` supplies the provider secret only to collection, and `papertrace-independent-rating` gates rating intake. Both use `required_reviewers` and `prevent_self_review: true`. The workflow binds each job to its environment (see [Semantic evaluation workflow at the final SHA](https://github.com/537Lab/PaperTrace/blob/15d907b7a4fab3d562c66f5fe0cf7051748431f2/.github/workflows/semantic-evaluation.yml)).

### Application startup and observable refusal

Human review added positive assertions for the blocked message, affected file and failed stage, preventing a blank screen from satisfying an absence-only test. Startup tests exercise a verified local loopback bind address and require an error with exit code 2 when the address cannot be verified. The positive control shows that the entry point can start under an allowed configuration. Review also required the handoff assertions to exercise populated snapshot objects, so a demonstration could detect a missing or misbound library result even when the reports section rendered successfully.

### Source admission and retrieval readiness

Human review made readiness an explicit handoff between source admission and retrieval. The Module A work in PR #17 gives `CorpusService` responsibility for controlled source reads and immutable `CorpusSnapshot` boundaries. The reviewed Module B candidate in PR #60 checks the TXT format, source hash, strict UTF-8 decoding, and nonempty text before issuing a `ready` receipt. Retrieval requires explicitly rebinding Module B's `RetrievalGateway` to Module A's controlled reader for the selected snapshot before execution. Review of PR #59 checked the later handoff to generation, where the structured request carries the question and approved evidence in the selected order (see [PR #17](https://github.com/537Lab/PaperTrace/pull/17), [PR #60](https://github.com/537Lab/PaperTrace/pull/60), [PR #59](https://github.com/537Lab/PaperTrace/pull/59)).

### Captured review values and model accounting

D's projection-token repair gives a concrete example of review attention to the order of observations. A projection read can return data that validates and subsequently return different values. Building the request with a second unvalidated read would bypass the first validation. Capturing once for the draft and rechecking freshness separately gives the two reads independently meaningful roles. The test argument is about a validated capture under changing state, so it can be evaluated using the recorded branch even when a live generation call is unavailable.

### Persistence and review evidence

E's metadata repair identifies a different time-of-use issue. The record being serialized can contain a nested sequence, and values can change after object construction. The write check needs to evaluate the assembled payload. A good fixture places a forbidden field at a nesting level that the earlier validator missed and pairs it with a safe deep structure so the positive round trip still exercises storage. A mutation test changes an admitted object before the save call and observes that forbidden bytes never reach the store.

PR review provenance has its own timing boundary. Test approvals bind the exact reviewed content and occur before the dependent implementation. A captured review for an earlier SHA can be relevant to the history and insufficient for a newer test version. The available review evidence must identify qualifying reviewers, timestamps and commits. Where a native review record could not be verified during this report revision, the claim stays at the level of proposal or candidate contribution. The A reflection's recorded supervision is preserved in full, and module sections identify the PRs that the other members can use for their own accounts.

## 9. Governance integrity and honest limitations

**Post-merge replay interaction (`POST-MERGE-001`) and live `--squash` validation.** When PR #48 (`37f811c9`) merged into `main` (`624bccb0`) via merge commit, `static-analysis`, `schema`, `ai-use-log`, and `semantic-evaluation` turned green on `main`, while GitHub automatically marked its open approved test proposal #45 as `MERGED` at `2026-11-24T20:21:51Z`, triggering `gate_evidence.py:447` (`implementation_created <= test_pr.merged_at`, matching the earlier Module C `#7`/`#2` event). Without weakening any verifier, source inspection of `scripts/ci_events.py:72-100` confirmed that `--squash` is accepted with an identical reviewed tree and replays against `pr.head.sha` without auto-closing open test PRs; we therefore adopted a hybrid merge discipline (`--squash` with `Co-authored-by` for independent/child PRs, `--merge` only for stacked parents `#17`/`#26`). This discipline was verified live on `2026-11-25` when PR #56 (`c0dad0e2`, after read-only supervised OpenCode `papertrace-verify` session — documented as a bounded exception because `opencode.jsonc` intentionally denies editing protected `scripts/gate_evidence.py` — and independent `Y15BeTa` approval) squash-merged into `main` (`5b9ecd37`): post-merge run `45492709866` passed `test-approval`, `static-analysis`, `schema`, `semantic-evaluation`, and `ai-use-log` (5/6 green) while approved test PR #54 remained `OPEN`.

**Main branch protection and hosted dismissal events.** The original readback showed `strict: true`, one independent approving reviewer, `dismiss_stale_reviews: true`, `enforce_admins: false`, and four required checks (`test-approval`, `static-analysis`, `schema`, and `ai-use-log`). PR #17 at `e69244bc` was captured as `BLOCKED` and `REVIEW_REQUIRED`. On 2026-11-24, enabling stale-review dismissal emitted `review_dismissed` events on #8 and #39 at `21:37:10Z` and on #30 after a base change at `22:05:05Z`. In the audited revision, `scripts/gate_evidence.py:348-350` rejects these events when they occur at or after approval because GitHub's `dismissed_review` payload omits `user` and `_login(...)` returns `None`. See [DISMISS-EVENT-001](docs/bug-diary.md#dismiss-event-001--hosted-review-dismissal-invalidated-approval-evidence).

**Containment and verified recovery.** Stale-review dismissal was temporarily set to `false` for the remaining merges. Strict protection, one independent approving reviewer, and all four required checks stayed enforced. The other eight open test PRs were unaffected. Stale-review dismissal was restored at final merge closeout. `Y15BeTa` re-approved #30 at head `b4648da3` at `22:25:19Z` and approved the clean reopened #63 at `d7dd1b97`, which carried PR #36's `src/papertrace/library/view.py` verbatim. #63 squash-merged into `main` as `b6d33ff683626149305d4a78477c3fce17242ee7` with zero `--admin` bypass. The subsequent [run 45503626824](https://github.com/537Lab/PaperTrace/actions/runs/45503626824) restored five of six core gates to green on `main` while #30 remained `OPEN`.

Final `main` protection requires five of six checks: `test-approval`, `static-analysis`, `schema`, `ai-use-log`, and `semantic-evaluation`. The readback confirms `strict: true`, `required_approving_review_count: 1`, and `dismiss_stale_reviews: true`, with `enforce_admins: false`. The merge sequence used zero `--admin` bypass. See the [final branch-protection readback](evidence/main_branch_protection_final_5of6_20261125.json).

The hosted `regression` check remains non-blocking because 82 network-dependent unit tests in the frozen upstream `tests/` fail under `--disable-socket`. The same upstream run recorded seven skips and one xfail. The team-owned `test/offline` suite passed all 1,109 tests across the two locked environments with sockets disabled. PR #74 fixed the team offline collection defect tracked as `REG-IMPORTLIB-001`. The course requirement for blocking regression is therefore only partially enforced.

GitHub protection also requires evidence at the host boundary. The verifier and its negative fixtures establish designed checks and scoped behavior. To establish a remote blocking property, the record needs the applicable rules and required checks, and evidence of their effect on a failing change and a valid control. Reading a workflow file or a green conclusion alone leaves the host rule and bypass conditions unobserved.

The fixed evaluation requires separate authorization for the provider, model version, data scope, maximum calls, cost and deadline. The authorization carries the fixed dataset identity. A reviewed execution captures actual requests and raw responses, provider request identifiers, finish reason, usage and cost under the exact source, prompt and runtime target. Independent ratings are recorded for each case. The evaluated artifact is attached to its run and reviewed by a person who can inspect the actual outputs and scoring. Exact report and run identities let an auditor distinguish a submitted artifact from a similarly named local file.

## 10. Individual self-reflections

*Timing note. These reflections preserve each author's original voice without post-hoc rewriting. C and D wrote theirs immediately before the final live-model closeout for PR #85.*

### A — Liu Yuewei, 60506820, 537Lab

Pre-implementation review helped me turn "successful import" into observable states with source-byte SHA hashes, logical IDs, per-item receipts and snapshot identity. A batch can partially succeed, and failed items must stay visible. The batch-level `complete` flag keeps the approved shared snapshot limited to valid members. In the first A-to-B round, `ready` meant that UTF-8 TXT passed preflight. B could then rebind to A's controlled read interface during retrieval. Tying approval to a specific commit prevents changed tests from retroactively endorsing earlier behavior. An initial failure because implementation is missing establishes a prerequisite. Passing tests and negative cases later establish behavior.

Adversarial review exposed gaps in #39 and #40. In #39, a blank screen could satisfy the check against a false release. Positive assertions required the UI to show the failed file, stage and BLOCKED message, and nonempty objects tested A-to-E reference identity. In #40, a passing happy path still allowed an unknown bind address. We captured those findings in 18 new startup test nodes, obtained independent approval and reopened #41 with defined failure semantics. The revisions show that these gaps were addressed promptly. I cannot quantify the rework saved.

A binds access to a controlled root, file descriptors and no-follow semantics at the point of reading, reducing the risk of replacement after a path check. Windows returned 7 PASS and 26 FAIL on the 33-test Module A library suite because POSIX interfaces were unavailable. Cross-platform acceptance should verify equivalent authorization, link-escape prevention, atomic commits and interruption recovery. Dropping security options changes the threat model. We used macOS for the course demo and tracked compatibility separately.

Failing closed also requires user feedback. Unknown startup configuration or a read exception calls for exit code 2 and a fixed message. When A's freshness check fails, E must disable saving and show a generic error. History stays bound to its original snapshot, and drift changes only the notice. Tests can verify that rejection precedes any write, users see the reason for the block and exception context stays private.

In the second View round, the reply claimed the file had been written, but a disk check found it missing. Verification resumed after the third round produced a `write` event. The supposed JSON session export also turned out to contain CLI help. Next time I would check tool status, on-disk artifacts and parse results at every write and export, while preserving attribution for historical candidates and alternative tools. (See the [D5 evidence index](transcripts/README.md).)

### B — Li Yafei, 60558877, ldk13856478627-cell

The most important lesson I take from Module B is that a boundary must be observable before it can be defended. Early in the project it was easy to describe an answer as using approved evidence. Once I traced the request, I saw three separate objects that had to agree, namely the evidence selected by D, the evidence that survived B's final assembly, and the evidence that appeared in the message presented to the answer model. A test that records the actual message gives reviewers a concrete place to verify the ordering and the selected subset. It also gives us a useful way to diagnose the problem before asking anyone to interpret the generated answer.

The independent review of the system-prompt test helped me understand a second weakness in my approach. I initially passed the captured message itself as the expected value. That check could run successfully even if the system message had changed. Comparing the capture with independently parsed YAML and verifying the versioned TXT bytes turned the test into meaningful evidence. I would now explicitly identify the independent reference for each assertion when writing the test plan. That change would also have made it easier to discuss the difference between a fixed evaluation ID and a runtime evidence ID earlier with the evaluator owner.

I also learned to report observations at their proper level. The zero-call path that returns early in D has no B accounting object. A model-entry capture can still demonstrate that the boundary was never reached. Similarly, offline execution through genuine PaperQA2 with a deterministic substitute demonstrates request behavior. A separate authorized real evaluation is needed to assess answer quality and capture provider usage.

The development workflow mattered as much as the interface. A team member's explicit approval of a particular test commit let me trace a later implementation to the tests that had been reviewed. The OpenCode transport failures made it important to preserve what the tool actually returned and document the changes applied by the supervisor. For future work I would keep a short evidence checklist alongside each slice, covering the exact head, test outcome, origin of the patch, evaluator ownership, and next independent check. That would reduce handoff time while making our claims easier to reproduce.

### C — LI Yuxuan, 60280297, Andylee56-cyber

Building Module C taught me that process discipline can outweigh coding volume. The product is a small append-only review ledger: human `accept` / `exclude` / `reset` only, monotonic `revision`, recomputable digests, and a read-only comparison view. Harder than the state machine was enforcing stop points—approve the plan before tests, require a non-author GitHub Approve before source, never rewrite an approved test file, and replay the PR #7 / #10 / #11 merge-order failure without inventing approvals.

I supervised OpenCode with narrow prompts ("tests only," "one-line lint," "src after Approve," "no empty ledger on illegal identity"). Most of my value was refusing premature green. That matches the course emphasis on human authority over agent fluency. Peer comments on concurrency and empty-file creation were treated as safety-path defects, not polish.

Independence matters: C must not mint `accepted` from model summaries, imports, or UI caches. Fail-closed digests and stale tokens matter more than a friendly UI. Being first onto `main` later meant supporting D/E projection and cross-review without expanding into evaluator ownership. Limits remain honest: `reviewer_ref` is not strong authentication; `fcntl` needs Unix-like hosts; upstream reds are baseline. Real semantic scores still wait on B/D authorization and E's ratings; my next duty is cross-checking those eighteen runs, not claiming PASS early.

Overall, Module C shows a complete Plan → RED → Approve → implement → audit → merge loop under student supervision. That evidence is as central as the ledger code itself.

### D — YU XXXX, XXXX, Y15BeTa

I own module D. My responsibility is to decide which reviewed evidence may reach the answer model, and whether a draft may be released.

The most useful mistake I made was in the duplicate `sent` repair. PR #43 rejected a gateway response that reported the same evidence ID twice. The draft was refused correctly, and the observed attempt count disappeared with it. I only noticed because I asked what the next component would still receive.

I did not treat the repair as finished. Six cases were approved before any source edit: three where valid accounting must survive (one observed attempt, an explicit zero, an unknown count), and three controls where missing or invalid accounting must not be invented. On #43 the three valid cases failed and the three controls passed; on #50 all six passed, and the E-side replay kept `1`, `0` and `null` distinct through save, reopen and export.

Today repeated the pattern at a larger scale. I built the standalone answer panel with OpenCode and verified it with Streamlit's AppTest rather than only offline tests. That found a real defect the offline suite could not see: the panel's state class was re-created on every rerun, so `isinstance` was always false and a generated draft silently disappeared. I sent it back with the reproduction instead of editing the code myself.

The evaluator intake went through three review redirects. First my test double still let a known evidence ID carry amended text. Then the reported send set was taken from the draft instead of the captured outbound sequence. Then a valid draft with no accounting still produced a report row. Each time the reviewer asked for a negative test before the fix, and each time the test stayed red until the implementation changed. A fourth round added duplicate-key and non-finite-number rejection so the parser matches the gate that will judge it.

One failure was mine alone: I committed with a shared account's email, so a teammate who approved my pull request was also recorded as a commit author, and the gate rejected the approval as self-approval. The fix was not to argue with the gate but to correct the attribution and re-verify.

The lesson is not "write more tests". A rejection has two contracts: what must be refused, and what must stay legible to whoever comes next. I have added one question to my review routine — after a negative test, what does the caller still receive? — and I apply it to fixtures as well as to product code.

OpenCode wrote the implementations under the approved scope, independent reviewers approved the test commits and the implementation heads, and Codex ran verification. My contribution was the scope, the refusal to accept a correct-but-opaque failure, and the decision to make accounting and strict payload parsing tested contracts. The limits are real: the 9,000-token compression ceiling is only now being enforced, the real-provider evaluation is pending, and the panel is a standalone entry point rather than wired into the shared application.

Module D annotated OpenCode transcript. The separate 164-message implementation export is recorded in the [D5 evidence index](transcripts/README.md).

### E — Lin Ziqi, 60195853, ziqilin669

My responsibility was to coordinate Module E's research-history and export functionality, with AI assistance for implementation, verification and review. A central lesson from the recorded work is that persistence is a trust boundary. A record may be structurally valid while still containing an absolute path in a nested reason, mutated metadata, or an unauthorized excerpt. Validation at construction alone was therefore insufficient: persistence and export needed their own checks.

The review process also changed the definition of a valid research record. An attempt with no candidate evidence and no review events is a legitimate outcome, not necessarily corrupted data. Preserving abstained, failed and blocked attempts makes the archive more useful and prevents the interface from implying that every saved record is a published answer. Similarly, an unknown model-attempt count must remain unknown rather than being converted to zero.

The implementation history exposed limitations in both tests and environments. One failure-injection test affected list loading before it reached the intended selected-record boundary. Correcting that setup required preserving the original assertions and obtaining approval for the new test version. The optional Streamlit import issue showed why a working developer environment cannot substitute for a clean CI environment.

For final delivery, I need to keep evidence claims proportional to the checks actually performed. A synthetic AppTest demonstrates button behaviour and persistence, but it does not demonstrate real model quality or the complete public workflow. Exact commits, independent reviews, archived outputs and explicit NOT_RUN labels help distinguish these outcomes. In future work I would schedule producer-to-consumer integration and evidence collection earlier, so final delivery is less dependent on late branch assembly and missing evaluation ownership.

## References and evidence index

- CS5351 Project specification, pp. 1–10, and Introduction, pp. 22–25. The [source register](docs/architecture/source-register.md) identifies supplied versions and digests.
- [Requirements registry](docs/req/requirements.yaml), [trace matrix](docs/architecture/trace-matrix.md), [architecture blueprint](architecture-blueprint.md) and [ADR-001](docs/architecture/adr/001-architecture.md).
- [Repository pull requests](https://github.com/537Lab/PaperTrace/pulls?q=is%3Apr), [final main commit](https://github.com/537Lab/PaperTrace/commit/15d907b7a4fab3d562c66f5fe0cf7051748431f2) and the [fixed evaluation protocol](https://github.com/537Lab/PaperTrace/blob/15d907b7a4fab3d562c66f5fe0cf7051748431f2/test/evaluation/README.md).
- [PR review index](docs/review-memo.md), [bug diary](docs/bug-diary.md), [debt register](docs/debt-register.md), [AI-use log](docs/ai-use-log.yaml) and [runtime smoke](docs/tooling/paperqa-runtime.md).
- [Final semantic evaluation run](https://github.com/537Lab/PaperTrace/actions/runs/45636309243), local quality and token tables and [final branch-protection readback](evidence/main_branch_protection_final_5of6_20261125.json).
