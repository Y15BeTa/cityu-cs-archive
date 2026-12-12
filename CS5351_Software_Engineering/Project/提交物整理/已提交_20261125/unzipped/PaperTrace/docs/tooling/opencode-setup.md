# OpenCode v2.0.12 Restricted Development Workflow

This guide applies to the OpenCode native v2 configuration specified by the repository's `$schema`. Use `permissions: [{action, resource, effect}]` and agent-local lists of the same shape. Do not apply v1 `permission` or `instructions` settings. Static checks inspect `.opencode/permissions.jsonc` as a manifest. OpenCode does not load it automatically. The engine reads `opencode.jsonc` and discovers project instructions through the root `AGENTS.md`.

## Students Decide Models and Credentials Separately

`opencode.jsonc` intentionally leaves `model`, `provider`, and the `provider.use` deny policy unset. This permits approved coding models students configure separately and does not select or call a model. Students authorize their own OpenCode use and confirm the model, data transmission, costs, call counts, and retries. Keep API keys, `.env`, and private authentication data out of the project, test output, and this guide.

The development assistant's coding model and the LLM that PaperTrace calls at runtime for papers and documents are separate. Development assistant provider configuration does not authorize product calls or change the product's human approval, citation, or budget governance. Offline verification uses only a local fake OpenAI-compatible endpoint and an explicitly synthetic token. No real provider or paid model was used.

## Plan → Test Preparation → GitHub Test Approval → Source Build → Verify

1. In the PaperTrace root, inspect `.opencode/rules.md`, `AGENTS.md`, `.agent/rules.md`, and `Prompt.md`. Running `opencode` directly defaults to `papertrace-plan`. Plan is read-only, produces an exact single-module plan, and stops.
2. The student personally reviews and approves the exact plan. The corresponding `papertrace-build-A` through `papertrace-build-E` role then generates only that module's independent tests/, fixtures/, and design records. Writing anywhere under `src/` is strictly prohibited even if native tool permissions allow source paths. Approved offline tests may show RED.
3. The test proposal PR may remain open and RED. Approval requires no merge. Another student who did not implement the tests must actually Approve the PR in GitHub against the specific test commit. Until genuine approval, Build must refrain from writing any module src.
4. After approval, create the implementation PR from a branch off the test head and include the exact field `Test approval PR: #N` in its description. The same module Build role can then implement the source, followed by independent verification using Verify. Rejection, silence, fake review, or role/permission alone grants no authorization.
5. Once the student confirms module scope and exact routine offline commands, routine edits within scope need no file-by-file authorization. Independent GitHub approval of the specific test commit remains mandatory. Stop immediately on overreach involving shared contracts, other modules, dependencies, paid calls or fees, security-sensitive paths, or budget.

Role permissions define which roles and paths tools can access. They establish neither human identity nor approval. The prohibition on writing src during test preparation is a behavioral rule and adds no role, automated phase gate, OS sandbox, or identity service. OpenCode path matching is lexical. Preflight can reject symlinks present at check time and cannot prevent later replacement or guarantee permanent isolation.

In these one-shot examples, replace `approved-provider/model-id` with a coding model identifier the student has already approved and configured. No credentials are supplied.

```sh
opencode run --agent papertrace-plan --model approved-provider/model-id \
  "Read Prompt.md and AGENTS.md. Plan only the single module I specify, then stop for human review."

# After plan approval, prepare tests only. Begin source Build only after another student approves the specific test commit in GitHub.
opencode run --agent papertrace-build-A --model approved-provider/model-id \
  "Attach the approved plan and generate only A's tests, fixtures, and design records. Do not write src."

opencode run --agent papertrace-verify --model approved-provider/model-id \
  "Inspect the diff and verification results read-only. Identify negative cases, unverified items, and limits. Do not approve."
```

These commands do not automatically verify identity or approval. Roles such as `papertrace-build-A` do not authorize bypassing Human Review. Keep secrets and private approval material out of command history. Where the agent needs approval material, provide only non-secret version, scope, or status references.

## Static Preflight and Actual Engine Probes

```sh
# Default: portable read-only static check. Does not start OpenCode, models, or network requests.
.venv/bin/python scripts/opencode_support.py

# CI should call the trusted base script and explicitly inspect the target checkout.
.venv/bin/python scripts/opencode_support.py --root "$TARGET_CHECKOUT"

# Optional on macOS: read back OpenCode v2 configuration and query permissions without starting models or tools.
.venv/bin/python scripts/opencode_support.py --verify-runtime \
  --binary "$HOME/.opencode/bin/opencode" --root "$PWD"
```

`--root PATH` checks governance markers and synchronization for `opencode.jsonc`, `.opencode/permissions.jsonc`, `.opencode/rules.md`, and `AGENTS.md` in the specified checkout. It also checks agent and manifest roles, candidate reads and writes, protected and sensitive paths, the command allowlist, symlinks, and traversal. It reads only configuration and rules, reads no environment credentials, and starts no model. On failure stdout emits JSON `status: FAIL` and the exit code is nonzero. CI can keep the trusted script outside the checkout, as shown below.

```sh
python "$CI_CONTROL/scripts/opencode_support.py" --root "$TARGET_CHECKOUT"
```

Never execute the gate script itself from an untrusted target checkout. `--verify-runtime` probes `/api/config` and `/api/session/.../permission` on the actual installed OpenCode. It invokes no model or file tools and does not constitute tool E2E testing.

## Reproducible Offline Tests

```sh
.venv/bin/python -m pytest -c papertrace.pytest.ini -q \
  test/offline/test_opencode_configuration.py

.venv/bin/python -m pytest -c papertrace.pytest.ini -q \
  test/offline/test_opencode_workflow.py

.venv/bin/python -m pytest -c papertrace.pytest.ini -q test/offline
.venv/bin/python -m ruff check --config papertrace.ruff.toml src/papertrace test/offline scripts
.venv/bin/python -m mypy --config-file mypy.ini src/papertrace
.venv/bin/python scripts/gates.py --gate schema
```

`test_opencode_workflow.py` starts a deterministic loopback-only fake and uses OpenCode v2.0.12 in a disposable checkout to run Plan, test-only preparation in the same Build role, source Build after simulated test review, and Verify. The fake tools first change only tests and observe RED, assert that the source is unchanged, then simulate review and verify successful module-local source writes, denied cross-module writes, and GREEN tests. The test review uses a simulated fixture and carries no genuine student or GitHub approval. It establishes no model compliance, identity, or automated source-phase gate. Native path permissions still allow the module's src. The ban on early src writes is behavioral. Matching is lexical, and symlink preflight checks only the current state. macOS `sandbox-exec` restricts only this verification process. Public JSON substitutes `<repo>` or `$HOME` for personal absolute paths. Exact argv is retained only in `.local/unblock/opencode/workflow-commands.json`, without process environment or keys. E2E skips without OpenCode or macOS. A skip does not count as a pass.
