# CS5351 考试作答手册 · 总纲 + Section A

更新：2026-11-22。用途：学习与练习时对照，不是开卷打印件（打印件另按 M 任务做）。
来源：course files/cs5351-review.pptx（11-20 版，考试结构与三部分要求）、课堂练习/cs5351-Quiz-Reference.pptx（本学期 Quiz 1 官方讲评，51 页）、Lecture/cs5351-2026-2027-RE.pdf。页码/页序均按本地文件核对。

---

## 0. 这场考试到底在考什么

| 项 | 内容 |
| --- | --- |
| 形式 | 机房上机、开卷（纸质）、无网无 AI；Canvas 里输入文字答案；另发一张纸手绘架构图 |
| 结构 | 一份 500 词以内的案例贯穿三部分，三部分相互独立：RE 35 + SA 45 + QA 20 = 100 |
| 建议顺序 | RE → SA → QA（复习课件建议）；约 40 分钟一部分 |
| 本质 | 不是覆盖所有章节，而是三种产出：审一份 AI 生成的需求列表、改造并评估一个架构、评估一条 CI/CD 流程与事故处置 |

一句话：这是一场审稿考试。题目把 AI 已经做出来的东西（需求、架构、流程）摆在面前，让你挑错、补全、改造、论证。背定义拿不到分，能指出哪一句错、错在哪、改成什么、为什么才拿分。

## 1. 贯穿三部分的五个动作

| # | 动作 | 问自己 | 写出来的开头 |
| --- | --- | --- | --- |
| 1 | Locate 定位 | 这句话的依据在案例哪一段？哪个 stakeholder 说的？ | The case states that ... / Nothing in the story supports ... |
| 2 | Classify 归类 | 它属于哪类缺陷 / 哪个质量属性？ | R-07 is a hallucination. / This is a reliability concern. |
| 3 | Complete 补全 | 缺哪条需求、哪个 invariant、哪个 fit criterion、哪段权限？ | A missing requirement is ... |
| 4 | Construct 构造 | 改成什么？画成什么？流程怎么改？ | Replace it with ... / Candidate H adds ... |
| 5 | Justify 论证 | 为什么有效、代价是什么、怎么验证？ | This works because ... at the cost of ...; it can be verified by ... |

这五步就是英文答案的四句骨架（见 2.6），也是三部分共用的采分动作。

---

## 2. Section A（RE，35 分）

### 2.1 题目给什么、要什么

给：一份由 requirements agent 生成的 12 条需求（约 23 words/条），外加一个 500 词以内的案例故事。

| 小问 | 分值 | 要你产出 |
| --- | --- | --- |
| 验证与补全 | 15 | 按五类问题逐条判定；补缺失需求；补带 fit criteria 的 invariant |
| 获取与协商 | 15 | 分析 stakeholder 的循环冲突与权限边界；评 2 个解决方案（各 1-2 句）并给 elicitation 技巧；与 stakeholder 确认优先级 |
| 验证 agent 的等价声明 | 5 | 三条声称等价的需求，判断是否真等价并说明差别 |

### 2.2 五类缺陷的判定树（Section A 的核心）

期末明确列出的五类：background 当需求、hallucination、AI misinterpretation、vague requirement、design proposal 当需求。下面用 Quiz 1 的官方例子（Quiz Reference slide 13）落地说清。

| 类型 | 判据（一句话问自己） | 官方例子 | 你的修正动作 |
| --- | --- | --- | --- |
| Hallucination | 这个数字/实体在故事里根本没有出现过？ | EnrolAssist shall process 4,000 requests within two weeks. | 删除；若吞吐确实重要，改写成由已知事实推出的 NFR，并给 fit criterion |
| AI misinterpretation | 故事的原意、强度或权限被颠倒/放大了？ | EnrolAssist shall automatically choose the top-ranked course match.（故事要求学生确认） | 恢复原意并引用故事依据；明确谁有最终决定权 |
| Background as requirement | 这只是帮助理解情境的信息，对系统不构成义务？ | Six SGS staff handle requests. | 移到 context/assumption；若隐含义务，改写成真正的需求 |
| Vague requirement | 无法判定"做到没有"？缺对象、阈值、时限、范围？ | EnrolAssist shall tell the student what can be done next. | 补 measurable 的 fit criterion（谁、在什么条件下、看到什么、多久内） |
| Design proposal | 它规定的是做法/机制，而不是需要？ | Use SSO. Don't invent another authentication system. | 改写成需要（身份须在处理前被认证），把机制留给架构选择 |

Quiz Reference 还给了一棵更细的决策树（slide 14），顺序是：

1. 这个数字/实体在故事里出现过吗？—— 没出现 → hallucination
2. 描述的是真的吗？—— 被颠倒/夸大 → misinterpretation
3. 它对系统构成责任/义务吗？—— 不构成 → background（或外部环境的 environment constraint，如 AIMS lookup is within 2 seconds）
4. 它是在说"怎么做"吗？—— 是 → design proposal
5. 剩下但无法验证的 → vague requirement（期末单列的一类）

注意：期末把 vague requirement 单列，Quiz 1 讲评里另有 environment constraint。答题时看到"2 秒内""六名员工"这类外部事实，先判断它是环境约束还是背景，别硬塞进五类里；能说清"它是什么、为什么不构成需求"就有分。

### 2.2.1 判类模板（背顺序，不凭感觉）

每拿到一条需求，按顺序问六句；**前一句不成立才问下一句**，最后一定要给"合格"留出口。

| 步 | 问句（中） | 问句（英，可直接念） | 成立时的类型 |
| --- | --- | --- | --- |
| 1 | 故事支持这个事实/义务吗？ | Does the story support this fact or obligation? | 否 → **hallucination** |
| 2 | 它在规定"怎么做"吗？ | Does it prescribe how the system is built? | 是 → **design proposal** |
| 3 | 它只是情境描述、对系统没义务吗？ | Is it merely context, with no obligation on the system? | 是 → **background** |
| 4 | 与故事相比，原意/权限/强度被改了吗？ | Compared with the story, is the meaning, authority, or strength changed? | 是 → **misinterpretation** |
| 5 | 能判定"做到没有"吗？ | Can we tell whether it has been met? | 否 → **vague requirement** |
| 6 | 以上都不是 | None of the above | **合格需求**（可补 fit criterion 或标优先级） |

每类的"一句话判定"英文句（考试直接改主语）：

- **Hallucination**: The story provides no basis for this fact; the number/obligation is invented.
- **Design proposal**: This states a mechanism, not a need; it removes the architect's choice.
- **Background**: This describes the situation; it imposes no obligation on the system.
- **Misinterpretation**: The agent has changed the authority/strength: the story says X, the requirement says Y.
- **Vague**: No observable condition is given, so the requirement cannot be verified.
- **合格**: This is a valid requirement; it needs a fit criterion / a priority.

### 2.2.2 需求里的情态动词强度

| 词 | 强度 | 含义 | 例 |
| --- | --- | --- | --- |
| **shall / must** | 最强 | 强制义务，必须满足 | The system shall not approve an over-capacity request. |
| **should** | 中 | 推荐、期望；允许有理由的例外 | The system should send a weekly email. |
| **may** | 最弱 | 允许，可选 | The student may appeal. |

所以：**should 比 shall 弱**，日常英语里"应该"听起来硬，但在规格语言里它是"建议"，不是"必须"。如果故事说 nice-to-have，写 should 是对的；如果故事说 must，写成 should 就是把强度改弱了（misinterpretation）。

### 2.3 补全：缺失需求 + invariant + fit criterion

三个模板，考试直接套：

缺失需求（从 stakeholder 目标倒查 12 条没覆盖的部分）：
> A missing requirement is <谁> shall be able to <做什么> when <条件>, because <故事里的哪个目标/痛点> has no requirement covering it.

Invariant（"永远不能发生"的横切约束，RE 讲义 p41）：
> No <对象> shall <危险动作> unless <必要条件>.
> Fit criterion: inject <反例>; the system must return <预期结果> and record <证据>.

Fit criterion（把"可验证"写死）：
> Given <状态>, when <动作>, then <可观察结果> within <时限/阈值>.

例（Quiz Reference slide 30 的思路）：
> No request shall be approved when it overfills a section or jumps the waitlist.
> Fit criterion: For a section at capacity, submit an eligible request; the outcome must be MANUAL REVIEW or INELIGIBLE, and the decision record must name the capacity value used.

### 2.3.1 fit criterion 什么时候写（不要每题都写）

原则：**fit criterion 是"修正"的一部分，不是每条需求的装饰。** 一条需求只有在需要被改写、被补全、或被证明可验证时，才附判据。

| 情形 | 写不写 | 说明 |
| --- | --- | --- |
| 题目明确要求（completion: missing requirements and invariants with fit criteria） | 必写 | 这是明文采分点 |
| 你判为 vague，并给出修正 | 必写 | 判据就是修正的核心 |
| 你新增 missing requirement / invariant | 必写 | 没有判据，等于又写了一条愿望 |
| 合格需求，本身已含可测条件 | 不必 | 写一句 "already verifiable as stated" 即可 |
| 判为 background / hallucination，直接删 | 不写 | 没有需求可验 |
| Section B 要把责任落到组件/测试 | 写，可简短 | 判据会成为测试场景 |
| 时间不够 | 不写 | 优先保证"类型 + 依据 + 修正"三件套 |

套话不得分：写 "verify by testing" 不算判据。要写清**观察对象、条件、预期结果、测量方式**（Given/When/Then 或阈值 + 方法）。

一句话：12 条里通常只有 5-7 条需要判据；**被改写的那几条必须有，没被改的那几条不必硬加。**

### 2.4 冲突与协商：循环冲突 + 权限边界

考的是三件事：找环、看权限、给两个方案。

找环：把需求按 stakeholder 分组，画箭头"谁的要求压住谁"。Quiz 1 的 U1 就是典型环：FR-004 要求完整评估 → 完整评估超 3,000 token → COST-001 禁止超 → 但 COST-001 又要求"不丢决策证据"。循环冲突的答案要写出这个环，而不只是"两条需求矛盾"。

权限边界：每条冲突问"谁有权让步？"。Raymond 有学术判断权、没有预算权；Grace 有预算权、不能替学术判断；Tommy 提供证据。没有人能单独授权对方的让步，所以必须协商——这句话本身就是采分点。

两个方案（各 1-2 句，必须写代价）：
> Resolution A: <做法>. It preserves <质量属性>, at the cost of <另一个质量属性>.
> Resolution B: <做法>. It keeps <约束>, but adds <延迟/人工/复杂度>.

Elicitation 技巧要跟冲突性质匹配（Quiz Reference slide 31）：

| 冲突性质 | 选什么技巧 |
| --- | --- |
| 需要创意/新方案 | Osborn's method（头脑风暴）、story co-telling |
| 需要共识 | facilitated workshop（引导式工作坊） |
| 涉及政策/规章 | document analysis（文档分析） |
| 涉及流程 | task analysis、ethnography（观察） |
| 需要澄清场景 | scenario-based elicitation |

优先级确认：不要写"团队决定"；写"与 <stakeholder> 开 <技巧>，确认 <需求> 的优先级，并把结论记入 <决策记录>"。

**例：U1 的权限映射（Quiz 1）**

| 角色 | 有什么权 | 没有什么权 |
| --- | --- | --- |
| Raymond（学术审批人） | 判断材料是否充分、是否给豁免 | 不能批准超预算 |
| Grace（财务/预算） | 批准或拒绝超 3,000 的支出 | 不能判断学术上是否"充分评估" |
| Tommy（AI/数据） | 提供 token 估算与提取事实 | 不能决定豁免，也不能定预算 |

结论：冲突跨了两条权限边界；任何"单方让步"的方案都无效，必须协商（facilitated workshop），或改政策（3,000 从绝对上限变成"正常阈值 + 超限标记"）。

**U1 的两个候选方案（可直接套）**

| | 做法 | 保住 | 代价 | 谁必须同意 |
| --- | --- | --- | --- | --- |
| A 质量优先 | 允许该类文档超 3,000；超限标记 + 记录；月均 1,500 不变 | 完整评估、决策质量 | 成本上限松动、评审负担增加 | Grace（预算例外）+ Raymond |
| B 成本优先 | 守住 3,000 硬上限，在限额内处理 | 预算可控 | 评估不完整，关键证据可能丢失，判断可能改变 | Raymond（接受不完整） |

英文版（各 1-2 句，考试直接用）：

> **A**: Allow exemption documents to exceed 3,000 tokens when complete evaluation is required to keep decision-relevant evidence; flag the exceedance to the reviewer and record actual usage, while keeping the monthly average at 1,500. It preserves decision quality, at the cost of a weaker cost cap and more review effort.

> **B**: Keep the 3,000-token hard cap and process the document within it. It protects the budget, at the cost of an incomplete evaluation: the faint contact-hours line may be lost, so Raymond may reach a different judgement.

配套技巧与优先级：

> Use a facilitated workshop with Raymond and Grace, because the resolution needs consensus on a policy change; add document analysis if the 3,000 figure is a written budget rule. Confirm the priority with both: the cap applies to routine cases, the exception to documents whose evidence would otherwise be lost.

### 2.4.1 冲突题五句骨架（任何案例都能套）

1. **X is a cyclic conflict: A requires …, B caps …, and C shows that …**
2. **The boundary is clear: A owns … but not …; B owns … but not …, so neither can concede for the other.**
3. **Candidate A allows …: … It preserves …, at the cost of …**
4. **Candidate B keeps …; it protects …, but …**
5. **Use … with …, because …, and confirm … with both.**

| 句 | 填什么 | 提醒 |
| --- | --- | --- |
| 1 | X=冲突编号；A/B=两个 stakeholder；C=提供关键事实的人 | 三个分句用逗号 + and 收尾 |
| 2 | owns 后填"有权的那块"，but not 后填"无权的那块" | **采分句，必写**；权限冲突万能句 |
| 3 | allows 后填例外；冒号后写做法；preserves / at the cost of 各一项 | 方案 1-2 句，必须带代价 |
| 4 | keeps 后填守住的约束；protects …, but … | 与 A 对称，别只写缺点 |
| 5 | Use 后填技巧；because 后填理由（共识/创意/政策/流程）；confirm 后填和谁 | 技巧必须匹配冲突性质 |

用法：五句不是五段。考试里 3-5 句就够，第 1、2 句可以合并成一段；第 3、4 句各 1-2 句；第 5 句一句收尾。

### 2.5 等价性判断（5 分，最容易白给）

两条需求"等价"当且仅当：义务集合相同、验收条件相同、强度相同、范围与例外相同。逐项比：

- 强度：shall vs should vs may（should 不是 shall）
- 范围：all / some / 某类文档
- 例外：unless / except / when
- 结果：approve vs route to review（拒绝 ≠ 转人工，这是最常见的不等价）

例：
> R-03 forbids approval above capacity; R-09 only requires routing such requests to manual review, which still permits approval after review. They are not equivalent; R-09 is weaker.

### 2.6 英文四句骨架（三部分通用）

Claim（判定）→ Evidence（案例依据）→ Action（改成什么）→ Validation（怎么验证 / 代价）

完整示例（可直接背结构，不背句子）：

例 1（hallucination）
> R-07 is a hallucination: the case gives no request volume, so "4,000 requests within two weeks" has no basis in the story. Delete it, or replace it with an NFR derived from the stated intake, with a fit criterion measured on pilot data.

例 2（design proposal）
> "Use SSO" is a design proposal, not a requirement: it fixes the mechanism before the architect has chosen one. Restate the need as "a request shall be authenticated before any model processing"; the existing university SSO then becomes one candidate mechanism, not the requirement.

例 3（循环冲突）
> REL-004 and COST-001 form a cycle with FR-004: the academic must see a fully evaluated document, full evaluation exceeds the 3,000-token path, and the budget forbids exceeding it. Resolution A raises the threshold for this document class and flags the exceedance to the reviewer; it preserves decision quality but weakens the cost cap. Resolution B routes these cases to a human reviewer before model processing; it keeps the cap but adds latency. Both need a facilitated workshop with Grace, Raymond and Tommy, because none of them can authorise the other's concession.

写作纪律：先结论，后依据；一句一个判断；用案例里的原词（stakeholder 名、需求 ID、数字）；不写 I think / It is very important；不写没有主语的长句。

### 2.7 术语表（Section A 高频，能在答案里直接用的）

| 术语 | 中文 | 在答案里怎么说 |
| --- | --- | --- |
| requirement | 需求 | This is a requirement because it imposes an obligation on the system. |
| stakeholder | 利益相关者 | The stakeholder who owns this decision is ... |
| viewpoint | 视角 | From the academic's viewpoint, ... |
| elicitation | 需求获取 | Elicit this by a facilitated workshop with ... |
| negotiation | 协商 | The conflict needs negotiation, not a design choice. |
| authority boundary | 权限边界 | Raymond can decide the exemption but cannot authorise the budget. |
| functional requirement (FR) | 功能需求 | FR-001 specifies what the system must do. |
| non-functional requirement (NFR) | 非功能需求 | This is an NFR: it constrains quality, not behaviour. |
| invariant | 不变式 | No decision shall be recorded without its rule version. |
| fit criterion | 适合性判据 | The fit criterion is: at capacity, the outcome must not be APPROVE. |
| acceptance criterion | 验收标准 | Without an acceptance criterion, the item is unverifiable. |
| ambiguity | 歧义 | The term "next" is ambiguous: next action, next course, or next step? |
| verifiability | 可验证性 | Rewrite it so that it is verifiable. |
| traceability | 可追溯性 | Each requirement must trace to a stakeholder goal and a test. |
| prioritization | 优先级 | Confirm the priority with the budget owner. |
| hallucination | 幻觉/编造 | The number is a hallucination: it appears nowhere in the case. |
| misinterpretation | 曲解 | The agent inverted the authority: the student confirms, not the system. |
| design proposal | 设计提案 | This states a solution, not a need. |
| background information | 背景信息 | This is background; it creates no obligation. |
| environment constraint | 环境约束 | The 2-second lookup is an external limit, not a requirement on us. |
| derived requirement | 派生需求 | The volume figure is derived, not stated. |
| equivalence | 等价 | They are not equivalent: one forbids, the other routes. |
| scope | 范围 | The scope is limited to exemption documents. |
| exception | 例外 | The exception applies only when the document exceeds 3,000 tokens. |
| shall / should / may | 必须/应当/可以 | Shall is binding; should is a preference. |
| resolution candidate | 解决方案候选 | Candidate A trades cost for decision quality. |
| analyst position | 分析师立场 | I take a social-relativist position: the conflict is resolved by negotiation. |
| facilitated workshop | 引导式工作坊 | Use a facilitated workshop to reach consensus. |
| document analysis | 文档分析 | Document analysis fits the policy-driven part. |
| Osborn's method | 奥斯本头脑风暴法 | Use Osborn's method when the resolution needs new options. |

### 2.8 评分点自查（按分值反推的采分动作，非官方 rubric）

- 15 分小问：每条被点名的需求 = 类型 + 依据 + 修正；只写类型不写修正，最多一半。
- 15 分小问：环画出来（谁压谁）+ 权限边界一句 + 两个方案各带代价 + 技巧与冲突性质匹配 + 优先级找对人。
- 5 分小问：逐条判等价/不等价 + 指出差别（强度/范围/例外/结果）。

### 2.9 三题自测（先自答，再看答案）

1. The system shall be user-friendly. 属于五类里的哪类？怎么改？
2. A reviewer shall approve every claim above HK$300,000 与 Claims above HK$300,000 shall be routed to a reviewer 等价吗？
3. 案例说现有系统已用 SSO，需求写系统应采用 SSO 登录。这是需求还是设计？

答案：
1. Vague：没有对象/阈值/可观察结果；改成 A first-time user shall complete a claim in under 5 minutes without help，并给 fit criterion。
2. 不等价：前者要求人工批准（必然经过人），后者只要求转人工（可能仍是自动决定）；强度与结果不同。
3. Design proposal：SSO 是机制；需求应写请求在处理前须完成身份认证，SSO 只是候选实现。

---

## 3. Section B / C 先知道练什么（细则另册）

### Section B（SA，45 分）

给：架构候选 G 的图，按两个 quality attribute cluster 分组，图上标 tactics/patterns（约 6-10 words/responsibility）。附录给三张 tactic 角色表（Authentication + Authorization、Human Review Checkpoint、Supervisor + Specialists）——表在考卷里给，不用背，但要会实例化。

要你产出：
1. 按题目指定的 tactics/patterns 画候选 H 并解释（22 分）
2. NFR 责任到组件的映射；按评估维度给 G、H 打分；验证 agent 声称 G supports X 的声明；列出 architectural artifacts（23 分）

练习的核心是一张六列表（Quiz Reference slide 35-37 就是这个格式）：

requirement | requirement responsibility | architectural responsibility | tactic | fixed tactic role | instantiated component

填完这张表，图就是把它画出来：每个 component 一个框，箭头写传什么/谁决定。

材料：SA 讲义 p23-24（ASR）、p31-40（ADD 7 步）、p47-65（ADR/责任图/不变式登记/追溯矩阵/风险清单）、p72-83（评估维度与打分）、p86-89（候选比较）、p118-125（模式治理约束）。

### Section C（QA，20 分）

给：一条 CI/CD pipeline、6 条 governance constraints、1 份 incident report、1 份处置提案。

要你产出：约束如何影响流程质量；提出更好的 CI/CD 以减少人工评审；评估提案并说明如何补足局限。

材料：QA 讲义 p52-56（configuration governance tests、AI 生成测试的质量）、p88-106（code review、CI weakening、tiered review、governance attestation）；SA p60-64（permission model、runtime policy）。

答题骨架：
> Constraint C3 forces every change through a human gate, so it raises assurance but adds queue time and reviewer fatigue. Replace the blanket gate with a tiered gate: low-risk changes pass automated checks, high-risk changes keep the human checkpoint, and each PR carries an attestation of the gates it passed. This reduces manual review without lowering the bar; the limitation is that tier assignment itself must be audited, so add a configuration test for the tier rules.

---

## 4. 从哪开始（不排日，按阶段）

- 阶段 0（今天 25 分钟）：读复习课件 p6（Section A 要求）→ Quiz Reference slide 13-14（五类 + 判断树）→ 看 slide 13 的一个完整例子 → 合上，用 Quiz 1 raw list 的 3 条做判定 → 对照。
- 阶段 1（Section A，约 3-4 次）：本手册 2 + Quiz 1 Part A（quiz1/afternoon.pdf p8-9）+ RE p38-43 的 Exercise。产出：五类判定表 + 3 条缺失需求 + 2 个 invariant。
- 阶段 2（Section B，约 5-6 次）：SA p23-40 + p47-65 + p72-89。产出：三张 tactic 角色表各实例化一张手绘图 + 一张 G/H 评分表。
- 阶段 3（Section C，约 2-3 次）：QA p52-56 + p88-106。产出：6 条约束的影响-改进-局限三列表。
- 阶段 4（考前 4-5 天）：Quiz 1 全卷限时 90 分钟重做 → 对照 Quiz Reference 打分；再用复习课件的三部分结构自造一份 12 条需求的迷你案例。
- 开卷材料：不是小抄，是检索表。每部分 1-2 页：判定树 + 四句骨架 + 术语 + 评分点自查；考场找一项 20 秒内。

## 5. 待确认 / 注意

- 复习课件可能继续更新（11-20 版），考前再核一次。
- 500 words 上限指案例长度还是答案长度，课件未说明。
- 个人考场号、纸质页数上限、U 盘许可仍未确认。
- 本手册的"评分点自查"是从分值反推的练习用检查表，不是官方 rubric。

## 来源

- 复习课件（p3-8）
- Quiz 1 讲评（slide 10-16、30-37、48-51）
- Quiz 1 题目（p8-12）
- RE 讲义（p38-43）
- SA 讲义
- QA 讲义
- 生词表（读材料用；本手册是写答案用）
