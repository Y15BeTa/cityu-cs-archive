# 共享回归诊断测试准备：隔离设置与基线验证

时间：2026-11-23 07:02 HKT。阶段：**READY for OpenCode test preparation**；学生已直接批准30号范围及监督隔离设置。Codex仅设置与验证，学生两文件仍由OpenCode撰写。

## 执行身份与范围

- checkout：`/Users/user/Documents/CS5351/Project/PaperTrace-shared-regression-tests`
- branch：`codex/shared-regression-tests`
- HEAD / 设置时刷新可信main：`6235c33d460b48d1ff11a10624d1bcd5919ea4f0`
- 既有解释器：`/Users/user/Documents/CS5351/Project/PaperTrace/.venv/bin/python`，CPython 3.14.8 / pytest 9.2.0；无安装、新环境或B/D donor源码。
- OpenCode新会话选择 `papertrace-build-D`：本隔离树内该角色明确改为共享诊断测试准备，精确两文件可写。
- 两个目标（尚不存在）：`test/offline/test_full_regression_diagnostics.py`、`docs/team/designs/shared/20261123-regression-diagnostics-plan.md`。运行时合成fixtures限tmp_path。
- 禁止共享runner/workflow/src/ADR/已有测试/日志/依赖修改、Git写入/提交/push/PR/Review/merge、上游完整回归、live/产品模型及安装。

## 本地配置与保护

仅新树 `opencode.jsonc` 与 `.opencode/permissions.jsonc` 的papertrace-build-D角色发生修改；其他角色与全局设置语义不变。必要tracked上下文可读，其余保护路径不可写。两个本地setup文件不得进入后续发布。

| 文件 | SHA256 |
| --- | --- |
| opencode.jsonc | `43b33376c8f73ebd5a451adeedebad160ee5cf4a6085d4db2ea7da234b8c87a1` |
| .opencode/permissions.jsonc | `738aef12ad975f7170369c62adf30a0f41ff508bd9caa68d35a911001090dc30` |

331个受保护tracked文件保持原始main bytes；index空。九个旧worktree的HEAD、status和各自两setup hashes全部保持原样，最终独立复核通过。精确edit allow/deny matcher及portable static preflight通过；不称native引擎工具E2E已验证（可执行文件不可用）。

## 实测基线

| 检查 | 退出码 | 结果 |
| --- | --- | --- |
| 完整test/offline（新测试未写） | 1 | 356 collected；349 passed / 5 failed / 2 skipped，51.61s |
| 既有runner/events/runner源码目标Ruff | 0 | PASS |
| 全配置Ruff | 1 | 仅未改scripts/paperqa_smoke.py:37 I001 |
| mypy | 0 | PASS，5源文件 |
| schema | 0 | PASS；remote_enforcement NOT_DEPLOYED_OR_VERIFIED |
| portable static preflight | 0 | PASS，无模型启动 |
| tracked diff --check | 0 | PASS |

失败节点：

1. `test/offline/test_opencode_configuration.py::test_human_only_rules_are_present_in_the_discovered_project_instructions`
2. `test/offline/test_opencode_configuration.py::test_role_permissions_allow_owned_work_and_restrict_shared_or_sensitive_paths`
3. `test/offline/test_opencode_configuration.py::test_role_permissions_separate_course_manifest_from_engine_configuration`
4. `test/offline/test_opencode_configuration.py::test_rules_are_embedded_in_every_active_agent_system`
5. `test/offline/test_full_regression.py::test_timeout_stops_owned_test_descendants`

前四项要求原宽D写权限，与本地收窄setup相冲突；不改既有断言或放宽权限求绿。第五项在177行启动ps时PermissionError [Errno1] Operation not permitted，为本监督沙箱观察，不是新诊断RED或远端上游失败归因。两skip是OpenCode executable不可用。作者以后实测必须另记，不能把环境变化称为本代码修复。

## NOT_RUN与停止点

学生两文件尚未生成，其收集/行为/Ruff均NOT_RUN。完整上游、live/产品模型、真实语义、native引擎工具E2E及GitHub Actions均未运行。本轮仅刷新main身份，未刷新PR21/其他PR；它们的状态仍是进度中注明时间的历史快照。未提交/push/建PR/Review/merge或发送微信。

下一步：在新checkout的新OpenCode会话选papertrace-build-D，发[已启用30号英文prompt](30_OpenCode_Shared_CI_Test_Preparation_EN.txt)全文。只写测试与设计，运行精确允许命令后停止，把报告交回监督。后续测试发布、精确独立Approve、共享实现/ADR安全审查与可信base采纳分别处理。

## 私有证据与接续

`/private/tmp/shared-regression-tests-setup31`：setup-manifest.json、tracked-before.json、old-worktrees-before.json、final-protection-check.json、baseline-offline.xml/log、baseline-summary.json、static-results.json及分项日志。基线摘要重建节点名省略.py，正确完整节点以上表为准。临时证据不发布；丢失后重新核验，不将记录冒充新实测。

英文prompt含完整精确离线命令及本地解释器。公共设计不得照抄本机路径、私有交接或权限配置。唯一动态真源：[进度日志](进度日志.md)。

## 同步闭环

腾讯本人D状态块KfdjWH5K1RIc0gsALB0pia与下一步块xC5jcGAOVQ0t6ZxgCMorIx已局部更新；读回文本与父cell逐一匹配，11/22 20:17起历史尾段与C历史块GFS7713SI86ELDf4fSX59L保持原样。进度日志当前摘要、下一步、流水与D-33决定已更新。本轮无微信发送。
