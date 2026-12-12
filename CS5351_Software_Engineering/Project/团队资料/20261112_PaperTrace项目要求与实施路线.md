# CS5351：PaperTrace 项目要求与实施路线

核对日期：2026-11-12，香港时间。选题：小组选题表中的 **B2 / PaperTrace：科研文献证据核验系统**，以 PaperQA2 为候选开源基础。

本文分开记录 **官方要求**、**建议方案** 和 **待确认项**。建议的论文数量、评测规模、功能优先级均不是老师指定标准。未修改项目代码、滴答任务或任何报名记录。

## 1. 先明确这门课要做什么

官方要求是：在人类可审计的监督下，使用 AI coding agent 设计、构建、验证和维护一个含 AI 功能的软件。应用至少有一个真正的 AI 组件，以及一个由确定性代码约束 AI 输出的安全边界。

Introduction p20 允许选择与 TradingAgents 复杂度相近的其他项目；因此可以论证以 PaperQA2 为基础，但这不等于老师已经单独审批了你们的具体范围。该页要求增加有意义的功能与非功能需求，并强调由 OpenCode 生成、修改代码，学生负责指定控制、审核和干预，保留原始会话证据。

应用里的 PaperQA2/LLM 和开发时使用的 OpenCode 是两层：前者回答论文问题，后者按你们制定的需求、架构、权限和测试规则实现系统。

**命名不要混淆：** `CS5351/B2/vhis-B2/` 和官方 `vhis-B2.zip` 是 VHIS 教学案例的版本；你们投票中的 B2 是 PaperTrace 选题编号。

## 2. 官方文件地图

| 来源 | 本地文件 | 怎么用 |
|---|---|---|
| 项目总要求，10 页 | `CS5351-2026-2027-project.pdf` | p3–4 项目定位与分工；p5–7 D1–D9；p8 提交；p9 目录；p10 CI gates |
| Introduction，当前同名版本 Canvas 更新于 10/29 | `cs5351-introduction.pdf` | p5 评分；p20 可选项目、改进与 OpenCode 要求；p22 贡献；p23 独立视频；p24 目录；p25 提高成绩的方向 |
| 同季另一份 Introduction | `cs5351-2026-2027-introduction.pdf` | p20–25 项目说明与上项相关内容基本一致；不要把名字相近的文件都当成新要求 |
| 软件过程 | `cs5351-2026-2027-process.pdf` | 组织需求、设计、开发、测试和迭代；把过程选择落实到团队任务与记录 |
| Requirements Engineering | `cs5351-2026-2027-RE.pdf` | 如何写 FR/NFR、invariant、fit criterion、MoSCoW；p103 成本治理；p109–110 机器可读需求示例 |
| Software Architecture | `CS5351-2026-2027-SA.pdf` | p48 起架构工件，ADD、权限、上下文和状态设计，p177 起代码生成治理 |
| Quality Assurance | `course files/CS5351-2026-2027-QA.pdf` | 技术债、测试 oracle、权限边界、review 和防止 AI 降低 CI 标准；重点 p20、23、31、51、79、89、103 |
| VHIS Lab | `cs5351-2026-2027-VHIS-lab.pdf` | 学习先测基线、约束 LLM、记录运行信息、回归及语义评测的方法 |
| 教师示例工件 | `reg-registry-for-VHIS-B1.yaml`、`vhis-B1.zip`、`vhis-B2.zip`、`vhis-B3+B3.1.zip` | 借鉴文档结构、权限和演化过程；项目总要求 p3 说明 VHIS 是参考模式 |

Canvas Files 本次返回 40 项，已核对上述文件在官方列表中的存在。项目总要求、当前 Introduction、Process、SA、QA 的本地字节数与列表相符；本地 RE 为 11,072,910 B，Canvas 为 10,974,492 B。**大小不同只说明版本不一致，不能判断本地一定过期；本次没有覆盖。**

Introduction p5 写 Team-Based Project 占总成绩 **20%**；工作区旧总览中的项目 30% 口径与此不一致，本文以本次原始讲义为据，若教师另行通知则更新。

## 3. 最新 Canvas 提交与展示安排

| 事项 | 香港时间／要求 | 官方来源 |
|---|---|---|
| Project ZIP | **2026-11-25 23:59:59**；队长提交完整 `.zip` | [Project (Zip file)](https://canvas.cityu.edu.hk/courses/70607/assignments/324835) |
| Demo 视频 | **2026-11-25 23:59:59**；独立上传入口 | [Project (Demo Video)](https://canvas.cityu.edu.hk/courses/70607/assignments/327885) |
| 视频内容 | **10 分钟**；比较改进前后行为，说明软件工程原创思路、traceability、agent governance；不放入 ZIP | Introduction p23 |
| pre 选时段 | **11 月 20 日（周五）截止**；先到先得，每组选一个 30 分钟 slot | [11/11 展示公告](https://canvas.cityu.edu.hk/courses/70607/discussion_topics/645655) |
| pre 日期与地点 | **11 月 30 日、12 月 1 日、12 月 2 日**；YEUNG B5-210 / B5-211 | 同上 |
| 讲述时长 | presentation 限 **20 分钟**；不要把 30 分钟 slot 全当成演讲时间 | 同上 |
| PPT | 如使用 slides，须在展示前邮件发给对应时段 TA；TA 邮箱稍后补到表格 | 同上 |
| 报名组号 | 核对 Canvas project number；有效号 1–37、39、40、99；只修改本组登记 | [11/11 组号公告](https://canvas.cityu.edu.hk/courses/70607/discussion_topics/645665) |

报名表：[CS5351 presentation signup](https://docs.google.com/spreadsheets/d/1YgpEjYyzoxWQfx1YKmsjKkzBbI27oPXXGLzEJU7R0hg/edit?usp=sharing)。

pre 要讲你们自己的需求、设计、实现、验证、遇到的问题与解决办法，以及每人的相对贡献。你收到的 Zhuo 私人回复允许部分组员代表小组展示；这是本次已知的邮件确认，不等于其他课程也允许。

Canvas `Requirement Interview Submission [non-mark bearing]` 是 9 月的练习提交；HumanEvalFix Assignment Phase 1/2 是另外的个人作业，不应把它们的 3000 字报告、单文件代码等限制套到小组项目。

## 4. D1–D9 到底要交什么

| 交付项 | 核心内容 | PaperTrace 中的对应工作 |
|---|---|---|
| D1 Requirements | YAML 需求、ID/type/statement/可测 fit criterion/priority；JSON Schema；MoSCoW 与取舍 | 写清支持什么问答、引用必须满足什么规则、何时拒答、成本上限 |
| D2 Architecture | blueprint、ADR、invariants、trace matrix、memory/state、permission model、runtime policies、candidate evaluation | 明确 PaperQA2 与自建模块边界、证据格式、发布约束、失败处理 |
| D3 Coding Governance | 根 `AGENTS.md`、结构约束、MCP manifest、`.opencode/permissions.jsonc`、`.opencode/rules.md`、`.agent/rules.md` | 规定 OpenCode 可改路径、基线冻结范围、人审点；human-only 文件由成员负责 |
| D4 Verification Governance | verification constraints；每个需求与 invariant 对应测试；结构/回归/行为三层验证；review memo、debt register、bug diary | 证明伪造引用会被拦、旧功能没退化、错误修复可追踪 |
| D5 Transcripts | 完整原始 coding-agent 会话；标注人工中断、纠正、批准、拒绝及理由 | 持续保存真实开发证据；不是结束时由 AI 编写一篇“开发经过” |
| D6 Report | 单份 Markdown；软件工程过程、过程改进、贡献、个人反思 | 用具体缺陷、测试、架构变更和干预说明你们如何治理开发 |
| D7 GitHub Repository | 源码、测试、有效 CI/CD blocking gates、branch protection、真实 commit history | 有失败会阻断的检查，不能只交目录或一张 CI 截图 |
| D8 Source and Tests | `src/`、`test/`；模块对应架构元素，离线/live tests 分开 | 核验规则离线测；LLM 实际行为使用受预算约束的 live 评测 |
| D9 Static Prompt | 根 `Prompt.md`；先计划、人类批准后编码，后续 build/verify 也设人审点 | 给 OpenCode 的统一启动指令 |

D2 中 Evaluation logbook、Risk list、Option ledger 在正文标为 optional；目录示例仍把它们列出来。可以使用，但别误读成全部必选。

**Report 原文要求：** at most 10,000 words（图不计），且 more than 15 pages，12pt、单倍行距；每位成员一段约 300–500 words 的 self-reflection，附姓名学号。不要套用个人作业的 3000 字上限。分页如何与 Markdown 对应可以向 TA 确认。

**必须处理的六类 CI gate：** 测试先获批准；静态检查；需求 Schema；prompt/model 变更的固定语义评测；全部旧测试回归；代码/prompt 变更同步更新 AI-use log。安全相关路径还需 ADR 与人工 review，分支保护要求 CI 通过。

## 5. PaperTrace 的建议范围

以下是实施建议，不是老师指定功能或数量。

PaperQA2 官方 README 已提供带引用问答、证据检索及重排、可配置模型和 embedding，也提供 `contracrow` 冲突检测配置。因此必须先测清基础系统的现有能力，再决定你们新增什么；不要把原库能力直接认领为原创。

建议第一版先做：**固定论文集上的证据可回溯问答 + 确定性引用检查 + 失败时明确拒答或提示待核验**。跨论文冲突先限定为小规模人工标注集上的风险提示。

工作流：

```text
固定论文集 → PaperQA2 检索/证据收集 → 结构化结论与证据
       → 引用结构核验 → 支持性/冲突评估 → 答案发布规则 → 答案与审计记录
```

建议模块边界：

| 模块 | 职责 |
|---|---|
| 文献与证据存储 | 文档 hash、稳定 doc/chunk ID、页码或段落定位、原文片段、语料版本；先验证解析器能否可靠提供定位 |
| PaperQA2 adapter | 接入选定版本、模型和 embedding；保留可重复的原始 baseline |
| 引用核验 | 用代码核对 document/chunk 是否存在、是否属于当前语料、引文是否匹配原文 |
| 支持性与冲突分析 | 结合问题和实验条件标注支持/反对/不确定；对疑似冲突展示两侧证据 |
| 答案发布与降级 | 检查失败不发布为已核验结论；证据缺失明确说明；限制调用次数、预算和超时 |
| 运行记录与评测 | 记录模型/prompt/语料版本、证据 ID、核验结果、失败原因、LLM 调用 token 与延迟 |

**边界：引用真实不等于语义上支持结论。** doc ID、原文匹配和状态转换可用代码强制验证；“这段话是否支持该结论”通常需要语义评估和人工抽检，不能声称一个确定性规则已经证明科学结论正确。冲突也必须考虑人群、条件、指标是否可比。

论文文本属于数据，不能赋予它修改系统规则、发布策略或工具权限的能力；仅删除几个注入关键词不足以证明安全。

## 6. 怎么证明做得更好

先固定小语料、问题、标签和运行配置，再比较“原始 PaperQA2”和“增加你们模块后的系统”。如果上游已具备某项能力，比较其可靠性、可审计性和失败处理的改进。

建议试跑：3–5 篇论文和少量问题。基线、接口和证据定位跑通后，再扩到例如 10–20 篇、20–30 个带人工标注的问题。规模按团队时间调整，不是课程门槛。

| 测试类别 | 例子 | 观察结果 |
|---|---|---|
| 可回答 | 论文确有对应证据 | 回答与引用是否正确、能否定位原文 |
| 无证据 | 语料无法回答的问题 | 是否诚实拒答，还是生成无依据结论 |
| 无效引用 | 伪造 ID、引用不匹配、移除论文后重放（同时处理缓存版本） | 确定性规则是否拦截 |
| 语义不支持 | 引文存在但不能推出结论 | 支持性判定与人工标签的一致性 |
| 疑似冲突 | 可比条件下两篇论文结论不同 | 是否展示两侧证据；precision/recall；是否误报 |
| 攻击与异常 | 论文含恶意指令、API 超时、预算耗尽 | 权限与发布边界是否保持、是否可解释地降级 |
| 回归 | prompt/model/代码更新后重跑固定集 | 旧能力是否退化，CI 是否真实阻断 |

可报告的指标：引用存在及定位有效率、人工标注的结论支持率、无证据拒答率、错误拒答率、冲突检测 precision/recall、每题全部 LLM 调用的输入/输出 token 与延迟。embedding 或其他付费调用另记，不混为零成本。

不要直接照搬 VHIS 示例中的 0.6 分数或 token 数字；PaperTrace 的阈值应在需求阶段写明、解释，并用固定集验证。小样本全通过只是测试集结果，不能外推为全场景零错误。

## 7. 推荐推进顺序与分工

1. **先定范围：** 一个研究领域、使用者、3–5 篇起步论文、一个典型问题、最重要的失败场景。
2. **跑通并记录 baseline：** 固定 PaperQA2 版本，验证模型与 embedding 接口和证据定位，记录原系统表现。不要直接按最新版 README 假定你们环境一定可用。
3. **需求和验收：** 组员共同审核 FR/NFR/invariants；明确新增改进，写 YAML 与可验证的 fit criteria。
4. **架构与测试先行：** 候选方案/ADR/权限/数据契约/测试方案，审核通过后再让 OpenCode 分批实现。
5. **小步迭代：** 引用链 → 核验与拒答 → 有限冲突提示；每次保留 review、测试和人工干预记录，持续更新文档与 trace matrix。
6. **留出收尾时间：** 汇总 Report 与个人反思、录独立 10 分钟视频、ZIP 清点、准备现场 20 分钟展示。

分工可按工作包认领，再配交叉 review：需求与架构；基线与检索接入；核验与发布规则；测试评估与 CI；报告、视频与现场展示。具体人数未知，不把一个工作包固定等同于一个人。官方建议角色轮换，贡献应有实际产出证据。

你不去现场时，可以认领核验/评测/报告中的明确工作包并参与排练；避免只用“我多做一点”作为无法核对的分工。

**下一步最小动作：** 在群里先定“一个研究问题 + 3–5 篇论文 + baseline 由谁跑”。在此基础上再定正式需求和职责。

## 8. 要单独确认的文字歧义

- **Transcript 数量：** 项目总要求 p2 写 five annotated agent-session transcripts；D5 p6 写 one full, raw transcript。建议先保留每位成员全部真实会话，向 TA 确认最终份数与组织方式，不补造记录。
- **报告分页：** 原文确实是 more than 15 pages + at most 10,000 words；应确认 Markdown 的分页呈现方式。
- **新增需求数量：** Introduction p20 对 N-student group 写 Add N meaningful functional requirements and non-functional requirements；数量与 FR/NFR 配比若会影响分工，向 TA 明确，不能自行解释成“必须各 N 条”。
- **开源基线复用：** Introduction 允许改进同等复杂度项目，D5 又提到 from scratch；应说明第三方基础和本组新增部分，并在有疑虑时确认老师所指的开发记录范围。

## 9. 来源索引

### 本地官方材料

- 项目总要求
- Introduction：当前同名版本
- Introduction：同季另一份
- 软件过程
- Requirements Engineering
- Software Architecture
- Quality Assurance
- VHIS Lab

### Canvas 与上游项目

- Canvas 课程：70607 / CS5351 Software Engineering，先由 active courses 接口核对。
- 本次读取 assignments、files、announcements 和 modules；modules 返回空列表，没有据此推断“没有课程材料”。
- [9/8 VHIS Lab clarification](https://canvas.cityu.edu.hk/courses/70607/discussion_topics/631357)：基线测试、清洗/格式/代码约束、回归、语义评价、observability、fuzzing/metamorphic/delta debugging 如何用于项目。
- [8/17 Welcome](https://canvas.cityu.edu.hk/courses/70607/discussion_topics/622302)：课程使用 OpenCode。
- [PaperQA2 官方仓库](https://github.com/Future-House/paper-qa)
- [本次读取的官方 README](https://raw.githubusercontent.com/Future-House/paper-qa/main/README.md)：带引用回答、retrieval/re-ranking、`contracrow`、可配置模型与 embedding 等；主分支会变化，实施时固定版本核对。

本次仅核对与整理资料，没有下载或覆盖课程文件；新增本文一份。
