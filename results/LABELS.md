# Stickler: why did the failures fail?

119 main-board failures with an answer. Two blind labellers (GPT-6.2-Astra, Sonnet 5.5) labelled 119. Agreement 115/119, Cohen's kappa 0.88. Counts below use only the failures both labellers agree on; disagreements go to a human (paper/SPOTCHECK.md).

| Model | Agreed | Right rule, slipped | Wrong rule | No rule stated | Disagreed |
| --- | --- | --- | --- | --- | --- |
| GPT-6.2-Astra | 5 | 1 | 4 | 0 | 0 |
| Fable 5.2 | 14 | 0 | 14 | 0 | 0 |
| Opus 5.5 | 21 | 1 | 20 | 0 | 1 |
| GPT-6.2-Sol | 19 | 5 | 14 | 0 | 0 |
| Sonnet 5.5 | 37 | 7 | 29 | 1 | 3 |
| Haiku 5.5 | 19 | 2 | 17 | 0 | 0 |
