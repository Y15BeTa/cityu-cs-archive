# Upstream baseline and scope of this round

The source is https://github.com/Future-House/paper-qa.
The pinned commit is `c692d0dfeac4a0296599f7fe21a253a58b7ac12a`.
The local tag is `papertrace-upstream-baseline`. The full Git history is preserved. Team initialization follows that history and retains upstream authorship. This round preserves `src/paperqa/`, `packages/`, the original `tests/`, `pyproject.toml`, `uv.lock`, and `LICENSE`.

`README.paperqa.md` preserves the original README bytes. `workflows/` preserves the original GitHub workflows with a `.disabled` suffix so Actions cannot automatically trigger upstream release or provider-credential workflows. The team added the root README and `.github/workflows/ci.yml` for project governance and recorded those layout changes separately from upstream core changes.

The upstream remote is fetch-only, with push URL `disabled://papertrace-read-only-upstream` and `push.default=nothing`. After explicit user authorization on 2026-11-13, the team configured the private `origin` at https://github.com/537Lab/PaperTrace and pushed main and three `papertrace-*` tags. The original history and pinned SHA were preserved. Branch protection was inactive at the time because the free plan returned 403.

Consult each package's LICENSE for copyright and licensing terms. Papers and recorded responses in upstream history require a redistribution review before upload. The shared package for this round excluded upstream papers, original course PDFs, API recordings, .git, and credentials. Before uploading the entire repository, review redistribution scope under `docs/licenses/license-review.md`.
