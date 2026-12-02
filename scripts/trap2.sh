#!/bin/bash
# Trap v2 for every model. GPT-6.2-Astra starts at once (its run_all part is done); Sol waits for its run_all jobs;
# Claude runs alongside run_all at 2 workers (the paper needs trap2 first; run_suite retries usage-limit errors).
# The original 12 trap answers are reused (same puzzles), everything else is new. Resumable: run it again any time.
cd "$(dirname "$0")/.."
export STICKLER_EFFORT=high
mkdir -p logs
seed() {  # copy the old 12 trap answers once
  if [ ! -f results/$1-trap2/results.jsonl ] && [ -f results/$1-trap/results.jsonl ]; then
    mkdir -p results/$1-trap2 && cp results/$1-trap/results.jsonl results/$1-trap2/results.jsonl
  fi
}
run() {  # tag agent model wait
  seed $1
  python3 scripts/run_suite.py --tag $1 --agent $2 --model $3 --suite trap2 --workers 2 --wait $4 >> logs/trap2-$1.log 2>&1
}
( run gpt-astra codex gpt-6.2-astra 300
  while pgrep -f "tag gpt-sol --agent codex" >/dev/null; do sleep 300; done
  run gpt-sol codex gpt-6.2-sol 300 ) &
( run fable claude claude-fable-5-2 1800; run claude claude claude-opus-5-5 1800
  run sonnet claude sonnet 1800; run haiku claude haiku 1800 ) &
wait
python3 scripts/trap_report.py > logs/trap2-report.log 2>&1
echo TRAP2-DONE
