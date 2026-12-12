#!/usr/bin/env python3
"""P2 final patch (B6c) — slimming + truncation recovery.

Six changes, two goals:

  pass  : recover from `finish_reason == "length"` instead of silently aborting
  tokens: stop shipping text the model does not need

  1. SYSTEM_PROMPT rewritten  ~640 -> ~430 chars, plus "analysis <= 2 sentences"
  2. lessons top-3 -> top-2
  3. error slice 800 -> 500 chars
  4. router max_tokens 900 -> 1100
  5. agent_loop: nudge on truncation / on prose-only replies (bounded, no loop)
  6. reflection prompt trimmed (6x200 -> 3x120 reasoning lines, error 600 -> 300)

Usage:
    python3 logs/p2_final_apply.py            # dry run
    python3 logs/p2_final_apply.py --apply    # back up demo.py, then apply
    python3 logs/p2_final_apply.py --revert   # restore the backup
"""

import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEMO = HERE.parent / "demo.py"
BACKUP = HERE.parent / "demo_p2_b6c_前.py"

NEW_SYSTEM_PROMPT = '''SYSTEM_PROMPT = (
    "Repair one Python function against a fixed test suite.\\n"
    "Reply with the generate_fix tool only: analysis in at most two sentences, then the complete "
    "corrected function (def line plus any imports it needs). Minimal change; no refactor, no comments.\\n"
    "Quote the error you are fixing and never resubmit identical code. If the same error repeats, "
    "change strategy. Use finalize only when out of ideas.\\n"
)
'''

NEW_CONSTANTS = '''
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
'''


def replace_between(text, start, end, new):
    assert text.count(start) == 1, f"start marker not unique: {start[:60]!r}"
    assert text.count(end) == 1, f"end marker not unique: {end[:60]!r}"
    i, j = text.index(start), text.index(end)
    assert i < j, "markers out of order"
    return text[:i] + new + text[j:]


def build(text):
    before = len(text)

    # 1) shorter system prompt
    text = replace_between(
        text, "\nSYSTEM_PROMPT = (", "\n\nRETRY_MAX = 3",
        "\n" + NEW_SYSTEM_PROMPT)

    # 2) two lessons instead of three
    old = "self.lessons = retrieve(entry, k=3)"
    assert text.count(old) == 1
    text = text.replace(old, "self.lessons = retrieve(entry, k=2)", 1)

    # 3) shorter error slice
    assert text.count("[:800]") == 2, text.count("[:800]")
    text = text.replace("[:800]", "[:500]")

    # 4) more room for the code inside one reply
    assert text.count("max_tokens=900,") == 1
    text = text.replace("max_tokens=900,", "max_tokens=1100,", 1)

    # 5) recovery constants + loop handling
    old_c = "ROUTER_EFFORT = os.environ.get(\"ROUTER_EFFORT\", \"low\")\n"
    assert text.count(old_c) == 1
    text = text.replace(old_c, old_c + NEW_CONSTANTS, 1)

    old_loop = """        steps += 1
        if steps > max_steps:"""
    assert text.count(old_loop) == 1
    text = text.replace(old_loop, """        steps += 1
        if steps > max_steps:""", 1)

    old_counters = "def agent_loop(messages: list, api_log: ApiCallLog, client, handlers: dict, model_name: str, max_steps: int = 10) -> tuple[int, int]:\n    steps = 0\n"
    assert text.count(old_counters) == 1
    text = text.replace(old_counters,
        "def agent_loop(messages: list, api_log: ApiCallLog, client, handlers: dict, model_name: str, max_steps: int = 10) -> tuple[int, int]:\n"
        "    steps = 0\n"
        "    truncation_nudges = 0\n"
        "    prose_nudges = 0\n", 1)

    old_exit = """            has_tc = msg.tool_calls is not None and len(msg.tool_calls) > 0
            if not has_tc or choice.finish_reason != "tool_calls":
                return steps, 0
"""
    assert text.count(old_exit) == 1
    new_exit = '''            has_tc = msg.tool_calls is not None and len(msg.tool_calls) > 0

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
'''
    text = text.replace(old_exit, new_exit, 1)

    # 6) cheaper reflection prompt
    assert text.count("str(self.entry_data.get('instruction', ''))[:300]") == 1
    text = text.replace("str(self.entry_data.get('instruction', ''))[:300]",
                        "str(self.entry_data.get('instruction', ''))[:200]", 1)
    assert text.count('self.failures[-1]["error"][:600]') == 1
    text = text.replace('self.failures[-1]["error"][:600]',
                        'self.failures[-1]["error"][:300]', 1)
    assert text.count("for t in self.thought_stream[:6]") == 1
    text = text.replace("for t in self.thought_stream[:6]",
                        "for t in self.thought_stream[:3]", 1)
    assert text.count("str(t['analysis'])[:200]") == 1
    text = text.replace("str(t['analysis'])[:200]", "str(t['analysis'])[:120]", 1)
    assert text.count("max_tokens=300,") == 1
    text = text.replace("max_tokens=300,", "max_tokens=250,", 1)

    return text, before, len(text)


def main():
    if "--revert" in sys.argv:
        assert BACKUP.exists(), f"no backup: {BACKUP}"
        shutil.copy(BACKUP, DEMO)
        print(f"reverted {DEMO.name} from {BACKUP.name}")
        return

    original = DEMO.read_text(encoding="utf-8")
    patched, before, after = build(original)
    compile(patched, str(DEMO), "exec")

    print(f"dry run OK: {before} -> {after} chars")
    for line in (
        "  1. SYSTEM_PROMPT rewritten (~45% shorter, 'analysis <= 2 sentences')",
        "  2. lessons: k=3 -> k=2",
        "  3. error slice: 800 -> 500",
        "  4. router max_tokens: 900 -> 1100",
        "  5. agent_loop: truncation / prose nudges (bounded)",
        "  6. reflection prompt trimmed, max_tokens 300 -> 250",
    ):
        print(line)

    if "--apply" in sys.argv:
        if not BACKUP.exists():
            shutil.copy(DEMO, BACKUP)
            print(f"backup written: {BACKUP.name}")
        DEMO.write_text(patched, encoding="utf-8")
        print(f"applied to {DEMO}")
    else:
        print("nothing written (pass --apply to write)")


if __name__ == "__main__":
    main()
