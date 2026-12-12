#!/usr/bin/env python3
"""Offline test suite for the Phase 2 agent — no network, no tokens.

Covers the paths that are expensive to trigger online:
   1. truncation recovery (finish_reason="length")
   2. prose-only reply nudged back to a tool call
   3. stalling guard
   4. oscillation guard
   5. attempt cap (R7)
   6. success path
   7. reflection parsing + fallback, and same-task exclusion in retrieval

Run:  ~/Documents/CS5351/.venv/bin/python logs/p2_offline_test.py
"""

import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEMO = HERE.parent / "demo.py"

os.environ.setdefault("REFLEXION_MEMORY", tempfile.mktemp(suffix="_offline.jsonl"))

spec = importlib.util.spec_from_file_location("demo_under_test", DEMO)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

PASS = FAIL = 0


def check(name, condition, detail=""):
    global PASS, FAIL
    if condition:
        PASS += 1
        print(f"  PASS  {name}")
    else:
        FAIL += 1
        print(f"  FAIL  {name}  {detail}")


# ---------------------------------------------------------------- fake OpenAI
class FakeFunction:
    def __init__(self, name, arguments):
        self.name = name
        self.arguments = arguments


class FakeToolCall:
    def __init__(self, tid, name, arguments):
        self.id = tid
        self.function = FakeFunction(name, arguments)


class FakeMessage:
    def __init__(self, content="", tool_calls=None):
        self.content = content
        self.reasoning_content = ""
        self.tool_calls = tool_calls


class FakeUsage:
    prompt_tokens = 100
    completion_tokens = 50
    total_tokens = 150
    completion_tokens_details = None


class FakeResponse:
    def __init__(self, message, finish_reason):
        self.choices = [type("Choice", (), {"message": message,
                                            "finish_reason": finish_reason})()]
        self.usage = FakeUsage()


class FakeCompletions:
    def __init__(self, queue):
        self.queue = list(queue)
        self.seen = []

    def create(self, **kwargs):
        self.seen.append(kwargs)
        if not self.queue:
            raise RuntimeError("fake client ran out of queued responses")
        return self.queue.pop(0)


class FakeClient:
    def __init__(self, queue):
        self.chat = type("Chat", (), {})()
        self.chat.completions = FakeCompletions(queue)


# ---------------------------------------------------------------- fixtures
entry = json.loads((HERE.parent / "HumanEvalFix" / "Python_0.json").read_text())
fake_entry = {
    "task_id": "Fake/0", "entry_point": "foo", "signature": "foo()",
    "buggy_solution": "def foo():\n    return 0\n", "test": "assert foo() == 1",
    "instruction": "", "import": "",
}


def new_agent(e=entry, client=None):
    return m.FixerAgent(e, client, "fake-model")


# ---------------------------------------------------------------- 1. truncation
print("\n[1] truncation recovery (finish_reason=length)")
truncated = FakeResponse(
    FakeMessage("", [FakeToolCall("call_1", "generate_fix", '{"analysis": "cut off mid')]),
    "length")
good = FakeResponse(
    FakeMessage("", [FakeToolCall("call_2", "generate_fix",
                                  json.dumps({"analysis": "short", "code": "def foo():\n    return 1\n"}))]),
    "tool_calls")
client = FakeClient([truncated, good])
messages = [{"role": "system", "content": "sys"}, {"role": "user", "content": "task"}]
log = m.ApiCallLog()
steps, _ = m.agent_loop(messages, log, client, {"generate_fix": lambda **kw: json.dumps({"passed": True})},
                        model_name="fake")
check("loop continued instead of aborting", steps == 2, f"steps={steps}")
def is_msg(x, **kw):
    return isinstance(x, dict) and all(x.get(k) == v for k, v in kw.items())

check("partial tool call got a tool reply",
      any(is_msg(msg, role="tool", tool_call_id="call_1") for msg in messages))
check("a nudge was appended",
      any(is_msg(msg, role="user") and "cut off" in str(msg.get("content")) for msg in messages))

# ---------------------------------------------------------------- 2. prose reply
print("\n[2] prose-only reply gets one nudge")
prose = FakeResponse(FakeMessage("I think the bug is in the loop.", None), "stop")
client = FakeClient([prose, good])
messages = [{"role": "system", "content": "sys"}, {"role": "user", "content": "task"}]
steps, _ = m.agent_loop(messages, m.ApiCallLog(), client,
                        {"generate_fix": lambda **kw: json.dumps({"passed": True})}, model_name="fake")
check("nudged once and finished", steps == 2, f"steps={steps}")

# ---------------------------------------------------------------- 3/4/5. guards
print("\n[3] stalling guard")
fa = new_agent()
stops = []
for i in range(1, 4):
    r = json.loads(fa._handler_generate_fix(analysis=f"try {i}",
                                            code=entry["buggy_solution"] + f"\n# v{i}"))
    stops.append((r.get("stop"), r.get("reason")))
check("fires on the third identical signature", stops[-1] == (True, "stalled"), str(stops))
check("stop_reason recorded", fa.stop_reason == "stalled")

print("\n[4] oscillation guard")
fa = new_agent()
res = [json.loads(fa._handler_generate_fix(analysis=f"try {i}", code=entry["buggy_solution"]))
       for i in range(1, 4)]
check("second attempt is flagged as repeat", res[1].get("repeat") is True)
check("third attempt stops", res[2].get("stop") is True and res[2].get("reason") == "oscillation")
check("harness not re-run on identical code", fa.hash_counts[next(iter(fa.seen_hashes))] == 3)

print("\n[5] attempt cap (R7)")
fa = new_agent()
fa.fix_attempts = m.MAX_FIX_ATTEMPTS
r = json.loads(fa._handler_generate_fix(analysis="11th", code="def has_close_elements(*a, **k): pass"))
check("stops past the cap", r.get("stop") is True and r.get("reason") == "max_attempts")

# ---------------------------------------------------------------- 6. success
print("\n[6] success path")
fa = new_agent(fake_entry)
r = json.loads(fa._handler_generate_fix(analysis="return 1", code="def foo():\n    return 1\n"))
check("passes", r.get("passed") is True)
check("stop_reason=passed", fa.stop_reason == "passed")

# ---------------------------------------------------------------- 7. reflection
print("\n[7] reflection + retrieval")
GOOD = ('{"root_cause": "compared each element with itself", "misleading": "looks like a nested '
        'comparison", "better_strategy": "track the smallest difference", "tags": ["off-by-one"]}')
fa = new_agent(entry, FakeClient([FakeResponse(FakeMessage(GOOD), "stop")]))
fa.api_log = m.ApiCallLog()
fa.passed, fa.stop_reason, fa.fix_attempts = True, "passed", 1
fa.thought_stream = [{"attempt": 1, "analysis": "boundary check reversed"}]
fa._reflect()
records = [json.loads(l) for l in open(m.REFLEXION_MEMORY, encoding="utf-8")]
check("record written", len(records) == 1)
check("json parsed", records[0].get("parse") == "ok" and records[0].get("tags") == ["off-by-one"])
check("reflection tokens counted", sum((c.get("usage") or {}).get("total_tokens", 0)
                                       for c in fa.api_log.calls) == 150)
check("same task id excluded from retrieval", m.retrieve(entry) == "")

other = dict(entry, task_id="Python/999")
check("another task can retrieve it", "compared each element" in m.retrieve(other))

fa2 = new_agent(other, FakeClient([FakeResponse(FakeMessage("not json at all"), "stop")]))
fa2.api_log = m.ApiCallLog()
fa2.passed, fa2.stop_reason, fa2.fix_attempts = False, "stalled", 3
fa2.failures = [{"error": "Traceback ... AssertionError"}]
fa2._reflect()
records = [json.loads(l) for l in open(m.REFLEXION_MEMORY, encoding="utf-8")]
check("bad json falls back without raising", records[-1].get("parse") == "fallback")

# ---------------------------------------------------------------- summary
print(f"\n{'=' * 46}\n  {PASS} passed, {FAIL} failed\n{'=' * 46}")
sys.exit(1 if FAIL else 0)
