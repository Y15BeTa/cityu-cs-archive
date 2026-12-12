# CS5351 Phase 1 执行计划 · 进度 · 完整性核查

> 创建：2026-10-03 ｜ 配套：`Phase1_要求汇总.md`（详细要求）、Canvas 通知
> 用法：① 按 §2 依次执行，做一步勾一步；② 每天更新 §1 进度总览；③ 提交前用 §5 逐项核查，全打勾才交。
> ⚠️ **截止时间：10/10（周六）晚上**。排期原则：**10/9（周五）晚完成并提交，10/10 只作救火缓冲**；确切钟点以 Canvas 为准并写进 §5.5。

---

## 0. 目标速记（老师通知，CSLab 模型口径）

| 指标 | 目标 | 你的最终值（全量跑完填） |
|---|---|---|
| Pass rate | > 90% | **100%（164/164，0 error）** ✅ |
| Total tokens | < 600,000 | **347,227** ✅ |
| Avg tokens / entry | < 4,000 | **2,117** ✅ |
| Avg steps | < 4 | **2.5** ✅ |
| Wall clock（单线程单进程） | < 3500 s | **2,267.9s（EntrySum 单线程等价）**；并行 2 实测 1,135.1s ✅ |

**交三样**：① `demo.py` 单文件 ② Markdown 报告 ≤3000 词 ③ OpenCode 开发会话摘要 ≤1000 词（原始记录用 `/export` 导出）

---

## 1. 进度总览（每天更新）

| 阶段 | 状态 | 实际用时 | 备注 |
|---|---|---|---|
| A 准备（key / 解压 / 环境 / 基线） | 🟢 基本完成（仅 A0 截止钟点待确认） | 约 1h | 10 题基线 100% pass |
| B 读懂代码 | 🟢 完成（讲解 + 架构图 + B4 三猜想） | | |
| C 实验调优 | 🟢 全部完成（C1✅C2✅C3✅C4✅C5✅；C6 已锁版 md5 89886cd6…） | | |
| D 全量验证 | 🟢 完成：**164/164（100%）、347,227 tok、2,117/题、2.5 steps、单线程等价 2,267.9s**，全指标达标 | | benchmark_20261006_061952 |
| E 交付物 | 🟢 完成：报告 1,432 词 + 摘要 760 词（已重交）；三件套已提交 Canvas | | |
| F 提交前核查 | 🟢 完成（§5 全部打勾；提交前复核通过） | | |

### 环境现状（2026-10-03 **已搭建完成**）

- [x] WSL Ubuntu 26.04：`~/CS5351/VHIS/.venv` 已装 `openai` + `dotenv`（复用）
- [x] WSL 原生 OpenCode **1.18.34** 已装：`~/.opencode/bin/opencode`
- [x] OpenCode 配置已从 Windows 复制到 WSL：`~/.config/opencode/`（AGENTS.md、opencode.json、skill）+ `~/.local/share/opencode/auth.json`
- [x] `CITYUCS_LLM_BASE_URL` / `CITYUCS_LLM_API_KEY` 已写入 WSL `~/.bashrc`（网关已实测可用，模型 `CS5351/DeepSeek-V4-Flash`）
- [x] `HumanEvalFix.zip` 已解压 → 164 个 json
- [x] **冒烟测试通过**：`python demo.py Python/0` → **pass**（3 steps / 2,728 tokens / 12.8s）
- [x] 原始备份已做：`demo_original.py`（勿动，提交前 diff 用）+ `demo_v0_备份_20261003.py`
- ⚠️ 在 WSL 终端里跑 demo.py；Windows 的 opencode 改代码没问题，但 Python 依赖只装在 WSL

---

## 2. 可执行计划

### 阶段 A：准备（约 2–4 小时；建议今天完成）

**A0. 确认截止时间**（5 分钟）
- 操作：打开 Canvas → Assignments → 找到 Assignment 1 / Phase 1，抄下确切截止时间
- 完成标准：把时间写进本文件 §5.5
- [ ] 完成

**A1. 拿到 CSLab API 地址 + key**（✅ 已解决，2026-10-03）
- 结果：从本机已有配置找到可用 key，实测网关 `https://llm.cs.cityu.edu.hk/v1` 正常、模型 `CS5351/DeepSeek-V4-Flash` 在列
- [x] 完成

**A2. 解压题库**（1 分钟）
```powershell
unzip -o "$HOME/Documents/CS5351/assignment/HumanEvalFix.zip" -d "$HOME/Documents/CS5351/assignment"
```
- 完成标准：`~/Documents/CS5351/assignment/HumanEvalFix/` 下有 164 个 `Python_*.json`
- [x] 完成（已解压，164 个 json）

**A3. 配置环境（WSL，10 分钟）**
```bash
echo 'export CITYUCS_LLM_BASE_URL="填地址"' >> ~/.bashrc
echo 'export CITYUCS_LLM_API_KEY="填key"' >> ~/.bashrc
source ~/.bashrc

# 验证：应输出 set / set / pkg OK
[ -n "$CITYUCS_LLM_BASE_URL" ] && echo set || echo missing
[ -n "$CITYUCS_LLM_API_KEY" ] && echo set || echo missing
source ~/CS5351/VHIS/.venv/bin/activate
python -c "import openai, dotenv; print('pkg OK')"
```
- 完成标准：`set` / `set` / `pkg OK`
- 🔒 安全：key 不进 git、不进报告、不发任何人
- [x] 完成（已写入 `~/.bashrc`，验证 set/set）

**A4. 跑通第 1 题**（10 分钟）
```bash
cd /mnt/f/CS5351/assignment
source ~/CS5351/VHIS/.venv/bin/activate        # 每个新终端都要
mkdir -p logs
python demo.py Python/0
```
- 完成标准：能看到修复过程 + pass/FAIL 结果，无异常退出
- 出报错：先做 A6 备份，然后把报错原文贴给 opencode/agent 处理
- [x] 完成（Python/0 → pass，3 steps / 2,728 tok / 12.8s）

**A5. 跑 10 题，记录基线**（15–30 分钟）
```bash
python demo.py 10 --parallel 2 2>&1 | tee logs/基线_$(date +%m%d_%H%M).txt
```
- 完成标准：把 4 个数填进 §4 实验记录表（pass 数 / total tokens / avg tok / 耗时）
- [x] 完成（10/10 pass，26,608 tok / 2,660 per entry / 3.0 steps / 84.2s）

**A6. 备份 + 建实验记录**（5 分钟）
```bash
cp demo.py demo_original.py                     # 原始版，永远别动，提交前 diff 用
cp demo.py "demo_v0_备份_$(date +%m%d).py"
```
- 在 §4 建表（或另存 `实验记录.md`）
- [x] 完成（`demo_original.py` + `demo_v0_备份_20261003.py` 已建；记录用本文档 §4）

---

### 阶段 B：读懂代码（2–3 小时）

**B1.** 在 assignment 目录打开 opencode，让它讲解 `demo.py`：router agent / fixer agent / run_test / finalize / 10 次迭代上限 / 重试机制
- 完成标准：你能用 3 句话解释"一条题的数据怎么流过程序"
- [x] 完成（讲解已存 `logs/B1_代码讲解.md`；建议自己复述一遍验证理解）

**B2.** 让 AI 生成一张 **Mermaid 流程图**存到 `logs/架构图_Phase1.md`（报告要用）
- [x] 完成（`logs/架构图_Phase1.md`，行号已核对）

**B3.** 找出代码里所有 `STUDENT WORK` 注释，列出"可改位置清单"
- [x] 完成（清单见 `logs/B1_代码讲解.md` §4，共 8 处）

**B4.** 写下 3 条你自己的改进猜想（先猜后做，是报告的素材）
- [ ] 完成

---

### 阶段 C：实验调优（压缩到 5–7 小时；一次只改一个变量）

> 铁律：同一批 10–20 题；改前改后各记一行数据；每次改前先备份 `cp demo.py demo_vN.py`。
> ⏰ 时间紧：C1 必做，C3 至少测一档，其余按 §3 砍单顺序取舍；**10/8 必须全量跑**，不许再调。

**C1. Prompt 改进**（1–2h）
- 改 `FIXER_SYSTEM_PROMPT` / `SYSTEM_PROMPT`：要求"只输出完整函数、不要解释、不要 markdown"
- 命令：`python demo.py 10 --parallel 2` → 记录
- ⚠️ 事实核查（2026-10-06 agent 核实）：题库 164 条 entry 的 `import` 字段**全部为空**，`_run_test` 靠 **fixer 输出的 import 兜底**（19 条题签名用 `List/Dict` 等；7 条题本体用 `math./re./collections.`）→ 改 prompt 时**不可禁止 import**，只能写 "Do not add imports unless the fixed code requires them"
- 完成标准：§4 多出一行 C1 数据，与基线可对比
- [x] 完成（2026-10-06：10/10；token 26,608→24,979，avg 2,660→2,497（-6%）；详见 `logs/实验记录.md`）

#### 📋 实验固定动作卡（C1~C5 每个实验通用，照做不漏）

```
① 备份    cp demo.py demo_v1_C1前.py        # 或让 opencode 备份
② 指令    发给 opencode：先给方案 → 我确认 → 再动手
③ 跑分    python demo.py 10 --parallel 2 2>&1 | tee logs/C1_$(date +%m%d_%H%M).txt
          # 可让 opencode 跑，或自己在另一个终端标签跑
④ 记录    对比 5 个数（pass / total tok / avg / steps / 时间）
          改后版本存一份：cp demo.py demo_v1_C1后.py
⑤ 汇报    把对比数据贴给 agent / 填本文档 §4 表
⑥ 收工    opencode 里 /export 存档会话（Transcript 摘要素材）
```

**C2. 失败反馈重试**（1–2h）
- 设计：`_handler_generate_fix` 里当 `retries>0` 时，把 `self.failures[-1]['error']`（截断 ~300 字符）加进 fixer_message；其他逻辑不动
- 验证：用**抽样 20 题（每隔 8 题取 1：Python/4,12,…,156）**做前后对比（10 题小样本从不重试，看不出效果）；指标 = pass / tokens / **业务重试题数（steps≥5 或出现 fix-2）**；API 层 429 另列
- 完成标准：数据入 §4；若样本无业务重试则如实说明，改动保留（老师明确要求 memory-guided retry）
- [x] 完成（2026-10-06，20 题抽样：前 46,110/2,305/3.4 → 后 52,252/2,612/3.5；收益无法体现（噪声+重试上下文开销）；改动保留）

**C3. Reasoning effort / thinking**（1–2h）
- 设计：fixer **第一遍尝试用 `reasoning_effort: "none"`**（关 thinking 省 token），失败重试保持原分级（1 次失败→medium，≥2 次→high）；router 不动
- 验证点：跑完检查 `results/api_log_*.json` 里 `fix-1` 的 `reasoning_tokens` 是否≈0（确认参数被网关接受）；若无效果，改试老师公告里的 `chat_template_kwargs: {"thinking": false}`
- 验收：pass 保持 10/10；avg token 明显低于 2,497（目标 ~2,000）
- ⚠️ 只在 fixer 上动（fixer 无工具调用，不影响 router 的 `tool_choice=required`）
- [x] 完成（2026-10-06：10/10；avg 2,497→**1,624**（-35%），wall 36.8s；fix-1 `reasoning_tokens` 全为 0，参数生效；已低于老师 benchmark 1,740）

**C4. 并发 scaling**（1h，可压缩）
```bash
for n in 1 2 4 8; do python demo.py 10 --parallel $n 2>&1 | tee logs/并发_${n}.txt; done
```
- 记录每个并发的耗时、429 次数、失败数（报告里的 scaling trend 素材）
- [x] 完成（2026-10-06：并发 1/2/4/8 → wall 45.0/90.8/95.6/27.2s；pass 10/10/8/10*/4/10；429 次数 0/8/29/37；硬上限 **50 req/min**（账号 cs5351:XXXXyu3）→ 全量必须并行 2~3。*注：C4 为连续跑，quota 累积；par2 干净时 36.8s）

**C5. 循环瘦身：pass 后自动终止（省掉 finalize 决策轮）**（1h，规则明确允许 "restructure the agent loop"）
- 设计：`agent_loop` 派发工具后检查本轮 tool 输出：若 JSON 里 `passed == true` → 直接 `return steps`（不再问 router 做 finalize 决策）。其余逻辑不动；判分仍扫描 messages 里带 `passed` 的 tool 消息（不受影响）
- 预期：router 调用 3→2 次/题，avg token 1,624 → ~1,150；steps 3.0 → 2.0
- 验收：10 题 pass 10/10、判分正常、token 大降；不达标回滚
- [x] 完成（2026-10-06：10/10；avg 1,624→**1,128**（-30.5%），steps 3.0→2.0，wall 24.4s；judge 正常）

**C6. 锁定最终版**（0.5h）
```bash
cp demo.py demo_phase1_final.py
```
- 完成标准：最终版能跑、token 统计完整、§4 有完整对比
- [ ] 完成

---

### 阶段 D：全量验证（2–4 小时）

**D1.** 用最终版再跑 10 题确认没退化（10 分钟）
- [x] 完成（C5 后复跑：10/10、11,289、24.4s）
**D2.** 全量跑 164 题（实际命令：`python demo.py 164 --parallel 2`）
- [x] 完成（2026-10-06 06:19；**164/164 pass、0 error、347,227 tok、2.5 steps；1,135.1s@2workers / EntrySum 2,267.9s**；日志 `logs/全量_phase1_1006_0600.txt` + `results/benchmark_20261006_061952.md`；跑前锁版 md5 `89886cd6f2770a4f703952116418a3a4`）

**D3.** 把 5 个指标填进 §0 表格，对照目标
- [x] 完成（全部达标）

**D4.** 达标 → 进入 E
- [x] 完成

**D5.** 备份全量日志与最终代码（至少留 2 份）
- [x] 完成（`demo_phase1_final.py` + 各阶段备份 v0–v3；logs/ 与 results/ 全保留）

---

### 阶段 E：交付物（3–5 小时）

**E1. Program（10 分钟）**
```bash
mkdir -p 提交
cp demo_phase1_final.py 提交/demo.py
```
- 完成标准：单文件、从干净终端能跑
- [ ] 完成

**E2. Markdown 报告 ≤3000 词**（2–3h，建议英文；⏰ 10/8 必须出初稿，10/9 定稿）
| 节 | 内容 | 建议词数 |
|---|---|---|
| 1 任务与目标 | 一句话任务 + benchmark 目标 | ~200 |
| 2 Agent 设计（Phase 1） | 结构说明 + **Mermaid 架构图** + 设计 rationale | ~600 |
| 3 实验设计 | 变量、样本量、记录方法、公平对比 | ~300 |
| 4 结果数据 | 各版本 vs 基线 vs 老师 benchmark 表格 | ~700 |
| 5 错误与修正 | 正确性 / 耗时 / 成功率 / token / 权衡 五方面 + 怎么发现怎么修 | ~900 |
| 6 结论与局限 | 达标情况、不足、Phase 2 计划 | ~300 |
- 完成标准：字数达标、每项改动都有数据和理由
- [x] 完成（草稿 `Report_Phase1.md` 已生成，~1,400 词；含设计/实验/数据/错误修正/journey；待本人核对后定稿）

**E3. Summary of Session Transcript ≤1000 词**（1h，建议英文，.md 文件）
- 对象：你在 OpenCode 里的**开发会话**（指挥 AI 改代码、跑实验的全过程）
- 第一步导出原始记录：OpenCode TUI 里输入 `/export`（用 nano 打开后另存为 `logs/opencode会话_日期.md`）；若有多个会话就分别导出
- 内容：会话中做了什么 → 运行输出 → 关键失败与处理 → **与 benchmark 的对比**（p10 要求）
- 建议结构（官方只点名 output + benchmark 对比，其余为建议）：① 设置（模型/端点/并发）② 会话里做了什么（关键实验与发现）③ 运行输出（pass / tokens / steps / wall、失败与超时）④ 与 benchmark 对比表 ⑤ 一句结论
- 素材：导出的会话 + `logs/` 运行日志 + §4 实验记录表；可让 AI 先浓缩，你再核对
- [x] 完成（草稿 `Session_Transcript_Summary.md` 已生成，~512 词；基于 `logs/opencode会话_phase1_20261006_ses-f01b.md`；待核对）

**E4. 红线自检**（30 分钟）→ 逐条执行 §5.2 / §5.4 的命令
- [x] 完成（2026-10-06 自检通过：diff 仅 33 行且全在允许区域；imports 仅标准库+openai；无 MCP / 无 hardcode / 无自验代码；提交前再复核一遍 §5.2）

**E5. Canvas 提交**（15 分钟）
- 三个框分别上传：Program / Markdown Report / Summary of Session Transcript
- 提交后截图保存（防扯皮）
- [x] 完成（2026-10-06：三件均已提交；Summary 按 760 词扩写版重交）

---

### 阶段 F：提交前终检（30 分钟）

- 逐项执行 **§5 完整性核查表**，全部打勾
- [x] 完成（§5.1–5.5 全部打勾；提交前复核通过）

---

## 3. 每日排期（✅ 已按 10/10 晚截止、从 10/6 起重新收紧）

| 日期 | 任务 | 预计 |
|---|---|---|
| 10/6（今） | ✅ 全部实验 + 锁版 + 全量 164（100% / 347,227 / 2.5）+ 报告 1,432 词 + 摘要 760 词 + **E5 提前提交** | ~8h |
| 10/7（周三） | Canvas Due（11:59pm）——已在此之前完成提交 | — |
| 10/8–10 | 缓冲：仅救火；下一阶段 Phase 2 在 Week 10 | — |

**进度落后时的砍单顺序（从后往前砍）**：
1. C4 并发 scaling → 只保留 1/2/4 三档
2. C5 token 精简 → 跳过
3. C2 失败反馈重试 → 跳过
4. C3 → 只测 low 一档
5. **不可砍**：A 全部、B1、C1、D2 全量跑、E 三件套

> 报告质量 > 实验完美度：Phase 1 只要 pass > 90% 就达标；宁可少做实验，也不能不交报告。

---

## 4. 实验记录表（每次跑完立刻填）

| 日期 | 版本 | 改了什么 | 样本 | pass | total tok | avg tok | 平均步数 | 耗时 | 429/失败 | 结论 |
|---|---|---|---|---|---|---|---|---|---|---|
| 10/3 | v0 基线 | 无 | 10 | **10** | **26,608** | **2,660** | **3.0** | **84.2s** | **0** | 小样本 100% pass；token 高于老师 1,740，有优化空间 |
| 10/6 | C1 | FIXER prompt 收紧（最小改动/不重构/不优化/import 按需） | 10 | **10** | **24,979** | **2,497** | **3.0** | **94.3s** | **0** | token -6%、pass 稳定；thinking 方差大 → 决定项在 C3 |
| 10/6 | C2 | fixer 重试注入 failure context | 20 | **20** | **52,252** | **2,612** | **3.5** | 182.3s | 429×1 | 20 题抽样前后对比：前 46,110/2,305；收益无法体现（重试 4→5 噪声主导），重试条目 +100~120 tok/次；按老师要求保留 |
| 10/6 | C3 | fixer 第一遍 `reasoning_effort="none"`（重试保持 medium/high） | 10 | **10** | **16,245** | **1,624** | **3.0** | **36.8s** | **0** | avg 已低于老师 1,740；fix-1 rt=0 参数生效；耗时减半 |
| 10/6 | C4 | 并发 1/2/4/8 scaling（同批 10 题；不改代码） | 10 | 10/10·10/10·8/10·4/10 | 16,234·17,020·15,257·8,135 | — | — | 45.0·90.8·95.6·27.2s | API 429：0/8/29/37 | 高并发被限流反噬；上限 50 req/min；全量用 2~3 |
| 10/6 | C5 | pass 后自动终止（省掉 finalize 轮） | 10 | **10** | **11,289** | **1,128** | **2.0** | **24.4s** | **0** | -30.5%；steps 3→2；judge 正常；单题 3 次调用 |
| | 最终 | 全量 | 164 | | | | | | | |

---

## 5. 提交前完整性核查表（全打勾才交）

### 5.1 交付物完整性

- [x] ① **Program**：`demo.py` 单文件；E4 复核通过（diff 仅 33 行、全在允许区域）；全量 164 跑验证可运行
- [x] ② **报告**：Markdown、**1,432 词** ≤3000；含设计/实验/数据/错误修正/journey/Mermaid
- [x] ③ **摘要**：Markdown、**760 词** ≤1000；基于 `/export` 会话；含运行输出与 benchmark 对比
- [x] 三件都在 Canvas 对应框上传成功（2026-10-06；Summary 已按 760 词版重交）

### 5.2 硬性规则自检（逐条执行命令）

- [x] **harness 未改**：diff 仅 33 行，`HumanEvalFix` / `_run_test()` / 统计打印 / `BENCHMARK_DIR` 零改动
- [x] **无 hardcode 答案**：改动通读，无按 entry id 写死的修复
- [x] **无新框架**：imports = 标准库 + `openai`（dotenv 为原代码的动态导入）
- [x] **无 MCP**：grep 无结果
- [x] **无自验代码**：C5 短路仅读 harness 的 `passed` 结果（与 judge 同源），未新增任何验证/测试代码行
- [x] **token 统计完整**：所有 LLM 调用走原 `ApiCallLog`，全量数字与 benchmark 一致
- [x] **用 OpenCode 完成**：全流程由 OpenCode 执行，会话已 `/export` 存档

### 5.3 指标核查

- [x] Pass rate > 90%（**100%**，164/164，0 error）
- [x] Total tokens < 600,000（**347,227**）
- [x] Avg tokens/entry < 4,000（**2,117**）
- [x] Avg steps < 4（**2.5**）
- [x] 单线程 wall clock < 3500 s（**2,267.9s** EntrySum 等价；并行 2 实测 1,135.1s）
- [x] 未达标项：无（全部达标）
- [x] `logs/全量_phase1_1006_0600.txt` 已保存

### 5.4 安全核查

- [x] 无 key 泄露：demo.py 无 `sk-` 字面量、无硬编码 key；未提交 agent.env
- [x] 未提交 `agent.env`、`.venv`、临时文件
- [x] 报告/摘要中无个人敏感信息（仅姓名/学号，属提交必要信息）

### 5.5 时间核查

- [x] Canvas 截止时间已确认：页面显示 **"Due Wednesday by 11:59pm"（10/7 周三）**；"Available until Oct 10" 为最后可交期限
- [x] 提交时间早于截止（2026-10-06 已提交；Summary 于截止前重交）

---

## 6. 风险与保底方案

| 风险 | 应对 |
|---|---|
| key 拿不到 | 立刻问 TA / 同学（A1 是唯一硬卡点） |
| 429 大量出现 | 降并发（2–4）+ 依赖重试；把 scaling 数据写进报告反而加分（群聊情报：CSLab ≈ 每分钟 10 次请求上限，并发 ≥8 大概率 429） |
| 时间不够 | 按 §3 砍单顺序砍实验；**10/8 停止调优直接全量跑**，当天出报告初稿 |
| 全量跑太久 | 用 `--parallel 4`；别用默认 164 并发 |
| CSLab 配额有限（课程按人发 token 预算） | 小样本调优后再全量；避免反复全量跑；429 时降并发 |
| 越改越差 | 每个版本都备份；回滚到上一版 |
| 环境报错 | 把完整报错贴给 opencode/agent；别自己瞎试 |

---

## 7. 官方要求对照（判据来源）

| 官方要求 | 对应章节 |
|---|---|
| 改进 demo.py，目标/评分（A+/A） | §0、§5.3 |
| 硬性规则（harness / 统计 / 无 hardcode / 无框架 / 无 MCP / 无自验） | §5.2 |
| 提交物三件（Program / Report / Transcript 摘要） | §5.1 |
| token 统计口径（所有 LLM 调用） | C5、§5.2 |
| 并发与 429 处理、scaling 报告建议 | C4、§6 |
| 详细原文 | `Phase1_要求汇总.md` |
