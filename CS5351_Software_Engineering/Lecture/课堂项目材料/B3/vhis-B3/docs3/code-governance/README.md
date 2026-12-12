# Code Governance — B3

> **Purpose**: Orthogonal constraints that govern HOW the coding agent implements B3 architectural elements. These apply regardless of which B1/B2 element is being extended. Referenced from `vhis/AGENTS.md`.

## Files

| File | Purpose | Consumed By |
|---|---|---|
| `structural-constraints.md` | Module organization, extension rules, traceability, authority boundaries | Build agent, Verification agent |
| `verification-constraints.md` | Test requirements, fit criterion coverage, invariant coverage, regression rules | Build agent, Verification agent, Human reviewer |
| `mcp-tool-manifest.md` | Tool definitions with allowed callers and input schemas. Generated from ADR-005. | Plan agent, Build agent |