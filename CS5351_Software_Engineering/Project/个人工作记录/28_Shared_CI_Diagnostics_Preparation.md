# 共享 CI 回归诊断准备

记录快照：2026-11-23 06:31 HKT。28号提示词已执行；当前后续见[29号审查](29_Shared_CI_Diagnostics_Plan_Review.md)及进度日志。本页保留初次准备证据，未改公共脚本、测试或CI。

## 已确认

- PR #21 精确 head `ab2df44c575536f9ef5991bc0dfb6bf42b34168c` 已获独立 APPROVE：Review `6014854354`，537Lab，2026-11-23 06:26:32 HKT；`test-approval` 已通过。PR 仍 Draft/open/unmerged，无需再次催本项审核。
- 历史动作：28号已发送并收回部分Plan；不要重发。下一步为29号一次聚焦修订，保持Plan。
- generation 的 B 引用语法及越界 sent 决定仍待答复；本次批准不扩及 generation 或共享门禁实现。

## 固定诊断证据

目标：PR21 / target ab2df44c / trusted base 6235c33。已捕获完成的 run `45075430367`、job `137371485693`；该 run 后续已重跑，必须绑定 job/attempt，不能以 run ID 混用结果。

| suite | collected / selected | 原生 outcomes | pending-live |
| --- | --- | --- | --- |
| team-offline | 427 / 427 | 426 passed / 1 failed | 0 |
| team-runtime | 1 / 1 | 1 passed | 0 |
| upstream | 377 / 368 | 324 passed / 82 failed / 7 skipped / 1 xfailed | 9 |

无 collection/configuration errors，missing_prior=[]，inputs_unchanged=true；artifact API 返回0。当前缺失败 nodeid、phase 与断言详情。82 是报告计数，不等于82个不同失败测试；414个 outcome 事件超过377个收集节点。源码可证聚合按 report 计数，具体多事件来源仍待真实诊断。不把远端1失败等同本地 ps 失败，也不把上游失败全部归因继承。

06:31快照：review触发 run `45077741441` 的 regression 仍 IN_PROGRESS；旧 run 的重跑回归已 FAIL但未重新提取明细，不把上表计数冒充这两次新执行的结果。两组 test-approval/schema/ai-log SUCCESS；static FAIL、semantic FAIL。已捕获静态日志与本地候选 stdout 同SHA256 `409a1e341be8fedccc9ace82ff031fd68d5879ec169d344ef94033624f2bc7ca`，支持公共 I001 归因。semantic 仍缺真实run证据，未授权真实评估。

## 证据缺口与最小方案方向

1. `full_regression.py` 仅聚合 runtest report，丢失运行期 nodeid/when/longrepr；现有 stdout/stderr/report 已写到 suite output，但门禁最终只公开哈希。
2. `ci.yml` 从可信 `.control` 执行 against `target`；文件实际在 `target/.local/full-regression/`，工作流无上传步骤。仅改候选脚本不会让可信基底执行新诊断逻辑。
3. 方案应增加有界、最小化、可归属的失败事件诊断及精确文件传输；保留原计数、选测、超时隔离与失败结论。报告缺失/截断/上传失败须明确；不可凭缺日志变绿。
4. 先提出独立诊断测试文件与合成负例；随后由共享维护者按 tests-first 与安全路径流程审查，再实现/adopt进main。CI、gates、full_regression属保护路径，D角色和PR21批准不能直接授权改动。

## 证据入口及验证边界

- 原生结果：`/private/tmp/d-c-adapter-after/pr21-regression.json`、`pr21-regression-summary.json`、`pr21-regression.log`。
- 审批与运行快照：同目录 `pr21-diagnostic-preflight.json`、`pr21-diagnostic-refresh.json`。
- 六个相关tracked文件与trusted main blob一致，身份列在28号英文提示词；本轮只读检查未执行全回归、安装依赖或调用产品模型。
- 27号保留发布历史，当前交接唯一入口仍为 [进度日志](进度日志.md)。临时原始证据丢失后需重新抓取/验证，不能把历史结果冒充新运行。

同步完成：PR21正文与本地27号正文存档逐字核对，仍Draft/open且head未变；腾讯本人D状态/下一步新块 `VdDeIfjgS2LPli5HwTh5zd` / `7fiiBZLb4lm2z4JNFUbk7z` 已逐字读回，父cell正确、C历史块/B协作历史尾段均保持。进度日志已更新，无额外微信群消息。
