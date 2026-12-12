# CS5351 PPT习题练习清单

更新与来源核对：2026-12-03。本学期本地2026/27讲义；未在本轮重新查询Canvas。收录RE 4组、SA 21组、QA 1组明确练习，另保留Quiz、访谈和实验入口。讲解型案例没有全部计入，题目也不等于期末原题。

**当前（12-07）：按复习计划进行考前收束：先完成一张候选H与解释，再练RE和QA各一轮，12-08考前短混合模拟。此清单作为定位题源，剩余时间不要求刷完全部26组；RE01及候选H均保留已有局部证据，整题未完成。**

起步建议：RE01 → RE02 → SA01 → SA03 → QA01，先尝试需求、架构、质量三部分，再根据实际卡点挑题。清单是选题池，不规定一天几题或必须先刷完所有题。

## 每次怎样用

1. 从复习计划顶部找到当前题号，先看题目页，遮住参考答案。
2. 说清题目要你做什么，再查《知识点汇编》：需求查A区、架构查B区、质量查C区；英文表达卡住时查G1。
3. 自己完成一个小问 → 对照教师讲评 → 记一个卡点 → 隔次遮答案重做或做变式。我会在实际收到作答后更新对应条目。

**勾选标准：独立完成整组题并核对后才勾选。** 听过讲解、看过答案、只答对其中一小问时保留未勾选。状态用：待开始／已讲解／提示后完成／独立完成待复测／复测通过／卡住；必要时在同一条后补“卡点、证据日志、复测结果”。

下面的“待开始”指整组原题尚无完成证据。此前U1局部问答及RE讲解证据保留在复习计划和日志中，不因为建清单而清零，也不折算成整题完成。

## 页码与版本

题目页 → 教师参考答案/讲评页，均按PDF实体页码。RE与QA的当前PPTX序号与PDF一致。SA当前PPTX有251张、2026/27 PDF有249页，中后段页码不同，PDF末段印刷页码也偏移，因此每题另列PPTX序号。

## RE：需求工程（4组）

来源：[RE PDF](../Lecture/cs5351-2026-2027-RE.pdf) · [RE PPTX](../Lecture/cs5351-RE.pptx)。

- [ ] **RE01｜Classification of VHIS requirements**｜PDF/PPTX 38 → 39。状态：提示后完成（业务动作、性能、超限变式、invariant中文教回/英文理由及最终决定权冲突变式；待隔次复测）。NFR-001/ARCH-001关系已讲解，解释一致性NFR分类与质量理由正确，英文修正版待重写；用户现转T02架构画图；deterministic code检索入口16页右列C2已定位，实际查找待验证；整题未完成。证据：12-03日志。

  练习产出：从产品经理一段话拆出功能、质量、安全、成本、治理和不变量；解释分类依据。

- [ ] **RE02｜FR, NFR, and INV**｜PDF/PPTX 42 → 43。状态：待开始。

  练习产出：Diamond Plan上限500,000、超过300,000需双人复核；补写需求、可测判据、不变量。

- [ ] **RE03｜Analysis of Follow-up interview**｜PDF/PPTX 63 → 64–65。状态：待开始。

  练习产出：对照既有登记表，判定重述、新增、冲突、歧义、拟采纳或无关信息；识别需要人决定的事项。

- [ ] **RE04｜Specification**｜PDF/PPTX 109 → 110。状态：待开始。

  练习产出：将8条政策写为含type、statement、fit_criterion、status的机器可读需求。

## SA：软件架构（21组）

来源：[SA PDF](../Lecture/CS5351-2026-2027-SA.pdf) · [当前SA PPTX（分四卷，见目录）](../Lecture/CS5351-SA_分卷/)。

### 需求、策略与职责

- [ ] **SA01｜ASR Identification：判断架构重要需求并选tactic**｜PDF 23 → 24；PPTX 23 → 24。状态：待开始。

- [ ] **SA02｜Classical vs Agent vs Both：架构关注点分类**｜PDF 43 → 44；PPTX 43 → 44。状态：待开始。

- [ ] **SA03｜Convert Tactics into Responsibilities：谁决定、检查、记忆、执行**｜PDF 45 → 46；PPTX 45 → 46。状态：待开始。

- [ ] **SA04｜Code-to-Architecture Mapping：函数、架构概念、模块、REQ对应**｜PDF 68 → 69；PPTX 69 → 70。状态：待开始。

- [ ] **SA05｜Invariant Register Practice：写不变量六字段**｜PDF 70 → 71；PPTX 71 → 72。状态：待开始。

### 候选架构与Agent任务边界

- [ ] **SA06｜Identify the Pattern：医疗聊天/贷款审批匹配候选架构**｜PDF 86 → 87；PPTX 87 → 88。状态：待开始。

- [ ] **SA07｜Exploration for New Req：生成、评分、比较候选方案**｜PDF 88 → 89；PPTX 89 → 90。状态：待开始。

- [ ] **SA08｜Stage 6 Agent Constraints：goal、约束、Plan/Build/Forbidden和三条规则**｜PDF 90–92 → 93–94；PPTX 91–93 → 94–95。状态：待开始。

### Agent模式与治理

- [ ] **SA09｜Pattern Selection and Constraint Specification：场景匹配agent模式及执行边界**｜PDF 118 → 119；PPTX 119 → 120。状态：待开始。

- [ ] **SA10｜Anti-Pattern Diagnosis：识别至少4项架构问题及修复**｜PDF 120 → 121；PPTX 121 → 122。状态：待开始。

- [ ] **SA11｜Write Pattern Governance Constraints：Supervisor–Worker权限与冻结项**｜PDF 123–124 → 125；PPTX 124–125 → 126。状态：待开始。

### 恢复、事故与运行机制

- [ ] **SA12｜Diagnose the Crash：checkpoint、幂等、WAL、lease等恢复机制**｜PDF 145 → 146；PPTX 146 → 147。状态：待开始。

- [ ] **SA13｜Production Incident Response：检测、回放、回滚、修订、再发布及证据**｜PDF 158–159 → 160；PPTX 159–160 → 161。状态：待开始。

- [ ] **SA14｜Assemble the Context：压缩触发、保留层、历史摘要、token计数**｜PDF 167–168 → 169；PPTX 168–169 → 170。状态：待开始。

- [ ] **SA15｜Harness Governance：Rate Limiter的MAY/MUST NOT/集成契约**｜PDF 175 → 176；PPTX 176 → 177。状态：待开始。

### 代码生成治理

- [ ] **SA16｜Detect Architectural Violations in B3：代码违反什么约束/不变量及修复**｜PDF 186 → 187；PPTX 187 → 188。状态：待开始。

- [ ] **SA17｜Write a Coding Governance Checklist：五条具体、可检验、可追溯的检查**｜PDF 188 → 189；PPTX 189 → 190。状态：待开始。

### 架构修改与验证

- [ ] **SA18｜Failure Classification：区分代码bug与架构缺口，选择变换**｜PDF 206 → 207；PPTX 207 → 208。状态：待开始。

- [ ] **SA19｜Delta Specification：OBSOLETED/ADDED/MODIFIED/FROZEN**｜PDF 208 → 209；PPTX 210 → 211。状态：待开始。

- [ ] **SA20｜Artifact Revision：修订ADR与Trace Matrix**｜PDF 210 → 211；PPTX 212 → 213。状态：待开始。

- [ ] **SA21｜Verification Plan：结构、回归、行为三层验证及fitness function伪代码**｜PDF 212 → 213；PPTX 214 → 215。状态：待开始。

当前SA PPTX第209张写明“Exercise 2 is Cancelled”，未计入21组；第212、214张有配套speaker notes，做SA20/SA21时一并查看。图像题题意已核对；并非所有答案均已逐页讲解。

## QA：软件质量（1组）

来源：[QA PDF](../Lecture/CS5351-2026-2027-QA.pdf) · [QA PPTX](../Lecture/CS5351-QA.pptx)。

- [ ] **QA01｜技术债检测策略**｜PDF/PPTX 25 → 26。状态：待开始。

  练习产出：针对过度抽象、幻觉API、难懂逻辑，分别指出要检测什么及检测方法。

## 后续综合练习与按需补充

- [ ] **期末架构画图补练｜候选H与Human Review Checkpoint入门**｜review PPTX 7–11（重点8、10）。状态：已讲解，尚无独立绘图证据。已有[5面紧凑手画教程](../开卷材料/CS5351_架构画图教程与案例.pdf)。12-03按用户请求增加聊天内缩小版G→H理赔整图示范，解释Review Queue→ClaimReviewQueue的实例化；队列职责变式示范后答对；全英文手画参考已讲解，Mermaid显示失败后已改为[直接显示的黑白PNG](../学习笔记/架构手画示例_黑白.png)：软件矩形、人工椭圆、记录存储圆柱，箭头标签不画框；下一步只手画一个Claim Review Queue矩形并写一句职责。教程本轮从8面压为5面：D1完整手画案例（下一步翻第1面）；D2三核心模式；D3组合与QA流程读图；D4 Quiz p35–38/48–50守卫、审计及预算图；D5 RE p21概念模型。框内保留编号和组件名，完整英文职责移至紧邻位置；课内补练的范围边界保留，不新增掌握证据。非新增PPT原Exercise，不计入26组；整题与实际手画未完成。证据：12-03日志。

- [QA讲义](../Lecture/CS5351-2026-2027-QA.pdf)：明确Exercise为 **25 → 26**，对三类技术债提出检测策略（过度抽象、幻觉API、难懂逻辑）。第31–56页测试、第59–75页debugging、第77–87页分析守卫、第89–106页review是讲解及代码案例，可后续改为场景练习；不能把改编题叫作老师原Exercise。
- 本学期Quiz Reference：Q1–Q10的讲评与参考解。Q2缺陷/冲突（10–23、42）；Q3归并、goal tree、viewpoints（24–29、43）；Q4可测判据（30、44）；Q5–Q6冲突、利益相关者、协商技术、解决方案（31–32、45–46）；Q7职责（33–34、47）；Q8–Q9 ADD及画图（35–38、48–50）；Q10未解决需求对架构的影响（39、51）。它是教师讲评，不是空白期末试卷，遮住参考答案再练；Q1涉及agent原始需求生成，纸笔阶段优先复盘输出而不重跑模型。
- [VHIS lab](../Lecture/cs5351-2026-2027-VHIS-lab.pdf)：六阶段在40、44、45、46、47、49页，包含fuzzing/蜕变测试/ddmin、确定性规则演进、无保护LLM、guardrail、解释质量、AI层debugging。优先取方法理解，不默认重跑API或安装环境；lab是否单独计入期末范围仍按既有待确认状态保留。
- Introduction与Process本轮文本检索未定位到明确编号的Exercise，暂不列入第一批原题；不能据此声称没有案例或不考。

## 进度维护

本文件维护逐题状态和题目定位；复习计划顶部维护唯一的当前下一步；复习日志目录保留真实作答、提示及复测证据。每题练完时在原条目补简短结果，不重复建立另一份进度表。