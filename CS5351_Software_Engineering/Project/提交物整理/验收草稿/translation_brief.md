# Translation brief for batch workers

Project root: /Users/user/Documents/CS5351/Project/PaperTrace
Goal: turn every Chinese prose segment in your assigned files into clear technical English, without changing meaning, structure, or machine-readable values.

## Hard rules

1. Preserve verbatim: fenced code blocks, inline code, file paths, file names, requirement IDs (FR-*, INV-*, COST-*, QA-*, PERF-*, GOV-*, SEC-*), test IDs, commit SHAs, PR numbers, URLs, dates, numbers.
2. Never translate YAML/JSON keys, enum values, status values, metric names, operator strings, or anything written in snake_case, kebab-case, or ALL_CAPS. Translate only human-readable string values (statement, purpose, note, summary, rationale, verification prose).
3. Keep heading levels and their count, table row/column counts, list nesting, and link targets. You may translate link text; never change the target.
4. Translate comments and docstrings, but never change executable string literals or test data.
5. Do not add claims, remove caveats, reorder sections, or "improve" facts. Keep the author's uncertainty and status labels.
6. Write the file in place as UTF-8 without BOM, keeping the final newline.
7. Touch only your assigned files. Do not run formatters, tests, git commands, or edit other files.
8. If a file has no Chinese left, skip it and say so.

## Glossary

- 证据 evidence; 获准证据 accepted evidence; 待审 pending; 排除 excluded
- 快照 snapshot; 审核 revision; 审核事件 review event; 账目 accounting
- 调用尝试 answer-model attempt; 空获准集 empty approved set
- 不变量 invariant; 门禁 gate; 阻断 blocking; 追溯矩阵 trace matrix
- 适配器 adapter; 网关 gateway; 受控回答端口 controlled answer port
- 需求注册表 requirements registry; 验收标准 fit criterion; 优先级 priority
- 发布 release; 草稿 draft; 拒答 abstention; 引用 citation
- 运行策略 runtime policy; 记忆/状态 memory/state; 权限模型 permission model
- 候选方案 candidate option; 评估表 evaluation table; 选项台账 option ledger
- 人工维护 human-only; 人审 human review; 批准 approval; 提案 proposal

## Report back

When done, reply with: files changed, files skipped (no Chinese), and any sentence where you were unsure of the technical meaning. Do not paste the translated text.
