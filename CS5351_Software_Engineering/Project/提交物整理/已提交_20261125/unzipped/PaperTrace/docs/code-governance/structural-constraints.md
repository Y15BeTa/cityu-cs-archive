# Structural Constraints (D3)

Basis includes ADR-001 and proposed ADR-002, both awaiting student approval, `INV-01`–`INV-08`, and the course Project brief, pp. 5–6. This document specifies the target structure without claiming that functional modules or tool permissions have been implemented or enforced.

## Module Responsibilities

- A `library/` owns import state, logical identity, SHA256 versions, and immutable snapshots. Only ready documents enter shared snapshots.
- B `retrieval/` owns the sole PaperQA2 adapter, neutral retrieval and generation ports, and controlled call metering.
- C `review/` owns genuine human commands, the append-only ledger, and revision/digest. Structural fields cannot prove that an actor is human.
- D `answer/` owns approved/sent/cited, deterministic context and budget handling, citation and freshness checks, and the sole release decision. It depends on an observable fake B port and cannot directly import `paperqa`.
- E `reports/` owns immutable research history and export within authorized scope. It cannot change authoritative A/C/D state.
- `contracts.py` is the sole shared data boundary. It must not become a sixth functional module. Thin views only display information and collect actions, and entry points do not duplicate authorization rules.

Leaf modules must avoid circular imports and must not directly import another module's private implementation. Modules hand off through approved neutral ports and the five shared models. Only B may import `paperqa` in new team-authored functional code. The authoritative review ledger, current snapshot, and release decision cannot reside in the UI or `session_state`.

## Traceable Structure

Every Must feature and safety-critical constraint must reference actual `FR-*` or `INV-*` IDs, at least one identifiable test, and the module brief or trace. Every feature needs at least one negative test that fails when its target boundary is violated. Changes to safety-critical semantics, including approval authority, source identity, outbound model traffic and budgets, release gates, permissions, and history, require an ADR and review by affected owners and the student. Editing implementation or tests alone cannot authorize such changes. Once a human approves a requirement or rule change, synchronize the relevant requirements, architecture, tests, permissions, and prompts within one sprint.

## Baseline and Exceptions

Upstream `src/paperqa/`, `packages/`, the original `tests/`, `pyproject.toml`, and `uv.lock` stay at the fixed baseline in ordinary feature PRs under the existing `frozen_check`. Necessary compatibility fixes require a separate ADR and human PR. Explicitly update the fitness rule or comparison criteria, document the issue, minimal diff, licensing and dependencies, and affected scope, and run negative tests and affected regressions. Verbal approval alone must not make current CI pass, and no parallel authorization platform should be added.

**Deny by default.** Every unapproved path has `R=deny, W=deny`. Feature ownership or a candidate directory in a module brief grants no write permission. The current Plan must list exact relative files, tools, and files to create and receive non-author approval. See [`permission-model.md`](../architecture/permission-model.md) for permission boundaries. Record actual tool and version evidence separately. Structural checks do not provide OS sandboxing.
