#!/bin/bash
# All six models on rule_lang (English + Hindi), sectors (hidden rule) and steps_curve.
# Codex (GPT) and Claude run side by side; Claude runs at most 3 suite jobs at a time (one model at a time).
# Each job is resumable and retries API / usage-limit errors after a wait (scripts/run_suite.py).
# Prints "MODEL-DONE <tag>" when a model has finished all three suites.
cd "$(dirname "$0")/.."
export STICKLER_EFFORT=high
run() {  # tag agent model suite filter workers wait
  python3 scripts/run_suite.py --tag $1 --agent $2 --model $3 --suite $4 --filter "$5" --workers $6 --wait $7
}
SUITES=${SUITES:-"rule_lang sectors steps_curve"}   # e.g. SUITES="rule_lang steps_curve" scripts/run_all.sh
model() {  # tag agent model workers wait
  for s in $SUITES; do
    f=''; [ $s = rule_lang ] && f='^lang-(en|hi)-'
    run $1 $2 $3 $s "$f" $4 $5 &
  done
  wait
  echo "MODEL-DONE $1"
}
GROUPS=${GROUPS:-"astra sol claude"}               # which model groups to run
for g in $GROUPS; do
  case $g in
    astra) ( model gpt-astra codex gpt-6.2-astra 2 300 ) & ;;
    sol) ( model gpt-sol codex gpt-6.2-sol 2 300 ) & ;;
    claude) ( model fable claude claude-fable-5-2 2 1800
              model claude claude claude-opus-5-5 2 1800
              model sonnet claude sonnet 2 1800
              model haiku claude haiku 2 1800 ) & ;;
  esac
done
wait
echo ALL-DONE
