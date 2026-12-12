# D 累计测试提案：PR #15 发布与验证

更新时间：2026-11-22 19:56 HKT。用途：PR #15发布与验证历史，当前动态状态以[进度日志](进度日志.md)为准；不是发给OpenCode的prompt。

当前补充：PR #15/head01b02a14已收到正式Request Changes（review6010033453，11/22 11:27 HKT）。需修新测试顶层导入缺D造成的collection中断和新增I001，保留23项原断言。先执行[14号OpenCode限定修订](14_OpenCode_D_TestProposal_Review_Fixes_EN.txt)，双基底监督复核后再发新SHA请求审批；尚未执行修订或源码实现。11:06审核请求已由用户发送，不重复催旧SHA。

本轮读完第二轮regression run44980716251：team-offline收集错误、BLOCKED/0执行；runtime1通过；upstream82失败/324通过/7skip/1xfail，pending-live9。未将上游失败一概归为继承。以下发布身份及首轮CI为历史快照，旧“只等批准”的下一步已被本段取代。

新工作树：`/Users/user/Documents/CS5351/Project/PaperTrace-D-cumulative-test-proposal`，分支`codex/d-cumulative-token-test-proposal`，已附加到当前Codex聊天。本次没有实现D源码或改变原测试准备树。

## 已发布范围

基底：`6235c33d460b48d1ff11a10624d1bcd5919ea4f0`，2026-11-22 10:51 发布前再次通过 GitHub API 核对 main 未变。

候选补丁：[13_D_Cumulative_Test_Publication_Candidate.patch](13_D_Cumulative_Test_Publication_Candidate.patch)。它只增加6份测试/fixture/设计文件并在共享AI日志末尾追加3项真实披露，共7个路径。

| 路径 | 候选 Git blob |
| --- | --- |
| `test/offline/test_answer.py` | `85540a46b1c3581800853d5e244a8fe62457a491` |
| `test/fixtures/answer/synthetic-corpus-a.txt` | `4b10e2fdf645af748c7baf58ad541c24130fb2bf` |
| `test/fixtures/answer/synthetic-corpus-b.txt` | `965ebb7edf6104a18210dc6bfe068737c5688d35` |
| `docs/team/designs/module-D/20261117-d-abstain-pre-generation-gate.md` | `18de58af2680d0db991c47749ccff6388b375678` |
| `test/offline/test_answer_validated_tokens.py` | `8b930374c685f1bb231788bd4199a25d38e15e86` |
| `docs/team/designs/module-D/20261122-d-validated-token-reuse.md` | `adce63999f6e892a8105fffac748bfb14ac56b1d` |
| `docs/ai-use-log.yaml` | `0ad7700cbfcc8a658b999b1e04c0da034c1acff0` |

前4项与旧测试PR #3精确blob相同；第5项为本轮374行测试，第6项为清理后249行设计。日志保留main原12项，追加旧D测试准备披露、本轮OpenCode测试准备披露及Codex监督/组包披露，共15个唯一entry_id；没有带入旧实现阶段条目来暗示本轮已实现源码。

补丁不含src/、本地权限配置、C→D尚待发布的独立测试稿、artifacts/verification或私人本机路径。OpenCode模型与时间按作者报告标注；未编造会话导出或独立真人审批。

## 已做验证与适用边界

- 新测试 SHA256：`d7385138a954d3f4d0c877f0681c1757093b3ec4a75ad6867de98981c8550a7c`；清理后设计：`f7e6ffa5b93ef175b78a9adce6419509db4cbf83be60776f86a9031322573da3`。两本地配置哈希及10个受保护文件与前轮一致。本轮未改项目文件，也未对文档改动重复运行产品行为套件。
- 七条路径全部通过main同版本`_test_file_allowed`检查；候选日志通过main同版本`log_entries`解析，12条旧记录规范化值全部保持。仅证明本地路径/日志结构，未运行实际远端test-approval gate。
- 原始main快照上补丁应用检查、实际试应用、逆向应用检查通过；最终候选逆向检查带`--whitespace=error-all`通过。没有在用户工作树应用补丁。
- **在已审D实现0fa0d01上**，前轮监督实测23项新测试12行为RED/11通过，旧D33通过；全离线17失败/393通过/2跳过，配对基线5失败/382通过/2跳过。公共5项为4项本地配置契约差异＋1项沙箱ps权限失败，Ruff另有公共I001。仍不是全绿或可合并结论。
- **在main为基底的干净候选快照上**，实际核对package来源正确且D源码不存在；运行新测试文件exit2，0 collected/1 collection error，`ModuleNotFoundError: papertrace.answer`，归类**依赖BLOCKED**。这次没有执行行为断言，不能称其重现了12项行为RED。
- 修复后结果NOT_MEASURED；完整上游、真实语义评估/产品模型、实际OpenCode可执行文件E2E和远端CI均未运行。原始OpenCode会话保留情况尚未独立审计，候选披露如实标记。

## 实际发布与首轮检查

- 本地提交时间：2026-11-22 10:52:59 HKT；父提交为main6235c33，7文件共1676行新增，工作树提交后干净。
- 已推送独立分支，已创建PR #15并attach到当前聊天；没有对#3/#13执行关闭、合并或推送。
- PR正文已分列七路径与作者归因、精确head审核请求、两个执行基底的行为RED/依赖BLOCKED、Ruff实际结果及后续审批时序；发布后补充了真实CI快照，head未变。
- 本分支实际schema/ai-log本地gate PASS，cached diff --check PASS。全离线389项被收集后因缺papertrace.answer产生1个collection error（exit2），没有执行任何测试；不能写成套件通过或12项行为RED。
- main基底上的全范围Ruff实际为2项I001：既有scripts/paperqa_smoke.py:37和新测试:15的导入分组。后者因papertrace.answer不存在改变自动分类；显式known-first-party诊断通过，不等于默认配置或CI通过。源码和测试均未改以求绿。

首轮GitHub Actions run：`44978196641`，2026-11-22 10:58快照：

| 检查 | 真实状态与含义 |
| --- | --- |
| schema | SUCCESS |
| ai-use-log | SUCCESS |
| semantic-evaluation | SUCCESS；内部semantic=NOT_REQUIRED，原因为无产品prompt/model/AI行为改动，没有执行真实语义评估 |
| test-approval | job失败；内部BLOCKED，reason=test-proposal-only-do-not-merge-red-tests；用于防止合并RED提案，仍可由独立学生审核测试head |
| static-analysis | FAIL；仅lint失败，另外7子项PASS。CI日志stdout_sha256=cbfe1bbd518df04a65825e5d51fdcdbf43140d79bd0ed4e9bd8e350bcd69c720，与本地完整Ruff输出2319字节精确匹配，确认上述2项I001 |
| regression | IN_PROGRESS；尚未取得最终输出，不推断全部上游失败归因 |

## 发布时下一步（历史，已被顶部审查修订取代）

本地进度与腾讯文档本人D行状态/下一步/链接已更新，完整回读并核对归属；原始/C→D/token/交付工作树的既有状态均保持，新发布工作树干净。

现在请另一位未参与本次测试实现的同学对PR #15精确head提交真实Approve；测试PR保持开放，不合并。当前没有该批准；本地监督复核不替代真人review。

获得该批准后，才另行授权最小源码修复，从新测试head建立实现分支并在批准后新建替代实现PR。现有#13的创建时间早于新测试批准，不能仅靠push修复时序。C→D adapter、generation和B→D联调仍在后续队列；真实产品模型/语义评估未获本轮授权。

群消息草稿（未代发，含精确SHA，不点名）：

> D累计测试提案PR #15已提交，麻烦未参与本次测试实现的同学审核并Approve提交01b02a14b9eb5588a765fbe2e90b35e75c130e53。测试PR保持开放，不要合并，谢谢！ https://github.com/537Lab/PaperTrace/pull/15

## 本次实际文件变更

- 新增：[旧D测试](../PaperTrace-D-cumulative-test-proposal/test/offline/test_answer.py)
- 新增：[令牌回归测试](../PaperTrace-D-cumulative-test-proposal/test/offline/test_answer_validated_tokens.py)
- 新增：[synthetic-corpus-a.txt](../PaperTrace-D-cumulative-test-proposal/test/fixtures/answer/synthetic-corpus-a.txt)
- 新增：[synthetic-corpus-b.txt](../PaperTrace-D-cumulative-test-proposal/test/fixtures/answer/synthetic-corpus-b.txt)
- 新增：[旧D设计](../PaperTrace-D-cumulative-test-proposal/docs/team/designs/module-D/20261117-d-abstain-pre-generation-gate.md)
- 新增：[token设计](../PaperTrace-D-cumulative-test-proposal/docs/team/designs/module-D/20261122-d-validated-token-reuse.md)
- 修改：[AI-use log](../PaperTrace-D-cumulative-test-proposal/docs/ai-use-log.yaml)
- 修改：本发布记录及[进度日志](进度日志.md)。候选patch保持原样。

## 私有接续证据

候选展开位置：`/private/tmp/papertrace-d-cumulative-rk3duwgz`；内有`supervisor-manifest.json`，该文件是临时监督证据，不在7路径补丁中。

最终补丁SHA256：`439e86004dc339087f14e5faa94ab874a07e42fceaba249312444f6b89354d9f`。此补丁不应用于当前含D源码及本地权限设置的测试工作树；应应用到届时经复核的main基底。
