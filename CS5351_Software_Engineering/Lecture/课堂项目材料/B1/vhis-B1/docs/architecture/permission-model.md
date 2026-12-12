# Permission Model — File-Level Agent Access

> **Purpose** (SA S58B): Define what each agent role may read, write, and what requires human approval. Permission violations → pre-commit hook blocks the change.

---

## Access Matrix

**Default policy: NO READ, NO WRITE — every path must be explicitly whitelisted.** 🟡

| Path | Plan Agent | Build Agent | Human Approval Required |
|---|---|---|---|
| `policy_core.py` | Read | **No access** | Yes — ADR required |
| `tests/` | Read | Read/Write | No |
| `src/safe_ai_adjudicator.py` | Read | Write (guarded) | Yes — if changing `enforce_business_limits()` |
| `prompts/` | Read | **No access** | Yes |
| `docs/architecture/adr/` | Read/Write | Read | Yes — ADRs require human approval |
| `architecture_blueprint.md` | Read | Read | Yes — any change requires ADR update |
| `docs/architecture/*.md` | Read | Read | 🟡 Yes — blueprint changes need ADR update |
| `docs/req/` | Read | Read | 🟡 No |
| `.opencode/` | Read | **No access** | 🟡 Yes (human-only) |
| **All other paths** | **No access** | **No access** | 🟡 — |

*(Rows 1-6: verbatim SA S58B. Rows 7-10: 🟡 inferred extensions to full vhis/ tree)*

---

## Role Definitions *(from SA S33, SA M1 S8)*

| Role | Permissions | Constraint |
|---|---|---|
| **Plan Agent** | Read-only where listed. R/W only in `docs/architecture/adr/`. | Cannot write code. Reads constraints, critiques for gaps. |
| **Build Agent** | Write in allowed paths only. Guarded write on `safe_ai_adjudicator.py`. | Cannot modify `policy_core.py`, `prompts/`, `.opencode/`. |
| **Review Agent** | Read-only: all files. | Reports to human. Cannot modify any file. |

---

## Guarded Write Explained *(from SA S58B)*

"Guarded write" on `src/safe_ai_adjudicator.py`:

| Stage | What Happens |
|---|---|
| 1 | Build agent proposes changes to `safe_ai_adjudicator.py` |
| 2 | Pre-commit hook flags the change for human review **if** it touches `enforce_business_limits()` |
| 3 | Human reviewer inspects the diff before merge |
| 4 | If the change alters plan limits, action vocabulary, or pipeline order → ADR update required |

**Rationale** (SA S68): `SafeAiAdjudicator` is the authoritative boundary. A change to `enforce_business_limits()` can silently alter which claims are auto-approved.

---

## Enforcement *(from SA S58B)*

| Mechanism | What It Blocks |
|---|---|
| **Pre-commit hook** | Any commit that writes to a No-access path (e.g., Build agent writing to `policy_core.py`) |
| **Guarded write flag** | Any commit touching `enforce_business_limits()` — flagged for human review |
| **CI gate** | Any PR modifying a Human-approval path without corresponding ADR update |

---

## Violation Examples

| Scenario | Violation | Response |
|---|---|---|
| Build agent adds `"OVERRIDE"` to allowed actions | Guarded write to `safe_ai_adjudicator.py` | Flagged for human review. If no ADR → blocked. |
| Build agent writes to `policy_core.py` | Write to No-access path | Pre-commit hook blocks immediately. |
| Build agent modifies `prompts/` | Write to No-access path | Pre-commit hook blocks. |
| Plan agent proposes ADR-002 | Write to `docs/architecture/adr/` | Allowed. Human approves before merge. |
| Build agent adds new test in `tests/` | Write to allowed path | Allowed. Test passes CI → merge. |

---

## Connection to Other Artifacts

| Artifact | Connection |
|---|---|
| **ADR-001** | Decides Guarded Hybrid — permission model enforces it at file level |
| **Invariant Register** | INV-003: Build agent No-access on `policy_core.py` is the enforcement |
| **Architecture Blueprint §7** | This document is the expanded source for Blueprint §7 |
