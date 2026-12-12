# Shared regression diagnostics — transport closure 独立复核

时间：2026-11-23 08:56 HKT。输入：附件474f2280及实际两稿。唯一动态状态见[进度日志](进度日志.md)。

**结论：CLI测试提案与上轮四个链路反例修订接受。暂不冻结发布：当前正例不符合Actions失败后条件和隐藏文件上传规则，会让预期诊断拿不到。37号只修这两项测试契约，继续原两文件，不再Plan。**

## 1. 身份与独立验证

工作树PaperTrace-shared-regression-tests，codex/shared-regression-tests，HEAD 6235c33d460b48d1ff11a10624d1bcd5919ea4f0。331保护tracked、两setup、index和学生稿验证前后均不变；未改源码/工作流/权限或学生文件。原两setup仅本地，不发布。

| 文件 | 行数 | 字节 | SHA256 |
| --- | --- | --- | --- |
| test/offline/test_full_regression_diagnostics.py | 2275 | 91636 | `20a8dfad8fac4dc4db0e210d443ccdc1fd0ba0b54a51113d10caba78c8a61ef2` |
| docs/team/designs/shared/20261123-regression-diagnostics-plan.md | 597 | 40491 | `3b2280c8c909ff7db5a05a4aa32919f390ea49c5dd94cc930c605d289208f8a6` |

两稿bytes/空白无tab或尾随空格。tracked diff --check通过，另核untracked，未混淆覆盖范围。

| 检查 | 监督实测 | exit |
| --- | --- | --- |
| 新文件collect | 68 collected，0 collection error | 0 |
| 新文件运行 | 36 passed /32 failed /0 skipped | 1 |
| existing runner/events50 | 49 passed /1 ps PermissionError | 1 |
| 全离线 | 424 collected；385 passed /37 failed /2 skipped | 1 |
| paired排除新文件 | 356 collected；349 passed /5 failed /2 skipped | 1 |
| 新/目标Ruff | PASS /PASS | 0 |
| 全Ruff | 仅未改公共scripts/paperqa_smoke.py:37 I001 | 1 |
| mypy /schema /preflight /tracked空白 | PASS5源文件 /PASS /PASS /PASS | 0 |

全与paired的356旧节点状态全部一致，差集精确68新项。32新失败为20 base marker、6 qualification function、5 CLI marker及1真实workflow gate-id availability；不冒称缺失功能已执行。36通过含legacy/subtests/gate控制及26合成workflow检查。作者386/36/2、paired350/4/2和existing50通过保留为不同环境记录；监督多1个ps沙箱失败，不称代码修复。5baseline=4本地收窄setup契约+1ps；2skip仍既有OpenCode不可用。

与34号52项比较，49个节点名保留；3个参数化正例因改条件而替换，净新增16项。不是52个旧参数ID逐字均保留。未跑完整上游、产品模型/live/真实语义、native引擎或Actions E2E；schema远端enforcement仍未部署/验证。

## 2. 接受的修订

四个上轮内存mutant均已被实际checker拒绝：注释冒充qualification、校验另一root、提前额外上传、gate if:false。CLI提案经真实main(argv)边界注入测试规定qualified=0、withheld=1、validation/unknown=2、意外异常传播；withheld保留六个物理文件的负例与独立元数据传递已补。因marker缺失，CLI行为本身仍NOT_REACHED，当前接受的是测试设计。

## 3. 两个实际Actions兼容性缺口

### A. 失败后上传条件缺状态函数

当前checker和正例强制仅`steps.<gate>.outcome == 'failure' && steps.<qualify>.outcome == 'success'`，并断言没有failure()/always()/success()。GitHub规则会对不含状态函数的if默认加success()。因此gate真实失败、qualification成功后，当前正例仍跳过upload。原state表只算两个字符串相等，遗漏执行前的默认状态条件，不能证明可达。

最小修正：采用窄形式`failure() && !cancelled() && steps.<gate>.outcome == 'failure' && steps.<qualify>.outcome == 'success'`。保留gate精确outcome和qualified约束；failure()仅取消隐式success门，不替代gate身份。取消是独立job状态：gate可能已经失败后才取消，不能推断gate必变cancelled。测试须覆盖该组合并拒绝旧无状态函数条件。无需实现通用表达式引擎。

### B. 六文件都在隐藏目录，upload action未开启hidden

当前正例用actions/upload-artifact@v4，六路径全部经过`.local`，却未设include-hidden-files。官方v4默认排除隐藏文件及隐藏目录内文件；if-no-files-found:warn可能仅提示而没有诊断包。checker也接受显式include-hidden-files:false。

最小修正：只在这个已有六字面路径allowlist的上传步骤要求include-hidden-files:true；缺失/false须被负测拒绝。不放宽为整目录或通配符，不锁死额外action版本，不增加框架。

独立probe：旧无状态函数正例被接收，修正后的显式failure/noncancelled条件被拒绝，include-hidden-files:false被接收；六路径均含.local。这些是静态/内存检查加官方规则推导，未执行Actions，也不冒称实测远端上传失败。

官方原始依据（2026-11-23核）：
- https://docs.github.com/en/actions/reference/workflows-and-actions/expressions#status-check-functions
- https://github.com/actions/upload-artifact/blob/v4/README.md#uploading-hidden-files

## 4. 下一步与停止点

[37号](37_OpenCode_Shared_CI_Actions_Semantics_EN.txt)仅要求修正上述两项测试/设计，现有Build-D两文件权限继续适用。保留CLI、四mutant、collector/预算/注入等已接受内容。完成监督验证后才准备干净test-only候选及真实AI披露，再精确独立真人Approve；共享实现/ADR/可信base采纳另阶段进行。本轮不新建PR、Review、合并、安装或产品模型调用。

证据：`/private/tmp/shared-regression-review36`（identities、commands/results、JUnit、逐节点delta及focused-probes.json）；这是私有监督材料，不放公开仓库。35号已执行，不重发。

同步确认：进度日志当前摘要/流水/决策D-36/待确认已更新；腾讯D两块局部替换并完整读回文本、父cell与历史尾段/C历史块，均保持。下一步37号，35号不重发；本轮未刷新GitHub或发送微信。
