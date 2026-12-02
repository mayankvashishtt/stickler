# Datasheet: Stickler

Following "Datasheets for Datasets" (Gebru et al., 2021). Covers the puzzle sets and model answers used in the
paper "Close but Wrong: Near-Miss Answers Hide Wrong Rules in Frontier Language Models on Fresh Grid Puzzles".

## Motivation

- **Why was it made?** To tell apart two ways a model can fail a reasoning puzzle: finding the wrong rule, or
  finding the right rule and slipping while applying it. Fixed public test sets can leak into training data, so
  the puzzles are generated fresh from seeds.
- **Who made it?** Mayank Vashishtt, independent researcher. No external funding.

## Composition

- **What is in it?** Grid puzzles. Each has four input/output example grids made by one hidden rule, a test input
  and the correct test output. Grids are matrices of digits 0-9 (0 = empty, 1-9 = colours), 11x11 to 30x30.
- **How many?** Main board: 73 puzzles (`data/stickler-74.jsonl` holds the 74 published before `d2m/10` was found
  ambiguous; the paper drops it). Further suites: hard board 24, breadth hard 48, many steps 12, fix the slip 22,
  tables 24, trap v2 144 (trap 48, far 48, Conway 24, trap with warning 24). Any number more can be generated.
- **Labels.** The correct output comes from the rule engine, not from people. Failure labels ("right rule,
  slipped" / "wrong rule" / "no rule stated") for 119 main-board failures come from two language models
  (`results/labels/`).
- **Model answers.** Every prompt, reply, parsed grid and score for six models: `results/<model>-<suite>/results.jsonl`.
- **Personal or sensitive data?** None. Puzzles are synthetic. Model replies contain only puzzle reasoning.
- **Known errors.** The fairness filter only rules out alternative rules inside the generator's library. Three
  puzzles were found ambiguous by hand (`d2l/17`, `d2m/13`, `d2m/10`) and are excluded. Others may exist.

## Collection

- **How was it made?** `stickler/gen.py` (chain rules), `stickler/hard.py` (Life, count, colour by size, trap),
  `stickler/hardfam.py`, `stickler/tables.py`. Each puzzle is a pure function of its seed and settings.
- **Checks.** An oracle that knows the rule solves 180/180 validation puzzles; copying the input solves 0/180.
  Unit tests: `python3 -m unittest discover -s tests -t .`
- **Model runs.** Claude models through the Claude Code CLI, GPT models through the Codex CLI, all tools off, one
  attempt, 15-minute limit. Main board 14-20 Nov 2026; trap v2 30 Nov-1 Dec 2026.

## Uses

- **Intended:** evaluating reasoning in language models; studying failure types; as an RL environment
  (`stickler/episode.py`, reward for exact and partial answers).
- **Not intended:** claims about general intelligence from one score. Results show behaviour on these puzzle
  families only.
- **Risk of overfitting:** training on the published seeds would inflate scores. Report results on fresh seeds
  when in doubt.

## Distribution and maintenance

- **Where:** https://github.com/mayankvashishtt/stickler, MIT licence.
- **Version used in the paper:** git tag `paper-v1`.
- **Contact:** mayankvashishtt@gmail.com. Corrections (for example a newly found ambiguous puzzle) go in the
  repository's issues and are listed in the README with the date.
