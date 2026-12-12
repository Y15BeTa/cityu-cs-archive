# D PR #15：Review 修订监督验证与发布记录

核查时间：2026-11-22 20:54 HKT。当前动态断点见[进度日志](进度日志.md)。本文件不是新的OpenCode执行prompt。

## 结论与边界

OpenCode两文件修订已通过监督复核。缺D基底离线收集和配置Ruff两项Review问题解决，5函数/23用例/原断言保持，未修token源码。学生本人已确认发布，三文件更新现已提交并推送至原PR #15，最新head `3f624b5b2f685cd0133291d97206176fe7daa290`；远端正文已更新并回读。无需再发Plan/Build返工；新精确head现已正式获批；下一步为学生确认16号最小源码实现范围，不合并测试PR。

PR仍open/unmerged，base `6235c33d460b48d1ff11a10624d1bcd5919ea4f0`，旧CHANGES_REQUESTED绑定01b02a1；新head已有正式APPROVED，详见下方更新。本地监督验证不代替独立学生批准。

## 身份与范围

- OpenCode工作树：`/Users/user/Documents/CS5351/Project/PaperTrace-D-token-tests`，HEAD `0fa0d01e4d3ddf26ffdc8200f86c1f53e51e23a6`。仍为两原有权限配置修改＋两未跟踪授权测试/设计，未动其Git分支或index。
- 作者测试397行，SHA256 `6b1a108f9d0ba9b58e3e72b2c18881585099af1f3a024da40b2e930aa673379b`；作者设计330行，SHA256 `cb9b3b8f69a792d8ee81943427a51ec85e15337aad17b92b28b51273b755edae`。
- 原有两配置仍为 `7bc38f91e011a01cf684de2d76e5247e0d4689e7a958407c4cf19fa89b627233` 与 `672dd7bb1a2f9633d451e09f786ae59c20d78ac7f2d13026cddefcbdec9e616f`；未纳入发布。
- 发布工作树：`/Users/user/Documents/CS5351/Project/PaperTrace-D-cumulative-test-proposal`，HEAD现为3f624b5b2f685cd0133291d97206176fe7daa290，branch `codex/d-cumulative-token-test-proposal`。仅复制作者两文件，在设计追加监督§9.3并据实追加共享AI日志；本次提交3路径，218新增/18删除；push完成后工作树/index干净。

| 已发布路径 | 最终SHA256 |
| --- | --- |
| `test/offline/test_answer_validated_tokens.py` | `6b1a108f9d0ba9b58e3e72b2c18881585099af1f3a024da40b2e930aa673379b` |
| `docs/team/designs/module-D/20261122-d-validated-token-reuse.md` | `b2a92654fa4d5a46cbfcc6c8ebb9f599185e7c84b509b09b469cce9b8ab7035b` |
| `docs/ai-use-log.yaml` | `4c7dda44d5d822c4eb651aa76ecdaacbe56554bd3846d430df7b00b0a7a97ed8` |

补丁：[15_D_PR15_Revision_Candidate.patch](15_D_PR15_Revision_Candidate.patch)，22084字节，SHA256 `83f53c18e7dd86d6be48e8339389fac721c83b28037c5522d92fb6b35fb8cfd5`；相对01b02a1共218行新增、18行删除。真实reverse-apply检查及whitespace检查通过。旧#3四份非日志文件未变，无src/、契约、CI/门禁、配置或依赖差异。

## 独立实测

使用既有项目解释器CPython3.14.8/pytest9.2.0，无依赖安装、产品模型调用或live运行。

| 检查 | 结果 |
| --- | --- |
| D存在：新文件收集 | exit0，23 collected |
| D存在：新文件执行 | 12 failed / 11 passed，0 error/skip |
| D存在：旧D测试 | 33 passed |
| D存在：全离线 | 17 failed / 393 passed / 2 skipped，412 collected，0 error |
| D存在：排除新文件的基线 | 5 failed / 382 passed / 2 skipped，389 collected，0 error |
| 真实发布树无D：全离线收集 | exit0，412 collected，0 collection error |
| 真实发布树无D：新文件执行 | 17 missing-D断言失败 / 6参数表自检通过，0 error/skip |
| 真实发布树无D：全离线执行 | 50 failed / 360 passed / 2 skipped，0 error |
| 两基底目标Ruff（旧＋新D测试） | 默认配置PASS，无override |
| 两基底全范围Ruff | 仅既有scripts/paperqa_smoke.py:37 I001；新增文件无问题 |
| D源mypy | 10源文件PASS |
| 两基底schema | PASS；不代表远端enforcement已生效 |
| 发布树AI-log，对原PR15 head比较 | PASS，2项新增披露；旧15项值保留、总17个唯一entry_id |
| 发布树diff/index/补丁 | 三路径；diff --check通过、index空、reverse-check通过 |

12 token RED仍为4 revision-value、2 digest-value、6 revision read-count，后六项之后digest-count断言未到达。11通过含6参数表自检，不将其计为产品服务通过。D存在的基线5失败为4本地权限配置契约差异＋1沙箱`ps: Operation not permitted`，与新增token缺陷分列。

无D真实发布树50失败逐项核查为旧D32项缺实现断言＋新D17项缺实现断言＋1沙箱ps失败。49项的失败message均含not implemented；没有其他新增失败或collection error。两skip是OpenCode可执行文件缺失。

作者的不同环境结果16/394/2与4/383/2保留于设计§9.2，不改写成监督侧结果。作者用import blocker模拟无D属于诊断；本轮监督的实际main基底无D实测没有blocker/stub或模块替换。

## 内容核对与未执行项

监督侧用AST归一化精确`d_symbol("NAME")`为既有import名称后，5个test函数体与decorator完全相同；参数表及case IDs逐项匹配。源文件、contracts、旧测试与fixtures一致于HEAD，两个基底package origin均已明确核对。裸解释器未设PYTHONPATH的首次来源诊断报找不到papertrace；使用项目src路径重跑已通过，不把该诊断当pytest错误，pytest配置自带pythonpath=src。

未写任何学生业务或测试代码；Codex只组包、补验证记录和披露。共享日志两新项据实分别记录作者修订与监督验证，timestamp是监督记录时间，不冒充作者会话开始时间，model/provider自报未独立证明。未编造原始会话或真人批准。

本轮本地完整上游回归、真实语义评估、live模型、OpenCode executable E2E均NOT_RUN；GitHub Actions已实际触发，状态见下；token修复后NOT_MEASURED。未来必须获新精确测试head独立Approve，另行授权源码修复，实施分支保留祖先/获批文件，批准后再新建替代实现PR。C→D/generation/发布控制未在本轮实现。

## 已完成发布与远端回读

用户明确确认后，核旧远端head01b02a1、三文件hash与空index，再stage精确3路径、提交并正常push现有分支（无force）。新提交 `3f624b5b2f685cd0133291d97206176fe7daa290`；PR总7路径、base未变，旧#3四blob保持，正文包含新精确SHA、两基底实测及本轮CI快照。#3/#13未改。候选patch保留为历史证据，不重写。

远端run `45023493995`，20:44 HKT快照：

- schema、ai-use-log：SUCCESS。
- semantic-evaluation：SUCCESS，实际gate为NOT_REQUIRED，无真实模型评估。
- test-approval：BLOCKED，reason=`test-proposal-only-do-not-merge-red-tests`；此为测试提案禁止合并规则。
- static-analysis：FAIL，仅lint失败，其余7子项PASS。CI记录stdout SHA256 `409a1e341be8fedccc9ace82ff031fd68d5879ec169d344ef94033624f2bc7ca`，与本地1263字节输出完全一致，唯一发现为公共scripts/paperqa_smoke.py:37 I001；新文件I001已解决。
- regression：IN_PROGRESS，最终结果待核，不把全部回归失败归为预期RED。

已回读新head、正文、files、open/unmerged及reviews（旧Request Changes仍在，尚无新head Approve）。腾讯文档本人D行3块已更新/回读，IDs：Z0x3XtNEXq5M8z931wIZ8N、HbqXT0Mu8iPaaaKmUHLN8A、hOqYvEsyzcqtplw5ApIkEI。parent cells归本人D行；独立C→D块及B协调备注保持。微信仅提供草稿，未发送。

## 正式测试批准更新（20:54 HKT）

官方API已核：精确head3f624b5b2f685cd0133291d97206176fe7daa290取得APPROVED：

- 6012347031，ziqilin669，2026-11-22 20:49:26 HKT。
- 6012350096，537Lab，2026-11-22 20:50:01 HKT。
- 6012350518，ziqilin669，2026-11-22 20:50:06 HKT。

Review自述AI辅助及检查限制，批准仅覆盖测试，不代表实现/合并/全CI或模型质量。后续approval job137213887640明确仍为test-proposal-only-do-not-merge-red-tests。PR保持open/unmerged；初次regression20:54仍运行中，旧快照没有覆盖为最终结果。

PR正文已补批准事实并回读；腾讯本人D行已同步，最新3块UQgrZDZneGDrI6qRw9IO4p/oPodPXpFOpmEUZCdhAR9je/5BE6JWoyEUHTtBb8pM7pvx，独立C→D块与B备注保留。16号源码Build交接已准备，尚未执行；源码、权限、分支、目标目录未改。

## 后续本地实现授权与准备（21:29 HKT）

学生已明确确认16号本地源码范围；独立codex/d-token-fix实现树从获批3f624b5建立并附加当前chat。既有5源恢复原0fa0d01且与远端287a55c逐blob一致，6获批文件不变；ADR-001原受审内容恢复，局部配置仅允许两个源文件＋新实现记录，配置不发布。静态preflight及精确权限匹配通过，实际OpenCode引擎E2E未跑。

当前源码仍有token缺陷，预修复本轮实测新12失败/11通过、旧D33通过；全15失败/395通过/2skip、412收集且0error。15=12token＋2旧广写权限配置契约＋1沙箱ps；目标Ruff/mypy10源/schema通过，全Ruff仅公共I001。16号已更新为授权/准备就绪，不是重复Plan；等待学生在新目录选择Build D发送全文，完成后交监督复测。

原run45023493995已结束regression FAIL：远端no-D team-offline50失败/362通过、0收集错误；runtime1通过；upstream82失败/324通过/7skip/1xfail，9pending-live，未逐节点归因，不全部称预期RED。本地离线基线与远端结果分列；真实模型/语义未授权。PR15正文与腾讯D行已同步并读回。

## 下一检查点

学生在已准备实现树将[16号完整Build指令](16_OpenCode_D_ValidatedToken_Implementation_EN.txt)发给OpenCode papertrace-build-D。实际修复返回后，监督独立复测、保护blob核对、披露/组包，准备晚于测试批准的新替代实现PR；精确实现head独立审查仍需。当前未commit/push/开实现PR/合并；#15保持开放。
