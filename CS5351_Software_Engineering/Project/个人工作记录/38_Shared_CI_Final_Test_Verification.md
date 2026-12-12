# Shared regression diagnostics — 最终测试准备复核

时间：2026-11-23 09:34 HKT。输入：附件8d035e8d与实际两稿。**本轮修订接受：显式状态函数/取消控制及隐藏文件opt-in均已修正，可以结束OpenCode改稿。37号已执行，无需新Plan或Build修订。下一步为39号干净三文件候选的发布确认，当前无新commit/PR。**

## 身份与范围

工作树PaperTrace-shared-regression-tests / codex/shared-regression-tests，HEAD6235c33d460b48d1ff11a10624d1bcd5919ea4f0。09:31HKT只读GitHub API刷新main仍此SHA；这是main查询，不是PR21/其他PR状态刷新。网络受限的初次尝试失败后，通过只读审批命令成功查询。

| 文件 | 行数 | 字节 | SHA256 |
| --- | --- | --- | --- |
| test/offline/test_full_regression_diagnostics.py | 2326 | 94133 | `6d24f8205c8062c6eaf63ea16af011938a56a1ac98bf7bdcd6c2c3c1831acf77` |
| docs/team/designs/shared/20261123-regression-diagnostics-plan.md | 672 | 46074 | `159837757ebc0ca619c60c577975adb46ece2926dd9f38d7e342c2cf6f67b2a4` |

331保护tracked、两setup、学生两稿bytes在验证前后相同，index空。两稿无tab/尾随空白；tracked diff --check另通过。Codex没有写学生测试或设计、源码、共享runner/workflow/ADR/权限。publication副本与真实AI披露另见39号，不进入作者树。

## 独立结果

| 检查 | 实际结果 |
| --- | --- |
| 新文件collect | 71 collected，exit0，无collection error |
| 新文件运行 | 39 passed /32 failed /0 skipped，exit1 |
| existing runner/events50 | 49 passed /1 sandbox ps PermissionError |
| 全离线 | 427 collected；388 passed /37 failed /2 skipped |
| paired排除新文件 | 356 collected；349 passed /5 failed /2 skipped |
| 旧节点比较 | 356旧节点状态全部相同，差集精确新71项 |
| 新/目标Ruff | PASS /PASS |
| 全Ruff | 仅未改公共scripts/paperqa_smoke.py:37 I001 |
| mypy /schema /static preflight /空白 | PASS5文件 /PASS /PASS /PASS |

32新失败=20base-diagnostics marker、6资格函数、5CLI marker、1真实workflow gate-id availability；未声称这些运行时功能已经实现或验证。39通过为10个legacy/subtests/gate控制与29合成workflow检查。5基线失败=4本地收窄setup契约+1ps沙箱；2skip仍为OpenCode不可用。作者full389/36/2、paired350/4/2和existing50通过保留为不同环境观察，不将ps变化归为产品修复。

## 修订验收

- 实际checker接受`failure() && !cancelled()`并绑定精确gate/qualification outcome；旧无状态函数guard现在被拒绝。状态表区分job取消与gate先前已经失败，取消后不上传。
- 隐藏文件输入true/字符串true被接受，缺失/false/字符串false负例被拒绝；六个准确字面路径保持，未放宽为目录或wildcard。
- 上轮四个注释冒充调用/另一root/提前额外上传/skipped gate反例仍全部拒绝。
- CLI/资格函数/collector/真实tamper断言仍因缺marker NOT_REACHED。合成checker验证与官方规则推导不是Actions E2E。
- 不再要求作者增加测试框架或新功能；目前测试准备可冻结。

## 限制与后续

完整上游、产品模型/live/真实语义、native引擎、Actions E2E、独立真人GitHub测试批准、共享实现/ADR与owner安全审查/可信base采纳仍未完成。schema remote_enforcement仍NOT_DEPLOYED_OR_VERIFIED。PR21原批准不能替代本共享测试批准。

证据：`/private/tmp/shared-regression-review38`，含identities、命令/结果、JUnit逐节点比较和focused-probes.json。干净test-only副本验证、冻结patch、PR正文与发布范围见[39号候选](39_Shared_CI_Test_Publication_Candidate.md)。唯一当前状态见[进度日志](进度日志.md)。

同步确认：进度当前摘要/流水/决策D-37与39号候选已更新；腾讯D状态/下一步完整读回文本、父cell与历史尾段/C历史块保持。学生原两稿与331保护tracked/setup始终未改；无新commit/PR。
