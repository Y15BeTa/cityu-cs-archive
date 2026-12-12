# OpenCode API 交接状态

更新于 2026-11-23 11:49 HKT。40 号为只读计划历史。学生批准的 44 号两文件测试准备已经完成，最终稿经监督侧双基验证。29 项新增用例到达缺发布模块的前置断言。本地测试提案待独立同学审批其 GitHub 精确提交。

发布检查工作证据见 [44 号实际提示词](44_OpenCode_D_Release_Gate_Test_Preparation_EN.txt)、[英文提交稿](历史会话/20261123_OpenCode_D_Release_Tests_Submission_EN.md)、[原始会话](历史会话/20261123_OpenCode_D_Release_Tests_Session.json)和 [API 回执](历史会话/20261123_OpenCode_D_Release_Tests_API_Receipt.json)。B 越界 sent 的并行修订见 [45 号实际提示词](45_OpenCode_D_B_Invalid_Sent_Contract_Tests_EN.txt)、[英文提交稿](历史会话/20261123_OpenCode_D_Invalid_Sent_Tests_Submission_EN.md)、[原始会话](历史会话/20261123_OpenCode_D_Invalid_Sent_Tests_Session.json)和 [API 回执](历史会话/20261123_OpenCode_D_Invalid_Sent_Tests_API_Receipt.json)。

- 2026-11-23 10:20:51 HKT 在用户明确授权后投递，10:26:43 HKT 完成。约 5 分 52 秒。会话 `ses_df9d508e9ffewKwpvyPr4d8pg8`，`papertrace-plan`，`deepseek/deepseek-flash` variant `max`。保持 edit、shell、external_directory 三项 deny。
- API 读回的提示词与 40 号原文件逐字节一致。最终 9 条消息，唯一用户消息 `msg_20634c40e001mv4bpHm4jwyMAO`，最终助手消息 `msg_2063577d1001fb4tHfdxJuFHjt`，随后 idle。工具调用仅为读取。一次测试目录读取被拒绝。完成后 HEAD、index、status 与 349 个 tracked 文件 SHA256 一致。
- [40 号原提示词](40_OpenCode_D_Release_Gate_ReadOnly_EN.txt) · [投递回执](历史会话/20261123_OpenCode_D_Release_Gate_API_Receipt.json) · [最终原始会话](历史会话/20261123_OpenCode_D_Release_Gate_Transcript.json) · [英文提交稿](历史会话/20261123_OpenCode_D_Release_Gate_Submission_Draft_EN.md)

## 复核与接续

保留 fail-closed 设计。全部检查通过时仍返回 `blocked / PUBLICATION_COMMIT_UNAVAILABLE`，以待核对的发布事务为显式阻塞。已读快照只对所捕获的数据负责。A、C 与未来 E 的一致性保证需要各自提供真实证据。

1. 统一步骤与 outcome 表。草稿引用的证据来源或版本失败应落在同一个检查阶段。用现有 `assess_eligibility` 时，说明如何构造 `AnswerRequest`，如何映射 scope、缺已批证据与 provenance 异常，以及如何只通过单次捕获读取投影。
2. 将超出草稿 approved 的 sent、超出 sent 的 cited 放在 `AnswerDraft` 合约验证组。运行时负例使用结构合法的草稿和不匹配的可信当前数据，例如草稿中多一个历史已批 ID、通过保留结构关系的方式引用该 ID。
3. 将单次读取保证写成只针对捕获结果。除非 port 明确保证组合视图的一致性，避免声称 A/C 快照是在一个时点同时获得。两个候选文件均不存在。当前工作树没有 `.venv/bin/python`，执行阶段须用已核实的现有解释器。

## 监督修订后的测试范围草案

以下口径优先于原计划。只拟新增 `test/offline/test_answer_release.py` 与 `docs/team/designs/module-D/20261123-d-release-gate-plan.md`，当前停在学生确认测试范围前。

- `ReleaseGate.check` 重新验证 `AnswerDraft`，对非 draft 返回 `DRAFT_NOT_RELEASABLE`，不读取 port。对合约有效的 draft 只调用一次 `read_current(question_id=...)`。以返回的 snapshot、evidence 与草稿的 question/answer ID 构造 `AnswerRequest`，注入同一次时钟读数。直接将 projection 传给 `assess_eligibility`，只消费该函数返回的 revision、digest 和 accepted 集合。不要在外面再读取 projection 属性。
- 依次比较 snapshot ID、评估 projection、比较两个审核 token、检查草稿声明的证据与引用。把 `ProjectionScopeMismatchError` 映射到 `REVIEW_SCOPE_MISMATCH`。把 `ProjectionShapeError`、`UnknownAcceptedEvidenceError` 及用于当前已批证据的 `EvidenceProvenanceError` 作为无判定的可信输入错误，保留原异常链。port I/O 和 C ledger 损坏异常原样传播。合约无效的草稿在运行时检查前拒绝。
- 草稿引用的 ID 不在当前允许集合或不具备可信证据记录时，证据检查为 false，引用检查尚未达到。已通过的 snapshot、review 和 answer 检查保留 true。运行时测试使用结构合法的旧证据集。超出草稿自身 approved 的 sent 或超出 sent 的 cited，只测试合约拒绝。空引用仍可用结构合法草稿覆盖运行时拒绝。
- 测试对给定 bundle 的判定、单次读取、首读 token、审核变更前后的顺序行为，以及五项全过仍为 `blocked / PUBLICATION_COMMIT_UNAVAILABLE`。不把跨 A/C 的组装读取解释成同一时点的一致读，也不让 E 消费它作为写入授权。待后续 A/C/E 确定正式获取与发布事务。生成测试、共享诊断提案各自独立。

批准后用已核实的现有解释器收集和运行上述新测试，按原计划复跑关联测试及 Ruff。同一快照里的已有失败单独记录。测试提案精确提交经独立学生批准后，再确定 D 实现范围与 ADR/owner 检查点。PR #22 的独立补测见进度日志和 42 号草稿。

## 历史预检与早期拦截


- 从已安装应用读取CLI实际帮助，无安装/升级/配置修改。可用自带命令：`run --agent ... --format json`、`api`、`session list`；本机服务提供`/openapi.json`。
- `session list`实际读到与桌面相同的现有项目会话。native UI先前点击未成功并报`noWindowsAvailable`，已结束computer-use；API不是绕过UI安全限制，走应用自带接口。
- 新会话：`ses_df9d508e9ffewKwpvyPr4d8pg8`；标题 `Module D deterministic release gate — read-only plan`；项目位置PaperTrace-D-c-adapter，head `ab2df44c575536f9ef5991bc0dfb6bf42b34168c`。
- 角色`papertrace-plan`；沿用桌面现有模型配置`deepseek/deepseek-flash`、variant `max`。本会话额外deny `edit/*`、`shell/*`、`external_directory/*`；没有放宽项目权限，没有使用`--auto`。
- 已准备[40号英文提示词](40_OpenCode_D_Release_Gate_ReadOnly_EN.txt)，31945bytes，SHA256 `6d523cbd270d1b2bafd79e73b103e415f9f79c65c5b5389ce2f12a1a712830a0`。内容为D发布门/审核新鲜度单一只读计划，附共享contracts、D model/service/c_adapter和C当前读取接口摘录；不含凭据或私人材料。它仍是内部项目源码，需要对具体外部provider发送获确认。

## 首次投递前的阻塞记录

`session.prompt`对应exec在创建进程前被auto-review拒绝：将内部源码/治理上下文发往DeepSeek需用户明确确认这份payload与目的地。没有通过其他接口重试或删改payload绕过。

后续API读回：`session.message.list`为空，cost/tokens均0，未启动新模型任务；没有plan结果、测试实现、源码实现或审批。原树349个tracked SHA256、HEAD/status/index逐项不变。

## 再次明确授权前的预检

- 从本机 API 复核了原会话身份、模型、三项 deny 权限、空消息及零 token/cost。40 号提示词 SHA256 与原记录一致。
- 自动审批先拒绝发送。随后收到「明确授权之后的工作」，再次提交审批仍被拒绝。审批要求用户无歧义地批准把含源码的 40 号发送给 `deepseek/deepseek-flash`。两次命令均在进程启动前被拦截。
- [本机 API 预检归档](历史会话/20261123_OpenCode_D_Release_Gate_Preflight.json)和[英文提交稿](历史会话/20261123_OpenCode_D_Release_Gate_Submission_Draft_EN.md)已保存。提交稿记录本轮实际尝试和阻塞状态。
