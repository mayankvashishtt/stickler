#!/bin/bash
# GPT-6.2-Astra (Codex CLI, tools off, high effort) on the hard versions of the three new suites:
# small slices of steps_curve and sectors, and the full rule_lang in English and Hindi (40 + 40).
# Tamil, Bengali and Marathi wait for a native-speaker review of the wording (REVIEW.md).
cd "$(dirname "$0")/.."
export STICKLER_EFFORT=high
python3 -m stickler bench --agent codex --model gpt-6.2-astra --suite steps_curve --workers 4 \
  --filter '^curve-k(01|03|08)-xxl/[0-3]$' --out results/gpt-astra-steps_curve-pilot &
python3 -m stickler bench --agent codex --model gpt-6.2-astra --suite sectors --workers 4 \
  --filter '^sector-[a-z]+/[01]$' --out results/gpt-astra-sectors-pilot &
python3 -m stickler bench --agent codex --model gpt-6.2-astra --suite rule_lang --workers 5 \
  --filter '^lang-(en|hi)-' --out results/gpt-astra-rule_lang-en-hi
wait
echo ALL-DONE
