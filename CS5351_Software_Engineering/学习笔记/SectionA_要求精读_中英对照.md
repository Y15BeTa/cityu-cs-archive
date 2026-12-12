# Section A 要求精读 · 中英对照

更新：2026-11-23。原文：course files/cs5351-review.pptx 第 6 页（11-20 版）。逐句核对，不是意译改写。
用途：读题时对照；词汇只有"这页会出现"的义项，不追求全义。

## 原文（逐段）

1. A list of 12 requirements produced by a requirements agent is provided. (~23 words / req)
2. Validate and Complete Agent-Generated Requirements (15 marks)
3. (1) background stated as a requirement; (2) hallucination; (3) AI misinterpretation; (4) vague requirement; (5) design proposal stated as a requirement;
4. Completion: Missing requirements and invariants with fit criteria
5. Requirement Elicitation and Negotiation (15 marks)
6. Analyze cyclic conflicts among stakeholders and their authority boundary
7. Evaluate 2 resolution candidates (1-2 sentences each) with elicitation techniques
8. Validate the priority of the validated requirements with stakeholders
9. Validate the Agent's Interpretation (5 marks)
10. Three requirements claimed by an agent to be equivalent, but it may or may not be the case.

## 逐块对照

### 第 1 句：题目给什么

> A list of 12 requirements produced by a requirements agent is provided. (~23 words / req)

译：题目会提供一份需求清单，共 12 条，由"需求 agent"生成；每条约 23 个词。

- a list of ... is provided：提供一份……清单（被动，考试常用）
- produced by ...：由……生成（过去分词短语，后置修饰 list）
- requirements agent：需求 agent（课程里指生成需求的 AI agent）
- ~：approximately，约
- req：requirement 的缩写

读法：先记住"12 条、每条约 23 词"。这决定你读题的时间预算：12 条合计约 280 词，加上案例本身，读两遍是可行的。

### 第 2-4 句：第一块任务（15 分）

> Validate and Complete Agent-Generated Requirements (15 marks)

译：验证并补全 agent 生成的需求（15 分）。

- validate：验证——判断"这条到底是不是需求、对不对"
- complete：补全——把"缺的"补上
- agent-generated：agent 生成的（复合形容词，中间有连字符）
- marks：分数；(15 marks) = 15 分

这一块拆成两半：**挑错**（validate）与**补缺**（complete）。

> (1) background stated as a requirement; (2) hallucination; (3) AI misinterpretation; (4) vague requirement; (5) design proposal stated as a requirement;

译：五类问题——(1) 把背景信息写成需求；(2) 幻觉（编造）；(3) AI 曲解；(4) 含糊需求；(5) 把设计方案写成需求。

- stated as：被表述为（stated 是过去分词）
- background：背景信息（帮助理解情境，但对系统不构成义务）
- hallucination：幻觉，指案例里根本没有的数字或事实
- misinterpretation：曲解，把原意、强度或权限弄反/放大
- vague：含糊的，无法判定"做到没有"
- design proposal：设计提案，规定"怎么做"而不是"需要什么"

官方例子（Quiz 1 讲评 slide 13）：
- background：Six SGS staff handle requests.
- hallucination：EnrolAssist shall process 4,000 requests within two weeks.
- misinterpretation：EnrolAssist shall automatically choose the top-ranked course match.
- vague：EnrolAssist shall tell the student what can be done next.
- design proposal：Use SSO. Don't invent another authentication system.

> Completion: Missing requirements and invariants with fit criteria

译：补全部分：缺失的需求，以及带 fit criteria 的 invariant。

- completion：补全（与 validate 相对）
- missing：缺失的
- invariants：不变式——任何时候都必须成立的约束，常写成 "No X shall Y unless Z"
- fit criteria：适合性判据——能判定"做到没有"的可观察标准（谁、在什么条件下、看到什么、多久内）
- with fit criteria：介词短语，修饰 invariants（也可理解为同时要求给缺失需求配判据）

读法：这一行是"补什么"的清单，不是"再挑一次错"。挑错在上半句，补缺在下半句。

### 第 5-8 句：第二块任务（15 分）

> Requirement Elicitation and Negotiation (15 marks)

译：需求获取与协商（15 分）。

- elicitation：需求获取——从 stakeholder 那里把需求"挖"出来（访谈、工作坊、文档分析等）
- negotiation：协商——冲突各方谈出一个可接受的结果

> Analyze cyclic conflicts among stakeholders and their authority boundary

译：分析 stakeholder 之间的循环冲突，以及他们的权限边界。

- cyclic：循环的（A 压 B、B 压 C、C 又压 A）
- conflict：冲突
- among：在……之间（三者以上）
- authority：权限
- boundary：边界
- authority boundary：权限边界——谁有权决定什么、谁无权替别人让步

> Evaluate 2 resolution candidates (1-2 sentences each) with elicitation techniques

译：评估 2 个解决方案候选（每个 1-2 句），并配上 elicitation 技巧。

- evaluate：评估（给优缺点/代价，不是"描述"）
- resolution：解决（办法）
- candidate：候选
- resolution candidates：候选解决方案
- each：每个
- techniques：技巧、方法

> Validate the priority of the validated requirements with stakeholders

译：与 stakeholder 一起确认"已验证需求"的优先级。

- priority：优先级
- validated requirements：已验证过的需求（前半句 validate 的结果）
- with stakeholders：与 stakeholder 一起（不是自己拍板）

读法：这句里的两个 validate 不是重复啰嗦：先验证需求，再验证优先级；优先级必须"和 stakeholder 确认"，这是采分点。

### 第 9-10 句：第三块任务（5 分）

> Validate the Agent's Interpretation (5 marks)

译：验证 agent 的解读（5 分）。

- interpretation：解读、理解（agent 对需求的理解）

> Three requirements claimed by an agent to be equivalent, but it may or may not be the case.

译：agent 声称三条需求是等价的，但未必如此。

- claimed ... to be：声称……是（claim 的过去分词短语）
- equivalent：等价的
- it may or may not be the case：情况未必如此（固定表达，= 不一定成立）

读法：这 5 分不是让你"再判一次类"，而是让你逐条比较：强度（shall/should/may）、范围、例外、结果，是否真的一样。

## 这页要你交的三样东西

| 块 | 分 | 你要交什么 |
| --- | --- | --- |
| Validate and Complete | 15 | 12 条逐条判类 + 修正；补缺失需求；补带 fit criteria 的 invariant |
| Elicitation and Negotiation | 15 | 循环冲突 + 权限边界；2 个方案各 1-2 句 + 代价；匹配的 elicitation 技巧；优先级找对人确认 |
| Validate Interpretation | 5 | 三条"等价"逐条判真假 + 说差别 |

## 关键词卡（这页专用）

| 词 | 音标 | 词性 | 这页里的意思 |
| --- | --- | --- | --- |
| validate | /ˈvælɪdeɪt/ | v. | 验证：判断是不是需求、对不对 |
| complete | /kəmˈpliːt/ | v. | 补全（动词，不是形容词"完整的"） |
| requirement | /rɪˈkwaɪəmənt/ | n. | 需求 |
| agent-generated | /ˈeɪdʒənt ˈdʒenəreɪtɪd/ | adj. | agent 生成的 |
| stated as | /steɪtɪd æz/ | phr. | 被表述为 |
| hallucination | /həˌluːsɪˈneɪʃn/ | n. | 幻觉：编造案例里没有的事实 |
| misinterpretation | /ˌmɪsɪnˌtɜːprɪˈteɪʃn/ | n. | 曲解 |
| vague | /veɪɡ/ | adj. | 含糊、不可验证 |
| design proposal | /dɪˈzaɪn prəˈpəʊzl/ | n. | 设计提案（写"怎么做"） |
| invariant | /ɪnˈveəriənt/ | n. | 不变式：任何时候都必须成立 |
| fit criterion / criteria | /fɪt kraɪˈtɪəriən/ | n. | 适合性判据：可观察的判定标准 |
| elicitation | /ɪˌlɪsɪˈteɪʃn/ | n. | 需求获取 |
| negotiation | /nɪˌɡəʊʃiˈeɪʃn/ | n. | 协商 |
| cyclic | /ˈsaɪklɪk/ | adj. | 循环的 |
| authority boundary | /ɔːˈθɒrəti ˈbaʊndri/ | n. | 权限边界 |
| resolution candidate | /ˌrezəˈluːʃn ˈkændɪdət/ | n. | 候选解决方案 |
| priority | /praɪˈɒrəti/ | n. | 优先级 |
| interpretation | /ɪnˌtɜːprɪˈteɪʃn/ | n. | 解读 |
| equivalent | /ɪˈkwɪvələnt/ | adj. | 等价的 |
| marks | /mɑːks/ | n. | 分数 |

## 补充词卡：判类与作答常用

| 词 | 音标 | 词性 | 中文 | 例句 / 说明 |
| --- | --- | --- | --- | --- |
| prescribe | /prɪˈskraɪb/ | v. | 规定（做法） | This requirement prescribes the mechanism. |
| mechanism | /ˈmekənɪzəm/ | n. | 机制、做法 | SSO is a mechanism, not a need. |
| design constraint | /dɪˈzaɪn kənˈstreɪnt/ | n. | 设计约束（外部强加的解法边界） | "Must use CityU SSO" is a design constraint. |
| constraint | /kənˈstreɪnt/ | n. | 约束 | Record it as a constraint with an owner. |
| obligation | /ˌɒblɪˈɡeɪʃn/ | n. | 义务 | A requirement imposes an obligation on the system. |
| mandatory | /ˈmændətəri/ | adj. | 强制的 | "Shall" marks a mandatory requirement. |
| preference | /ˈprefrəns/ | n. | 偏好（非强制） | "Should" expresses a preference. |
| exception | /ɪkˈsepʃn/ | n. | 例外 | Allow the exception only when the document exceeds 3,000 tokens. |
| restate | /ˌriːˈsteɪt/ | v. | 改写、重述 | Restate it as a need, not a mechanism. |
| derive | /dɪˈraɪv/ | v. | 推导出 | The volume figure is derived, not stated. |
| assumption | /əˈsʌmpʃn/ | n. | 假设 | State the assumption explicitly. |
| trade-off | /ˈtreɪdɒf/ | n. | 权衡 | The resolution is a trade-off between cost and quality. |
| verify | /ˈverɪfaɪ/ | v. | 验证（实现是否符合规格） | Verify the implementation against the spec. |
| validate | /ˈvælɪdeɪt/ | v. | 确认（需求是否成立/是否正确） | Validate the requirement with the stakeholder. |
| context | /ˈkɒntekst/ | n. | 情境、背景 | This sentence is context, not a requirement. |
| exemption | /ɪɡˈzempʃn/ | n. | 豁免；免修/学分豁免 | Every exemption document must be fully evaluated. |
| exempt | /ɪɡˈzempt/ | v./adj. | 使豁免；被豁免的 | Transfer-credit cases are never auto-enrolled. |
| exceedance | /ɪkˈsiːdəns/ | n. | 超限、超出量 | The exceedance shall be flagged to the reviewer. |
| flag | /flæɡ/ | v. | 标记（引起注意/转人工） | Flag the case instead of deciding it. |

## 三题自测

1. "The team has six reviewers." 属于五类里的哪类？为什么？
2. "The system shall respond quickly." 属于哪类？怎么改？
3. fit criteria 是配给谁的？它解决什么问题？

答案：
1. background：它描述情境，没有给系统增加义务。
2. vague：没有阈值和可观察结果；改成 "A routine request shall return an outcome within 2 seconds at the 95th percentile"，并给测量方法。
3. 配给缺失需求和 invariant；它把"做到没有"变成可观察、可验证的判断，避免又写出一条含糊需求。

## 来源

- 复习课件 第 6 页
- Quiz 1 讲评 slide 13-14（例子与判断树）
- 考试作答手册
