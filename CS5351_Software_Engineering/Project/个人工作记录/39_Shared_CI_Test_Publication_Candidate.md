# 共享诊断测试提案 — 已发布记录

更新时间：2026-11-23 09:56 HKT。**学生已确认发布；已正常 commit/push 并创建测试提案 [PR #22](https://github.com/537Lab/PaperTrace/pull/22)。精确 head `6567515bd9cf77751e296c925201d4981f742614`；OPEN、未合并、尚无独立 Review。两份作者稿和冻结 tree 保持，未实现 runner/workflow。**

## 精确发布对象

- 基底：最新main只读核对仍`6235c33d460b48d1ff11a10624d1bcd5919ea4f0`。已发布分支`codex/shared-regression-test-proposal`，单独测试提案，不更新既有D/B PR。
- 测试与设计从authoring原样复制；两个本地权限配置使用main原blob，未携入改动。原作者树与index保持不变。
- 发布仅三路径：一个新测试、一个英文设计、docs/ai-use-log.yaml。原12条日志parsed值保持，追加两条真实作者/监督披露，14个唯一ID；没有编造session或真人批准。
- 测试路径白名单与可信log_entries结构校验通过；schema与ai-log实际门禁通过。冻结patch正向check/重建精确tree/反向check通过。
- 完整tree：`d5f5aaa700bfd2fb42347994fe45be5c3ed91eab`。
- patch SHA256：`fac3df17d441236cfca5cd5ff3fc8fb75a494297924249942b610b33a56ec5da`。
- [冻结patch](39_Shared_CI_Test_Publication_Candidate.patch) · [拟PR正文](39_Shared_CI_Test_PR_Body.md)。标题：`test(shared): propose bounded regression diagnostics and failure artifact transport`。

| Path | Frozen Git blob |
| --- | --- |
| test/offline/test_full_regression_diagnostics.py | `524384dd424665b3770e7313121fa3a197890510` |
| docs/team/designs/shared/20261123-regression-diagnostics-plan.md | `55129d475427315a8449c845e622e692d5e5d14b` |
| docs/ai-use-log.yaml | `4168af363690ee276ddb88d09739b2a4cefbc0df` |

## 干净候选实测

| 检查 | 结果 |
| --- | --- |
| 全离线 | 427收集，392通过 /33失败 /2跳过 |
| 配对排除新文件 | 356收集，353通过 /1失败 /2跳过 |
| 新文件差集 | 精确71项：39通过 /32缺功能前置失败 /0跳过 |
| 旧节点一致性 | 356旧节点状态全部相同 |
| restricted→clean | 精确4个本地配置契约失败转绿；其余节点状态均保持 |
| 新文件Ruff /schema /AI-use log /cached空白 | PASS /PASS /PASS /PASS |

32新RED不是collection error，也不证明真实collector/资格函数/CLI已执行。单个基线失败仍为ps沙箱PermissionError，2skip仍OpenCode可执行文件不可用；作者该节点通过的实测另保留。target Ruff/mypy5等不受打包影响的同字节检查见38号；full Ruff仍公共I001。未调用上游完整回归、产品模型/live/真实语义/native引擎或Actions。schema远端enforcement仍未部署/验证。

## 远端发布与 CI

- 交付树：`/Users/user/Documents/CS5351/Project/PaperTrace-shared-regression-proposal`，工作树干净，upstream正常一致。原authoring的两配置修改/两稿untracked及空index保持。
- PR #22 head `6567515bd9cf77751e296c925201d4981f742614`；base/唯一parent `6235c33d460b48d1ff11a10624d1bcd5919ea4f0`。远端完整tree、三个path/blob、PR正文均与冻结候选精确相同；已附加本聊天。
- Actions run `45096103685`：schema/AI-use-log成功；semantic-evaluation成功的业务含义为 **NOT_REQUIRED**（无产品prompt/model/AI行为变更），没有真实语义调用。
- test-approval：**BLOCKED**，具体原因 `test-proposal-only-do-not-merge-red-tests`，是开放RED测试提案的预期检查点，不能绕过，也不代表已有真人批准。
- static-analysis：仅lint失败，其余七项通过。监督在精确发布树复现Ruff，stdout1263字节、SHA256 `409a1e341be8fedccc9ace82ff031fd68d5879ec169d344ef94033624f2bc7ca` 与远端摘要完全相同；唯一 `scripts/paperqa_smoke.py:37 I001`，该公共文件未改。
- regression：2026-11-23 09:57 HKT最终 **FAIL**。team-offline与upstream失败，team-runtime通过；完整结果保存在regression-gate-final.json。未完成逐节点诊断，不将全部失败归为预期RED，也不将本地计数当远端结果。

## 下一步与授权边界

1. 请未参与本次测试实现的另一位学生审核并对 **PR #22 / `6567515bd9cf77751e296c925201d4981f742614`** 正式 Approve；测试提案保持开放、不合并。无需再发Plan或修改已接受测试。
2. 精确测试批准后，从获批head准备单独共享实现；受保护runner/workflow范围须另行授权，并落实适用ADR、owner安全审查及可信base采纳。保留获批head祖先与测试/计划blob，不提前实现。
3. generation仍等待B对括号引用语法及越界sent处理的确认；其他D PR保持不合并。

## 可复制群消息（草稿，未发送）

共享回归诊断测试提案已提交 PR #22，麻烦未参与测试编写的同学审核并 Approve 精确提交 `6567515bd9cf77751e296c925201d4981f742614`。新增71项：39通过、32项因诊断功能尚未实现而RED。测试PR保持开放，不要合并，谢谢！
https://github.com/537Lab/PaperTrace/pull/22

## 腾讯同步待确认（本轮未生效）

目标：腾讯文档 `FFbyxfhVTsLr` / 页面 `WiFMlRSXLnyZp8AYt2EyE2`，第18节本人D行，仅替换状态及下一步两段，保留历史尾段与他人内容。

拟状态：共享诊断测试提案PR #22已发布，head `6567515bd9cf77751e296c925201d4981f742614`（https://github.com/537Lab/PaperTrace/pull/22），仅测试/英文计划/AI日志三文件，远端精确身份核对通过。本地新71项39通过/32缺功能RED；干净全离线392通过/33失败/2跳过。远端schema/AI日志通过；semantic为NOT_REQUIRED；test-approval预期BLOCKED；static仅原公共I001，输出hash一致；regression仍运行。待独立精确Approve，未实现共享功能；generation待B。

拟下一步：请非作者审核PR #22精确head并Approve，测试PR开放不合并；批准后单独授权受保护runner/workflow实现及适用ADR/owner审查和可信base采纳。generation继续等B接口确认。11/22 20:17起历史尾段原样保留。

两次smartcanvas局部替换均被自动审批拒绝：要求明确确认此具体目标文档和含PR/SHA/CI的完整写入内容。未重试或绕过，腾讯现状仍09:36版；本地记录已更新。待学生确认后仅写上述两段并读回。

私有证据：`/private/tmp/shared-regression-publication39`，含manifest、远端PR/commit/tree/job JSON、三项完成门禁日志及复现Ruff输出；原本地验证见38号。临时目录丢失时依据commit/冻结patch重建，不能冒充新实测。唯一动态真源见[进度日志](进度日志.md)。
