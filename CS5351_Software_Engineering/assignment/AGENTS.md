# CS5351 Assignment Phase 1 — 项目规则（给 AI coding agent）

## 项目背景

本项目是 CS5351 作业：改进 HumanEvalFix code-fix agent（`demo.py`，单文件）。
Agent 通过 LLM + 工具循环（generate_fix → run_test → finalize）修复 164 条 buggy Python。
运行环境：WSL Ubuntu；Python venv 在 `~/CS5351/VHIS/.venv`（含 openai + dotenv）；
LLM 走 CSLab 网关（环境变量 `CITYUCS_LLM_BASE_URL` / `CITYUCS_LLM_API_KEY` 已在 `~/.bashrc`）。

## 老师硬性规则（违反会扣分，任何改动都必须守住）

1. 保持 harness 原样：`HumanEvalFix()` 和 `_run_test()` 必须原样工作，**不得改测试语义**
2. **不得修改统计计算**和 `./HumanEvalFix` 目录访问
3. **不得 hardcode** 特定 entry 的修复答案
4. **不得引入 OpenAI client 之外的新框架**
5. Phase 1 **不得调用 MCP**
6. Phase 1 新代码**不得包含 exam/validate/check/verify/test 被修复代码或测试代码的代码行**
   （对错只能由原有 run_test 判定；禁止"自己偷偷验证答案"）
7. **所有 LLM 调用的 input + output token 都要计入统计**并正确打印（包括中间分析调用）
8. 用 OpenCode 作为 AI coding agent（老师指定）

## 工作方式（重要）

- 改代码前**先给方案（Plan）**：说明改哪里、为什么、预期影响哪项指标；经我确认后再动手
- 每次改动前**先备份**（`cp demo.py demo_vN.py`），便于回滚
- 验证一律用**小样本**：`python demo.py 5 --parallel 2` 或指定单题（`python demo.py Python/0`）
  ⚠️ **不要擅自跑全量 164 题**（CSLab 有课程 token 预算，先小样本调好）
- 每次实验后把「改动内容 / 原因 / 结果数据（pass、tokens、steps、耗时）」追加记录到 `logs/实验记录.md`
- 记录 AI 引入的 dirty fixes / 新 bug，以及"如何发现、修正、预防"（Phase 2 报告要求）
- 遇到 429 / rate limit：降低并发、加强重试，不要猛跑
- 每次收工前**提醒我执行 `/export`** 导出会话（作业要交会话摘要）

## 交流与边界

- 用中文解释，代码和术语保留英文
- **不要让我把 API key 等敏感信息贴进对话**
- 不确定时先问我，不要擅自扩大改动范围
- 不要为了"让所有题通过"而走捷径（hardcode、读取测试、特判 entry id 一律禁止）
