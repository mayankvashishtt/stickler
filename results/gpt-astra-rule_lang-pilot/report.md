# Stickler report: codex:gpt-6.2-astra

Solved 9/12 (75%).

### By depth

| depth | n | solved | pass@1 | mean cell acc |
| --- | --- | --- | --- | --- |
| en | 6 | 67% | 67% | 1.00 |
| hi | 6 | 83% | 83% | 1.00 |

### By size

| size | n | solved | pass@1 | mean cell acc |
| --- | --- | --- | --- | --- |
| xl | 12 | 75% | 75% | 1.00 |

### Every task

| id | solved | cell acc | rule |
| --- | --- | --- | --- |
| lang-en-count-xl/0 | no | 1.00 | each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->3, 2->7, 3->4, 4->1 |
| lang-en-gravity-xl/0 | yes | 1.00 | every coloured square falls down as far as it can; colour 6 stays where it is and blocks the others |
| lang-en-gravity-xl/1 | yes | 1.00 | every coloured square falls right as far as it can; colour 6 stays where it is and blocks the others |
| lang-en-life-xl/0 | yes | 1.00 | one step of a Life-like automaton: empty cell with [5, 6] live neighbours is born, live cell with [0, 2, 3, 5] survives (8 neighbours) |
| lang-en-life-xl/1 | no | 0.99 | one step of a Life-like automaton: empty cell with [2] live neighbours is born, live cell with [6, 8] survives (8 neighbours) |
| lang-en-sizecolor-xl/0 | yes | 1.00 | each shape is recoloured by its cell count: 1->8, 2->7, 3->9, 4->5, 5->8, 6->5 |
| lang-hi-count-xl/0 | yes | 1.00 | each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->3, 2->7, 3->4, 4->1 |
| lang-hi-gravity-xl/0 | no | 1.00 | every coloured square falls down as far as it can; colour 6 stays where it is and blocks the others |
| lang-hi-gravity-xl/1 | yes | 1.00 | every coloured square falls right as far as it can; colour 6 stays where it is and blocks the others |
| lang-hi-life-xl/0 | yes | 1.00 | one step of a Life-like automaton: empty cell with [5, 6] live neighbours is born, live cell with [0, 2, 3, 5] survives (8 neighbours) |
| lang-hi-life-xl/1 | yes | 1.00 | one step of a Life-like automaton: empty cell with [2] live neighbours is born, live cell with [6, 8] survives (8 neighbours) |
| lang-hi-sizecolor-xl/0 | yes | 1.00 | each shape is recoloured by its cell count: 1->8, 2->7, 3->9, 4->5, 5->8, 6->5 |
