# Stickler report: codex:gpt-6.2-astra

Solved 7/12 (58%).

### By depth

| depth | n | solved | pass@1 | mean cell acc |
| --- | --- | --- | --- | --- |
| k01 | 4 | 100% | 100% | 1.00 |
| k03 | 4 | 75% | 75% | 0.98 |
| k08 | 4 | 0% | 0% | 0.84 |

### By size

| size | n | solved | pass@1 | mean cell acc |
| --- | --- | --- | --- | --- |
| m | 12 | 58% | 58% | 0.94 |

### Every task

| id | solved | cell acc | rule |
| --- | --- | --- | --- |
| curve-k01-m/0 | yes | 1.00 | one step of a Life-like automaton: empty cell with [1, 6] live neighbours is born, live cell with [1, 3] survives (8 neighbours) |
| curve-k01-m/1 | yes | 1.00 | one step of a Life-like automaton: empty cell with [1, 2, 8] live neighbours is born, live cell with [1, 4] survives (8 neighbours) |
| curve-k01-m/2 | yes | 1.00 | one step of a Life-like automaton: empty cell with [1] live neighbours is born, live cell with [2, 3, 6] survives (8 neighbours) |
| curve-k01-m/3 | yes | 1.00 | one step of a Life-like automaton: empty cell with [1, 4, 8] live neighbours is born, live cell with [2, 5, 7] survives (8 neighbours) |
| curve-k03-m/0 | yes | 1.00 | one step of a Life-like automaton: empty cell with [1, 6] live neighbours is born, live cell with [1, 3] survives (8 neighbours) (applied 3 times) |
| curve-k03-m/1 | no | 0.93 | one step of a Life-like automaton: empty cell with [1, 2, 8] live neighbours is born, live cell with [1, 4] survives (8 neighbours) (applied 3 times) |
| curve-k03-m/2 | yes | 1.00 | one step of a Life-like automaton: empty cell with [1] live neighbours is born, live cell with [2, 3, 6] survives (8 neighbours) (applied 3 times) |
| curve-k03-m/3 | yes | 1.00 | one step of a Life-like automaton: empty cell with [1, 4, 8] live neighbours is born, live cell with [2, 5, 7] survives (8 neighbours) (applied 3 times) |
| curve-k08-m/0 | no | 0.92 | one step of a Life-like automaton: empty cell with [1, 6] live neighbours is born, live cell with [1, 3] survives (8 neighbours) (applied 8 times) |
| curve-k08-m/1 | no | 0.94 | one step of a Life-like automaton: empty cell with [1, 2, 8] live neighbours is born, live cell with [1, 4] survives (8 neighbours) (applied 8 times) |
| curve-k08-m/2 | no | 0.93 | one step of a Life-like automaton: empty cell with [1] live neighbours is born, live cell with [2, 3, 6] survives (8 neighbours) (applied 8 times) |
| curve-k08-m/3 | no | 0.59 | one step of a Life-like automaton: empty cell with [1, 4, 8] live neighbours is born, live cell with [2, 5, 7] survives (8 neighbours) (applied 8 times) |
