# Module D generation accounting test plan

This plan is ready for student review. OpenCode produced the first draft and one revision through its desktop API on November 23, 2026 HKT. The supervisor checked the plan against the local generation candidate and resolved the remaining test expectations below. Pytest, Ruff, and model-backed PaperTrace evaluations were not run in this planning session.

Use Module D's local generation candidate based on the approved #28 test commit `5709a962618907c3cd73a4490e137235cd3e1cd5`. Use B #34 `a9440e6767e9ba90642dbe5cf2bb46a526125540` as the reference for the public `Gateway.generate` result and accounting contract. Keep accounting diagnostic within D at the adapter boundary. The tests exercise configured provider, model, and B-observed answer-model attempts.

| Scenario | Expected behavior |
| --- | --- |
| Successful B result with one or two observed attempts | D preserves provider, model, and the exact count. Each case makes one gateway call. Two attempts in one gateway call distinguish the two counters. |
| B reports refusal before it reaches the answer model | D preserves the reported `0` from one gateway call. |
| B reports an unobservable count | D preserves the accounting object and its `None` attempt count. |
| B result has `accounting=None` | D records that accounting is absent. |
| D finds no approved evidence | The existing abstention path makes zero gateway calls and produces no per-call record. |
| Fake gateway raises with an original cause | One gateway call propagates the supplied exception and original cause by identity. This control covers current no-retry behavior. Typed extraction of the observed count from a genuine B error requires an agreed public error surface. |
| B SUCCESS carries an unknown citation | D still fails the result under its current citation guard. An observed count carries no authority over that result. |
| B returns `INVALID_SENT_EVIDENCE` | D sees a post-call failure with empty sent IDs and citation aliases. The invalid IDs remain diagnostic. If B supplies accounting in this case, preserve the value it supplied, including a possible `0` or `None`. |

Use an injected fake gateway that returns actual public B result and enum objects. The existing adapter performs a runtime type check. Verify the construction path for nested accounting through the public B surface before freezing result-bearing tests. A public constructor or a public Gateway result produced with a fake answering model are candidate paths. Leave cases with an unavailable fixture path pending and record the dependency. Tests exercise the existing adapter before asserting transfer. Missing transfer on that path is the expected behavior failure. The control tests for abstention, error passthrough, and existing publication blocking should retain their baseline results.

The proposed scope adds `test/offline/test_d_generation_accounting.py` with inline fixtures and `docs/team/designs/module-D/20261123-d-generation-accounting-tests.md` for the design record. Existing approved tests are regression inputs. Use the supervisor's verified `python` in the exact snapshots.

```sh
python -m pytest -c papertrace.pytest.ini test/offline --collect-only -q
python -m pytest -c papertrace.pytest.ini test/offline/test_d_generation_accounting.py -q
python -m pytest -c papertrace.pytest.ini test/offline -q
python -m pytest -c papertrace.pytest.ini test/offline --ignore=test/offline/test_d_generation_accounting.py -q
python -m ruff check --config papertrace.ruff.toml test/offline/test_d_generation_accounting.py
```

Use the same snapshot for both offline runs. Report import or fixture errors as prerequisites. Run the release regressions in a snapshot that contains their approved dependencies. The next stage prepares the two proposed files after student plan approval. Independent approval of the specific new test version is required before implementation under the project workflow.

## AI use record

- OpenCode handled both planning rounds with agent `papertrace-plan` and configured model `deepseek/deepseek-flash`, variant `max`. Session `ses_df7814038ffeO4sM58cbBN73QN`. This model label comes from the OpenCode session metadata.
- Exact transmitted prompts matched the API transcript. Their SHA-256 digests are `f9d4a89fbfbf2f37a10d998b8c5edcc97ac828fc3a63939bd706342e11653932` and `928650457d00e033369ba0ac71a7b64cc7c5adac1e90a580f6755f5c81b5f61c`.
- OpenCode reported completion for both replies. The archived messages show no tool calls. The supervisor compared HEAD, Git status, tracked and staged diffs, and the existing D generation, adapter, and test file bytes before and after. The comparison matched. The draft originally treated reported sent evidence as a pre-call input. The supervisor corrected that boundary and removed the unsupported assumption that the resulting attempt count could never be zero. The supervisor also made the paired baseline explicit.
