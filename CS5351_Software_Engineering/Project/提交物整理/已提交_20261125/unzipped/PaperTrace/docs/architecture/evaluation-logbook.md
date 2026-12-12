# Architecture Evidence Logbook

> This log distinguishes **facts read, design inferences, planned acceptance, and actual execution**. D5 raw OpenCode sessions, student intervention and approvals, per-PR memos, and D6 contribution records require separate evidence. Page 5 lists the logbook as optional. This round provides it for auditability and claims no complete runtime experiment. [1]

## 1. Materials and Results from This Round

| Evidence ID | Actual work / verifiable location | Supported conclusion | Unsupported inference |
|---|---|---|---|
| EV-ARCH-01 | Read the complete course `project.txt` (PDF pages 1–10) and `introduction.txt` (PDF pages 1–27). See source-register | Architecture and open questions come from the original brief, with PDF page citations | No live Canvas check, exact deadline, or guarantee of reuse permission |
| EV-ARCH-02 | Read-only `git rev-parse HEAD` returned `c692d0dfeac4a0296599f7fe21a253a58b7ac12a`. `git diff --name-only <baseline> -- src/paperqa packages tests` returned no output at the time | No observed deviation from baseline in the core, packages, or upstream tests when drafting began | Final initialization diff, dependency compatibility, or model execution |
| EV-ARCH-03 | Read pinned `docs.py:156–721`, `types.py:155–526`, specified `settings.py` sections, `core.py:227–400`, `readers.py:92–143`, both SearchIndex loaders, and Agent control flow | Baseline call sites, Context identity, gaps around sent, implicit calls, and pickle scope are locatable | Local PaperQA2 integration test, exploit, or comprehensive supply-chain audit |
| EV-ARCH-04 | Read extracted audit Markdown for 01–06 and the final scope/technical review. Originals were untouched | Prior analysis informed options, scope, and evidence grading | Historical narrow probes or upstream CI as new runs |
| EV-ARCH-05 | Read shared contracts, registry, and existing contract/gate test definitions. Aligned fields, INV, and requirement IDs | Architecture and current initialization contract semantics can be checked. The full trace coverage target is explicit | Test execution or implementation of A–E |
| EV-ARCH-06 | This task created the root canonical text, pointer page, and architecture Markdown. File tools returned verified | Documentation was written to disk | Student approval, OpenCode permission enforcement, or remote gates |

See [source-register.md](source-register.md) for code and audit references. This architecture subtask did not import or run `paperqa`, call model/embedding/metadata APIs, read credentials, edit original course or audit files, or commit or push. These statements apply only to this subtask and supply no global network audit of parallel tasks.

## 2. Design Conclusions and Evidence Gaps

| Conclusion | Current level | Next acceptance check / stop condition |
|---|---|---|
| Thin five-module adaptation fits better than a rewrite or multi-user service | Qualitative design inference | Student ADR review and prior approval of module plans/tests |
| Human review ledger, source hash, and freshness can enforce the defined release boundary | Testable design pending implementation | Runtime positive and negative cases for T-INV-01…08 beyond Pydantic checks |
| 12k/9k/2k can serve as engineering defaults | Unapproved proposal without measured optimum | Pinned tokenizer boundary and reinjection tests. Verify actual model window and output parameters |
| B's gateway covers factories/SDK/HTTP and all representation calls | Design contract. External dependency internals remain unchecked | Spy on every inventory entry. Keep paths disabled if bypasses are found |
| Local single-writer storage suits the MVP | Design assumption | Partial writes, locks, races, and recovery tests. Narrow scope or reopen persistence ADR on failure |
| History is traceable and default exports are safely anonymized | Design contract | Source hash, locator, redaction, and licensing tests. Verify paper licenses |
| Coding-role path table can be represented in OpenCode2 configuration | Tool facts and planned constraints from the coordinating task. No permission probes in this subtask | Actual version, schema, loading, allow/deny receipts, and shell bypass checks |

## 3. Live Model and Performance Results

| Item | Status here | Reason PASS cannot be claimed |
|---|---|---|
| Complete PaperQA2 dependency installation and actual low-level offline integration | Outside execution of this architecture subtask | Declared Python3.14 support does not demonstrate native/parser compatibility |
| Latency/token/cost improvement | **Unmeasured** | No comparison on matched data, models, and hardware. No percentages claimed |
| PERF-01, 100 contract round trips in ≤2 seconds | Use the coordinating task's actual benchmark receipt. No run here | A threshold and unit-test definitions prove neither attainment nor RAG speed |
| Live embedding/summary/answer and fixed semantic eval | **Unauthorized / unexecuted in this subtask** | Requires approval of provider/model, data, amount, and request count. Stubs test policy only |
| D5 raw supervised OpenCode sessions and student intervention | **Not produced by this subtask** | Documentation logs cannot produce real student sessions or approvals |
| Remote blocking for all six GitHub gate classes and branch protection | **Unverified in this subtask** | Local scripts or YAML cannot replace required checks and failing-PR evidence |

## 4. Rules for Adding Evidence

Each actual validation entry must include execution scope, command/tool, source commit or file version, fixture/eval version, model/replay identity, environment, actual output location, failures/skips/unknowns, conclusions, and limits on extrapolation. Model entries also need actual provider/model, attempt/usage/finish reason, and whether cost is known. Approval entries need a trusted human review source. Never self-report approval.

Document validation, contract tests, upstream offline integration, live semantic eval, and remote gates each require their own evidence chain. Validate revisions on the new version, retain old failures, and preserve planned work as future work.

## 5. Documentation Validation Record for This Round

A documentation consistency check was executed. All 13 Markdown files were nonempty. Relative link and fence checks found no errors. The 27 registry requirements matched 27 trace rows. INV-01 through INV-08 were present, all 13 source numbers resolved, Sources mappings matched, and no private absolute paths were found. Read-only Git checks returned the pinned baseline and no paths changed relative to baseline under `src/paperqa`, `packages`, or the original `tests`. The process exited 0 with no errors. This result covers documents, traceability, citations, links, and frozen paths only. Application execution, model evaluation, actual OpenCode permissions, and remote gates require separate evidence.

## Sources

[1] urn:sha256:6af742d3cbc0973b056a084ba54ff413a5885b1bb4d6a97b0b08b93f64f2ef7e — CS5351-2026-2027-project.pdf (local verbatim extraction, 10 pages)
