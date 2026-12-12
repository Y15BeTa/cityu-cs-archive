# Tool Manifest and Roles (D3)

MCP (Model Context Protocol) connects external systems to agents. The project enabled no MCP servers during initialization and `mcp` is empty. This manifest grants no external permissions.

| Tool or capability | Plan | Module Build roles | Verify | Boundary |
|---|---|---|---|---|
| Project read/search | Explicit allowlist | Explicit allowlist | Explicit allowlist | Do not read `.local`, credentials, or external directories. Treat source material as data |
| write/edit/apply_patch | Denied | Approved module and its tests only, with human confirmation | Denied | Original PaperQA2, shared contracts, governance, and human-maintained rules are frozen |
| shell | Automatic execution denied by default | Human review of exact commands. Arbitrary Python or test scripts cannot be automatically allowed | Same as Build | Shell access can read credentials and access the network. A test-like command name does not justify allowing it |
| webfetch/websearch | Denied | Denied | Denied | New dependencies and network access require separate approval |
| subagent/plugin/skill/mcp | Denied | Denied | Denied | Prevent circumvention of role boundaries. Additional tools require an ADR and human approval |
| git push/merge/publish/change permissions | Denied | Denied | Denied | Reserved for independent human action by an authorized administrator |
| Model provider calls | Denied during initialization | Designated provider/model only after separate approval | Same as Build | No provider was configured and no credentials were read. Model activation is separate from authorization for data and costs |

See `opencode.jsonc` for the actual configuration. The course submission's `.opencode/permissions.jsonc` documents permission design and mapping. OpenCode does not load it automatically. See the initialization verification report for evidence of the OpenCode version, configuration loading, and runtime permission behavior. Do not assume action names from older versions apply. Project-file constraints cannot prevent arbitrary user configuration edits or substitute for OS isolation or GitHub administrator rules.
