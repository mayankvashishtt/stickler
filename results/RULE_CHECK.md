# Does the stated rule explain the wrong squares?

99 failures in the Life, count-neighbours and colour-by-size families. A model's stated rule (as extracted by GPT-6.2-Astra) was applied with code to the test input.

- Extracted and applied: 90; unclear: 9; not yet run: 0
- Stated rule gives the TRUE answer on this test (the rule difference does not matter, so the failure is a slip): 31. By agreed label: {'RIGHT_RULE_SLIP': 15, 'WRONG_RULE': 15, 'disagree': 1}
- Stated rule gives a WRONG answer on this test: 59. By agreed label: {'WRONG_RULE': 59}
  - its output equals the model's grid exactly: 39
  - it explains at least half of the model's wrong squares: 54
  - wrong squares explained overall: 2745 of 3179 (86%)

## Every case

| Failure | Agreed label | Stated = truth | Stated = model grid | Wrong squares explained |
| --- | --- | --- | --- | --- |
| Fable 5.2|life-l/12 | WRONG_RULE | False | False | 405/411 |
| Fable 5.2|life-l/4 | WRONG_RULE | False | True | 2/2 |
| Fable 5.2|life-l/7 | WRONG_RULE | False | True | 8/8 |
| Fable 5.2|life-l/9 | WRONG_RULE | False | True | 34/34 |
| Fable 5.2|life-m/0 | WRONG_RULE | False | False | 47/57 |
| Fable 5.2|life-m/2 | WRONG_RULE | False | True | 1/1 |
| Fable 5.2|life-xl/11 | WRONG_RULE | False | True | 9/9 |
| Fable 5.2|life-xl/12 | WRONG_RULE | False | True | 8/8 |
| Fable 5.2|life-xl/5 | WRONG_RULE | False | True | 43/43 |
| Fable 5.2|life-xl/8 | WRONG_RULE | False | True | 6/6 |
| Fable 5.2|life-xl/9 | WRONG_RULE | False | True | 119/119 |
| Fable 5.2|sizecolor-m/2 | WRONG_RULE | False | True | 5/5 |
| GPT-6.2-Astra|count-l/3 | RIGHT_RULE_SLIP | True | False | 0/1 |
| GPT-6.2-Astra|life-l/12 | WRONG_RULE | True | False | 0/1 |
| GPT-6.2-Astra|life-m/1 | WRONG_RULE | False | True | 3/3 |
| GPT-6.2-Astra|life-xl/5 | WRONG_RULE | False | True | 1/1 |
| GPT-6.2-Sol|life-l/0 | WRONG_RULE | False | True | 16/16 |
| GPT-6.2-Sol|life-l/12 | WRONG_RULE | False | True | 18/18 |
| GPT-6.2-Sol|life-l/13 | RIGHT_RULE_SLIP | True | False | 0/2 |
| GPT-6.2-Sol|life-l/6 | WRONG_RULE | True | False | 0/1 |
| GPT-6.2-Sol|life-l/9 | WRONG_RULE | True | False | 0/4 |
| GPT-6.2-Sol|life-xl/11 | WRONG_RULE | True | False | 0/5 |
| GPT-6.2-Sol|life-xl/12 | WRONG_RULE | True | False | 0/2 |
| GPT-6.2-Sol|life-xl/4 | WRONG_RULE | True | False | 0/1 |
| GPT-6.2-Sol|life-xl/5 | WRONG_RULE | True | False | 0/10 |
| GPT-6.2-Sol|life-xl/6 | WRONG_RULE | False | False | 33/38 |
| GPT-6.2-Sol|life-xl/7 | WRONG_RULE | False | False | 51/54 |
| GPT-6.2-Sol|life-xl/8 | WRONG_RULE | False | False | 1/2 |
| GPT-6.2-Sol|life-xl/9 | WRONG_RULE | True | False | 0/6 |
| GPT-6.2-Sol|sizecolor-l/0 | RIGHT_RULE_SLIP | True | False | 0/2 |
| GPT-6.2-Sol|sizecolor-l/1 | RIGHT_RULE_SLIP | unclear: could not apply: invalid literal for int() with base 10: '4+ | | |
| GPT-6.2-Sol|sizecolor-l/2 | RIGHT_RULE_SLIP | True | False | 0/26 |
| GPT-6.2-Sol|sizecolor-m/1 | RIGHT_RULE_SLIP | True | False | 0/2 |
| Haiku 5.5|count-l/1 | RIGHT_RULE_SLIP | True | False | 0/3 |
| Haiku 5.5|count-l/2 | RIGHT_RULE_SLIP | True | False | 0/6 |
| Haiku 5.5|count-m/1 | WRONG_RULE | True | False | 0/1 |
| Haiku 5.5|life-l/1 | WRONG_RULE | unclear: The solver gave the unchanged input as a placeholder and did | | |
| Haiku 5.5|life-l/13 | WRONG_RULE | False | False | 72/263 |
| Haiku 5.5|life-l/2 | WRONG_RULE | True | False | 0/1 |
| Haiku 5.5|life-l/3 | WRONG_RULE | False | True | 5/5 |
| Haiku 5.5|life-m/0 | WRONG_RULE | unclear: The solver rejected the Life-like rule and copied the test i | | |
| Haiku 5.5|life-m/2 | WRONG_RULE | False | True | 1/1 |
| Haiku 5.5|life-xl/13 | WRONG_RULE | True | False | 0/2 |
| Haiku 5.5|life-xl/4 | WRONG_RULE | False | False | 0/144 |
| Haiku 5.5|life-xl/5 | WRONG_RULE | False | False | 43/52 |
| Haiku 5.5|life-xl/8 | WRONG_RULE | False | False | 6/9 |
| Opus 5.5|count-l/1 | RIGHT_RULE_SLIP | True | False | 0/4 |
| Opus 5.5|life-l/0 | WRONG_RULE | True | False | 0/2 |
| Opus 5.5|life-l/10 | WRONG_RULE | False | True | 8/8 |
| Opus 5.5|life-l/12 | WRONG_RULE | False | False | 2/6 |
| Opus 5.5|life-l/13 | disagree | True | False | 0/1 |
| Opus 5.5|life-l/3 | WRONG_RULE | True | False | 0/1 |
| Opus 5.5|life-l/4 | WRONG_RULE | False | True | 2/2 |
| Opus 5.5|life-l/7 | WRONG_RULE | False | True | 70/70 |
| Opus 5.5|life-l/8 | WRONG_RULE | False | True | 6/6 |
| Opus 5.5|life-l/9 | WRONG_RULE | False | False | 1/3 |
| Opus 5.5|life-m/0 | WRONG_RULE | False | True | 7/7 |
| Opus 5.5|life-m/1 | WRONG_RULE | False | True | 3/3 |
| Opus 5.5|life-m/2 | WRONG_RULE | False | True | 1/1 |
| Opus 5.5|life-xl/10 | WRONG_RULE | False | True | 22/22 |
| Opus 5.5|life-xl/11 | WRONG_RULE | False | True | 9/9 |
| Opus 5.5|life-xl/12 | WRONG_RULE | False | False | 254/254 |
| Opus 5.5|life-xl/5 | WRONG_RULE | False | True | 18/18 |
| Opus 5.5|life-xl/6 | WRONG_RULE | False | True | 29/29 |
| Opus 5.5|life-xl/7 | WRONG_RULE | True | False | 0/15 |
| Opus 5.5|life-xl/8 | WRONG_RULE | False | True | 6/6 |
| Opus 5.5|life-xl/9 | WRONG_RULE | False | True | 119/119 |
| Sonnet 5.5|count-l/1 | RIGHT_RULE_SLIP | True | False | 0/9 |
| Sonnet 5.5|count-l/2 | RIGHT_RULE_SLIP | True | False | 0/9 |
| Sonnet 5.5|count-l/3 | RIGHT_RULE_SLIP | True | False | 0/8 |
| Sonnet 5.5|count-m/0 | RIGHT_RULE_SLIP | True | False | 0/9 |
| Sonnet 5.5|count-m/1 | RIGHT_RULE_SLIP | True | False | 0/2 |
| Sonnet 5.5|count-m/2 | RIGHT_RULE_SLIP | True | False | 0/1 |
| Sonnet 5.5|count-m/3 | RIGHT_RULE_SLIP | True | False | 0/4 |
| Sonnet 5.5|life-l/0 | WRONG_RULE | False | True | 16/16 |
| Sonnet 5.5|life-l/1 | WRONG_RULE | False | False | 60/61 |
| Sonnet 5.5|life-l/10 | WRONG_RULE | False | True | 26/26 |
| Sonnet 5.5|life-l/11 | WRONG_RULE | unclear: The solver guessed a top-down scan for the test and computed | | |
| Sonnet 5.5|life-l/12 | WRONG_RULE | False | True | 2/2 |
| Sonnet 5.5|life-l/13 | disagree | unclear: The solver copied the input as a placeholder and did not sel | | |
| Sonnet 5.5|life-l/3 | WRONG_RULE | False | False | 2/3 |
| Sonnet 5.5|life-l/4 | WRONG_RULE | False | False | 128/159 |
| Sonnet 5.5|life-l/5 | WRONG_RULE | False | False | 12/17 |
| Sonnet 5.5|life-l/6 | NO_RULE_STATED | unclear: The solver rejected Conway’s rule and echoed the test input  | | |
| Sonnet 5.5|life-l/7 | WRONG_RULE | False | True | 65/65 |
| Sonnet 5.5|life-l/8 | WRONG_RULE | unclear: The solver copied the input as a placeholder and gave no bir | | |
| Sonnet 5.5|life-l/9 | WRONG_RULE | False | True | 174/174 |
| Sonnet 5.5|life-m/0 | WRONG_RULE | False | False | 7/11 |
| Sonnet 5.5|life-m/2 | WRONG_RULE | False | True | 1/1 |
| Sonnet 5.5|life-m/3 | WRONG_RULE | True | False | 0/81 |
| Sonnet 5.5|life-xl/10 | WRONG_RULE | False | True | 260/260 |
| Sonnet 5.5|life-xl/11 | WRONG_RULE | False | False | 9/10 |
| Sonnet 5.5|life-xl/12 | WRONG_RULE | False | False | 8/9 |
| Sonnet 5.5|life-xl/4 | WRONG_RULE | False | True | 1/1 |
| Sonnet 5.5|life-xl/5 | WRONG_RULE | unclear: The solver guessed a cyclic shift down two rows, which canno | | |
| Sonnet 5.5|life-xl/6 | WRONG_RULE | False | True | 225/225 |
| Sonnet 5.5|life-xl/7 | disagree | unclear: The solver copied the test grid as a placeholder and gave no | | |
| Sonnet 5.5|life-xl/8 | WRONG_RULE | False | False | 6/18 |
| Sonnet 5.5|life-xl/9 | WRONG_RULE | False | True | 249/249 |
