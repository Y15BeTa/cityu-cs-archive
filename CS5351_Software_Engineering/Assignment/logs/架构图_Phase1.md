# CS5351 demo.py 架构图（Phase 1）

> 本图对应 `demo.py`（代码修复 agent 骨架），仅展示结构，未改动任何代码。
> 行号标注为 `demo.py` 中的位置。

## 1. 整体结构（main → 并发 worker → FixerAgent）

```mermaid
flowchart TD
    A["main()<br/>demo.py:753"] --> B["argparse 解析参数<br/>数量 / 具体 entry ID / --parallel"]
    B --> C["Config()<br/>读 agent.env<br/>demo.py:74"]
    B --> D["HumanEvalFix 加载数据集<br/>demo.py:111"]
    D --> E{"参数类型?"}
    E -- "无参数" --> F["get_first_n(1)"]
    E -- "数字 N" --> G["get_first_n(N)"]
    E -- "entry ID" --> H["get_by_ids(...)"]

    F & G & H --> I["ThreadPoolExecutor<br/>max_workers = --parallel 或 N<br/>demo.py:880"]
    I --> J["worker(entry, idx)<br/>demo.py:804"]
    J --> K["每线程独立 OpenAI client<br/>demo.py:809"]
    K --> L["FixerAgent(entry, client, model)<br/>demo.py:510"]
    L --> M["agent.run()<br/>demo.py:604"]
    M --> N["ApiCallLog.save → results/<br/>demo.py:253"]
    N --> O["倒序扫 messages 判 pass/fail<br/>demo.py:828"]
    O --> P["BenchmarkResults.save<br/>demo.py:632"]
```

## 2. FixerAgent.run 与 agent_loop（router 决策循环）

```mermaid
flowchart TD
    A["FixerAgent.run()<br/>demo.py:604"] --> B["组装 messages<br/>[system=SYSTEM_PROMPT, user=Task ID]<br/>demo.py:614"]
    B --> C["agent_loop(messages, ...)<br/>max_steps=10<br/>demo.py:438"]
    C --> D{"steps > 10?"}
    D -- "是" --> E["record 'max steps'<br/>return (steps, 0)"]
    D -- "否" --> F["router LLM 调用<br/>retry_with_backoff 包裹<br/>demo.py:449"]
    F --> G{"有 tool_calls 且<br/>finish_reason == tool_calls?"}
    G -- "否" --> E2["return (steps, 0)<br/>结束循环"]
    G -- "是" --> H["遍历每个 tool_call<br/>查 handlers 字典<br/>demo.py:482"]
    H --> I{"工具名?"}
    I -- "generate_fix" --> J["_handler_generate_fix<br/>demo.py:536"]
    I -- "run_test" --> K["_handler_run_test<br/>demo.py:582"]
    I -- "finalize" --> L["_handler_finalize<br/>返回 __FINALIZE__<br/>demo.py:601"]
    J & K --> M["结果以 role=tool<br/>追加回 messages<br/>demo.py:500"]
    M --> C
    L --> N["should_finalize=true<br/>return (steps, 0)"]
```

## 3. 工具 handler 内部（fixer LLM + 真实测试）

```mermaid
flowchart TD
    subgraph FIX["_handler_generate_fix（fixer 内层 LLM）"]
        F1["按 len(self.failures) 定档<br/>0→low, 1→medium, ≥2→high<br/>demo.py:543"] --> F2["组装 fixer_message<br/>buggy_solution + signature + instruction<br/>demo.py:553"]
        F2 --> F3["fixer LLM 调用<br/>system=FIXER_SYSTEM_PROMPT<br/>retry_with_backoff 包裹<br/>demo.py:560"]
        F3 --> F4["取 content，空则回落 reasoning_content<br/>demo.py:577"]
        F4 --> F5["写入 self.raw_fix<br/>返回 {status: fix generated}"]
    end

    subgraph TEST["_handler_run_test（真实测试）"]
        T1{"self.raw_fix 为空?"} -- "是" --> T2["返回 No fix generated"]
        T1 -- "否" --> T3{"与上次 fix 相同?"}
        T3 -- "是" --> T4["返回 duplicate — fix unchanged"]
        T3 -- "否" --> T5["_run_test(task_id, raw_fix)<br/>demo.py:324"]
        T5 --> T6{"passed?"}
        T6 -- "否" --> T7["test_fail_count++<br/>记录进 self.failures<br/>demo.py:591"]
        T6 -- "是" --> T8["test_fail_count=0<br/>返回 {passed: true}"]
    end
```

## 4. 失败重试（两层）

```mermaid
flowchart TD
    subgraph L1["第一层：API 指数退避 retry_with_backoff (demo.py:425)"]
        A1["调用 fn()"] --> A2{"抛异常?"}
        A2 -- "否" --> A3["正常返回"]
        A2 -- "是" --> A4{"attempt == RETRY_MAX-1<br/>(=2)?"}
        A4 -- "是" --> A5["抛出异常"]
        A4 -- "否" --> A6["sleep uniform(0.5,<br/>min(30, 1.0·2^attempt))"]
        A6 --> A1
    end

    subgraph L2["第二层：业务 10 步上限 agent_loop (demo.py:438)"]
        B1["steps=0"] --> B2["循环: steps++"]
        B2 --> B3{"steps > 10?"}
        B3 -- "是" --> B4["终止，判 fail"]
        B3 -- "否" --> B5["一次 router 决策 + tool 派发"]
        B5 --> B2
    end
```

## 关键行号速查

| 组件 | 行号 |
|------|------|
| `TOOLS` 定义（STUDENT WORK） | 295 |
| `TOOL_CHOICE`（STUDENT WORK） | 404 |
| `SYSTEM_PROMPT` / `FIXER_SYSTEM_PROMPT`（STUDENT WORK） | 408 / 415 |
| `retry_with_backoff`（API 重试，3 次） | 425 |
| `agent_loop`（router 循环，max_steps=10） | 438 |
| router `reasoning_effort`（STUDENT WORK） | 456 |
| `FixerAgent` 类 | 510 |
| `_handler_generate_fix`（fixer，STUDENT WORK ×3） | 536–557 |
| `_handler_run_test` | 582 |
| `_handler_finalize` | 601 |
| `_run_test`（真实子进程跑测试） | 324 |
| 判分（倒序找 passed） | 828 |
| 并发 worker | 804 / 880 |
