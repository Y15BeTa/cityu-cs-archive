# CS5351 Assignment（Phase 1）要求汇总

> 整理时间：2026-10-03
> 来源：`cs5351-2026-2027-introduction.pdf` p9–12、`assignment/demo.py` docstring、Canvas 讨论帖 / 老师通知（用户提供）、本地文件核对
> ⚠️ Canvas 上的 "Assignment 1" = 课程 **Assessment 2「Agent Generation」的 Phase 1**。若本文件与 Canvas 最新通知冲突，**一切以 Canvas 为准**。

---

## 1. 作业概览

| 项目     | 内容                                                                                                                            |
| -------- | ------------------------------------------------------------------------------------------------------------------------------- |
| 课程     | CS5351 Software Engineering, 2026-2027 Sem A（W.K. Chan）                                                                       |
| 总评     | Coursework 60%（Assignment 20% + Quiz 20% + Project 20%）+ Final Exam 40%                                                       |
| 本作业   | Assessment「Agent Generation」共 20%：**Phase 1 占 10%（Week 6 交）**，Phase 2 占 10%（Week 10 交）                       |
| 任务     | 改进老师给定的 HumanEvalFix code-fix agent 骨架`demo.py`（单文件 Python），在 164 条 buggy Python 上运行，达到/超过 benchmark |
| 评分线   | **A+ = 超过 benchmark；A = 达到 benchmark**；F ~ A- 视差距（p9）                                                          |
| 评估模型 | `deepseek-v4-flash`（CSLab 部署）；评估与讲义均以此模型为准（p6）                                                             |
| 工具约束 | **所有 assessment 基于 OpenCode** 作为 AI coding agent；用其它 harness（如 Codex）可能拿不到对应结果、导致分数降低（p5）  |
| 说明文档 | "No document will be given to you."（没有额外作业文档，靠读懂给定代码 + 用 coding agent 完成）（p9）                            |

### 关键时间线

| 时间             | 事件                                                                     |
| ---------------- | ------------------------------------------------------------------------ |
| Week 2           | VHIS Code Lab / Assignment Release（课表 p7）                            |
| **Week 6** | **Assignment (Phase 1) 截止**（实际日期以 Canvas 为准）            |
| Week 7（预计）   | TAs 分享全班 Phase 1 的改进风格，作为 Phase 2 的共同基线（老师通知原话） |
| Week 10          | Assignment (Phase 2) 截止                                                |

---

## 2. 官方要求来源对照（本地文件）

| 来源                                  | 位置           | 内容                                                                                                            |
| ------------------------------------- | -------------- | --------------------------------------------------------------------------------------------------------------- |
| `cs5351-2026-2027-introduction.pdf` | p9–12         | Assessment 2 总览 +**Phase 1 官方要求** + 优化方向图（**最权威**）                                  |
| `cs5351-introduction.pdf`           | p9–12         | 旧版简介，内容基本相同（差异见 §7.7）                                                                          |
| `assignment/demo.py`                | 顶部 docstring | 学生任务清单、baseline 指标、运行方法                                                                           |
| `assignment/` 目录              | —             | 骨架三件 `demo.py` / `demo_responses.py` / `agent.env` + `HumanEvalFix/`（已解压 164 题）+ 生成文档（`Phase1_*.md`、`AGENTS.md`、`logs/`、`results/`）；**没有单独的 assignment1.pdf** |
| Canvas 讨论帖 / 通知                  | —             | 目标下调、API 口径、token 统计、并发问答（见 §6、§10）                                                        |
| `CS5351-2026-2027-project.pdf`      | —             | 这是 Team Project（Assessment 3），**不是本作业**                                                         |

---

## 3. 作业内容与给定材料

### 3.1 骨架 `demo.py` 是什么

- 一个**工具调用循环（tool-calling loop）**的自动程序修复 agent：
  - **Router agent（编排者）**：选择工具、控制流程，工具链 `generate_fix → run_test → finalize`
  - **Fixer 子 agent（代码修复者）**：独立的 LLM 调用，输入 = buggy code + instruction + 之前失败上下文
  - 推理默认发生在**孤立的 fixer 调用**中（而不是 router 的上下文里）——这正是 Phase 2 要改的点
- 教学骨架对应学习 Claude Code 的模式：s01 单 agent 循环、s02 工具分发表、s06 子 agent、s11 失败重试指数退避、s15 ThreadPoolExecutor 并行 entries
- `demo_responses.py` = 同一骨架的 **Responses API 版本**。老师明确：在作业场景下用它没有实际收益（网关会丢 tool context，input cache 失效）；且 Azure DSv4-Flash 的 Responses API 不支持 reasoning（报 400）→ **建议以 `demo.py` 为基准**

### 3.2 数据集

- `HumanEvalFix.zip` → `HumanEvalFix/` 目录，共 **164 条 entries**（`Python/0` … `Python/163`）
- 每条 entry 包含：buggy Python function、自然语言 instruction、function signature、单元测试（assertions）
- harness 用 subprocess 跑测试，超时 10s；"Pass" 由现有 harness 定义

### 3.3 运行方式（docstring 原文）

```bash
python3 demo.py 10                        # 前 10 条
python3 demo.py 10 --parallel 8           # 8 个并发 worker
python3 demo.py Python/0 Python/1         # 指定 entries
```

- 默认并发 = 全部 entries（164 workers）
- 环境变量在 `agent.env`：`AZURE_FOUNDRY_BASE_URL` / `AZURE_INFERENCE_CREDENTIAL` / `DEEPSEEK_V4_FLASH_DEPLOYMENT`（值为 `${CITYUCS_LLM_BASE_URL}` 等插值，从系统环境变量解析，**无明文 key**）
- ✅ `HumanEvalFix.zip` 已于 2026-10-03 解压（`HumanEvalFix/` 下 164 个 json）

### 3.4 学生任务清单（docstring L20–25）

- Prompt engineering: 改进 `FIXER_SYSTEM_PROMPT` 和 `SYSTEM_PROMPT`
- Thinking effort calibration: 按重试层级调 `reasoning_effort`
- Concurrency tuning: `--parallel N` 找最优吞吐
- Token optimization: 比较不同 prompt / effort 配置的 token 预算
- Tool dispatch: 工具 schema 如何影响 LLM 行为

### 3.5 可操作的优化杠杆（p12 图）

| 杠杆               | 说明                                                     |
| ------------------ | -------------------------------------------------------- |
| Prompt Engineering | 写清晰、简洁、有效的 prompt                              |
| Reasoning Effort   | 调`reasoning_effort`（low/medium/high）或关闭 thinking |
| Tool Schema Design | 给工具加丰富描述和参数，引导选择                         |
| Retry Strategy     | 利用失败上下文、调整 effort、限制无效重复                |
| Parallelism Tuning | 选最优 worker 数提升吞吐                                 |
| Token Efficiency   | 减少啰嗦、避免重复、控制输出长度                         |

---

## 4. Phase 1 硬性规则（p10–11）

1. **harness 不许动**：`HumanEvalFix()` 和 `_run_test()` 必须原样工作；"Pass" 以现有 harness 为准；**不得改测试语义**
2. 可以自由重构 agent loop、添加组件
3. **不得改统计计算** 和 **`./HumanEvalFix` 目录访问**
4. **不得 hardcode** 特定 entry 的答案
5. **不得引入 OpenAI client 以外的框架**
6. **Phase 1 新代码不得包含 exam/validate/check/verify/test 被修复代码或测试代码的代码行**
7. **Phase 1 不得调用任何 MCP**
8. 目标 **≤ 2 failed fixes**，但 agent 应具备 **100% pass 能力**（老师版 100%）
9. 迭代上限：**10 次尝试封顶**（demo.py `max_steps=10`；老师 run 中 9 条因 rate limit 超轮数 timeout）

---

## 5. 提交物（= Canvas 三个提交槽）

| Canvas 槽                               | 内容                     | 规格                                                           |
| --------------------------------------- | ------------------------ | -------------------------------------------------------------- |
| **Program**                       | agent 的`.py` 文件     | **单文件**                                               |
| **Markdown Report**               | 设计、过程、错误与修正等 | Phase 1**≤ 3000 词**（p10；p11 只写 "markdown report"） |
| **Summary of Session Transcript** | **OpenCode 开发会话**摘要（原始记录用 `/export` 导出） | **≤ 1000 词**（p11）                                    |

- **只交摘要，不交全文对话**：老师在讨论帖明确纠正（"i recall that the slide mentioned to submit a summary of the session transcript"）
- ⚠️ 中文摘要是否需要翻译成英文：老师**未正面回答**，建议直接写英文
- **对象 = 你在 OpenCode 里的开发会话**（指挥 AI 改代码、跑实验的全过程）；原始记录可用 TUI 命令 `/export` 导出成 Markdown（Canvas 作业页原话，Phase 1/2 均适用）
- 摘要应包含：会话中做了什么 + 运行输出 + **与 benchmark 结果的对比**（p10）

---

## 6. 目标与评分

### 6.1 评分线（p9）

- **A+**：超过 benchmark result
- **A**：达到 benchmark result
- **F ~ A-**：不同程度未达标

### 6.2 slide p19 表（chat API 口径；Phase 1 列 = 老师结果）

| Metric           | Baseline | Phase 1 | Phase 2 (cold) | Phase 2 (warm+reflexion) | Suggested Target                 |
| ---------------- | -------- | ------- | -------------- | ------------------------ | -------------------------------- |
| Pass rate        | 92.1%    | 100%    | 100%           | 98.8%                    | ≥ 97%                           |
| Total tokens     | 954,920  | 287,196 | 276,337        | 587,141                  | < 600,000                        |
| Avg tokens/entry | 5,822    | 1,740   | 1,685          | 3,580                    | < 4,000                          |
| Avg steps        | 4.8      | 3.2     | 1.23           | 1.40                     | < 4（Phase 1）；< 2.2（Phase 2） |
| Wall clock       | 267.3s   | 57s     | 45s            | 150s                     | < 180s                           |

- 表中绿色列（Phase 1 / Phase 2 两列）最终要**替换成你自己的数据**（p19）
- 备注（新版 p19）：CSLab LiteLLM 目前产生更差的结果，例如 Phase 2 pass rate ~95%
- Wall clock 因平台、时段、负载不同不可直接比较

### 6.3 ⭐ CSLab 下调后的 Suggested Target（通知，最重要）

| 指标                                 | 下调目标                                      |
| ------------------------------------ | --------------------------------------------- |
| pass_rate                            | **> 90%**（原 ≥ 97%）                  |
| total tokens                         | < 600,000                                     |
| avg tokens / entry                   | < 4,000                                       |
| avg steps                            | < 4                                           |
| wall clock（**单线程单进程**） | **< 3500 秒**（原 < 180s 是大并发口径） |

### 6.4 老师参考 run（2026-09-15，CSLab 模型，2 worker threads）

| 指标             | 值                                                  |
| ---------------- | --------------------------------------------------- |
| Pass             | **151 / 164（92.1%）**                        |
| Cannot fix       | 4                                                   |
| Timeout          | 9（收到大量 "Rate limit exceeded"，触发 10 轮上限） |
| Total tokens     | 280,814                                             |
| Wall clock       | 1447s（2 workers）≈ 单线程 ~2.9k s                 |
| Avg tokens/entry | 1712                                                |
| Avg steps/entry  | 3.2                                                 |

- 进度节奏：前 1/3 约 6.4 entries/min → 前 1/2 加速到 9.5 → 到 60% 后因 rate limit 降到 < 4.6
- 对比 slide p19（100% / 287,196 / 1740 / 3.2 / 57s）是老师**更早、更优的 run**，平台/负载不同，不要直接对比
- 老师原话：**LLM 本质不确定**，同 agent 不同 run 结果不同；如果花时间/烧 token 太多，要反思设计

### 6.5 `demo.py` 内嵌 baseline 表（docstring L27–36，164 entries / 164 workers）

| Metric         | demo (baseline) | teacher's code | Student target |
| -------------- | --------------- | -------------- | -------------- |
| Pass rate      | 100%            | 100%           | 97%            |
| Total tokens   | 389,524         | 280,638        | < 600,000      |
| Avg tok/entry  | 2,375           | 1,711          | < 4,000        |
| Wall clock     | 133.2s          | 51.4s          | < 180s         |
| Entry CPU sum  | 2,076.6s        | 779.3s         | < 1,200s       |
| Avg time/entry | 12.7s           | 4.8s           | < 8s           |
| Retry entries  | 71              | 15             | no target      |

> ⚠️ 口径注意：docstring 的 teacher's code 列（280,638 / 1,711 / 51.4s / 4.8s）与同文件打印的比较值（L727–731：287,196 / 1,740 / 57.0s / 3.2s，对齐 slide p19）不一致；**以 slide p19 + 6.3 下调目标为准**。

---

## 7. API 技术口径（Canvas 通知）

### 7.1 thinking × tool_choice 互斥（核心规则）

> DeepSeek v4 全家桶：**thinking 开启时不能强制 tool call**（`tool_choice: "required"` 或 named-function 形式会 HTTP 400 "Thinking mode does not support this tool_choice"）。

**二选一**：

- thinking ON → `tool_choice` 只能用 `"auto"` / `"none"`
- thinking OFF → 才能用 `"required"`

CSLab 部署的模型默认 thinking OFF，所以 `tool_choice: "required"` **开箱即用**；官方 `api.deepseek.com` 默认 thinking ON，所以 `"required"` 会失败，需先禁用 thinking。

### 7.2 各端点 thinking 开关对照

**Table 1 — Chat Completions API（`/v1/chat/completions`）**

| Model                   | Thinking ON                                | Thinking OFF                                               | Separation |
| ----------------------- | ------------------------------------------ | ---------------------------------------------------------- | ---------- |
| DSv4（local, CS5351）   | `chat_template_kwargs: {thinking: true}` | `chat_template_kwargs: {thinking: false}`（default OFF） | Yes        |
| Azure DeepSeek-V4-Flash | `reasoning_effort: "high"`               | `reasoning_effort: "none"`（default OFF）                | Yes        |

**Table 2 — Responses API（`/v1/responses`）**

| Model                   | Thinking ON                                                                                        | Thinking OFF                                  | Separation |
| ----------------------- | -------------------------------------------------------------------------------------------------- | --------------------------------------------- | ---------- |
| DSv4（local, CS5351）   | `reasoning_effort: "high"` 或 `reasoning: {effort: "high"}`                                    | `reasoning_effort: "none"` 或省略 reasoning | Yes        |
| Azure DeepSeek-V4-Flash | **不支持**——返回 400，`reasoning.effort is not supported with this model`，要用 Chat API | N/A                                           | —         |

### 7.3 要点与坑

- **参数名不一致** ⚠️：Table 1 写 `chat_template_kwargs: {thinking: true}`，同一通知正文却写发送 `{"chat_template_kwargs": {"enable_thinking": true}}` —— 实测确认哪个生效
- CSLab 今天修复了 thinking bug：以前 thinking ON + reasoning effort HIGH 被模型忽略；现在能真正思考，**但 reasoning context 进入响应、延迟增加**
- CSLab 部署**不支持** `thinking.type` 参数
- 官方 DeepSeek 想用 `"required"`：发 `{"thinking":{"type":"disabled"}}`
- 不同平台的 DeepSeek 行为可能不同（有的默认开 reasoning、有的默认关）
- CSLab 模型是**临时本地部署**；财务批准订阅后会换成官方模型但 URL/API/model 组合不变

### 7.4 Token 统计要求（老师提醒）

> 所有 LLM 调用的 **input + output tokens 都要计入**并正确打印，无论用途。例如：分析代码的 LLM 调用、把分析结果喂给 fixer——这些分析 token 也要算进 total 和 per-entry 均值。

### 7.5 并发与 429（老师回答）

1. 可以改并发实现（synchronized → async，或更自律的并发调度），Phase 1 / Phase 2 均可
2. **HTTP 429 是 agent 应该自己处理的错误**（例如聪明的重试策略）
3. 如果并发被服务器限制，可以在报告里给不同 worker 数的统计对比：**1, 2, 4, 8, 16, 32, 64, ALL**，说明 scaling trend 并联系你的设计给出 rationale

### 7.6 个人 API vs CSLab API

- 同学困惑：用个人 `api.deepseek.com` 的 flash 效果满足要求，用老师 LiteLLM 的 flash 差很多
- 老师回应：CSLab 对学生的限制比老师账号更严（限并发、限 token 速率、限调用次数）；**Phase 1 目标已按 CSLab 模型下调**（见 6.3）；更弱的模型反而能暴露你 agent 的设计弱点
- ⚠️ **能否用个人 API 提交作业，老师没有正面禁止也没有明确允许** —— 建议问 TA 确认；评估大概率在 CSLab 模型上进行

### 7.7 两份 Introduction PDF 的差异（`cs5351-2026-2027-` 为较新）

- Quiz：新版 "Either Week 9 or Week 10"，旧版 "Week 10"
- 新版 p15 增加 "Be careful：不同平台 DeepSeek 行为不同"
- 新版 p19 增加 CSLab LiteLLM 质量更低备注；p20 增加 "Self-grouping by Friday of Week 2"
- 作业相关内容（p9–12）两版基本相同

---

## 8. 当前本地文件与代码速查

### 8.1 `assignment/` 目录

```
assignment/
├── demo.py               # 作业骨架（改进对象；老师"针对 CSLab 限制优化过"的版本）
├── demo_original.py      # 原始版备份（勿动，提交前 diff 用）
├── demo_v0_备份_20261003.py
├── demo_responses.py     # Responses API 版（建议不用）
├── agent.env             # CityUCS 网关配置（插值，无明文 key）
├── AGENTS.md             # 项目规则（AI coding agent 自动读取）
├── Phase1_要求汇总.md / Phase1_执行计划与核查.md
├── HumanEvalFix.zip      # 原始压缩包（已解压）
├── HumanEvalFix/         # ✅ 164 个 Python_*.json（题库）
├── logs/                 # 运行日志、架构图、B1 讲解、会话导出（待）
└── results/              # demo.py 每次运行的 api_log + benchmark 汇总
```

### 8.2 `assignment/demo.py` 关键位置

| 行        | 内容                                                                                  |
| --------- | ------------------------------------------------------------------------------------- |
| L324      | `_run_test()`：subprocess 跑测试，10s 超时（harness，不许动）                       |
| L403–404 | `TOOL_CHOICE = os.environ.get("DEMO_TOOL_CHOICE", "required")`                      |
| L422–434 | `RETRY_MAX=3`，指数退避 + 随机抖动                                                  |
| L438      | `agent_loop(..., max_steps: int = 10)`（迭代上限 10）                               |
| L453–458 | router 调用：`tool_choice=TOOL_CHOICE` + `extra_body={"reasoning_effort": "low"}` |
| L510      | `class FixerAgent`（子 agent）                                                      |
| L541–549 | fixer 重试分层：low / medium / high effort                                            |
| L575–577 | CityUCS 网关`reasoning_content` 回退（content 为空时取它）                          |
| L727–731 | 打印对比用的 teacher's code 值（287,196 / 1,740 / 57.0s / 3.2s）                      |
| L790      | `--parallel` 默认 = 全部 entries（164 并发，429 重灾区）                            |

### 8.3 版本提醒 ⚠️

- 根目录 `~/Documents/CS5351/demo.py`、`demo_responses.py` 与 `assignment/` 下的是**不同版本**：
  - 根目录版较旧（Student target 98%、env 示例是占位 URL、无 `reasoning_content` 回退）
  - `assignment/` 版较新（97% target、CityUCS 配置、reasoning_content 回退、改进的清理逻辑）
- **改作业以 `assignment/` 的版本为基准**，别把两份弄混

### 8.4 运行方式（2026-10-03 环境已就绪）

1. ✅ 题库已解压、环境变量已配（`~/.bashrc`）、依赖在 `~/CS5351/VHIS/.venv`
2. 每次开工三句话：
   ```bash
   cd /mnt/f/CS5351/assignment
   source ~/CS5351/VHIS/.venv/bin/activate
   opencode
   ```
3. 跑题示例：`python demo.py 5 --parallel 2`（小样本）；`python demo.py --parallel 4`（全量，谨慎）
4. ⚠️ 只在 WSL 侧跑 demo.py（Windows 没装依赖）；Windows 的 opencode 可编辑 F: 文件但不能跑 python

---

## 9. 附：Phase 2 预告（同一 Assessment 2 的第二阶段，提前了解）

- Week 10 交，占 10%
- 围绕 **ReAct**（Think → Act → Observe，推理进入累积上下文）+ **Reflexion**（口头自我反思并持久化）重设计 agent，要求**更准且更便宜**（少做无用功，而不是把单次调用变便宜）
- 架构必须包含 7 条：
  1. 至少一个 ReAct loop（推理随迭代演进）
  2. living thought stream 作为工作记忆（每次迭代的推理与观察对后续可见）
  3. Memory-guided retry（失败后下一轮知道为什么失败）
  4. 每 entry 结束后生成 Reflexion 叙事（root cause / 什么误导了修复 / 什么策略本可成功），持久化存储
  5. Cross-entry learning（进入新 entry 前检索并注入相关反思）
  6. Termination discipline（自停：振荡、停滞、预算耗尽）
  7. 10 次尝试封顶（infinite loop 保护）
- 报告（≤3000 词）必须含：两 Phase 设计 + rationale、对比、**每 Phase 一张 Mermaid 架构图**、evaluation comparison table（164 entries / 164 workers）、四方面（correctness / turnaround / success rate / token）错误与修正 + tradeoff、从 demo.py 到提交的 journey、findings 讨论

---

## 10. 待办 / 开放问题

- [x] 解压 `HumanEvalFix.zip`（2026-10-03 完成）
- [ ] 实测 CSLab thinking 参数名：`{thinking: true}` vs `{enable_thinking: true}`
- [ ] 问 TA：能否用个人 API 完成/提交
- [ ] 问 TA：session transcript 摘要语言（中文 or 英文）
- [ ] 问 TA：下调目标与 A / A+ 评分线的对应关系
- [ ] 确认 Canvas 上 Report 字数上限与 p10（3000 词）是否一致
- [ ] 设计并发 scaling 实验（1/2/4/8/16/32/64/ALL）并记录
- [ ] 记录每次改动与踩坑（Phase 2 报告要求写 mistakes + 发现/修正过程）
- [ ] 关注 Canvas 后续通知（TA 可能在 Week 7 分享全班改进风格）

---

## 11. Canvas 讨论帖原文存档（用户 2026-10-03 提供）

### 11.1 通知：CSLab LLM (Reasoning Bug fixed, but Slow)

> CSlab fixed a critical bug in the DeepSeek Flash model's infrastructure today. If your agent tuned THINKING on, it can now provide the reasoning context and thus really think (previously, even if you set THINKING ON and the reasoning effort HIGH, the model just ignores the setting). Since the reasoning context is in the response, the latency is INCREASED.
>
> Table 1 — Chat Completions API (/v1/chat/completions)
>
> | Model                   | Thinking ON                            | Thinking OFF                                          | Separation |
> | ----------------------- | -------------------------------------- | ----------------------------------------------------- | ---------- |
> | DSv4 (local, CS5351)    | chat_template_kwargs: {thinking: true} | chat_template_kwargs: {thinking: false} (default OFF) | Yes        |
> | Azure DeepSeek-V4-Flash | reasoning_effort: "high"               | reasoning_effort: "none" (default OFF)                | Yes        |
>
> Table 2 — Responses API (/v1/responses)
>
> | Model                   | Thinking ON                                                                                                         | Thinking OFF                               | Separation |
> | ----------------------- | ------------------------------------------------------------------------------------------------------------------- | ------------------------------------------ | ---------- |
> | DSv4 (local, CS5351)    | reasoning_effort: "high" or reasoning: {effort: "high"}                                                             | reasoning_effort: "none" or omit reasoning | Yes        |
> | Azure DeepSeek-V4-Flash | NOT SUPPORTED — Responses API returns 400 reasoning.effort is not supported with this model. Use Chat API instead. | N/A (disabled)                             | —         |

### 11.2 通知：CSLab DeepSeek vs Official DeepSeek and common limitations

> 要点：
>
> - 当前 CSLab DeepSeek 是本地临时部署；财务批准后会换成官方模型，但 URL/API/model 不变
> - thinking mode 与 forced tool choice 互斥：要么 thinking enabled + `tool_choice: "auto"/"none"`，要么 thinking disabled + `tool_choice: "required"`
> - 官方 DeepSeek（api.deepseek.com）：thinking 默认开 → `"required"` 会失败；要 `"required"` 就禁用 thinking（`{"thinking":{"type":"disabled"}}`），否则用 `"auto"/"none"`
> - CSLab 部署：thinking 默认关，`"required"` 开箱即用，不传 thinking.type（不支持）
> - 想开 thinking：发送 `{"chat_template_kwargs": {"enable_thinking": true}}`，且必须用 `"auto"/"none"`

### 11.3 通知：Assignment Phase 1 (Target on CSLab Model)

> 要点：
>
> - 老师承认 CSLab 对学生的限制更严；per-entry 时间受服务器负载和账号影响，不期待学生达到老师的 latency；**token per entry 可比**
> - Suggested Target 下调（CSLab 部署模型）：
>   - pass_rate > 90%
>   - total token < 600000
>   - avg tokens / entry < 4000
>   - avg steps < 4
>   - wall clock（单线程单进程）< 3500 秒
> - CSLab 员工自部署的 DS 不如官方版本，并限制并发、token 消费速率、LLM 调用次数
> - 更弱的模型能帮助暴露自己 agent 的设计弱点；报告里要写 design tradeoff rationales
> - 老师 2026 年 5 月开发 Phase 1 时用的是 2026 年 4 月发布的官方 DS v4 flash（比 CSLab 版更弱）；demo.py 发布版已进一步优化，减少"部分"难度并解决部分 CSLab 部署限制
> - LLM 本质不确定，不同 run 结果不同
> - Phase 1 是自我探索阶段；**Phase 1 提交后，TA 会在 Week 7（预计）向全班分享不同的设计改进风格**，作为 Phase 2 的共同基线
> - 老师 2026-09-15 参考 run：151 pass（92.1%）、4 cannot fix、9 timeout（rate limit 超 10 轮）、280814 tokens、1447s wall（2 workers，单线程约 2.9k s）、avg 1712 tokens/entry、avg 3.2 steps；slide 19 Phase 1 数字（100% / 287196 / 1740 / 3.2）是更早的 run

### 11.4 Q&A：Token Counting

> Just a reminder that in your submitted code, you should count all LLM input and output tokens for all LLM calls, regardless of what you do. For instance, if your code spends a great deal of LLM power on analyzing the code and feeds the analysis result to your code fixer, the LLM analysis token costs should be accounted for in your agent's total token costs and average per entry consumed (and print correctly).

### 11.5 Q&A：Session Transcript

> 学生问：是否需要保存并提交**完整对话**？中文是否需要翻译成英文？
> 老师回复（Sep 18 5:22pm）：where did you get that students need to submit the session transcript, please? i recall that the slide mentioned to submit a **summary** of the session transcript for the assessment in either phase.
>
> → 结论：**只交摘要**（对象 = OpenCode 开发会话；原始记录用 `/export` 导出）；翻译问题老师未答。
>
> 📌 佐证：提问里说 "my conversations"、"translate them into English"——"能翻译的对话"只能是 AI 会话记录；再结合 Canvas 作业页 "use `/export` to export the raw session transcript"（`/export` 导出的就是 OpenCode 对话），可确认对象 = **OpenCode 开发会话**，而非 demo.py 运行日志。

### 11.6 Q&A：并发设置（学生问于 Sep 18 前，老师答 Sep 18 12:52pm）

> 学生：Phase 2 表格说 "164 entries, 164 workers"，baseline/teacher 参考值（267s / 57s、92.1%）像是 164 全并发口径。CSLab 网关高并发下大量 429，--parallel 4 干净但 wall clock 高。必须 164 workers 吗？
>
> 老师答：
>
> 1. 可以改并发实现（synchronized → async，或更自律的调度），Phase 1 / Phase 2 均可
> 2. HTTP 429 是 agent 应该处理的错误，例如用聪明的重试策略
> 3. 如果并发被服务器限制，可以在报告里对比不同 worker 数（1, 2, 4, 8, 16, 32, 64, ALL）的统计，展示 scaling trend 并联系设计 rationale

### 11.7 同学原问题（Shengjin DUAN, Sep 14）与老师处置

> 已对 demo.py 做初步修改；用个人 API（官方 deepseek）效果满足要求，用 LiteLLM 的效果差。问该继续用 LiteLLM 还是用个人 API？
> 老师（Sep 15 1:50pm）：please see my response in the next announcement so that all students will not miss it.（→ 即 11.3，目标按 CSLab 下调；未正面回答可否用个人 API）

---

## 12. 课程主页（Canvas Home）信息要点

> 来源：Canvas 课程主页（用户 2026-10-03 提供原文）

- **OpenCode 安装要求**：Week 1 在自己电脑安装；Week 2 及之后的课堂都要用
- **Windows 用户**：设置 WSL + Ubuntu；安装 npm、nodejs、git；从 https://opencode.ai/ 安装；安装有困难看 Week 2 notes 的 slides 3-4
- **装完自检**：随便问一句，确认 LLM 能正常回答（不是报错/无响应）
- **排错口径**：如果 opencode 报错，检查 `~/.config/opencode/opencode.jsonc` 里 model foundry 的配置（provider + base url + api key + deployment model name，**全部大小写敏感**）
- **没有免费 LLM 额度时**（主页原文建议）：可考虑 OpenRouter 等 provider 的免费 plan；Week 2 的 VHIS agent 代码也需要自己配 LLM 连接
- **评估总口径**：所有 coursework assessments 基于 **OpenCode + DeepSeek V4 Flash（deepseek-v4-flash）**；模型与工具迭代快，课程前几周可能调整要求与指南
- **CSlab LLM Router**（主页当时写 "unavailable yet"）：用 CityU 学生身份访问 deepseek-v4-flash，**每位学生有 CS5351 课程专属 token 预算**，释放后通知
  - 📌 现状（2026-10-03 已核实）：网关已可用 `https://llm.cs.cityu.edu.hk/v1`，模型 `CS5351/DeepSeek-V4-Flash`；本机 WSL 环境已配置完成
- ⚠️ 预算提示：课程 token 预算按人发放 → **demo.py 先小样本调好再全量跑**，避免反复全量浪费

---

## 13. 口径更正记录（agent 整理，防混淆）

| 日期 | 曾用错误说法 | 更正后（以官方原文为准） |
|---|---|---|
| 2026-10-03 | "Session Transcript = demo.py 运行日志的摘要；opencode 会话不是" | **错**。Session Transcript = **你在 OpenCode 里的开发会话**；提交其 ≤1000 词 .md 摘要；原始记录用 TUI `/export` 导出（Canvas 作业页原话）；Phase 1/2 同格式 |
| 2026-10-03 | "opencode 会话对 Phase 1 无用" | **错**。会话是摘要的唯一来源；运行日志（`logs/`、`results/`）用于报告数据与摘要里的 output/benchmark 对比部分 |
| 2026-10-03 | 摘要内容 = "环境→命令→结果"（自拟） | 官方原文只写 "with the output and result comparison with the benchmark results"；其余为建议结构（见 §5 与执行计划 E3） |

> 更正依据：Canvas 作业页 "/export" 提示 + §11.5 同学提问与老师回复 + §12 课程主页。

---

## 14. 群聊情报（CS5351 微信群，2026-10-05 整理）

> 来源：群聊截图（已存 `群聊记录/群聊截图_1.jpg`、`_2.jpg`）；完整整理见 `群聊记录/群聊整理_20261005.md`

1. ⭐ **老师本人确认 token 口径**（WK Chan 群内回复）："yes, count all token usages returned by all LLM calls in the whole program."（程序内所有 LLM 调用都计入 → 与 §11.4 一致）
2. **CSLab 限流（学生实测口径）**：约 **每分钟 10 次请求**；并发 ≥8 大概率 429；串行也可能 429
3. **原始 demo 通过率环境差异大**：不同同学跑出 70%+ / 99.4%（163/164）/ 100%；与模型版本（官方 API 4.1 vs 学校 4.0）和环境有关
4. **wall clock**：多名同学确认"公告说了不用太在意"；单线程全量实测 1000s ~ 6000s 不等
5. **同学实操**：日常用个人 API 测试、最终按 CSLab 口径跑；并发多用 2~3；有大菜"并行 3 约 40 分钟跑完全量"
6. ⚠️ 群里有人问"报告里提不提借助 Codex 写 prompt"，**无权威答复**；课程规定评估基于 OpenCode → 稳妥只用 OpenCode 并如实记录
7. **达标同学实例（focused. 的 v1 全量）**：Pass 97.6%、tokens 536,177、avg 3,269、steps 3.33、wall 2936s（2 workers）、retry 14 —— 全部指标达标，说明 CSLab 上目标可达（截图见 `群聊记录/群聊图片_3_focused对照表.png`）
