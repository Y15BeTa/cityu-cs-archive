# 共享回归诊断方案：监督审查

核查：2026-11-23 06:44 HKT。输入为用户粘贴的只读方案（附件9c9dbe38）；本轮没有刷新GitHub、执行测试或修改仓库。

结论：方向接受，暂不冻结测试准备范围。OpenCode如实报告六个必要文件均读取受限，当前方案属于基于监督材料的部分方案；无需再尝试相同被拒绝路径。下一步只发送[29号定点修订提示词](29_OpenCode_Shared_CI_Diagnostics_Revision_EN.txt)，保持Plan。提示词内嵌已核源码片段，无需改权限或切换工具读取被拒文件。

## 必须修正

| 问题 | 修正要求 |
| --- | --- |
| 仅在run_suite结束后调用writer，但hooks未保存事件 | 明确子进程hooks、增量有界持久化、父进程各早退/超时路径与最终打包；不能凭空生成records |
| 三suite共用同一目录/两同名文件，prior inventory混用 | suite/phase隔离；显式区分current execution与collection-only prior；避免覆盖 |
| 只测serializer；所有用例统称import RED；最终顺序先代码后测试 | 增加真实合成pytest子进程链路测试；运行期缺模块分类不打断收集；先计划批准/测试准备/精确独立批准，再实施 |
| failure()-only与成功bundle不一致；目录不等于精确allowlist | 固定允许文件及状态矩阵；实际upload outcome独立记录，manifest不能预测上传；静态测试不证明GitHub上传实际运行 |
| 截断后unique仍当精确、容量和采样不闭合 | UTF-8序列化总预算；内存也有界；丢弃/截断与partial明确；legacy计数和新raw-event计数分开 |
| 归属与事实不准确 | helper加载须来自可信control；GITHUB_JOB是job key非数字ID；full_regression/workflow确定触发安全路径；不发明control手动resync流程 |

补充：414的算术差异本身不能证明计数实现；report计数由源码支持，具体多事件根因未知。IN_PROGRESS不是NOT_RUN。timeout可包含已完成PASS事件，只是不允许将不完整执行认证为suite PASS。异常longrepr可能含捕获内容，需先界定最小摘要，不能直接整段转字符串再声称未含stdout/locals。

## 已核依据与边界

监督重新核对六个相关tracked文件，Git blob全部与trusted main6235c33一致；29号包含hook/run_suite/run_full、隔离环境、可信helper加载、安全路径和workflow关键片段。未修改受限OpenCode设置，也未执行其被拒绝工具。

当前只读审查不授权共享工具实现或新增学生测试；D21原独立Approve不扩大范围。29号为一次聚焦修订，收回后按具体接口/测试范围决定是否进入测试准备，避免泛化反复规划。腾讯D行只同步本轮诊断阶段；原PR正文无需因方案文字审阅而改动。

同步：腾讯D状态/下一步已更新并逐字读回（InJ6BkkbToi0pk0Q9L4Hu7 / AXXpZ0suAHrOZtMDjrAp3G），父cell及历史内容保持；当前交接已写进进度日志。PR正文与仓库文件本轮未修改。

后续（06:50）：29号修订已收回，主要设计接受；剩余校正由监督直接并入30号最终测试范围，Plan往返结束。当前等待学生批准及共享隔离设置，勿再重发29号或直接用当前D树Build。见30_Shared_CI_Diagnostics_Final_Test_Scope.md。
