#!/usr/bin/env python3
"""P2 slimming patch — prepared 2026-10-29, NOT applied by itself.

Three cuts to token cost, all behaviour-neutral in theory but they must be
re-verified against pass rate before the final run:

  1. SYSTEM_PROMPT   ~640 -> ~400 chars   (~60-70 tokens per router call)
  2. lessons top-3   -> top-2             (~40 tokens per entry when memory exists)
  3. error slice     800 -> 500 chars     (only affects entries that retry)

Usage:
    python3 logs/p2_slim_apply.py            # dry run: verify anchors, print savings
    python3 logs/p2_slim_apply.py --apply    # back up demo.py, then apply
    python3 logs/p2_slim_apply.py --revert   # restore the backup
"""

import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEMO = HERE.parent / "demo.py"
BACKUP = HERE.parent / "demo_p2_slim_前.py"

NEW_SYSTEM_PROMPT = '''SYSTEM_PROMPT = (
    "Repair one Python function against a fixed test suite.\\n"
    "Think first (analysis), then submit the whole corrected function (code), including its def "
    "line and any imports it needs. Minimal change; no refactor, no comments.\\n"
    "Quote the error you are fixing and never resubmit identical code. If the same error repeats, "
    "change strategy. Use finalize only when out of ideas.\\n"
)
'''


def replace_between(text, start, end, new):
    assert text.count(start) == 1, f"start marker not unique: {start[:50]!r}"
    assert text.count(end) == 1, f"end marker not unique: {end[:50]!r}"
    i, j = text.index(start), text.index(end)
    assert i < j, "markers out of order"
    return text[:i] + new + text[j:]


def build(text):
    before_len = len(text)

    # 1) shorter system prompt
    text = replace_between(
        text,
        "\nSYSTEM_PROMPT = (",           # leading \n so REFLECT_SYSTEM_PROMPT does not match
        "\n\n# --- Termination discipline",
        "\n" + NEW_SYSTEM_PROMPT,
    )

    # 2) two lessons instead of three
    old = "self.lessons = retrieve(entry, k=3)"
    assert text.count(old) == 1, "retrieve call not found exactly once"
    text = text.replace(old, "self.lessons = retrieve(entry, k=2)", 1)

    # 3) shorter error slice
    assert text.count("[:800]") == 2, f"expected 2 error slices, found {text.count('[:800]')}"
    text = text.replace("[:800]", "[:500]")

    return text, before_len, len(text)


def main():
    apply = "--apply" in sys.argv
    revert = "--revert" in sys.argv

    if revert:
        assert BACKUP.exists(), f"no backup to restore: {BACKUP}"
        shutil.copy(BACKUP, DEMO)
        print(f"reverted {DEMO.name} from {BACKUP.name}")
        return

    original = DEMO.read_text(encoding="utf-8")
    patched, before_len, after_len = build(original)

    compile(patched, str(DEMO), "exec")          # syntax check on the patched text
    print(f"dry run OK: {before_len} -> {after_len} chars in source")
    print("  system prompt: rewritten, ~45% shorter")
    print("  lessons: k=3 -> k=2")
    print("  error slice: 800 -> 500")

    if apply:
        if not BACKUP.exists():
            shutil.copy(DEMO, BACKUP)
            print(f"backup written: {BACKUP.name}")
        DEMO.write_text(patched, encoding="utf-8")
        print(f"applied to {DEMO}")
    else:
        print("nothing written (pass --apply to write)")


if __name__ == "__main__":
    main()
