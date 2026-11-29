#!/bin/bash
# Small GPT-6.2-Astra pilot (Codex CLI, tools off, high effort) on the three new suites.
cd "$(dirname "$0")/.."
export STICKLER_EFFORT=high
python3 -m stickler bench --agent codex --model gpt-6.2-astra --suite steps_curve --workers 4 \
  --filter '^curve-k(01|03|08)-m/[0-3]$' --out results/gpt-astra-steps_curve-pilot &
python3 -m stickler bench --agent codex --model gpt-6.2-astra --suite rule_lang --workers 4 \
  --filter '^lang-(en|hi)-(life-xl/[01]|count-xl/0|sizecolor-xl/0|gravity-xl/[01])$' --out results/gpt-astra-rule_lang-pilot &
python3 -m stickler bench --agent codex --model gpt-6.2-astra --suite sectors --workers 4 \
  --filter '^sector-[a-z]+/[01]$' --out results/gpt-astra-sectors-pilot
wait
echo ALL-DONE
