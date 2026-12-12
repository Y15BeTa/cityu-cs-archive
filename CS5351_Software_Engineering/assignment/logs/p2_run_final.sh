#!/bin/zsh
# Final Phase 2 measurement — run this when you are back on the network.
# Usage:  ~/Documents/CS5351/assignment/logs/p2_run_final.sh
set -e

cd ~/Documents/CS5351/assignment
PY=~/Documents/CS5351/.venv/bin/python

# --- preflight -------------------------------------------------------------
[[ -n "$(security find-generic-password -a cityucs -s cityucs-llm-key -w 2>/dev/null)" ]] \
  || { echo "keychain entry missing: cityucs / cityucs-llm-key"; exit 1; }
grep -q "TRUNCATION_NUDGE" demo.py || { echo "patch not applied; run logs/p2_final_apply.py --apply"; exit 1; }
grep -q "max_tokens=1100" demo.py || { echo "patch not applied (max_tokens)"; exit 1; }

export CITYUCS_LLM_BASE_URL="https://llm.cs.cityu.edu.hk/v1"
export CITYUCS_LLM_API_KEY="$(security find-generic-password -a cityucs -s cityucs-llm-key -w)"
export ROUTER_EFFORT=none

# --- cold run --------------------------------------------------------------
echo "=== B6c COLD FULL $(date +%H:%M:%S) ==="
rm -f reflexion_memory.jsonl
$PY demo.py 164 --parallel 3 2>&1 | tee logs/P2_B6c_cold_1029.txt | tail -22
cp reflexion_memory.jsonl logs/reflexion_memory_b6c_cold.jsonl

# --- warm run --------------------------------------------------------------
echo "=== B6c WARM FULL $(date +%H:%M:%S) ==="
$PY demo.py 164 --parallel 3 2>&1 | tee logs/P2_B6c_warm_1029.txt | tail -22
cp reflexion_memory.jsonl logs/reflexion_memory_b6c_warm.jsonl

# --- archive the result files ---------------------------------------------
LATEST=$(ls -t results/benchmark_*.json | head -2)
for f in ${(f)LATEST}; do cp "$f" logs/; cp "${f%.json}.md" logs/ 2>/dev/null || true; done

echo "=== DONE $(date +%H:%M:%S) ==="
echo "cold:"; grep -E "Pass rate|Tokens:|Avg/entry" logs/P2_B6c_cold_1029.txt | tail -3
echo "warm:"; grep -E "Pass rate|Tokens:|Avg/entry" logs/P2_B6c_warm_1029.txt | tail -3
