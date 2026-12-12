#!/usr/bin/env python3
"""
demo.py — Teaching skeleton for HumanEvalFix agent (s01+s02+s06+s11+s15 according to learning claude code github repo)

Teaching patterns implemented:
  s01: Single agent loop — while True, stop when no tool_calls
  s02: TOOL_HANDLERS dispatch map (generate_fix, run_test, finalize)
  s06: Sub-agent fixer — separate LLM call for code repair
  s11: Retry with exponential backoff on API failures
  s15: Parallel entry workers via ThreadPoolExecutor

Core patterns:
  - FixerAgent class with per-entry state isolation
  - ThreadPoolExecutor concurrency with configurable max workers
  - Retry with exponential backoff (3 attempts)
  - Per-thread OpenAI client isolation (thread-safe)
  - Print/results locks to prevent interleaved output
  - Fixer→router communication via tool result context

Student Tasks to complete for the assignment:
  - Prompt engineering: improve FIXER_SYSTEM_PROMPT and SYSTEM_PROMPT
  - Thinking effort calibration: tune reasoning_effort per retry tier
  - Concurrency tuning: --parallel N to find optimal throughput
  - Token optimization: compare token budgets across prompt/effort configs
  - Tool dispatch: how tool schemas affect LLM behavior

Baseline performance (164 entries, 164 workers):
  | Metric             | demo (baseline)   | teacher's code    | Student target |
  |--------------------|-------------------|-------------------|----------------|
  | Pass rate          | 100%              | 100%              |  97%           |
  | Total tokens       | 389,524           | 280,638           | <600,000       |
  | Avg tok/entry      | 2,375             | 1,711             | <4,000         |
  | Wall clock         | 133.2s            | 51.4s             | <180s          |
  | Entry CPU sum      | 2,076.6s          | 779.3s            | <1,200s        |
  | Avg time/entry     | 12.7s             | 4.8s              | <8s            |
  | Retry entries      | 71                | 15                | no target      |

NOTE: Prompts and reasoning strategy are intentionally basic — students improve them in the assignment.
NOTE: agent.env is a file to contain the environmental variables for API endpoint, key, and model name. It is not included in the repo for security reasons.

agent.env example:
ACTIVE_AGENT_TIER="flash"
AZURE_FOUNDRY_BASE_URL="${CITYUCS_LLM_BASE_URL}"
AZURE_INFERENCE_CREDENTIAL="${CITYUCS_LLM_API_KEY}"
DEEPSEEK_V4_FLASH_DEPLOYMENT="CS5351/DeepSeek-V4-Flash"  


Main:
  python3 demo.py 10                        # first 10 entries
  python3 demo.py 10 --parallel 8           # 8 concurrent workers
  python3 demo.py Python/0 Python/1         # specific entries
"""

import argparse
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import random
from openai import OpenAI
from pathlib import Path


# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

class Config:
    def __init__(self, env_path: str = "agent.env"):
        if importlib.util.find_spec("dotenv"):
            from dotenv import load_dotenv
            load_dotenv(dotenv_path=env_path, override=True)
        else:
            self._load_dotenv_manual(env_path)
        self.base_url = os.environ.get("AZURE_FOUNDRY_BASE_URL", "").rstrip("/")
        self.api_key = os.environ.get("AZURE_INFERENCE_CREDENTIAL", "")
        self.model_name = os.environ.get("DEEPSEEK_V4_FLASH_DEPLOYMENT", "")
        if not self.base_url or not self.api_key:
            raise RuntimeError(f"Missing env vars. Check {env_path}.")

    @staticmethod
    def _load_dotenv_manual(env_path: str) -> None:
        p = Path(env_path)
        if not p.exists():
            return
        for line in p.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                key, _, val = line.partition("=")
                key = key.strip()
                val = val.strip().strip("\"'")
                if key.startswith("export "):
                    key = key[7:]
                if val.startswith("${") and val.endswith("}"):
                    val = os.environ.get(val[2:-1], "")
                os.environ[key] = val


# ---------------------------------------------------------------------------
# HumanEvalFix Dataset
# ---------------------------------------------------------------------------

class HumanEvalFix:
    BENCHMARK_DIR = Path(__file__).parent / "HumanEvalFix"

    def __init__(self):
        if not self.BENCHMARK_DIR.is_dir():
            raise FileNotFoundError(f"Benchmark dir not found: {self.BENCHMARK_DIR}")

    def get_by_ids(self, entry_ids: list[str]) -> list[dict]:
        results, missing = [], []
        for eid in entry_ids:
            fname = eid.replace("/", "_") + ".json"
            fpath = self.BENCHMARK_DIR / fname
            if fpath.exists():
                results.append(json.loads(fpath.read_text()))
            else:
                missing.append(eid)
        if missing:
            print(f"  [WARN] Entries not found: {missing}", file=sys.stderr)
        return results

    def get_first_n(self, n: int) -> list[dict]:
        files = sorted(
            self.BENCHMARK_DIR.glob("Python_*.json"),
            key=lambda p: int(p.stem.split("_")[1]),
        )
        return [json.loads(f.read_text()) for f in files[:n]]

    @staticmethod
    def entry_key(entry: dict) -> str:
        return entry.get("task_id", "unknown")


# ---------------------------------------------------------------------------
# API Call Logger
# ---------------------------------------------------------------------------

class ApiCallLog:
    def __init__(self):
        self.calls: list[dict] = []

    def record(self, round_num: int, messages_sent: list, response, latency_s: float):
        if response is None:
            self.calls.append({
                "round": round_num,
                "latency_s": round(latency_s, 2),
                "messages_sent_summary": [{"note": "no response — max steps"}],
                "response_summary": {"content": "(no response)", "content_len": 0, "thinking_len": 0, "thinking": ""},
                "usage": None,
            })
            return

        choice = response.choices[0]
        msg = choice.message

        msg_summary = []
        for m in messages_sent:
            role = m.get("role") if isinstance(m, dict) else getattr(m, "role", None)
            content = m.get("content") if isinstance(m, dict) else (getattr(m, "content", None) or "")
            tool_calls = m.get("tool_calls") if isinstance(m, dict) else (getattr(m, "tool_calls", None) or [])
            entry = {
                "role": role,
                "content_len": len(content or ""),
                "content_preview": (content or "")[:300],
            }
            if tool_calls:
                entry["tool_calls"] = [
                    {"name": tc.function.name if hasattr(tc, "function") else tc.get("function", {}).get("name", "?"),
                     "args_len": len(tc.function.arguments if hasattr(tc, "function") else json.dumps(tc.get("function", {})))}
                    for tc in (tool_calls if isinstance(tool_calls, list) else [])
                ]
            msg_summary.append(entry)

        reasoning_content = getattr(msg, "reasoning_content", None) or ""

        resp_summary = {
            "finish_reason": choice.finish_reason,
            "content_len": len(msg.content or ""),
            "content": (msg.content or "")[:2000],
            "reasoning_len": len(reasoning_content),
            "reasoning": reasoning_content[:5000],
            "tool_calls": [],
        }
        if msg.tool_calls:
            for tc in msg.tool_calls:
                resp_summary["tool_calls"].append({
                    "name": tc.function.name,
                    "args": tc.function.arguments,
                })

        usage = response.usage
        usage_dict = {}
        if usage:
            usage_dict = {
                "prompt_tokens": usage.prompt_tokens,
                "completion_tokens": usage.completion_tokens,
                "total_tokens": usage.total_tokens,
            }
            if hasattr(usage, "completion_tokens_details") and usage.completion_tokens_details:
                details = usage.completion_tokens_details
                reasoning_tok = getattr(details, "reasoning_tokens", None)
                if reasoning_tok is not None:
                    usage_dict["reasoning_tokens"] = reasoning_tok

        self.calls.append({
            "round": round_num,
            "latency_s": round(latency_s, 2),
            "messages_sent_summary": msg_summary,
            "response_summary": resp_summary,
            "usage": usage_dict if usage_dict else None,
        })

    def record_sub(self, label: str, response, latency_s: float):
        """Record a sub-agent LLM call (e.g. generate_fix)."""
        choice = response.choices[0]
        msg = choice.message
        reasoning = getattr(msg, "reasoning_content", None) or ""
        usage = response.usage
        usage_dict = {}
        if usage:
            usage_dict = {
                "prompt_tokens": usage.prompt_tokens,
                "completion_tokens": usage.completion_tokens,
                "total_tokens": usage.total_tokens,
            }
            if hasattr(usage, "completion_tokens_details") and usage.completion_tokens_details:
                rt = getattr(usage.completion_tokens_details, "reasoning_tokens", None)
                if rt is not None:
                    usage_dict["reasoning_tokens"] = rt

        self.calls.append({
            "round": label,
            "latency_s": round(latency_s, 2),
            "response_summary": {
                "finish_reason": choice.finish_reason,
                "content_len": len(msg.content or ""),
                "content": (msg.content or "")[:2000],
                "reasoning_len": len(reasoning),
                "reasoning": reasoning[:5000],
            },
            "usage": usage_dict if usage_dict else None,
        })

    def save(self, task_id: str, results_dir: Path):
        total_reasoning = sum(
            (c.get("usage", {}) or {}).get("reasoning_tokens", 0) or 0
            for c in self.calls
        )
        log = {
            "task_id": task_id,
            "timestamp": datetime.now().isoformat(),
            "total_calls": len(self.calls),
            "total_tokens": sum((c.get("usage") or {}).get("total_tokens", 0) or 0 for c in self.calls),
            "total_reasoning_tokens": total_reasoning,
            "calls": self.calls,
        }
        path = results_dir / f"api_log_{task_id.replace('/', '_')}.json"
        path.write_text(json.dumps(log, indent=2))
        return path


# ---------------------------------------------------------------------------
# Tool: run_test
# ---------------------------------------------------------------------------

# Helper functions referenced by test harnesses but not part of the buggy code.
# Injected silently into the test script — the fixer LLM never sees them.
HUMANEVAL_HELPERS = {
    "encode_cyclic": """
def encode_cyclic(s: str):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[1:] + group[0]) if len(group) == 3 else group for group in groups]
    return "".join(groups)
""",
    "encode_shift": """
def encode_shift(s: str):
    return "".join([chr(((ord(ch) + 5 - ord("a")) % 26) + ord("a")) for ch in s])
""",
    "poly": """
def poly(xs: list, x: float):
    return sum([coeff * x ** i for i, coeff in enumerate(xs)])
""",
}

# ---------------------------------------------------------------------------
# Phase 2 (B1): the router reasons AND writes the code itself, so the reasoning
# stays inside its own message history (ReAct R1/R2). The old isolated fixer
# call is gone, therefore generate_fix now takes the code as an argument.
# ---------------------------------------------------------------------------
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "generate_fix",
            "description": (
                "Submit a corrected version of the buggy function together with your reasoning. "
                "The test harness runs immediately and its pass/fail result is returned as the "
                "observation of this turn."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "analysis": {
                        "type": "string",
                        "description": (
                            "Why the code currently fails, and what you are changing. If a previous "
                            "attempt failed, quote its error message before explaining your new idea."
                        ),
                    },
                    "code": {
                        "type": "string",
                        "description": (
                            "The complete corrected function, including its def line and any imports "
                            "it requires. No markdown fences, no prose."
                        ),
                    },
                },
                "required": ["analysis", "code"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "finalize",
            "description": "Stop working on this entry because you cannot make further progress.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
]

# Per-thread entry cache: keys are task_ids, no overlap between threads
_entry_cache: dict[str, dict] = {}
_entry_cache_lock = threading.Lock()


def _run_test(task_id: str, fixed_code: str) -> dict:
    """Execute the test harness, return {'passed': bool, 'output': str}."""
    with _entry_cache_lock:
        entry = _entry_cache.get(task_id)
    if not entry:
        return {"passed": False, "output": f"Unknown task_id: {task_id}"}

    test_code = entry["test"]
    entry_point = entry["entry_point"]

    code = fixed_code.strip()
    body = [l for l in code.splitlines() if not l.strip().startswith(("import ", "from "))]

    # Seek the first def/class so leading prose doesn't get wrapped into a SyntaxError.
    def_idx = next(
        (i for i, l in enumerate(body) if l.strip().startswith(("def ", "class "))),
        None,
    )
    if def_idx is not None:
        head = body[def_idx:]
        if head and head[0].strip().startswith("```"):
            head = head[1:]
        func_def = "\n".join(l for l in head if l.strip() != "```").strip()
    else:
        # Fallback: generic wrapper when no def is present.
        func_def = f"def {entry_point}(*args, **kwargs):\n"
        for line in body:
            if line.strip():
                indent = "    " if not line.startswith("    ") and not line.startswith("\t") else ""
                func_def += f"{indent}{line}\n"

    import_stmt = entry.get("import", "")
    extra_imports = []
    for line in fixed_code.strip().splitlines():
        ls = line.strip()
        if ls.startswith(("import ", "from ")):
            extra_imports.append(ls)

    lines = []
    if import_stmt:
        lines.append(import_stmt)
    elif extra_imports:
        for imp in extra_imports:
            lines.append(imp)
    lines.append(func_def)

    # Inject helper functions — skip comment-only occurrences
    for helper_name, helper_code in HUMANEVAL_HELPERS.items():
        code_only = "\n".join(l for l in test_code.splitlines() if not l.strip().startswith("#"))
        if helper_name in code_only:
            lines.append(helper_code)

    lines.append(test_code)
    full_source = "\n".join(lines)

    tmp = tempfile.NamedTemporaryFile(
        mode="w", suffix=".py", prefix=f"test_{entry_point}_", delete=False,
    )
    tmp_path = tmp.name
    try:
        tmp.write(full_source)
        tmp.close()
        result = subprocess.run(
            [sys.executable, tmp_path],
            capture_output=True, text=True, timeout=10,
            env={"PATH": os.environ.get("PATH", ""), "HOME": os.environ.get("HOME", "")},
        )
        if result.returncode == 0:
            return {"passed": True, "output": result.stdout.strip()}
        err = result.stderr.strip() or result.stdout.strip()
        return {"passed": False, "output": err}
    except subprocess.TimeoutExpired:
        return {"passed": False, "output": "TIMEOUT (>10s)"}
    except Exception as e:
        return {"passed": False, "output": f"EXCEPTION: {e}"}
    finally:
        Path(tmp_path).unlink(missing_ok=True)


# STUDENT WORK: try different tool_choice values: "required", "auto", "none"
TOOL_CHOICE = os.environ.get("DEMO_TOOL_CHOICE", "required")

# --- STUDENT WORK AREA: prompts and reasoning strategy ---
# Modify these to improve agent performance.
SYSTEM_PROMPT = (
    "Repair one Python function against a fixed test suite.\n"
    "Reply with the generate_fix tool only: analysis in at most two sentences, then the complete "
    "corrected function (def line plus any imports it needs). Minimal change; no refactor, no comments.\n"
    "Quote the error you are fixing and never resubmit identical code. If the same error repeats, "
    "change strategy. Use finalize only when out of ideas.\n"
)


RETRY_MAX = 3
RETRY_BASE_DELAY = 1.0

# --- Termination discipline (Phase 2, R6/R7) -------------------------------
MAX_FIX_ATTEMPTS = 10          # R7: hard cap on repair attempts per entry
PER_ENTRY_TOKEN_BUDGET = 6000  # R6: token budget for one entry
STALL_LIMIT = 3                # R6: same error signature 3 times in a row -> stop
REPEAT_LIMIT = 3               # R6: same code submitted 3 times -> stop

# Router thinking budget, overridable for the B6 ablation (default = shipped value)
ROUTER_EFFORT = os.environ.get("ROUTER_EFFORT", "low")

# --- Truncation recovery (Phase 2, B6c) ------------------------------------
TRUNCATION_NUDGE_LIMIT = 2
TRUNCATION_NUDGE = (
    "Your previous reply was cut off by the output limit. Reply again with the generate_fix tool "
    "call only: analysis in at most two sentences, then the complete function, nothing else."
)
PROSE_NUDGE = (
    "You replied without calling a tool. Call generate_fix with analysis and the complete "
    "corrected function; the harness will run it for you."
)

def retry_with_backoff(fn, label="API call"):
    for attempt in range(RETRY_MAX):
        try:
            return fn()
        except Exception as e:
            if attempt == RETRY_MAX - 1:
                raise
            delay = random.uniform(0.5, min(30.0, RETRY_BASE_DELAY * (2 ** attempt)))
            print(f"  [retry] {label} attempt {attempt+1}/{RETRY_MAX} failed: {e}. "
                  f"Retrying in {delay:.1f}s...", flush=True)
            time.sleep(delay)


def agent_loop(messages: list, api_log: ApiCallLog, client, handlers: dict, model_name: str, max_steps: int = 10) -> tuple[int, int]:
    steps = 0
    truncation_nudges = 0
    prose_nudges = 0

    while True:
        steps += 1
        if steps > max_steps:
            api_log.record(steps - 1, messages, None, 0)
            return steps, 0
        spent = sum((c.get("usage") or {}).get("total_tokens", 0) or 0 for c in api_log.calls)
        if spent > PER_ENTRY_TOKEN_BUDGET:
            api_log.record(steps, messages, None, 0)
            return steps, 0
        t0 = time.time()

        response = retry_with_backoff(
            lambda: client.chat.completions.create(
                model=model_name,
                messages=messages,
                tools=TOOLS,
                tool_choice=TOOL_CHOICE,
                temperature=0.0,
                max_tokens=1100,
                # STUDENT WORK: the router uses reasoning_effort "low" by default with
                # tool_choice="required". Try "auto" to see what happens with thinking.
                extra_body={"reasoning_effort": ROUTER_EFFORT},
            ),
            label=f"router step {steps}",
        )
        latency = time.time() - t0

        recorded = False
        try:
            choice = response.choices[0]
            msg = choice.message
            if msg is None:
                raise AttributeError("message is None")

            api_log.record(steps, messages, response, latency)
            recorded = True

            messages.append(msg)

            has_tc = msg.tool_calls is not None and len(msg.tool_calls) > 0

            # Truncated reply: answer the partial tool calls so the history keeps a
            # valid tool_call -> tool pairing, then ask for a shorter retry.
            if choice.finish_reason == "length":
                if msg.tool_calls:
                    messages.extend(
                        {"role": "tool", "tool_call_id": tc.id,
                         "content": json.dumps({"error": "reply truncated by the output limit"})}
                        for tc in msg.tool_calls
                    )
                truncation_nudges += 1
                if truncation_nudges <= TRUNCATION_NUDGE_LIMIT:
                    messages.append({"role": "user", "content": TRUNCATION_NUDGE})
                    continue
                return steps, 0

            # The model answered in prose instead of calling a tool: one nudge.
            if not has_tc:
                prose_nudges += 1
                if prose_nudges <= 1:
                    messages.append({"role": "user", "content": PROSE_NUDGE})
                    continue
                return steps, 0

            if choice.finish_reason != "tool_calls":
                return steps, 0

            results = []
            should_finalize = False
            for tc in msg.tool_calls:
                fn_name = tc.function.name
                handler = handlers.get(fn_name)
                if handler is None:
                    output = json.dumps({"error": f"Unknown tool: {fn_name}"})
                else:
                    try:
                        args = json.loads(tc.function.arguments)
                        output = handler(**args)
                        if output == "__FINALIZE__":
                            should_finalize = True
                    except Exception as e:
                        output = json.dumps({"error": f"Tool {fn_name} failed: {e}"})
                results.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": output,
                })
            messages.extend(results)
            for out in results:
                try:
                    parsed = json.loads(out["content"])
                    if isinstance(parsed, dict) and parsed.get("passed") is True:
                        return steps, 0
                    if isinstance(parsed, dict) and parsed.get("stop") is True:
                        return steps, 0
                except (json.JSONDecodeError, TypeError):
                    pass
            if should_finalize:
                return steps, 0
        except (IndexError, AttributeError) as e:
            print(f"  [router] step {steps} response processing failed: {e}", flush=True)
            if not recorded:
                api_log.record(steps, messages, response, 0)
            continue


# ---------------------------------------------------------------------------
# Episodic memory (Phase 2, R4/R5): a JSONL file of post-entry reflections.
# CoALA calls this "episodic memory"; writing to it is the "learning" action and
# reading from it is the "retrieval" action.
# ---------------------------------------------------------------------------

REFLEXION_MEMORY = Path(os.environ.get(
    "REFLEXION_MEMORY", str(Path(__file__).parent / "reflexion_memory.jsonl")))

REFLECT_SYSTEM_PROMPT = (
    "You are reviewing one finished attempt at repairing a Python function.\n"
    "Answer with JSON only, no prose, no markdown fences:\n"
    '{"root_cause": "...", "misleading": "...", "better_strategy": "...", "tags": ["...", "..."]}\n'
    "root_cause = why the original code was wrong. "
    "misleading = what made the failed attempts look reasonable. "
    "better_strategy = what would have worked sooner. "
    "tags = 2-4 lowercase keywords describing the failure kind."
)

_memory_lock = threading.Lock()
_memory_cache: list[dict] | None = None

_WORD_STOP = {
    "the", "and", "for", "with", "that", "this", "from", "have", "has", "are",
    "was", "were", "will", "not", "you", "your", "should", "return", "function",
    "write", "given", "list", "def", "python", "which", "when", "into", "than",
}


def _words(text: str) -> set:
    return set(re.findall(r"[A-Za-z_]{3,}", (text or "").lower())) - _WORD_STOP


def load_reflections() -> list[dict]:
    """Read the memory file once, then serve from cache."""
    global _memory_cache
    with _memory_lock:
        if _memory_cache is None:
            records: list[dict] = []
            if REFLEXION_MEMORY.exists():
                for line in REFLEXION_MEMORY.read_text(encoding="utf-8").splitlines():
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        records.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue          # one corrupt line must not kill the run
            _memory_cache = records
        return list(_memory_cache)


def store_reflection(record: dict) -> None:
    """Append one reflection; append-only keeps concurrent writers safe."""
    global _memory_cache
    with _memory_lock:
        REFLEXION_MEMORY.parent.mkdir(parents=True, exist_ok=True)
        with REFLEXION_MEMORY.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        if _memory_cache is not None:
            _memory_cache.append(record)


def retrieve(entry: dict, k: int = 3) -> str:
    """Pick at most k past lessons that look relevant to this entry.

    Scoring is deliberately lexical (entry_point / bug_type / failure_symptoms /
    instruction overlap): zero extra LLM calls, fully explainable, and the
    dataset already ships these fields. Records from the same task_id are
    excluded, so a warm start cannot "remember" the answer to the entry it is
    solving.
    """
    records = load_reflections()
    if not records:
        return ""

    ep = entry.get("entry_point", "")
    bt = entry.get("bug_type", "")
    fs = entry.get("failure_symptoms", "")
    words = _words(entry.get("instruction", ""))

    scored: list[tuple[float, dict]] = []
    for rec in records:
        if rec.get("task_id") == entry.get("task_id"):
            continue                       # never reuse the same entry
        score = 0.0
        if rec.get("entry_point") == ep:
            score += 2.0
        if bt and rec.get("bug_type") == bt:
            score += 2.0
        if fs and rec.get("failure_symptoms") == fs:
            score += 1.0
        if words:
            score += len(words & _words(rec.get("instruction", ""))) / len(words)
        if score > 0:
            scored.append((score, rec))

    scored.sort(key=lambda x: -x[0])
    lines = []
    for _, rec in scored[:k]:
        lines.append(
            f"- [{rec.get('entry_point','?')} | {rec.get('bug_type','?')}] "
            f"root cause: {str(rec.get('root_cause',''))[:160]}; "
            f"misled by: {str(rec.get('misleading',''))[:120]}; "
            f"strategy: {str(rec.get('better_strategy',''))[:160]}"
        )
    return "\n".join(lines)


def extract_json_object(text: str) -> dict | None:
    """Pull the first {...} block out of a model reply (tolerates fences)."""
    raw = (text or "").strip()
    if not raw:
        return None
    start, end = raw.find("{"), raw.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        value = json.loads(raw[start:end + 1])
        return value if isinstance(value, dict) else None
    except json.JSONDecodeError:
        return None


class FixerAgent:
    """Per-entry state container for fix generation and test dispatch.

    State is isolated per instance — each entry gets its own FixerAgent.
    Handlers return JSON tool responses; agent_loop orchestrates the ReAct flow.

    STUDENT WORK: _handler_generate_fix contains the prompts and reasoning
    strategy. Modify FIXER_SYSTEM_PROMPT and reasoning_effort there.
    """

    AUTO_DEEP_AFTER = 2

    def __init__(self, entry: dict, client, model_name: str):
        self.task_id = HumanEvalFix.entry_key(entry)
        self.entry_data = entry
        self.client = client
        self.model_name = model_name
        self.raw_fix = ""
        self.failures: list[dict] = []
        self.test_fail_count = 0
        self._last_test_fix = ""
        self.thought_stream: list[dict] = []
        self.fix_attempts = 0
        self.seen_hashes: set[str] = set()
        self.hash_counts: dict[str, int] = {}
        self.error_signatures: list[str] = []
        self.stop_reason: str | None = None
        self.passed = False
        self.lessons = retrieve(entry, k=2)

        # Populate the module-level entry cache (needed by _run_test)
        with _entry_cache_lock:
            _entry_cache[self.task_id] = entry

    def _handler_generate_fix(self, analysis: str = "", code: str = "", **kwargs) -> str:
        """ReAct "Act" step: the router both reasons and writes the code.

        Phase 2 (B1) removed the isolated fixer LLM call. The reasoning now lives
        in the router's own message history, which is exactly what the ReAct
        requirement asks for. The harness runs immediately, so its result comes
        back to the router as the observation of this very turn (one step per
        attempt instead of two).
        """
        self.fix_attempts += 1
        if self.fix_attempts > MAX_FIX_ATTEMPTS:
            self.stop_reason = "max_attempts"
            return json.dumps({"passed": False, "stop": True,
                               "reason": "max_attempts",
                               "attempt": self.fix_attempts})
        code = (code or "").strip()
        if not code:
            return json.dumps({
                "passed": False,
                "error": "No code submitted. Call generate_fix again with the full function.",
                "attempt": self.fix_attempts,
            })

        self.thought_stream.append({"attempt": self.fix_attempts, "analysis": analysis})
        self.raw_fix = code

        result = json.loads(self._handler_run_test())
        result["attempt"] = self.fix_attempts
        return json.dumps(result)

    @staticmethod
    def _error_signature(error: str) -> str:
        """Return the informative line of a traceback.

        The last non-empty line carries the actual failure ("AssertionError: ..."),
        while the first lines are just file paths. Bounded to 120 chars so it can
        be used as a cheap equality key for stall detection.
        """
        lines = [l.strip() for l in (error or "").strip().splitlines() if l.strip()]
        return lines[-1][:120] if lines else "unknown"

    def _handler_run_test(self, **kwargs) -> str:
        """ReAct "Observe" step: run the harness and report a *usable* error.

        Phase 2 (B2): error 100 -> 800 chars, whole-episode hash dedup, and a
        short ``signature`` (last traceback line) for comparing failures.
        Phase 2 (B3): the same two signals now drive termination: repeating one
        code three times is "oscillation"; three identical signatures in a row
        is "stalling". Either sets ``stop`` so the loop ends on purpose instead
        of burning its whole step budget.
        """
        code = self.raw_fix
        if not code:
            return json.dumps({"passed": False, "error": "No code submitted yet.",
                               "signature": "empty"})

        h = hashlib.md5(code.encode("utf-8")).hexdigest()[:8]
        n = self.hash_counts.get(h, 0) + 1
        self.hash_counts[h] = n

        # --- oscillation: this exact code has already been tried -------------
        if h in self.seen_hashes:
            last = self.failures[-1] if self.failures else {}
            payload = {
                "passed": False,
                "error": last.get("error", "identical code already failed"),
                "signature": last.get("signature", "unknown"),
                "hash": h,
                "repeat": True,
                "hint": ("This exact code was already submitted and failed the same way. "
                         "Change the strategy instead of resubmitting it."),
            }
            if n >= REPEAT_LIMIT:
                payload["stop"] = True
                payload["reason"] = "oscillation"
                self.stop_reason = "oscillation"
            return json.dumps(payload)

        self.seen_hashes.add(h)
        self._last_test_fix = code

        result = _run_test(self.task_id, code)
        if not result.get("passed"):
            err = result.get("output", "")
            sig = self._error_signature(err)
            self.test_fail_count += 1
            self.error_signatures.append(sig)
            self.failures.append({"fix": code[:300], "error": err[:500], "signature": sig})

            payload = {"passed": False, "error": err[:500], "signature": sig, "hash": h}
            tail = self.error_signatures[-STALL_LIMIT:]
            if len(tail) == STALL_LIMIT and len(set(tail)) == 1:
                payload["stop"] = True
                payload["reason"] = "stalled"
                self.stop_reason = "stalled"
            return json.dumps(payload)

        self.test_fail_count = 0
        self.passed = True
        self.stop_reason = "passed"
        return json.dumps({"passed": True, "hash": h})

    def _handler_finalize(self) -> str:
        return "__FINALIZE__"

    def run(self) -> tuple:
        """Set up messages and run the agent loop. Returns (steps, tokens, messages, api_log)."""
        self.api_log = ApiCallLog()

        handlers = {
            "generate_fix": self._handler_generate_fix,
            "run_test": self._handler_run_test,
            "finalize": self._handler_finalize,
        }

        user_prompt = (
            f"### Buggy code\n```python\n{self.entry_data['buggy_solution']}\n```\n\n"
            f"### Signature\n{self.entry_data['signature']}\n\n"
            f"### Instruction\n{self.entry_data.get('instruction', '')}"
        )
        system_content = SYSTEM_PROMPT
        if self.lessons:
            system_content += (
                "\n### Lessons from previous entries (hints only; verify before trusting)\n"
                + self.lessons + "\n"
            )
        messages = [
            {"role": "system", "content": system_content},
            {"role": "user", "content": user_prompt},
        ]

        steps, _ = agent_loop(messages, self.api_log, self.client, handlers, model_name=self.model_name)
        if self.stop_reason is None:
            spent = sum((c.get("usage") or {}).get("total_tokens", 0) or 0 for c in self.api_log.calls)
            if self.passed:
                self.stop_reason = "passed"
            elif spent > PER_ENTRY_TOKEN_BUDGET:
                self.stop_reason = "budget"
            else:
                self.stop_reason = "max_steps"

        self._reflect()
        # Token counting: agent_loop returns 0 for tokens (deferred).
        # Full tally (router + fixer calls) computed from api_log below.
        tokens = sum((c.get("usage") or {}).get("total_tokens", 0) or 0 for c in self.api_log.calls)

        return steps, tokens, messages, self.api_log

    def _reflect(self) -> None:
        """Reflexion (R4): turn the finished episode into one stored lesson.

        Runs after every entry, pass or fail. Cost is one extra LLM call whose
        tokens are recorded with record_sub(), because the assignment requires
        every LLM call to be counted. A broken reply never fails the entry:
        the raw text is stored instead (fail-open on the *learning* path, while
        the *decision* path stays untouched by design, cf. INV-007).
        """
        if self.client is None:
            return                              # offline unit tests

        last_error = self.failures[-1]["error"][:300] if self.failures else "none"
        reasoning = "\n".join(
            f"- attempt {t['attempt']}: {str(t['analysis'])[:120]}" for t in self.thought_stream[:3]
        ) or "- (no reasoning captured)"
        prompt = (
            f"Entry: {self.task_id} ({self.entry_data.get('entry_point', '')})\n"
            f"Instruction: {str(self.entry_data.get('instruction', ''))[:200]}\n"
            f"Outcome: {'PASSED' if self.passed else 'FAILED'}\n"
            f"Stop reason: {self.stop_reason}\n"
            f"Attempts: {self.fix_attempts}\n"
            f"Last error:\n{last_error}\n"
            f"Reasoning per attempt:\n{reasoning}"
        )

        record = {
            "task_id": self.task_id,
            "entry_point": self.entry_data.get("entry_point", ""),
            "bug_type": self.entry_data.get("bug_type", ""),
            "failure_symptoms": self.entry_data.get("failure_symptoms", ""),
            "instruction": str(self.entry_data.get("instruction", ""))[:300],
            "passed": self.passed,
            "stop_reason": self.stop_reason,
            "attempts": self.fix_attempts,
            "timestamp": datetime.now().isoformat(timespec="seconds"),
        }

        try:
            t0 = time.time()
            response = retry_with_backoff(
                lambda: self.client.chat.completions.create(
                    model=self.model_name,
                    messages=[
                        {"role": "system", "content": REFLECT_SYSTEM_PROMPT},
                        {"role": "user", "content": prompt},
                    ],
                    temperature=0.0,
                    max_tokens=250,
                    extra_body={"reasoning_effort": "none"},
                ),
                label=f"reflect {self.task_id}",
            )
            self.api_log.record_sub("reflect", response, time.time() - t0)
            text = (response.choices[0].message.content or "").strip()
            parsed = extract_json_object(text)
            if parsed:
                record.update({
                    "root_cause": str(parsed.get("root_cause", ""))[:300],
                    "misleading": str(parsed.get("misleading", ""))[:300],
                    "better_strategy": str(parsed.get("better_strategy", ""))[:300],
                    "tags": [str(t)[:30] for t in (parsed.get("tags") or [])][:6],
                    "parse": "ok",
                })
            else:
                record.update({"root_cause": text[:300], "misleading": "",
                               "better_strategy": "", "tags": [], "parse": "fallback"})
        except Exception as exc:                # never fail the entry for a reflection
            record.update({"root_cause": "", "misleading": "", "better_strategy": "",
                           "tags": [], "parse": "error", "error": str(exc)[:200]})

        store_reflection(record)



# ---------------------------------------------------------------------------
# Benchmark Results
# ---------------------------------------------------------------------------

class BenchmarkResults:
    RESULTS_DIR = Path(__file__).parent / "results"

    def __init__(self):
        self.RESULTS_DIR.mkdir(exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.path = self.RESULTS_DIR / f"benchmark_{ts}.md"
        self.json_path = self.RESULTS_DIR / f"benchmark_{ts}.json"

    def save(self, results: list[dict], wall_seconds: float = 0.0, metadata: dict = None):
        total = len(results)
        passed = sum(1 for r in results if r["status"] == "pass")
        failed = sum(1 for r in results if r["status"] == "fail")
        errors = sum(1 for r in results if r["status"] == "error")
        total_tokens = sum(r.get("tokens", 0) for r in results)
        total_steps = sum(r.get("steps", 0) for r in results)
        total_time = sum(r.get("duration_s", 0) for r in results)

        lines = [
            f"# Benchmark Results — {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            "",
            "| Metric | Value |",
            "|--------|-------|",
            f"| Total entries | {total} |",
            f"| Passed | {passed} |",
            f"| Failed | {failed} |",
            f"| Errors | {errors} |",
        ]
        if total > 0:
            lines.append(f"| Pass rate | {passed / total * 100:.1f}% |")
        lines += [
            f"| Total tokens | {total_tokens:,} |",
            f"| Total steps | {total_steps} |",
            f"| Wall clock | {wall_seconds:.1f}s |",
            f"| Entry sum | {total_time:.1f}s |",
        ]
        if total > 0:
            lines += [
                f"| Avg tokens/entry | {total_tokens // total:,} |",
                f"| Avg steps/entry | {total_steps / total:.1f} |",
                f"| Avg time/entry | {total_time / total:.1f}s |",
            ]

        lines += [
            "", "## Per-entry Results", "",
            "| Entry | Status | Steps | Tokens | Time (s) |",
            "|-------|--------|-------|--------|----------|",
        ]
        for r in results:
            lines.append(
                f"| {r['task_id']} | {r['status']} | {r.get('steps', '-')} | "
                f"{r.get('tokens', '-')} | {r.get('duration_s', '-')} |"
            )

        if metadata:
            meta_lines = ["## Metadata\n"]
            for k, v in sorted(metadata.items()):
                meta_lines.append(f"- **{k}**: {v}\n")
            meta_lines.append("\n")
            lines = meta_lines + lines
        output = "\n".join(lines)
        self.path.write_text(output)
        # Also write machine-parseable JSON
        json_output = {
            "metadata": metadata or {},
            "summary": {
                "total": total, "passed": passed, "failed": failed, "errors": errors,
                "total_tokens": total_tokens, "total_steps": total_steps,
                "wall_seconds": wall_seconds, "entry_sum_seconds": total_time,
            },
            "entries": results,
        }
        self.json_path.write_text(json.dumps(json_output, indent=2))
        print(f"\n  Results saved: {self.path}")

        print("\n" + "=" * 60)
        print("  BENCHMARK SUMMARY")
        print("=" * 60)
        print(f"  Entries: {total}  |  Pass: {passed}  |  Fail: {failed}  |  Error: {errors}")
        if total > 0:
            print(f"  Pass rate: {passed / total * 100:.1f}%")
        print(f"  Tokens: {total_tokens:,}  |  Steps: {total_steps}  |  Wall: {wall_seconds:.1f}s  |  EntrySum: {total_time:.1f}s")
        if total > 0:
            print(f"  Avg/entry: ~{total_tokens // total:,} tok  |  {total_steps / total:.1f} steps  |  {total_time / total:.1f}s")
        print("=" * 60)

        # Print teacher's code comparison table for student reference
        COL = 11
        agent_tok  = f"{total_tokens:>{COL},}"
        agent_avg  = f"{total_tokens // total:>{COL},}" if total else "???".rjust(COL)
        agent_wall = f"{wall_seconds:.1f}s".rjust(COL)
        agent_time = f"{total_time / total:.1f}s".rjust(COL) if total else "???".rjust(COL)
        agent_ret  = f"{sum(1 for r in results if r.get('steps', 0) > 3)}".rjust(COL)

        TCOL = 17
        teach_tok  = "287,196".rjust(TCOL)
        teach_avg  = "1,740".rjust(TCOL)
        teach_wall = "57.0s".rjust(TCOL)
        teach_time = "3.2s".rjust(TCOL)
        teach_ret  = "15".rjust(TCOL)

        print("\n  Your baseline vs teacher's code (164 entries, 164 workers):")
        print("  ┌────────────────────┬─────────────┬───────────────────┐")
        print("  │ Metric             │ Your agent  │ Teacher's code    │")
        print("  ├────────────────────┼─────────────┼───────────────────┤")
        print(f"  │ Total tokens       │ {agent_tok} │ {teach_tok} │")
        print(f"  │ Avg tok/entry      │ {agent_avg} │ {teach_avg} │")
        print(f"  │ Wall clock         │ {agent_wall} │ {teach_wall} │")
        print(f"  │ Avg time/entry     │ {agent_time} │ {teach_time} │")
        print(f"  │ Retry entries      │ {agent_ret} │ {teach_ret} │")
        print("  └────────────────────┴─────────────┴───────────────────┘")
        print("\n  Close the gap: improve FIXER_SYSTEM_PROMPT, tune reasoning_effort,\n"
              "  add tool descriptions, and experiment with thinking modes.")
        print("=" * 60)
        return output


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="HumanEvalFix benchmark agent (skeleton to implement your assignment)",
    )
    parser.add_argument(
        "args", nargs="*",
        help="Number of entries (e.g. 5) or specific entry IDs (e.g. Python/0 Python/22)",
    )
    parser.add_argument(
        "--parallel", type=int, default=None,
        help="Max concurrent worker threads (default: number of entries)",
    )
    parsed = parser.parse_args()

    print(f"  Loading config...")
    config = Config()

    print(f"  Loading HumanEvalFix...")
    dataset = HumanEvalFix()

    raw_args = parsed.args
    if not raw_args:
        entries = dataset.get_first_n(1)
        print("  No args given. Default: 1 entry")
    elif len(raw_args) == 1 and raw_args[0].isdigit():
        n = int(raw_args[0])
        entries = dataset.get_first_n(n)
        print(f"  Args: count={n}")
    else:
        entries = dataset.get_by_ids(raw_args)
        print(f"  Args: {len(entries)} specific entries")

    if not entries:
        print("  No entries to process.")
        sys.exit(1)

    num_entries = len(entries)
    max_workers = max(1, parsed.parallel if parsed.parallel is not None else num_entries)
    print(f"  Running {num_entries} entries with max {max_workers} concurrent workers...")

    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(exist_ok=True)

    # Pre-allocate results list (preserve input order)
    all_results: list = [None] * num_entries
    results_lock = threading.Lock()
    print_lock = threading.Lock()

    processed = 0
    started = 0

    def worker(entry: dict, idx: int):
        """Process one entry in a worker thread."""
        nonlocal processed, started
        task_id = HumanEvalFix.entry_key(entry)

        client = OpenAI(
            base_url=config.base_url,
            api_key=config.api_key,
            timeout=60.0,
        )

        with print_lock:
            started += 1
            print(f"  [{started}/{num_entries}] {task_id}  ...", flush=True)

        t0 = time.time()
        try:
            agent = FixerAgent(entry, client, config.model_name)
            steps, tokens, msgs, api_log = agent.run()
            duration = round(time.time() - t0, 2)

            log_path = api_log.save(task_id, results_dir)

            # Determine pass/fail from last tool result
            passed = False
            test_output = ""
            for m in reversed(msgs):
                role = m.get("role") if isinstance(m, dict) else getattr(m, "role", None)
                content = m.get("content") if isinstance(m, dict) else (getattr(m, "content", None) or "")
                if role == "tool" and isinstance(content, str):
                    try:
                        parsed = json.loads(content)
                        if isinstance(parsed, dict) and "passed" in parsed:
                            passed = parsed["passed"]
                            test_output = parsed.get("output", "") or parsed.get("error", "")
                            break
                    except (json.JSONDecodeError, TypeError):
                        pass

            status = "pass" if passed else "fail"
            result = {
                "task_id": task_id,
                "entry_point": entry["entry_point"],
                "status": status,
                "steps": steps,
                "tokens": tokens,
                "duration_s": duration,
                "test_output": test_output,
                "api_log": str(log_path),
            }

            with results_lock:
                all_results[idx] = result

            with print_lock:
                processed += 1
                print(f"  [{processed}/{num_entries}] {task_id}  {status} "
                      f"({steps} steps, ~{tokens} tok, {duration}s)", flush=True)

        except Exception as e:
            duration = round(time.time() - t0, 2)
            result = {
                "task_id": task_id,
                "entry_point": entry.get("entry_point", ""),
                "status": "error",
                "error": str(e),
                "steps": 0,
                "tokens": 0,
                "duration_s": duration,
            }
            with results_lock:
                all_results[idx] = result
            with print_lock:
                processed += 1
                print(f"  [{processed}/{num_entries}] {task_id}  ERROR: {e}", flush=True)

    executor = ThreadPoolExecutor(max_workers=max_workers)
    futures = []
    wall_t0 = time.time()
    for i, entry in enumerate(entries):
        futures.append(executor.submit(worker, entry, i))
    executor.shutdown(wait=True)

    for i, fut in enumerate(futures):
        if all_results[i] is None:
            try:
                fut.result()
            except Exception as exc:
                with print_lock:
                    print(f"  [{processed}/{num_entries}] entry idx={i}  UNHANDLED: {exc}")
    wall_elapsed = time.time() - wall_t0

    # Verify all results collected
    missing = [i for i, r in enumerate(all_results) if r is None]
    if missing:
        print(f"\n  WARNING: {len(missing)}/{num_entries} entries produced no results (indices: {missing[:10]}{'...' if len(missing) > 10 else ''})")
        all_results = [r for r in all_results if r is not None]
        if not all_results:
            print("  ERROR: No results collected. Exiting.")
            sys.exit(1)

    bm = BenchmarkResults()
    metadata = {
        "model": config.model_name,
        "timestamp": datetime.now().isoformat(),
    }
    bm.save(all_results, wall_elapsed, metadata=metadata)


if __name__ == "__main__":
    main()
