# Check captured evidence before publication

Test approval PR: #24
Architecture decision: docs/architecture/adr/001-architecture.md

D revalidates an eligible answer draft and checks its snapshot, review revision and digest, evidence membership, and citations against a single captured view. A view that passes still yields `PUBLICATION_COMMIT_UNAVAILABLE` until the application and E provide a final consistency check and a publication transaction.

The implementation commit is `6a98c9c7b2069c8329237c15e82bdbf60097c5c7`. The approved test head `f0b251fad52061a0d60e0674f078b2e63d1c81fb` is its direct parent. GitHub review `6016556804` approved that test head on November 23, 2026. The approved test, fixtures and plan retain their original bytes. Six D source files and their supporting records come from independently reviewed PR #21 at `ab2df44c575536f9ef5991bc0dfb6bf42b34168c`. The new implementation is `release.py`. The candidate includes the inherited disclosures and adds two entries for the release work.

The local candidate passed the offline suite with 454 passed and 2 skipped, including all 29 approved release tests. Targeted Ruff, mypy for 12 source files, schema, AI-use log, and whitespace checks passed. The prior full Ruff run reported the shared `scripts/paperqa_smoke.py:37` import ordering issue. Full upstream regression, live model evaluation, and implementation GitHub Actions are pending.

ADR-001 is included at its existing limited approval scope. Please explicitly record whether that decision covers the deterministic release check and review this exact implementation commit. The future publication transaction, a live model run, and merge readiness each require their own evidence. Keep PR #24 open during implementation review.
