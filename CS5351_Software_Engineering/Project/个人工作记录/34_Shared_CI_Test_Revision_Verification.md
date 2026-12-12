# Shared regression diagnostics — 修订稿监督验证

时间：2026-11-23 08:28 HKT。输入：附件2c54b696与两份实际修订稿。

**结论：已接受subtests、故障路径绑定和既有条件反例修复；不再重做整个方案。仍有一个阻塞：qualification函数结果到真实CLI退出码/上传条件的衔接没有闭合，静态检查也忽略提前额外上传。35号只收口这条链路，仍限原两文件；目前不冻结或发布。**

## 1. 身份、范围与保护

checkout `/Users/user/Documents/CS5351/Project/PaperTrace-shared-regression-tests`，branch `codex/shared-regression-tests`，HEAD `6235c33d460b48d1ff11a10624d1bcd5919ea4f0`。331保护tracked、两setup SHA256和index核对通过，原两个本地setup不进入交付。本轮监督没有修改作者测试/设计、源码/workflow/ADR/权限。

| 文件 | 行数 | 字节 | SHA256 |
| --- | --- | --- | --- |
| test/offline/test_full_regression_diagnostics.py | 1787 | 72745 | `31494b9df73df315be10eb6584e3d1cf7dcbeca8378bdb4e13bf769308faa680` |
| docs/team/designs/shared/20261123-regression-diagnostics-plan.md | 477 | 31767 | `8383e4895a32f4d3fa9b71e46673c497b36390c5077ada2255a353edf0c51277` |

两稿直接bytes/空白扫描无trailing whitespace/tab，独立验证前后hash不变。tracked diff --check另通过，不假称覆盖untracked。

## 2. 独立实测

| 检查 | 监督实测 | exit |
| --- | --- | --- |
| 新文件collect | 52 collected，无collection error | 0 |
| 新52运行 | 25 passed / 27 failed / 0 skip | 1 |
| 既有runner/events50 | 49 passed / 1 ps PermissionError | 1 |
| 全离线 | 408 collected；374 passed / 32 failed / 2 skipped | 1 |
| paired排除新文件 | 356 collected；349 passed / 5 failed / 2 skipped | 1 |
| 新文件/目标Ruff | PASS / PASS | 0 |
| 全Ruff | 仅公共scripts/paperqa_smoke.py:37 I001 | 1 |
| mypy/schema/static preflight/tracked空白 | PASS（5源文件）/PASS/PASS/PASS | 0 |

356旧节点状态逐一一致，差集精确新52项。27失败细分20 runner marker、6 transport marker/entry、1真实workflow链路availability；没有宣称这些诊断行为通过。25通过包含真实内置subtests控制与原15个workflow合成正负控制。原9个通过控制保留。

5项baseline失败仍为4本地收窄setup契约＋1ps沙箱环境失败；2skip是既有OpenCode可执行文件不可用。作者报告375/31/2与paired350/4/2、existing50通过保留为不同环境结果，不误称代码修复。schema remote_enforcement仍NOT_DEPLOYED_OR_VERIFIED；未跑上游完整、live/产品模型、真实语义、native引擎/Actions E2E。

## 3. 已解决部分

- 不再根据外部pytest_subtests包skip；真实子进程控制证实内置fixture执行，legacy failed2/passed2，0collection error；诊断subtest字段仍NOT_REACHED。
- tamper测试先检查真实功能可用性，再把唯一DIAGNOSTIC环境项与父fixture的精确目录/事件路径比较；两次写入后才生成proof并由父侧核对。原错误HOME选择已去除；实际注入仍NOT_REACHED，不冒称通过。
- 旧四个condition子串反例现在有严格supported subset及合成正负控制。实际YAML也调用同一checker；这是实质改进，但不等于上传执行语义已验证。
- 新增资格函数测试覆盖正常六文件、stale/unknown、symlink、超限、partial；当前按transport marker可用性失败，功能本体尚未执行。

## 4. 唯一剩余阻塞：实际上传链路闭合

### 4.1 已复现的四个漏检

监督仅在内存对workflow_with_transport结果做合成mutations，实际workflow未改，以下四种均被validate_regression_diagnostics_workflow接收：

1. qualification的run仅含注释`# .control/scripts/full_regression.py --qualify-diagnostics`，随后打印withheld/files=[]并exit0；没有执行资格检查。
2. qualification把root改成other-tree，与上传固定target文件不是同一对象。
3. gate之前另插入一个`if: always()`的相同诊断上传；checker只数qualification之后的上传，漏掉这个额外步骤。
4. gate本身加`if: false`仍被checker接收；upload条件依赖job级failure()，没有绑定真实gate执行结果。

证据为focused-probes.json；这是测试检查器探针，不是Actions执行。以上属于上轮已提出的边界连接问题，不要求新增诊断功能或通用表达式/安全框架。

### 4.2 函数契约与CLI契约未连接

函数返回withheld/files=[]，但原文件仍存在于六个硬编码上传路径。当前CLI没有任何测试，design §5未规定withheld必须非零或输出qualified=false。上传只看qualification step的outcome==success：如果CLI打印withheld而正常exit0，进程成功不等于材料合格，现有测试无法发现。正向workflow fixture也未传递或验证expected_identity输入，命令root匹配本轮target的要求未被checker约束。

所需最小修订：在原两稿内明确并测CLI到函数的参数/状态/退出契约，绑定target/output和独立预期身份；withheld/异常不允许开启上传。检查workflow中的真实非注释可信调用与其参数绑定，扫描完整workflow中的诊断上传（不能只看qualification后的窗口），并给gate绑定明确step outcome。用有限状态表拒绝PASS、gate前失败/跳过、withheld/校验错误的上传，同时summary仍可达。支持的取消策略须明确且不能将未执行gate当已生成partial；可保守选择取消不上传、summary记未知。实际Actions仍NOT_RUN。

可用测试方式：通过真实module.main(argv)调用拟议CLI，monkeypatch实际qualification边界返回qualified/withheld或抛受控错误，断言该边界确实被调用且参数匹配；这是CLI控制流测试，真实validator行为继续由现有六项约束，不能在helper里写生产fallback。这里不是授权源码实现。

## 5. 后续与停止点

发[35号最小链路收口prompt](35_OpenCode_Shared_CI_Transport_Closure_EN.txt)至当前papertrace-build-D会话。保留其余已经接受的工作与实测历史，不再Plan或申请新权限，不写第三文件/共享实现/发布。完成后监督核四mutant、CLI状态表、新增delta，再准备干净test-only候选、真实AI披露、精确独立测试Approve。共享实现/ADR安全审查/可信base采纳仍后续处理。

当前没有测试commit/新PR，PR21与其他PR本轮未刷新或操作。未安装、修改权限、发送微信或调用产品模型。证据目录`/private/tmp/shared-regression-review34`，含identities、commands/results、JUnit、旧节点逐一比较、focused-probes.json；不可发布其中本机路径或私有材料。

唯一动态真源：[进度日志](进度日志.md)。

同步确认：本轮已更新唯一进度日志、决策D-35及30号范围时间；腾讯D状态/下一步两块完成局部替换并读回完整文本、父cell与原历史尾段/C历史块，均一致。下一步发35号到现有Build会话。未刷新或修改GitHub、未发送微信。
