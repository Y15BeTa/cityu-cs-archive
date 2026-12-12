# CS5351 Assignment Phase 2 · 完整要求 + 执行计划 + 提交物检测

> 整理时间：2026-10-28
> 依据：Canvas 作业页（4 个提交槽）+ `cs5351-2026-2027-introduction.pdf` p16–19 + `demo.py` 现状 + 本机环境实查
> 前作：`Phase1_要求汇总.md`、`Phase1_执行计划与核查.md`、`logs/实验记录.md`
> 代码基线：`assignment/demo.py`（929 行，与 `demo_phase1_final.py` 完全一致 = Phase 1 提交版）

---

## 0. 一页速览

| 项 | 内容 |
|---|---|
| 作业 | Assessment 2「Agent Generation」**Phase 2**，占总评 **10%** |
| DDL | **2026-11-04（三）23:59**（Canvas 显示 `2026-11-04T15:59:59Z` = HKT 23:59） |
| 可选文档 DDL | **2026-11-06（五）23:59**（`.zip`，≤3000 词） |
| 一句话任务 | 围绕 **ReAct + Reflexion** 重写 agent，做到**更准 + 更省**；省钱靠「少做无用功」，不是「把单次调用压便宜」 |
| 交什么 | ① 单文件 `.py` ② 报告 `.md`（≤3000 词，**用学号命名**）③ 会话摘要 `.md`（≤1000 词）④〔可选〕额外文档 `.zip` |
| 评分线 | 超过 benchmark = A+；达到 = A；差多少扣多少（F ~ A-） |
| 剩余时间 | 今天（10-28）到 11-04，**7 天** |

### ⚠️ 开工前的 3 个已知阻塞

1. **LLM 凭据没配**：本机 shell 里 `CITYUCS_LLM_BASE_URL` / `CITYUCS_LLM_API_KEY` **都不存在**（实查 `env | grep -c CITYUCS` = 0）。`demo.py` 一跑就会报 `Missing env vars`。→ 见 Step 0。
2. **Phase 1 的全量数据是 WSL + 旧网关跑的**（164/164 pass，347,227 tokens，2.5 steps，1135.1s @ parallel 2）。CSLab 在 **10-23 已改指 `platform.deepseek.com`**，同一份代码在新网关重跑后**明显变差**：

   | 指标（10 题，--parallel 2） | 旧网关（10-06） | **新网关（10-29 实测）** |
   |---|---|---|
   | Pass | 10/10 | 10/10 |
   | Avg tokens/entry | 1,128 ~ 1,624 | **2,309** |
   | Avg steps | 2.0 | **3.8** |
   | Retry entries（steps>3） | 少 | **9 / 10** |
   | Avg time/entry | 2.4s ~ 3.7s | **11.6s** |

   → **Phase 2 的对比基线必须用新网关重跑**（已跑，见 §6 第 0 行）。好消息：新网关下「浪费」特别多（10 条里 9 条在重试），正好是 Phase 2 要砍的东西，反而更好写。
3. **164 workers 在本机跑不动**：CSLab 限流是 **50 req/min**（Phase 1 实测），164 并发会大面积 429。报告里必须同时给「164 workers」和「实际可用并发」两组数（老师 p7.5 明确允许给 scaling 表）。

---

## 1. 完整要求（官方原文口径）

### 1.1 任务定义（p16）

> Redesign the agent (`demo.py` or `demo_responses.py`) around **ReAct** (Reasoning + Acting) and **Reflexion** (verbal self-improvement) so that it is both **more accurate and cheaper** to run than the baseline. Measure your agent's real cost (tokens, wall time, retry counts), where **the primary cost reduction is by doing less wasted work rather than by cheapening individual calls**.

- **ReAct**：交错的 **Think → Act → Observe** 循环，**reasoning 是 agent 上下文的一部分**，不是一次隔离的子调用。
- **Reflexion**：每条任务结束后，用自然语言反思「哪里错了 / 什么会有效」，**反思要持久化**并指导下一次尝试。

### 1.2 架构里「必须全部具备」的 7 条（p17）

| # | 要求（原文要点） | 通俗解释 |
|---|---|---|
| R1 | 至少一个 single ReAct loop；reasoning 必须在累积上下文里，且**跨迭代演化** | 不能「router 只看工具返回值、思考全在 fixer 里」 |
| R2 | living thought stream 作 working memory；每轮 reasoning + observation 对后续轮可见 | 上一轮想过什么、看到什么，下一轮必须能看到 |
| R3 | memory-guided retry：失败后下一轮**必须知道为什么失败**；盲目重生成同一个 fix = 设计失败 | 错因要进上下文，且要能识别「又生成了一遍同样的东西」 |
| R4 | 至少一个 Reflexion loop；每条 entry 结束（pass 或 fail）都产出反思叙事：**root cause / 是什么误导了这次尝试 / 什么策略会成功**，并**持久化** | 反思要落文件，不是只 print |
| R5 | cross-entry learning：进入新 entry 前/中，**检索并注入**相关历史反思 | 越跑越强，不是每条从零开始 |
| R6 | termination discipline：每个 ReAct loop 要能自停——检测**振荡 / 停滞 / 预算耗尽** | 不能只靠 max_steps 硬截断 |
| R7 | 10 次尝试封顶 | 同一条 buggy code 修 10 次就停 |

### 1.3 仍然有效的 Phase 1 硬规则（p10）

1. **harness 不许动**：`HumanEvalFix()` 与 `_run_test()` 原样工作；**Pass 由现有 harness 定义**，不得改测试语义。
2. 可以自由重构 agent loop、加组件。
3. **不得改统计计算**、**不得改 `./HumanEvalFix` 的目录访问**。
4. **不得 hardcode** 任何 entry 的答案。
5. **不得引入 OpenAI client 以外的框架**（不要 langchain / autogen / crewai…）。
6. 所有 LLM 调用的 **input + output tokens 都要计入** total 与 per-entry 均值（分析调用、反思调用都算）。
7. 〔Phase 1 专属措辞，Phase 2 页未重复〕新代码不许出现 exam / validate / check / verify / test 被修复代码或测试代码的行；不许调用 MCP。→ **既然没解禁，就当仍然适用**，要写自检逻辑先问 TA。

### 1.4 指标线与评分（p19 + CSLab 下调版）

| Metric | Baseline | Phase 1 | P2 冷启动（无 reflexion） | P2 热启动（带 reflexion 记忆） | Suggested Target |
|---|---|---|---|---|---|
| Pass rate | 92.1% | 100% | 100% | 98.8% | **≥ 97%**（CSLab 下调 **> 90%**） |
| Total tokens | 954,920 | 287,196 | 276,337 | 587,141 | **< 600,000** |
| Avg tokens/entry | 5,822 | 1,740 | 1,685 | 3,580 | **< 4,000** |
| Avg steps | 4.8 | 3.2 | **1.23** | **1.40** | P1 < 4；**P2 < 2.2** |
| Wall clock | 267.3s | 57s | 45s | 150s | < 180s（CSLab：**单线程 < 3500s**） |

**必须替换的三列**（p19 绿字）：你自己的 Phase 1、P2 冷启动、P2 热启动。数据要求「**164 entries × 164 workers**」的口径。

> 口径提醒：`demo.py` 里 `steps` = router 循环轮数（`agent_loop` 的 `steps`）。Phase 1 你的全量是 2.5 steps/entry。P2 目标 < 2.2 意味着**首修就得过**；ReAct 多轮设计天然会抬高这个数 → 报告里要交代「steps 的口径」并说明取舍，而不是硬压。

---

## 2. 提交物（4 个槽，逐项对照）

| # | Canvas 槽 | 文件 | 命名 | 硬性规格 | 备注 |
|---|---|---|---|---|---|
| 1 | Program | `demo.py`（单文件） | 无强制 | 单文件、ReAct + Reflexion 都启用 | 不能依赖自己新建的第二个 `.py`（反思记忆是**数据文件**，不算代码文件） |
| 2 | Markdown Report | `.md` | **学号.md**（如 `6100001.md`） | **≤ 3000 词** | 必含两阶段 Mermaid 图 + 评测表 |
| 3 | Summary of Session Transcript | `.md` | 无强制 | **≤ 1000 词** | OpenCode 里 `/export` 导出原始记录，再写摘要 |
| 4 | Additional Document〔可选〕 | `.zip` | 无强制 | ≤ 3000 词，**11-06** 截止 | 放不下的细节、日志、多次 run 的原始表 |

### 2.1 报告必含内容（p18，缺一项就扣）

- [ ] Phase 1 **和** Phase 2 的**全部设计** + rationale
- [ ] **两阶段设计对比**
- [ ] **每阶段一张 Mermaid 架构图**（代码块，不是截图）
- [ ] **评测对比表**（164 entries，164 workers）
- [ ] 你犯的错 → 怎么发现 → 怎么修正，覆盖 **5 个维度**：
      ① 正确性 ② 周转时间 ③ 成功率 ④ token 消耗 ⑤ 上面四者的取舍
- [ ] 从 `demo.py` 走到最终版的**过程叙事**（对齐 benchmark）
- [ ] 针对评测表结果的 **discussion / findings**

> 写报告时最省力的做法：**边做边写**。每个 Step 结束时把数据填进 `logs/实验记录.md` 和本文件的 §6 表格，最后只是拼装。

---

## 3. 当前代码基线（动手前必须看懂这 6 个位置）

> 行号按当前 `demo.py`（929 行）标注；改动后会漂移，请用**函数名**定位。

| 位置 | 行 | 作用 | Phase 2 要动它吗 |
|---|---|---|---|
| `_run_test()` | 324 | 写临时文件 + subprocess 跑测试 | **绝对不动** |
| `class HumanEvalFix` | 前段 | 数据集读取 | **绝对不动** |
| `TOOLS` | 295 | 三个工具的 schema（**目前参数全空**） | **要动**：加参数与 description |
| `SYSTEM_PROMPT` | 408 | 4 行流程指令 | **要动** |
| `agent_loop()` | 438 | router 主循环；`max_tokens=400`、`reasoning_effort=low`；第 501–507 行是「测试通过就短路」 | **大改**（ReAct 主场） |
| `FixerAgent` | 517 | 每条 entry 一个实例；`_handler_generate_fix`（543）**独立调一次 LLM 产出代码**；`_handler_run_test`（597） | **大改**（把隔离调用并进上下文） |
| `BenchmarkResults.save()` | 656 | 统计与汇总打印 | **不动** |

**Phase 1 版的设计缺陷（正好是 Phase 2 的靶子）**：
- 思考发生在 `_handler_generate_fix` 的**独立 fixer 调用**里，router 只看到 `{"status": "fix generated"}` → 违反 R1/R2。
- 失败上下文只塞了 `error[:300]`，没有「上一轮想过什么」→ 半满足 R3。
- 没有任何反思、没有跨条目学习 → 完全缺 R4/R5。
- 终止只有 `max_steps=10` 硬截断 + 重复 fix 检测 → 弱 R6。

---

## 4. 分步骤执行计划（10-28 → 11-04）

> 时间按「预估 ×1.2 = 实际」算，每天主线 **≤ 3 件**。跑全量的两天不要同时排别的重活。
> 每天结束记一行到 `logs/实验记录.md`（改动 / 原因 / 结果），这是报告素材，别事后回忆。

### 每日排期总表

| 日期 | 主线（≤3） | 产出 |
|---|---|---|
| **10-29 四** | ✅ 配环境 + 基线（已完成：3.8 steps）· ① 设计定稿 ② **B1 地基（R1+R2）** | 施工图 `logs/P2_设计表.md` + steps 降到 ≤2.0 |
| **10-30 五** | ① B2 观察质量（R3）② B3 终止纪律（R6/R7）③ 10 题验证 | `demo_p2_c2/c3_*.py` + 差距表 |
| **10-31 六** | ① B4 反思（R4）② B5 跨条目（R5）③ 单题日志核对 | **7 条要求全齐** + `reflexion_memory.jsonl` |
| **11-01 日** | ① 164 题**冷启动** ② 164 题**热启动** | **两列核心数据**（周报 16:00 前也要 push，别撞车） |
| **11-02 一** | ① 补跑 scaling 表 ② 填评测表 ③ 报告 §4–7 | 报告正文完成 |
| **11-03 二** | ① 会话摘要 1000 词 ② 报告压到 3000 词内 ③ 全部自检 | 4 件套齐活 |
| **11-04 三** | ① 最后一轮全量复跑（可选）② 上传 ③ **23:59 前确认收到** | 提交完成 |

> 施工顺序的**依赖关系与批次划分**见 `logs/P2_设计表.md` §8（R6/R7 必须排在 R4 之前，这个顺序别调）。

---

### Step 0 · 环境就绪与基线复现 `[90min]`

**目标**：让 `demo.py` 在 macOS 上跑通，并拿到「同一份 Phase 1 代码 + 新网关」的基线数字。

**怎么做**：

1. **配凭据（不要贴进任何文件/仓库）**——key 从 Canvas 公告或你自己的记录里取：
   ```bash
   # 存进钥匙串（只做一次）
   security add-generic-password -a cityucs -s cityucs-llm-key -w
   # 写进 ~/.zshrc（不存明文）
   echo 'export CITYUCS_LLM_BASE_URL="https://llm.cs.cityu.edu.hk/v1"' >> ~/.zshrc
   echo 'export CITYUCS_LLM_API_KEY="$(security find-generic-password -a cityucs -s cityucs-llm-key -w)"' >> ~/.zshrc
   source ~/.zshrc && env | grep -c CITYUCS     # 应输出 2
   ```
2. **跑 1 题冒烟**：
   ```bash
   cd ~/Documents/CS5351/assignment
   ~/Documents/CS5351/.venv/bin/python demo.py Python/0
   ```
   预期：`pass (2 steps, ~1.1k tok)`，`results/` 下新增 `benchmark_*.md`。
3. **备份基线**（后面的 diff 全靠它）：
   ```bash
   cp demo.py demo_p2_v0_备份_20261028.py
   cp demo.py demo_p2_phase1_基线对比用.py
   ```
4. **跑 10 题基线**（用 Phase 1 的 best 配置 `--parallel 2`）：
   ```bash
   ~/Documents/CS5351/.venv/bin/python demo.py 10 --parallel 2 | tee logs/P2_基线_10题_1028.txt
   ```

**验收**：
- [ ] `env | grep -c CITYUCS` = 2
- [ ] 单题跑通，pass
- [ ] `logs/P2_基线_10题_1028.txt` 里有 pass rate / tokens / steps / wall

**▶ 第一步（2 分钟）**：把 key 存进钥匙串（只敲一条命令）。

---

### Step 1 · 设计定稿（先画图，再写码） `[60min]`

**目标**：把「7 条要求」逐条映射到**具体函数/字段**，避免写到一半推翻。

**怎么做**：填这张表（直接抄到报告里，后面还能复用）：

| 要求 | 落地位置（建议） | 一句话机制 |
|---|---|---|
| R1 ReAct | `agent_loop` + `TOOLS.generate_fix(code, analysis)` | **router 自己产出代码**，思考写进 `analysis` 参数；不再单独调 fixer |
| R2 thought stream | `messages`（原生累积）+ `FixerAgent.thought_stream`（落盘用） | 每轮 `analysis` 追加进 messages，测试结果作为 `tool` 消息回灌 |
| R3 memory-guided retry | `_handler_run_test` 返回完整 error → messages；`_handler_generate_fix` 检查 duplicate | 错误签名 hash 去重 + 「必须引用上次错因」的 system 指令 |
| R4 Reflexion | 新增 `_reflect()`：entry 结束后 1 次 LLM 调用 | 输出 JSON `{root_cause, misleading, better_strategy, tags}` → 追加写 `reflexion_memory.jsonl` |
| R5 cross-entry | `FixerAgent.__init__` 里 `retrieve(task, k=3)` | 按 tags / `entry_point` / instruction 关键词重叠打分，注入 system prompt |
| R6 termination | `agent_loop` 里三个计数器 | ①重复 fix ②同一 error 连续 2 次 ③per-entry token 预算（如 6000） |
| R7 10 次封顶 | `fix_attempts` 计数器 | 按**修复次数**算，不按 router 轮数算 |

**画两张 Mermaid**（报告必需，现在就画省得最后赶）：
```mermaid
flowchart LR
  A[Entry] --> B[generate_fix]
  B --> C[run_test]
  C -- pass --> D[short-circuit]
  C -- fail --> B
```
（Phase 1 就长这样；Phase 2 的图再加上 Thought / Reflection / Memory 三条边。）

**验收**：表填满 7 行；两张图能渲染。

**▶ 第一步（2 分钟）**：新建 `logs/P2_设计表.md`，把上面 7 行表复制进去。

---

### Step 2 · ReAct 重构（P2-C1） `[150min]`

**目标**：reasoning 进主上下文，**一次通过率不掉**。

**怎么做**：

1. **改 `TOOLS`**（行 295）给 `generate_fix` 加参数：
   ```python
   {"type":"function","function":{
     "name":"generate_fix",
     "description":"Emit a corrected version of the function plus your reasoning about the bug.",
     "parameters":{"type":"object","properties":{
        "analysis":{"type":"string","description":"Why the current code fails the tests, and what you will change."},
        "code":{"type":"string","description":"The complete corrected function, including its def line. No markdown."}},
      "required":["analysis","code"]}}}
   ```
2. **改 `_handler_generate_fix`**：`def _handler_generate_fix(self, analysis="", code="", **kwargs)` → `self.raw_fix = code`；`self.thought_stream.append(analysis)`；**不再调用 LLM**。返回 `json.dumps({"status":"fix recorded"})`。
3. **改 `agent_loop`**：`max_tokens=400` **太小**（要它写整段代码）→ 调到 `900`；`tool_choice` 保持 `"required"`（thinking 关着才能用），`reasoning_effort` 先保持 `"low"`。
4. **把用户消息补全**：目前 user prompt 只有 `Task ID: xxx`，buggy code / signature / instruction 都没进 router → 加进去（这也是 R2 的前提）：
   ```python
   user_prompt = (f"### Buggy code\n```python\n{entry['buggy_solution']}\n```\n\n"
                  f"### Signature\n{entry['signature']}\n\n"
                  f"### Instruction\n{entry.get('instruction','')}")
   ```
5. **跑 10 题**，和 Step 0 的基线比：
   ```bash
   cp demo.py demo_p2_c1_react_1029.py
   ~/Documents/CS5351/.venv/bin/python demo.py 10 --parallel 2 | tee logs/P2_C1_10题_1029.txt
   ```

**验收**：
- [ ] pass 率 ≥ 基线
- [ ] `grep -c "fixer" logs/P2_C1_*.txt` ≈ 0（确认不再有独立 fixer 调用）
- [ ] steps 没暴涨（> 4 就要看是不是在反复试）

**风险提示**：这一步很可能**token 反而上升**（代码进 router 上下文、每次都要重发）。这是正常的——Step 4/5 的「一次过 + 少重试」才是省钱的地方。**不要在这里为了省钱退回去**。

**▶ 第一步（2 分钟）**：打开 `demo.py` 第 295–317 行，只改 `TOOLS`。

---

### Step 3 · Reflexion + 跨条目学习（P2-C2 / C3） `[150min]`

**目标**：R4 + R5 落地，形成 `reflexion_memory.jsonl`。

**怎么做**：

1. **写反思**（entry 结束后调用一次）：
   ```python
   REFLECT_PROMPT = (
     "You just finished one HumanEvalFix entry. Produce JSON only:\n"
     '{"root_cause": "...", "misleading": "...", "better_strategy": "...", "tags": ["error_type", "feature"]}'
   )
   ```
2. **持久化**（原子写，避免中途被杀导致文件损坏）：
   ```python
   def store_reflection(rec: dict) -> None:
       with open("reflexion_memory.jsonl", "a", encoding="utf-8") as f:
           f.write(json.dumps(rec, ensure_ascii=False) + "\n")
   ```
3. **检索注入**（不引入新框架，纯字符串打分）：
   - 打分 = `+2` `entry_point` 相同 / `+1` tags 交集 / `+1` instruction 词重叠
   - 取 top-3，拼成 `### Lessons from previous entries\n- ...` 塞进 system prompt
   - **冷启动**：文件不存在 → 空 memory（这就是「P2 冷启动」那一列）
4. **token 必须计入**：反思调用的 usage 要 `api_log.record_sub("reflect", ...)`，否则 total tokens 少算 → 直接被扣分（老师 p7.4 明确要求）。
5. **20 题验证**（顺序跑，`--parallel 1`，让记忆真正积累）：
   ```bash
   ~/Documents/CS5351/.venv/bin/python demo.py 20 --parallel 1 | tee logs/P2_C3_20题_cold_1030.txt
   ~/Documents/CS5351/.venv/bin/python demo.py 20 --parallel 1 | tee logs/P2_C3_20题_warm_1030.txt
   ```
   第二次 = 热启动（复用第一次的 `reflexion_memory.jsonl`）。

**验收**：
- [ ] `reflexion_memory.jsonl` 有 20 行
- [ ] warm 的 pass 率 ≥ cold、`retry entries` 下降（哪怕只降 1–2 条）
- [ ] total tokens 里**包含**反思调用（对比 `api_log` 里的 `reflect` 条目）

**▶ 第一步（2 分钟）**：在 `FixerAgent.__init__` 里加一行 `self.thought_stream = []`。

---

### Step 4 · 终止纪律 + 参数定稿（P2-C4） `[120min]`

**目标**：R6/R7 满足，steps 向 < 2.2 靠。

**怎么做**：

1. 三个计数器（写在 `agent_loop` 或 `FixerAgent` 里）：
   - **重复**：`code` 的 md5 已出现过 → 直接判「oscillation」，注入「换策略」提示，并向 finalize 收敛
   - **停滞**：同一 `error` 签名连续 2 次 → 强制换策略提示 + 提高 `reasoning_effort`
   - **预算**：单 entry token > 6000 → 立即终止
2. **10 次上限**：用 `fix_attempts` 计，别用 router `steps`（ReAct 一轮可能用掉多个 step）。
3. **参数扫描**（10 题 × 4 组，`--parallel 2`）：
   | 组 | router effort | fix effort | max_tokens |
   |---|---|---|---|
   | a | low | none | 900 |
   | b | low | low | 900 |
   | c | medium | none | 900 |
   | d | none/省略 | none | 900 |
4. 每组跑完记录：pass / tokens / steps / wall。

**验收**：
- [ ] 4 组数据进 `logs/实验记录.md`
- [ ] 选定一组写进 `demo.py`（并说明为什么）
- [ ] 人为制造一次「连续失败」，确认程序在第 10 次停下来而不是死循环

**▶ 第一步（2 分钟）**：在 `agent_loop` 里加一个 `fix_attempts` 变量并打印。

---

### Step 5 · 全量两跑：冷启动 + 热启动 `[300min，可拆两天]`

**目标**：拿到报告里那三列的核心数据。

**怎么做**：

```bash
cd ~/Documents/CS5351/assignment
cp demo.py demo_p2_final.py

# 0) 清空记忆，保证 cold 干净
mv reflexion_memory.jsonl reflexion_memory.old_$(date +%m%d).jsonl 2>/dev/null

# 1) 冷启动（并发按限流选 2~4，别用 164）
~/Documents/CS5351/.venv/bin/python demo.py 164 --parallel 3 | tee logs/P2_全量_cold_1101.txt

# 2) 热启动（复用第 1 步生成的记忆文件）
~/Documents/CS5351/.venv/bin/python demo.py 164 --parallel 3 | tee logs/P2_全量_warm_1101.txt

# 3) 补 scaling 表（可选，报告加分）
for n in 1 2 4 8; do ~/Documents/CS5351/.venv/bin/python demo.py 20 --parallel $n; done
```

**注意**：
- **cold 与 warm 必须是同一天、同一时段、同一并发**，否则不可比（老师 p19 原话：平台与时段不同不可直接比较）。
- 164 workers 那组如果一定要跑，**单独跑一次**并**如实标注大量 429**，作为 scaling 讨论的素材，不作为主数据。
- 跑完立刻把 `results/benchmark_*.json` 复制到 `logs/`，`results/` 会被后续 run 淹没。

**验收**：
- [ ] 两行完整的「pass / total tokens / avg tok / avg steps / wall」
- [ ] `results/` 里对应的 `.md` + `.json` 都备份进 `logs/`

**▶ 第一步（2 分钟）**：`mv reflexion_memory.jsonl reflexion_memory.old.jsonl`。

---

### Step 6 · 写报告 + 会话摘要 `[240min]`

**怎么做**（照这个骨架写，字数可控）：

| 节 | 内容 | 词数预算 |
|---|---|---|
| 1 | 问题与目标（baseline 是什么、要改什么） | 200 |
| 2 | **Phase 1 设计** + rationale + Mermaid 图 | 500 |
| 3 | **Phase 2 设计**（逐条对应 R1–R7）+ Mermaid 图 | 900 |
| 4 | 两阶段对比（表格：设计差异 / 代价 / 收益） | 300 |
| 5 | 评测表（164 entries）+ findings 讨论 | 500 |
| 6 | 犯的错：5 维度 × (现象 / 怎么发现 / 怎么修 / 怎么防) | 500 |
| 7 | 局限与后续（429、模型不确定性、steps 口径） | 200 |
| **合计** | | **≈3100 → 压到 3000** |

**会话摘要（≤1000 词）**怎么写才拿分：不写流水账，写**「我怎么指挥 AI、AI 哪里错了、我怎么发现的、最后数字」**。评审看的是**你真的在监督 AI**，而不是 AI 替你写完。

```bash
# 导出原始会话（在 OpenCode TUI 里）
/export
```

**▶ 第一步（2 分钟）**：新建 `6100001.md`（换成你的学号），先把 §5 的评测表贴进去——表最难写，先做难的。

---

### Step 7 · 自检 + 提交 `[90min]`

见 §5 检测清单。**23:59 前完成上传并刷新页面确认**（Canvas 上传成功但忘记点 Submit 是常见事故）。

---

## 5. 提交物检测清单（逐条可勾）

### 5.1 程序（Program）

| 检查 | 命令 / 做法 | 期望 |
|---|---|---|
| 单文件 | `ls *.py`，确认没有依赖自己新增的模块 import | 除 `demo.py` 外无自建 import |
| 语法 OK | `python -m py_compile demo.py` | 无输出 |
| harness / 数据集 / 统计 未动 | 见下方 AST 比对脚本 | 三个都 `OK` |
| 无新框架 | `grep -E "^(import\|from) " demo.py` | 只有标准库 + `openai` + `dotenv` |
| 无 MCP | `grep -i "mcp" demo.py` | 无 |
| 无硬编码 | 搜 `Python/0`、`entry_point ==`、具体函数名常量 | 不应出现「按题号给答案」 |
| token 全计入 | 跑 1 题，`api_log` 里 `reflect` 也在；total 与手算一致 | 一致 |
| 能跑通 | `python demo.py Python/0` | pass |

**harness / 数据集 / 统计未动（AST 比对，比 diff 可靠）**：

```bash
cd ~/Documents/CS5351/assignment && python3 - <<'EOF'
import ast
def grab(path, name):
    src = open(path, encoding="utf-8").read()
    for n in ast.parse(src).body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == name:
            return ast.unparse(n)
    return None
for name in ["_run_test", "HumanEvalFix", "BenchmarkResults"]:
    a = grab("demo_p2_v0_备份_20261028.py", name)
    b = grab("demo.py", name)
    print(f"{name:16s}", "OK" if a == b else "CHANGED ← 不许提交")
EOF
```

> 注意：**不要**用 `sed '/^def _run_test/,/^def /p'` 那种区间 diff —— 起止模式命中同一行时只会打印 1 行，比对会「假通过」。

### 5.2 报告（Markdown Report）

| 检查 | 命令 | 期望 |
|---|---|---|
| 文件名 | `ls` | **学号.md** |
| 字数 | `wc -w 学号.md` | **≤ 3000**（英文词；中文按 2 字≈1 词估） |
| 两张 Mermaid | `grep -c '```mermaid'` | **≥ 2** |
| 含评测表 | 搜 `Pass rate` | 有 164 entries 的表 |
| 含 5 维度错误复盘 | 搜 `Correctness` / `Turnaround` / `Success Rate` / `Token` / `Tradeoff` | 5 个都在 |

### 5.3 会话摘要

| 检查 | 命令 | 期望 |
|---|---|---|
| 字数 | `wc -w summary.md` | **≤ 1000** |
| 含与 benchmark 的对比 | 搜 `benchmark` / `tokens` | 有具体数字 |

### 5.4 上传后

| 检查 | 做法 |
|---|---|
| 4 个槽都显示已交 | Canvas 作业页逐个刷新 |
| 时间戳是否早于 23:59 | 页面会显示提交时间 |
| 可选文档是否要交 | 有额外材料 → 11-06 前补，`.zip` |

---

## 6. 数据记录表（边做边填，报告直接抄）

| # | 版本 | 改动 | 日期 | Pass | Total tok | Avg tok/entry | Avg steps | Wall | Retry entries | 结论 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | `demo_p2_v0` | Phase 1 代码 @ 新网关 | 10-29 | **10/10** | **23,092** | **2,309** | **3.8** | **61.5s @ par2** | **9** | 基线（新网关比旧网关差很多：steps 2.0→3.8） |
| 1 | `demo_p2_b1_react` | ReAct（拆墙合体，方案 B） | 10-29 | **10/10** | **18,732** | **1,873** | **1.9** | **27.7s @ par2** | **0** | ✅ steps 3.8→1.9，token −19%（意外的好） |
| 2 | `demo_p2_b2` | 观察质量：错因 800 + 签名 + hash 查重 | 10-29 | **10/10** | **19,750** | **1,975** | **1.9** | 66.1s @ par2（波动） | 0 | ✅ 观察 146→474 字符；重复代码不再重跑 harness |
| 3 | `demo_p2_b3` | 终止纪律：振荡/停滞/预算/10 次 + `stop_reason` | 10-29 | **10/10** | **19,662** | **1,966** | **1.9** | 78.6s @ par2 | 0 | ✅ 4 个离线用例全过；难题 4/4（1.2 steps） |
| 4 | `demo_p2_b4` cold | + Reflexion 写入 + 跨条目检索（空记忆） | 10-29 | **10/10** | **21,668** | **2,166** | **1.4** | 81.3s @ par2 | 0 | 含反思成本 |
| 5 | `demo_p2_b4` warm | 热启动（带 10 条记忆） | 10-29 | **10/10** | **19,652** | **1,965** | **1.2** | 71.3s @ par2 | 0 | ✅ −9% tok / −14% steps（单次，含噪声） |
| 6 | `demo_p2_b4` 全量 cold | 164 题冷启动 | 10-29 | **163/164 = 99.4%** | **295,859** | **1,804** | **1.1** | 884.4s @ par3 | 0 | ⚠️ 1 条因 `max_tokens` 截断失败 |
| 7 | `demo_p2_b4` 全量 warm | 164 题热启动（带 164 条记忆） | 10-29 | **161/164 = 98.2%** | **302,005** | **1,841** | **1.1** | 991.6s @ par3 | 0 | ⚠️ 记忆未带来收益（负面结果，复现两次） |
| 8 | `demo_p2_b6c` 全量 cold | 164 题冷启动（含截断修复 + 瘦身） | 10-30 | **164/164 = 100%** | **250,465** | **1,527** | **1.1** | 3,499.7s※弱网 | 0 | ✅ 低于老师 276,337（−9.4%） |
| 9 | `demo_p2_b6c` 全量 warm | 164 题热启动 | 10-30 | **163/164 = 99.4%** | **255,703** | **1,559** | **1.1** | 6,096.2s※弱网 | 0 | ✅ 远低于老师 587,141（−56%） |

※ wall clock 受凌晨弱网影响不可用；同代码正常网络下 164 题为 884s（cold）/ 992s（warm），见 §6 第 6–7 行。

---

## 7. 坑与对策（从 Phase 1 直接继承）

| 坑 | 表现 | 对策 |
|---|---|---|
| **429 限流 50 req/min** | 并发一高就 pass 率崩、wall 反而变长 | 全量固定 `--parallel 2~3`；报告里给 scaling 表说明 |
| **thinking × tool_choice** | thinking 开 + `tool_choice="required"` → HTTP 400 | 「required」只在 thinking 关（`reasoning_effort: none`）时用 |
| **网关把答案放 `reasoning_content`** | `msg.content` 为空 | 已有兜底（行 592），改代码时别删 |
| **LLM 不确定性** | 同代码两次跑差 5–10% token | 每个配置**至少跑 2 次**取中位；报告里主动承认 |
| **反思把 steps 抬高** | 每条 entry 多一次调用 → avg steps 上升 | 反思调用**不计入** router steps（只计 token），并在报告里说明口径 |
| **warm 数据不可信** | 并发跑 → 记忆几乎为空 | 热启动必须**等 cold 跑完**再跑 |
| **改坏 harness** | 测试语义变了 → 分数全废 | 每次提交前跑 §5.1 的 diff |
| **统计被改** | 数字对不上 TA 的复算 | `BenchmarkResults` 一个字都别动 |

---

## 8. 报告可直接引用的现成素材

- Phase 1 的 5 个实验（C1 改 prompt / C3 关 thinking / C4 并发 / C2 失败上下文 / C5 短路）：`logs/实验记录.md`
- Phase 1 架构图：`logs/架构图_Phase1.md`
- Phase 1 全量结论：164/164 pass，347,227 tok，2,117 avg，2.5 steps，1135.1s @ parallel 2，retry 39
- **「我犯的错」现成 3 条**（报告 §6 直接用）：
  1. C2 加失败上下文后 **tokens +13%、重试 +1**（噪声 + 无收益）→ 如实写「未体现收益，但保留为 R3 的基础」
  2. C4 用 `--parallel 8` 跑出 **40% pass**，误以为是代码 bug，实际是 429 → 「指标要连带环境解释」
  3. demo.py docstring 说「默认全部 entries」，实际代码默认 **1 entry** → 「AI 生成的文档与代码不一致」

---

## 9. 一句话提醒

Phase 2 真正的难点不是「让 pass 率到 100%」（Phase 1 已经做到了），而是**在 100% 的前提下把 wasted work 砍掉**：一次就过、不用重试、不重复思考。所以**每一步都要拿数字说话**，不要凭感觉说「变好了」。
