# PR 审批材料索引

用途：本会话后续审核同学 PR 的材料入口。当前状态只维护在[进度日志](进度日志.md)；下方证据均为对应日期的历史快照，审批前重新查询 GitHub HEAD/base/reviews/checks。

## 先读哪些材料

1. 教师要求：`../团队资料/CS5351-2026-2027-project.pdf` p10 §6；课程依据索引 `../PaperTrace/docs/sources/course-compliance.md`。D7 包含六类阻断门禁；prompt/model 变更按适用范围要求语义评估。源码批准、CI 通过、允许合并、真实评估完成分别核验。
2. 仓库规则：`../PaperTrace/AGENTS.md`、`Prompt.md`、`architecture-blueprint.md`、`.opencode/rules.md`、`.agent/rules.md`；再读目标模块 `docs/team/module-*.md`、requirements、`contracts.py`、integration-contract 和相关 ADR。已批准测试先于实现，公开披露实际工具身份。
3. 当前远端：`gh api repos/537Lab/PaperTrace/pulls/N`、`pulls/N/reviews`、`commits/SHA/check-runs`。正式 review 指定完整 `commit_id`。旧 APPROVED 必须核验对应 SHA、最新是否 DISMISSED/CHANGES_REQUESTED、reviewer 是否独立。
4. 私人证据：[本轮 #17 审查与后续交接（英文）](历史会话/20261125_PR17_Review_Submission_EN.md)、[原始 API/命令/59 个 PR 快照](历史会话/20261125_PR17_Review_Evidence.json)。本轮只复审 #17，PR 清单用于定位依赖，不代表其他 PR 本轮也已验收。

## 已有审查锚点

| 范围 | 查阅材料 | 复核边界 |
| --- | --- | --- |
| A 基础文献库 #5 → #17 | [本轮英文审查](历史会话/20261125_PR17_Review_Submission_EN.md) | #5 `310ebb3b`；#17 `e69244bc`。本地 398 PASS / 2 OpenCode skip，包含 A 33；POSIX 单写者及合成摄取范围。 |
| A 视图 #30 → #36；入口 #39 → #41 | [36/39 证据](历史会话/20261123_PR36_PR39_Review_Evidence.json)、[41 审查](历史会话/20261123_PR41_Review_Submission_EN.md) | 核查最新累计依赖；入口回环校验及异常脱敏不等于整条生产链路已验收。 |
| Workbench #46 → #52 | [46 审查](历史会话/20261124_PR46_Review_Submission_EN.md) | #46 `167deaa8` 是测试批准；平台 basename 夹具语义修复不等于原生 Windows 实跑。 |
| evaluator #51 → #53 | [51 审查](历史会话/20261124_PR51_Review_Submission_EN.md)、[53 审查及回执](历史会话/20261125_D_PR53_QUAL02_Closeout/review-en.md) | 测试提案与源码分别批准；artifact 绑定、原始请求捕获、实模和评分分别验收。 |
| gate #54 → #56；workflow #55 → #58 | [本轮原始快照](历史会话/20261125_PR17_Review_Evidence.json)、[进度日志](进度日志.md) | #56 已采纳不能代替 #58 审查；OpenCode 只读验证记录不能改称源码由其编写。 |
| B QUAL-02 #57 → #59 → #61 | [B/D 交接](61_BD_Semantic_Evaluation_Handoff_EN.md)、[本轮 PR 快照](历史会话/20261125_PR17_Review_Evidence.json) | 绑定版本化 system、固定 ID、最终原始出站、sent 顺序及账目；不以自比较代替独立预期。 |
| D 账目 #49 → #50 | [实现记录](历史会话/20261124_OpenCode_D_Duplicate_Sent_Fix_Submission_EN.md)、[验收清单](59_D_Integration_Acceptance_EN.md) | 本人参与编写时不代替独立同学审批；失败正文拒绝与合法内部账目保留分别核验。 |
| E 核心 #8 → #65 | [测试复批](历史会话/20261125_PR8_Approval_Refresh_EN.md)、[65 源审](历史会话/20261125_PR65_Review_Submission_EN.md)、[65 原始证据](历史会话/20261125_PR65_Review_Evidence.json) | #8 `1506de96`；#65 `50f356e4` 正式批准，534 PASS / 2 OpenCode skip。E 页面、可信许可签发和最终发布事务另验；#65已于11-25 09:47合入main f90db298；E页面另审。 |
| E 页面 #31 → #66 | [31复批](历史会话/20261125_PR31_Approval_Refresh_EN.md)、[原始证据](历史会话/20261125_PR31_Approval_Refresh_Evidence.json) | #31 `8e4a4d74` 正式批准6050542598；117测试/计划与7e70e139同blob；精确89PASS28缺页面RED、组合149PASS。测试PR保持OPEN/未合并；#66 `34b49b4e`获Approve6051009072，149定向/全离线563PASS2SKIP，五核心CI通过、回归仍运行。见[66源审](历史会话/20261125_PR66_Review_Submission_EN.md)和[证据](历史会话/20261125_PR66_Review_Evidence.json)，仍Draft/OPEN未合并。 |
| 共享 CI Gate 5 #71 | [71 测试审查](历史会话/20261125_PR71_Review_Submission_EN.md) · [证据](历史会话/20261125_PR71_Review_Evidence.json) | `84988882` 已批准；精确 RED、隔离窄路径 30 PASS、组合收集 85。配置实现另审，保持 OPEN/未合并。 |
| 共享 CI Gate 5 实现 #74 | [74 实现审查](历史会话/20261125_PR74_Review_Submission_EN.md) · [证据](历史会话/20261125_PR74_Review_Evidence.json) | `d0811a95` 已批准6052366488；测试/计划同#71，30PASS、666收集。完整团队642PASS/2SKIP/22依赖ERROR仍FAIL；与main冲突，同步后新SHA另审，#71/#74 OPEN。 |
| B 主干继承 #69 → #70 | [70 审查与外部合并](历史会话/20261125_PR70_Review_Submission_EN.md) · [证据](历史会话/20261125_PR70_Review_Evidence.json) | #70 `f9c83518` 审查期间外部合入 `b9f79a92`，本会话未追加批准。隔离构建环境 298 定向 PASS；全量/实模另验，远端红灯未豁免。 |
| D7 分支保护 | [旧审计](历史会话/20261125_D7_Branch_Protection_Audit.json)、[本轮快照](历史会话/20261125_PR17_Review_Evidence.json) | 旧 protected=false 已过期。可读四必需检查与六门禁完整强制不同；详细 strict/review/dismiss 配置按管理员记录核查。 |

## 每次审批闭环

- 锁定完整 HEAD、base、diff、测试批准提交和独立 reviewer；核对 tests/fixtures/plans blob 及冻结/受保护路径，不为求绿改阈值或既批测试。
- 区分测试提案的预期 RED、真实行为失败、收集/缺依赖失败和未执行。只复用明确绑定同一源码与环境的证据；必要时在临时精确快照复跑，保留原工作树。
- 源码审查覆盖失败关闭、权限和版本边界、异常/日志泄漏、账目与持久化一致性；根据变更读取 ADR 与实际工具会话证据。AI 协助如实披露，不虚构学生手动审查或 provenance。
- 按已授权范围提交精确 SHA 的 Approve / Request Changes，读回 review、HEAD 和 OPEN/unmerged；批准后新 CI 的实际结果另记。保持开放，不代合并，不自动启动实模。
- 将英文 review、原始回执、命令和限制留到私人历史；更新进度日志。给用户一段短微信群稿，由用户自行复制发送。

原始凭据、本机路径及私人会话不写入公开仓库。后续版本变化时更新动态进度及新证据，不覆盖旧审查事实。
