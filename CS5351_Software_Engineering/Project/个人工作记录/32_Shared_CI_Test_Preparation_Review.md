# Shared regression diagnostics：首稿监督复核与一次聚焦修订

时间：2026-11-23 07:29 HKT。输入：OpenCode报告附件a4f02dea及真实两稿。**结论：基本范围与RED实测可信，但暂不接受冻结/发布；保留原稿，由OpenCode按33号在同两文件内做一次聚焦修订，无需再Plan或扩大源码权限。**

## 1. 身份与范围核对

checkout `/Users/user/Documents/CS5351/Project/PaperTrace-shared-regression-tests`，branch `codex/shared-regression-tests`，HEAD `6235c33d460b48d1ff11a10624d1bcd5919ea4f0`。331保护tracked文件与main bytes一致，两setup SHA256与31号一致，index空。没有监督改写学生测试/设计、共享源码、workflow、ADR或权限。

| 文件 | 行数 | 字节 | SHA256 |
| --- | --- | --- | --- |
| test/offline/test_full_regression_diagnostics.py | 1287 | 52615 | `c7eb63a8f6d97345fbe6c276e620b77c12d1e8f67b322b7816141686e575da77` |
| docs/team/designs/shared/20261123-regression-diagnostics-plan.md | 349 | 23534 | `47b0db03ed8f013ceb56c6ff0c0919e144edcc9fa920de4d8c492bdada005f6a` |

两文件直接扫描无trailing whitespace/tab；验证前后hash完全一致。tracked diff --check单独通过，不用它冒充覆盖untracked。

## 2. 独立实测与作者报告区分

| 检查 | 监督实际结果 | 退出码 |
| --- | --- | --- |
| 新文件收集 | 32 collected，无collection error | 0 |
| 新文件执行 | 9 passed / 22 failed / 1 skipped | 1 |
| 既有runner/events 50项 | 49 passed / 1 failed（ps沙箱限制） | 1 |
| 全离线 | 388 collected；358 passed / 27 failed / 3 skipped | 1 |
| paired排除新文件 | 356 collected；349 passed / 5 failed / 2 skipped | 1 |
| 新文件/目标Ruff | PASS / PASS | 0 / 0 |
| 全Ruff | 仅公共scripts/paperqa_smoke.py:37 I001 | 1 |
| mypy | PASS，5源文件 | 0 |
| schema / static preflight / tracked空白 | PASS / PASS / PASS；schema远端强制未部署/验证 | 0 |

逐节点对照：356个旧节点状态全部相同；差集恰为新32项，9通过/22失败/1跳过。22失败确为19个runner marker availability及3个workflow availability；不是19个诊断行为断言已运行。5个baseline失败＝4本地权限配置契约＋1个ps PermissionError。3个skip＝2既有OpenCode缺失＋1个本稿外部subtests插件判断。作者50/0、全359/26/3、paired350/4/2保留为不同运行环境实测，不能将ps节点通过称为修复。

## 3. 发布前必须修正的四项

### A. subtests前提判断错误（test:1169–1186；design §8）

当前实际pytest9.2.0的default_plugins已含subtests，`_pytest.subtests`可导入；外部pytest_subtests虽不存在，不构成内置subtests的阻塞。监督用真实run_suite及默认pytest_socket、未安装/请求旧插件，运行3个内置subtests，collection_errors为空且实际触发失败；legacy outcomes为failed2/passed2（子case与父报告计数），不能把report次数当独立节点数。本稿find_spec外部插件后skip会漏掉可执行覆盖。

修改：使用现有内置能力，无安装/额外插件；保留真实子进程，先证明fixture工作，再让尚缺诊断成为精确availability RED。后续断言须观察subtest失败报告，不能只看到父测试失败就宣称子case覆盖。不得改legacy计数算法求绿。

### B. 故障注入命中错误目录（test:877–925，尤其888）

子进程按“环境值含diagnostics”猜路径。pytest临时目录名本身含test_diagnostics，HOME也满足，最终写到了evidence/home/events.jsonl和manifest.json。监督仅在内存绕过availability断言作注入边界探针（不构成实现验证）：tamper-fired存在，错误HOME两文件存在，真正evidence/diagnostics/manifest不存在。说明sentinel只证明执行过一段代码，没有证明污染了真实诊断流。

修改：从父fixture明确传递预期当前suite/events路径，在子进程写入前验证精确路径/类型/绑定，或对唯一诊断env key及准确值作等价校验；不能凭路径字符串包含词猜测。故障marker须在真实目标写入后产生，父侧核对注入字节/位置确实命中。缺功能时应窄availability RED，不把未到达的故障路径称已验证。

### C. Workflow检查只看子串，无法证明条件语义（test:1226–1287）

监督给原检查函数注入合成YAML（未改真实workflow），以下四种错误全部通过现有三项transport检查：

- upload `failure() || true`：成功也上传；
- upload `failure() && false`：从不上传；
- summary `always() && false`：上传失败后也不会总结；
- upload/summary放在无regression gate的unrelated job：不构成目标门禁诊断链路。

修改：对实际ci.yml regression job定位真实gate、validation、upload、summary及依赖/顺序；用窄且显式的条件契约或安全的受限表达式判定，覆盖PASS、FAIL/BLOCKED、gate前置失败、缺/partial材料、upload失败、取消矩阵，不能实现eval/exec或无限通用Actions解释器。加入上述负向mutant，确保检查器拒绝它们，同时有合理正向fixture；同一检查器必须应用于真实YAML。实际upload.outcome与conclusion不同，不能仅以可能被continue-on-error改写的conclusion声称实际上传成功。

### D. 上传前验证尚未形成可测约束（design §5 + workflow tests）

六个字面路径限制了路径名字，但现有测试/§5没有要求一个实际位于upload前的可信验证步骤核对本轮provenance、普通文件、symlink/逃逸、序列化字节上限及总量；不能从run_suite启动前清理推导传输时仍有效。缺失、旧轮次、越界/非普通文件必须阻止不合格材料上传，同时保留原门禁结果和可达summary。

修改：在同两稿中补最小proposed上传资格交接契约，测试真实runner父链路/拟议验证入口与实际YAML连接；helper名称不作无关锁定，缺新增能力在运行期显式RED。合成当前有效/旧或未知归属/逃逸symlink/超限文件做正负对照，证明实际边界故障；不得在test helper中写production validator fallback，也不加第三文件/源码。允许明确不上传partial的窄策略或安全验证后上传已标partial材料，须在设计和矩阵中一致。

## 4. 文档同步与边界

§7保留作者实测，追加本次监督快照，不覆盖历史。修订后结果先NOT_RUN再实测；纠正skip前提与覆盖表。修正“完整行原子写”绝对保证：单写者写完整序列化行不证明中断不会留下torn tail。模型身份加self-reported/unverified；无产品live/网络测试不等于助手自身无provider通信。

旧workflow断言冲突确实已在设计§10列出，但未来更新既有断言仍需owner审查和实现授权；本轮不改它们。测试commit尚不存在；没有GitHub独立Approve或共享实现安全ADR。PR21状态不刷新，也不套用其批准。本轮未发布、安装、改权限、发送微信或调用产品模型。干净publication候选尚未准备，本稿修订接受后再处理。

## 5. 下一步与证据

在现有新树/同papertrace-build-D会话发送[33号英文聚焦修订](33_OpenCode_Shared_CI_Test_Revision_EN.txt)，只编辑原两稿。完成获准检查后停，交监督复核。30号已执行，不再重发；不再Plan，不需重复申请当前两文件授权。

私有证据：`/private/tmp/shared-regression-review32`的identity-before/after.json、collect/new/existing/full/paired日志与JUnit、results.json、node-results.json、focused-probes.json。探针只验证测试前提/检查器/注入路径，绝不表示未实现诊断功能通过。临时探针脚本仅在系统临时目录，不进入仓库。

唯一动态真源：[进度日志](进度日志.md)。腾讯同步结果记录其中；共享AI-use log尚未写入。

## 6. 同步闭环

腾讯D本人状态/下一步两块已局部更新并读回完整文本/父cell；11/22 20:17起历史尾段及C历史块保持不变。进度当前摘要、下一步、流水、D-34决定已同步；30号标EXECUTED，33号为当前唯一下一步prompt。作者两稿未被监督修改，当前无publication候选。
