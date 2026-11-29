#!/bin/bash
# Run the other five models on the breadth_hard suite (48 puzzles). Sol via Codex; Claude models via the Claude CLI,
# the big two first, then Sonnet and Haiku, so the Claude usage limit is hit less.
cd "$(dirname "$0")/.."
python3 -m stickler bench --agent codex --model gpt-6.2-sol --suite breadth_hard --workers 4 --out results/gpt-sol-breadth_hard &
python3 -m stickler bench --agent claude --model claude-fable-5-2 --suite breadth_hard --workers 3 --out results/fable-breadth_hard &
python3 -m stickler bench --agent claude --model claude-opus-5-5 --suite breadth_hard --workers 3 --out results/claude-breadth_hard
wait
python3 -m stickler bench --agent claude --model sonnet --suite breadth_hard --workers 3 --out results/sonnet-breadth_hard &
python3 -m stickler bench --agent claude --model haiku --suite breadth_hard --workers 3 --out results/haiku-breadth_hard
wait
echo ALL-DONE
