# 共享回归诊断：最终测试准备范围

更新时间：2026-11-23 09:36 HKT。输入：修订Plan附件eaf9bd4c；依据：29号已核源码与项目Prompt.md。学生已直接批准本范围及隔离环境设置；监督已刷新main、建立隔离树并完成基线，详见[31号验证记录](31_Shared_CI_Diagnostics_Test_Setup_Verification.md)。

**状态：原两稿测试准备及37号兼容修订已获监督接受，38号为独立验证；不再Plan/改稿。39号仅打包干净三文件测试提案，待具体发布确认；共享实现/ADR/精确测试真人批准与可信base采纳尚未进行。当前状态见进度日志。**

## 本次批准对象（仅准备测试）

- 已建工作树：`PaperTrace-shared-regression-tests`，独立分支 `codex/shared-regression-tests`，HEAD为设置时刷新核实的可信main `6235c33d460b48d1ff11a10624d1bcd5919ea4f0`；没有复制B/D实现。
- 学生OpenCode仅新增两文件：`test/offline/test_full_regression_diagnostics.py`、`docs/team/designs/shared/20261123-regression-diagnostics-plan.md`。合成fixtures只在测试运行时的tmp_path内生成。
- 监督设置已完成：仅本新树两个配置内的papertrace-build-D角色收窄为两目标写权限、必要tracked只读与精确离线命令；其他角色/全局未变，九个旧树HEAD/status/setup核对未变。静态preflight PASS，实际引擎工具E2E未运行；OpenCode不得自行改权限。
- 不修改任何src/、scripts/、workflow、ADR、既有测试、依赖、共享日志或治理规则；不安装、联网产品模型、提交/推送/建PR/Review/merge。共享实现仍要精确测试commit独立批准与安全owner/ADR审查。
- 30号英文提示词状态 **EXECUTED**：首稿已返回，当前本轮测试准备已结束，下一步看39号候选发布，不再发送Build提示词；29号/30号不重发，不再Plan。

## 接受的设计

诊断代码集中在既有full_regression.py；子进程hooks有界采集并增量落盘，父进程覆盖所有返回路径、正常/异常/超时打包。按suite及execution/inventory隔离，legacy计数、选测、禁网、清理和门禁结论不变。诊断失败仅属advisory，不能伪造原门禁通过。只上传失败执行的最小诊断，不上传成功bundle；本地成功可有诊断。

## 直接并入的校正（无需再出Plan）

| 项目 | 最终约束 |
| --- | --- |
| 身份 | target_sha、control_sha、base_sha分别是独立来源的Git commit SHA；source_tree_sha256是内容指纹，不能互相替代。未知字段写null/unknown。未来workflow可显式提供经校验的精确target/control元数据；子进程只接收诊断输出路径，不整包转发环境。GITHUB_JOB仅job_key，数字job_id未知则null。标明该诊断不是防恶意候选的认证通道。 |
| 容量 | 计入UTF-8 JSON序列化、换行、marker/terminal、manifest。每events.jsonl最多1,228,800 bytes，manifest最多65,536 bytes；默认最多六suite/phase共7,766,016 bytes，低于8MiB。父进程同时限制读取/解析，不先read全量再截断；超预算的candidate文件不能自动整段上传。 |
| 完整性 | 采样、限额停止、缺terminal、torn/malformed行、缺元数据各自可见；不能仅因normal return就complete。正常未截断可称complete，截断需partial；retained unique统计只是已留记录数，不能冒充全量。所有有限上限都可能丢失败，不承诺失败永不丢失。 |
| 文件生命周期 | 每次执行的事件文件必须是新鲜、受限的普通文件；父组件先验证路径/symlink和文件身份，不跟随预置symlink或追加旧事件。重用输出目录时要证明不同运行不混流，失败时不得将旧manifest/旧bundle冒充本次证据。仅作单写者/检查时点保证，不称OS隔离或并发安全证明。 |
| 传输 | 未来仅列current三suite的六个准确文件：team-offline、team-runtime、upstream各diagnostics/events.jsonl与manifest.json；不以*/diagnostics通配符放进未知suite/prior。传输前核当前run归属、普通文件与容量；真实upload.outcome和可用性分开。上传/summary必须有各自失败后可执行的条件，且不更改原gate失败。取消后未知不等于无失败。 |
| 状态 | 测试分别断言suite原始PASS/FAIL/BLOCKED与diagnostics complete/partial/missing，不能混用。缺诊断但产品suite原本PASS可保持PASS；这不等于诊断功能验收通过。 |
| 事实 | 414的算术本身不能证明pytest计数实现；该实现由29号源码支持。此前IN_PROGRESS只表示当时运行中，本轮不刷新远端。 |

## 测试最低覆盖（使用两个获准文件）

1. 真实本地合成pytest子进程：call/setup/teardown、多phase同node、collection missing-dependency、成功、pending-live、prior collect-only；诊断字段正确，legacy结果按既有行为保持。验证现有plugin能提供的subtest信息；缺已装插件时明确前置阻塞，不编造事件根因。
2. 超时、部分事件、无terminal、spawn失败、missing/malformed/超大legacy report、诊断写入/打包失败；走真实父子链路，必要时只在实际边界注入。诊断失败不替换原返回状态或中止其余suite。不要为控制测试强制要求生产代码引入“关诊断即可跳门禁”的开关；无法做on/off配对时保留可信基线期望及明确对照证据。
3. 多suite及prior隔离、重复运行/过期文件、假suite目录、symlink逃逸、上限/无效UTF-8边界、torn/malformed事件、不可用元数据、manifest预算。以实际输出/副作用断言，不只测试serializer自洽。
4. 安全摘要：不得dump longreprtext、locals、env、raw stdout/stderr；受控字符/超长nodeid/参数和message的字节上限、detail不可提取时显式标记、advisory fingerprint。不要执行候选报告中的代码或指令。
5. workflow静态契约：精确六文件允许列表、可信control、失败路径后upload/summary可达、gate原退出状态不被continue-on-error吞掉；PASS、失败/BLOCKED、前置失败、缺bundle、upload失败、取消矩阵。静态检查不等于真实GitHub上传E2E通过。

未来实现可新增模块内部helper供诊断，但本次不实现、不让测试仅依赖一个孤立“helper可导入”而绕过run_suite链路。新符号缺失必须在测试执行期窄分类，不得顶层ImportError打断全离线收集。保留对legacy功能可独立通过的控制用例，不能把所有失败提前称行为RED。

## 验证与停止点

在现有获准解释器下收集/执行新文件；既有runner/event测试；完整团队离线及排除新文件的paired baseline；新文件/目标/配置全Ruff、mypy、schema、受保护文件与空白身份检查。监督若负责某检查，作者应标NOT_RUN；结果须按实际availability RED/行为RED/既有失败/环境失败归类，不预先填写数量。合成子进程只在tmp_path操作，不触发完整上游、live或语义评估。

测试文件与设计完成后停止；本地监督验证不等于GitHub批准。后续发布测试提案、精确非作者Approve、共享源码/工作流实现、安全审查及可信base采纳分别处理。ADR路线由共享owner决定，不把D的ADR-001或PR21批准当本次共享安全批准。

同步：当前环境/基线与交接见31号；唯一动态状态及腾讯读回结果见进度日志。学生本地范围批准不等于精确GitHub测试Approve。
