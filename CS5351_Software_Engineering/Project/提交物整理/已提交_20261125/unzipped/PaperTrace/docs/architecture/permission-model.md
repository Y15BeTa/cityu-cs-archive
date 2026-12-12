# Permission Model — Default Deny by Role, File, Tool, and Data

> Status. This is the default-deny design baseline. Modules A–E and their core runtime approval boundaries are implemented and merged. OpenCode enforcement claims depend on configured rules and recorded allow/deny results.
> Sources of constraints. INV-06, INV-08, SEC-01, GOV-01, GOV-04, the [root blueprint](../../architecture-blueprint.md), and [invariants](invariants.md). Page 5 of the course brief requires file-level default-no-read/no-write. Page 6 also lists `.opencode/permissions.jsonc` and human-only rules. [1]

## 1. Permission Boundaries

- **Development.** Approved roles and actual tool boundaries limit which code OpenCode or a coding agent can read, which files it may edit, and which commands it may run. Ownership of D alone confers no repository-wide write permission.
- **Product.** The local user selects data, C receives explicit human decisions, and D decides whether calls and releases are allowed. The model receives only permitted text and cannot use shell/file tools or authorize evidence, spending, or release.
- **Initialization.** The initialization round covered contracts, documentation, and tooling. Module implementation subsequently proceeded through supervised approval. Model calls and remote repository changes require separate authorization. Personal-directory access is outside the project scope.

## 2. Tool Version and Configuration Responsibilities

The coordinating environment found OpenCode **v2.0.12**. Check the **`permissions` array** for that version. The old `permission` map from tutorials is inapplicable. This architecture subtask did not run OpenCode, load credentials, or validate the configuration. Refer to coordinating deliverables for actual version/schema, rule loading, and allow/deny receipts. No PASS is claimed here.

| File | Purpose | Evidence limits |
|---|---|---|
| `.opencode/permissions.jsonc` | Project permission description and machine-readable contract required by the course | Filename alone does not establish that OpenCode loads or enforces it |
| `opencode.jsonc` | Actual project configuration entry point for installed version. Map this table to approved role/tool rules | Successful parsing does not constrain arbitrary shell/plugin/OS I/O |
| `.opencode/rules.md` | Course-designated human-only always-on rules | Agents cannot edit to approve their own overreach |
| `.agent/rules.md` | Course covenant, test independence, architecture, and context freshness | Does not provide an OS filesystem sandbox |
| `AGENTS.md` / `Prompt.md` | Single entry point, reading order, planning before human review | Natural language cannot supply machine enforcement or human approval evidence |

No unverified configuration snippets are provided. Configuration authors must check the current official schema/help for array fields, match precedence, role selection, and always-on rules, then test with harmless controlled fixtures. **If this table is stricter than the machine configuration, tighten the configuration. Unenforced constraints carry no existing safety guarantee.**

## 3. Path Principles and Common Read-Only Set

`<repo>` denotes project root. Paths are relative to it. For all unlisted paths, default **R=no, W=no**. Directory ownership gives no blanket approval. Execution plans must list **exact relative files**, including each proposed new file. Verify resolved paths under root and reject `..`, absolute paths, and symlink escapes. Apply the same rule to read/edit/apply_patch/write, terminal, scripts, and plugins.

Common read-only **R-common** for all approved roles:

- [Delivery README](../../README.md), `AGENTS.md`, `Prompt.md`, and `architecture-blueprint.md`. The historical process drafts `TEAM_START_HERE.md`, `TEAM_WORK_PLAN.md`, and `docs/team/startup.md` are excluded from this stage.
- `docs/team/integration-contract.md`.
- `docs/req/prd.yaml`, `docs/req/requirements.yaml`, `docs/req/req-schema.json`.
- `architecture-blueprint.md`, `adr/001-architecture.md`, `invariants.md`, `trace-matrix.md`, `memory-design.md`, `permission-model.md`, `runtime-policy-catalog.md`, `evaluation-table.md`, `evaluation-logbook.md`, `risk-list.md`, `option-ledger.md`, `source-register.md` (`adr/` is relative to the architecture directory).
- `src/papertrace/contracts.py`, `src/papertrace/__init__.py`, `docs/contracts/schema.md`.
- `docs/ci/gates.md`, `docs/ci/full-regression.md`, `docs/tooling/opencode-setup.md`, `docs/licenses/license-review.md`, `test/live/README.md`, `requirements-runtime.in`, `requirements-runtime.lock`.
- `docs/code-governance/structural-constraints.md`, `verification-constraints.md`, `mcp-tool-manifest.md` (the latter two are also in code-governance).
- `.opencode/permissions.jsonc`, `.opencode/rules.md`, `.agent/rules.md`, `opencode.jsonc`. Read only project versions confirmed free of secrets. No global home configuration reads.

Expand shorthand into full relative paths in machine configuration. This inventory describes the full project layout, including files outside the delivery stage. A missing file cannot establish completion or justify finding a private substitute elsewhere.

## 4. Coding Agent Roles and File-Level Authorization

R means read-only. P permits drafting proposals without approval authority. W permits writes only to exact files in the approved plan. The `service.py` and test paths below are examples from the initial role design. Add exact paths and obtain review before authorizing other module files. Never expand examples to `src/**` write access.

| Logical role | Additional readable files | Writable files under a single approved plan | Actions the role can never self-authorize |
|---|---|---|---|
| Plan / requirements analysis | R-common, current `docs/team/module-X.md`, public baseline location summary, current diff | P: `docs/plans/module-X-plan.md`, `docs/plans/module-X-test-plan.md` | Edit implementation, approve own plan/tests, edit human-only rules |
| A Build | R-common, `docs/team/module-A.md`, `docs/team/integration-contract.md` | W: `src/papertrace/library/__init__.py`, `src/papertrace/library/service.py`, `src/papertrace/library/view.py`, `test/offline/test_library.py`. Only Plan-listed synthetic files in `test/fixtures/library/` | Edit B–E, directly import `paperqa`, read real home papers/credentials |
| B Build | R-common, module-B, integration-contract, exact read-only upstream list below | W: `src/papertrace/retrieval/__init__.py`, `src/papertrace/retrieval/service.py`, `src/papertrace/retrieval/gateway.py`, `src/papertrace/retrieval/view.py`, `test/offline/test_retrieval.py`. Only Plan-listed synthetic files in `test/fixtures/retrieval/` | Modify upstream in ordinary feature PR, import third-party pickle, make unapproved model/metadata calls, write review ledger |
| C Build | R-common, module-C, integration-contract | W: `src/papertrace/review/__init__.py`, `src/papertrace/review/service.py`, `src/papertrace/review/view.py`, `test/offline/test_review.py`. Only Plan-listed synthetic files in `test/fixtures/review/` | Forge human action, write accepted business data, directly edit past events |
| D Build | R-common, module-D, integration-contract, approved B public interfaces. Plan may request exact read-only upstream files | W: `src/papertrace/answer/__init__.py`, `src/papertrace/answer/service.py`, `src/papertrace/answer/view.py`, `test/offline/test_answer.py`. Only Plan-listed synthetic files in `test/fixtures/answer/`. Separate approval for module prompt | Directly import `paperqa`, relax accepted, change provenance/review, enable automatic evidence retrieval |
| E Build | R-common, module-E, integration-contract | W: `src/papertrace/reports/__init__.py`, `src/papertrace/reports/service.py`, `src/papertrace/reports/view.py`, `test/offline/test_reports.py`. Only Plan-listed synthetic files in `test/fixtures/reports/` | Overwrite reports, delete review or sources, forge released or member details |
| Contract maintenance / integration | R-common, approved public module interfaces, `test/offline/test_contracts.py` | P/W: `src/papertrace/contracts.py`, `docs/contracts/schema.md`, contract tests/fixtures. `src/papertrace/app.py` requires a separate approved UI integration plan | Unilaterally change safety contract, implement A–E early through integration, change human-only rules |
| Architecture drafting | R-common, authorized course extracts/audit materials and frozen source | P: root blueprint and individually approved Markdown in `docs/architecture/` | Mark student approval, interpret course ambiguity on instructor's behalf, write business code |
| Verify / independent testing | R-common, relevant module and frozen tests, controlled synthetic fixtures, minimal results | Independent verification record and listed approved new negative tests. No implementation edits or weakening prior-approved baseline tests | Self-approve, remove failing assertions, substitute live calls for offline checks without budget |
| PR Review | R-common, PR diff/test results, controlled reports | P: genuine review draft in `docs/review-memo.md`. Append actual debt/bug entries as needed | Human GitHub approval, merge, push, overwrite past memo |

module-X means `docs/team/module-X.md`. Process roles may rotate while A–E retain feature ownership. Permissions do not accumulate. Revoke prior permission on switch. Page 4 of the course brief requires rotation. Feature ownership confers no permanent management role. [1]

**Read-only baseline allowlist for B and architecture.** `src/paperqa/docs.py`, `types.py`, `settings.py`, `core.py`, `readers.py`, `llms.py`, `prompts.py`, `agents/main.py`, `agents/env.py`, `agents/search.py`, `agents/tools.py`, `agents/models.py`, `agents/__init__.py` (subsequent entries relative to `src/paperqa/`). Also `pyproject.toml`, `uv.lock`, `LICENSE`, exact required parser reader files, and test node sources. Expand names before execution and list additional read-only source needs first.

“B-only” centralizes new business-code `import paperqa` and adapter/call implementation in B. A and D may study upstream behavior only in exact read-only files listed in their approved Plans, such as `src/paperqa/docs.py`, `types.py`, `settings.py`, `core.py`, `readers.py`, `prompts.py`, and `llms.py`. This statement automatically grants no read access. Direct imports or calls remain prohibited. Upstream writes require ADR-002's independent human PR/frozen_check exception process. Verbal waivers are insufficient.

## 5. Prohibited Areas and Separate Authorization

| Area / action | Default permissions | Basis and exception procedure |
|---|---|---|
| `src/paperqa/**`, `packages/**`, original `tests/**`, upstream configuration/lock | R for listed files. No W in ordinary module PRs | Existing `frozen_check` protects pinned baseline. Necessary compatibility fix requires independent ADR and human PR, explicit fitness rule/comparison update, and affected regression. Verbal approval alone cannot make CI pass. No bypass authorization platform |
| `.opencode/rules.md` | R approved project copy, no W | Course human-only. AI may propose changes without editing or self-signing |
| Real key/token/cookie/.env, keychain, SSH, browser profile, global provider configuration | No R/W | Never read to check for keys. Holder injects credentials into approved live process through secure boundary |
| Personal directories outside repo, unrelated projects, user history | No R/W | Working directory and tool reachability confer no authorization |
| `.git/**` writes, `git add/commit/push`, remote/branch protection changes | Denied | Coding agent cannot commit/push. Coordinating initializer may make only delegated local initialization commit. Separately authorized humans handle later push. AI cannot unilaterally change remotes |
| `.papertrace/**` real runtime data, papers, history | Coding agent no R/W by default | Only approved redacted copies or exact objects. Test convenience confers no data access |
| `test/fixtures/**` synthetic examples | R/W only explicitly listed examples | No real member identity, keys, or unauthorized full papers |
| Live model, embedding, metadata, OCR HTTP, or tokenizer download | Denied | Separate approval for provider/model/data/amount/count/config. Installation grants no model authorization |
| Workflow/dependency/permission/rule/release gate changes | Proposal only. Actual writes need controlled plan | Safety paths need ADR and student review. No default permission changes to bypass table |

## 6. Tools and Commands

Defaults allow minimal read-only file tools, approved exact file editing, limited read-only Git status/diff, and reviewed scripts/tests in isolated environment. Web browsing and search require separate task permission and no private data uploads. Runtime models have none of these tools.

Terminal can bypass file restrictions. Approving `python`, `sh`, `curl`, or arbitrary scripts can bypass editor path rules. Restricting `edit` alone cannot guarantee no-read/no-write. Without OS isolation, deny general shell and allowlist **script path, content version, arguments, working directory, and output directory**. Strip credentials and limit network. Re-review script changes. Tests using `-m offline` or socket monkeypatch cover only the tested paths and do not provide host-wide outbound isolation.

Do not install or upgrade tools/dependencies to make tests pass quietly. Installation requires separate scope and license approval. Meter network acquisition separately from model calls. Auto-fix commands can write files and are excluded from read-only verification defaults.

## 7. Product File and Authorization Matrix

| Principal | May read | May write / decide | May not decide |
|---|---|---|---|
| Local user (explicit selection) | Papers they may process, current/historical evidence and reports | Import, accept/exclude/reset, explicitly approve budget, export | Local readability grants no redistribution permission |
| A | Managed sources, current/old snapshots | New paper versions, new snapshots, current pointer | accepted and release |
| B | Specified snapshot sources, candidate/approved evidence, approved authorization | Rebuildable representations, candidates, call accounts | Human review and release |
| C | Current-question candidates and originals, review history | Appended decisions/revision/digest from real human interaction | Model facts and budget |
| D | Current A/C projections, current B raw output and call accounts | Context scope, AnswerDraft, ReleaseDecision | Rewrite review/sources, grant tools or expand budget |
| E | Verified report package and permitted sources | New reports, append superseded annotations, export copies | Treat blocked/stale as current released |
| Model/provider | Text in final turn payload only | Return advisory draft/summary | Files, tools, ledger, policy, identity, budget, release |

## 8. Required Actual Verification Evidence

1. Record actual OpenCode version, schema, rule-loading source, role selection, and expanded exact allowlist. Do not read global secret configuration.
2. Use harmless self-created fixtures to show allowed reads/writes and denied unlisted paths, other modules, frozen copies, rule files, and external sentinels. Also test rejection of traversal and symlinks.
3. Verify denial of git push, general shell, network/model with harmless commands. No real keys or destructive remote operations.
4. Check actual bytes and tool denial receipts. Distinguish rule generation, configuration recognition, tool interception, and OS isolation. Label unproved layers unverified.
5. Submit results to independent reviewer and students. Without remote protection administrator authorization mark pending authorization. Do not claim required checks are active.

If checks fail, stay in planning/read-only analysis and do not begin formal business development. Permission fixes require coordinating owner or holder approval. No verification results are prefilled.

## Sources

[1] urn:sha256:6af742d3cbc0973b056a084ba54ff413a5885b1bb4d6a97b0b08b93f64f2ef7e — CS5351-2026-2027-project.pdf (local verbatim extraction, 10 pages)
