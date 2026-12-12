# ADR-002 — Single Entry Point, Independent Fake-Based Development, and Reviewed Upstream Fixes

- **Status: proposed-awaiting-human**. This status records the original proposal.
- **Scope.** Clarify development startup, parallel boundaries for A–E, and the PaperQA2 baseline exception process. FR/INV, shared model fields, the six gate classes, and feature ownership remain as defined.
- **Authoritative entry point.** The delivery package opens at the [root README](../../../README.md). The staged startup instructions are in [`AGENTS.md`](../../../AGENTS.md) and [`Prompt.md`](../../../Prompt.md). [`integration-contract.md`](../../team/integration-contract.md) and the actual `src/papertrace/contracts.py` govern the interfaces.

## Problem

The old module briefs duplicated startup commands, reading order, approval workflows, and integration details. B's upstream adapter could be misread as a prerequisite for D. The upstream freeze could also be read as barring even necessary fixes. This raises startup costs, serializes module work, and obscures the safety exception process.

## Proposed Decision

1. **Use one startup entry point.** The historical process draft `TEAM_START_HERE.md` centralized startup, with `docs/team/startup.md` as a clone and initialization reference. The [root README](../../../README.md) is the delivery package entry point. Plan reads the root startup rules, assigned module brief, relevant registry/contract, and interface agreement. Consult architecture material as needed and keep the required reading finite.
2. **Separate B's mechanisms and D's policies.** B maintains the sole PaperQA2 adapter and neutral retrieval and generation ports. D owns authorization sets, context and budget rules, citation verification, and the release gate. D develops independently against a fake port that records the final payload, calls, and freshness. D can start before B is complete. Direct imports of `paperqa` in D are prohibited. An approved Plan may specify exact read-only upstream source paths for D to check behavior.
3. **Develop against fakes first and evaluate live behavior separately.** All A–E modules may use valid shared contracts and their own synthetic fixtures. Fakes must expose actual inputs, state, counts, and failures. They verify deterministic logic only. Model quality, paper permissions, and remote protections require separate evidence.
4. **Keep the baseline for ordinary feature changes.** The pinned tag/commit is the audit baseline, protected by the existing `frozen_check`. Ordinary module PRs may not change `src/paperqa/`, `packages/`, the original upstream tests, or the dependency lock. Necessary compatibility fixes require a separate ADR and human PR. Explicitly update the `frozen_check` fitness rule and comparison criteria. Provide a reproduction, minimal diff, license/dependency impact, affected owners, positive and negative tests, and affected regressions. Verbal approval alone cannot make the current CI pass. Keep fixes out of business PRs and prohibit parallel authorization systems that bypass the process.
5. **Keep default-deny permissions.** Unlisted paths are unreadable and unwritable by default. Allowlists are scoped to the role and approved plan for the round and may use explicit module directory rules. Once the scope is approved, routine edits, new files, and common offline commands require no per-action approval. State the boundaries of necessary directory globs and verify that resolved paths stay inside the repository. Unconditional allow-all exceptions are prohibited.

## Consequences and Acceptance

A/C/E can proceed without installing real PaperQA2. D can verify zero calls, the three sets, and freshness first. B remains responsible for the only upstream call boundary. Interface and safety changes remain subject to the integration contract, requirements traceability, and ADR review. Build, dependency installation, model calls, external networking, permission changes, and upstream writes require separate authorization. Treat this as a proposal until students accept it. Preserve proposed/blocked status without measured results and leave PASS unclaimed.
