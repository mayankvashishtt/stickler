# Stickler report: codex:gpt-6.2-astra

Solved 28/80 (35%).

### By depth

| depth | n | solved | pass@1 | mean cell acc |
| --- | --- | --- | --- | --- |
| en | 40 | 42% | 42% | 1.00 |
| hi | 40 | 28% | 28% | 0.99 |

### By size

| size | n | solved | pass@1 | mean cell acc |
| --- | --- | --- | --- | --- |
| giant | 80 | 35% | 35% | 0.99 |

### Every task

| id | solved | cell acc | rule |
| --- | --- | --- | --- |
| lang-en-fall_count-giant/0 | no | 1.00 | every coloured square falls down as far as it can; colour 7 stays where it is and blocks the others -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->9, 2->2, 3->3, 4->4 |
| lang-en-fall_count-giant/1 | no | 1.00 | every coloured square falls up as far as it can; colour 7 stays where it is and blocks the others -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->8, 2->9, 3->5, 4->3 |
| lang-en-fall_count-giant/2 | yes | 1.00 | every coloured square falls left as far as it can; colour 2 stays where it is and blocks the others -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->7, 2->8, 3->5, 4->1 |
| lang-en-fall_count-giant/3 | yes | 1.00 | every coloured square falls right as far as it can; colour 6 stays where it is and blocks the others -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->9, 2->3, 3->8, 4->2 |
| lang-en-fall_count-giant/4 | no | 1.00 | every coloured square falls down as far as it can; colour 3 stays where it is and blocks the others -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->6, 2->7, 3->5, 4->4 |
| lang-en-fall_count-giant/5 | no | 1.00 | every coloured square falls down as far as it can; colour 9 stays where it is and blocks the others -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->7, 2->6, 3->4, 4->3 |
| lang-en-fall_count-giant/6 | no | 1.00 | every coloured square falls up as far as it can; colour 5 stays where it is and blocks the others -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->2, 2->9, 3->6, 4->8 |
| lang-en-fall_count-giant/7 | yes | 1.00 | every coloured square falls left as far as it can; colour 1 stays where it is and blocks the others -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->2, 2->5, 3->8, 4->4 |
| lang-en-fall_count-giant/8 | no | 1.00 | every coloured square falls up as far as it can; colour 3 stays where it is and blocks the others -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->9, 2->4, 3->2, 4->6 |
| lang-en-fall_count-giant/9 | no | 0.99 | every coloured square falls left as far as it can; colour 4 stays where it is and blocks the others -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->3, 2->5, 3->7, 4->2 |
| lang-en-fall_size-giant/0 | yes | 1.00 | every coloured square falls right as far as it can -> recolour shapes by size: 1->3, 2->7, 3->2, 4+->1 |
| lang-en-fall_size-giant/1 | yes | 1.00 | every coloured square falls down as far as it can -> recolour shapes by size: 1->4, 2->8, 3->7, 4->8, 5+->9 |
| lang-en-fall_size-giant/2 | yes | 1.00 | every coloured square falls right as far as it can -> recolour shapes by size: 1->4, 2->6, 3->7, 4->7, 5+->1 |
| lang-en-fall_size-giant/3 | yes | 1.00 | every coloured square falls down as far as it can -> recolour shapes by size: 1->4, 2->9, 3->4, 4+->3 |
| lang-en-fall_size-giant/4 | yes | 1.00 | every coloured square falls down as far as it can; colour 4 stays where it is and blocks the others -> recolour shapes by size: 1->1, 2->2, 3->8, 4+->1 |
| lang-en-fall_size-giant/5 | yes | 1.00 | every coloured square falls right as far as it can -> recolour shapes by size: 1->7, 2->7, 3->6, 4->6, 5+->7 |
| lang-en-fall_size-giant/6 | yes | 1.00 | every coloured square falls down as far as it can; colour 8 stays where it is and blocks the others -> recolour shapes by size: 1->4, 2->4, 3->5, 4+->3 |
| lang-en-fall_size-giant/7 | no | 1.00 | every coloured square falls right as far as it can -> recolour shapes by size: 1->3, 2->3, 3->2, 4->3, 5+->8 |
| lang-en-fall_size-giant/8 | yes | 1.00 | every coloured square falls right as far as it can; colour 1 stays where it is and blocks the others -> recolour shapes by size: 1->9, 2->2, 3->3, 4->3, 5+->7 |
| lang-en-fall_size-giant/9 | yes | 1.00 | every coloured square falls right as far as it can -> recolour shapes by size: 1->7, 2->1, 3->2, 4->1, 5+->6 |
| lang-en-hoodlife-giant/0 | yes | 1.00 | Life-like automaton on a hidden neighbourhood (vline): empty cell with [3, 4] live neighbours is born, live cell with [0, 1, 2] survives |
| lang-en-hoodlife-giant/1 | no | 1.00 | Life-like automaton on a hidden neighbourhood (diag): empty cell with [2, 3] live neighbours is born, live cell with [0, 4] survives |
| lang-en-hoodlife-giant/2 | no | 1.00 | Life-like automaton on a hidden neighbourhood (hline): empty cell with [1, 3] live neighbours is born, live cell with [0, 2, 3] survives |
| lang-en-hoodlife-giant/3 | no | 1.00 | Life-like automaton on a hidden neighbourhood (diag): empty cell with [1] live neighbours is born, live cell with [2, 4] survives |
| lang-en-hoodlife-giant/4 | yes | 1.00 | Life-like automaton on a hidden neighbourhood (vline): empty cell with [1, 4] live neighbours is born, live cell with [1, 2, 3] survives |
| lang-en-hoodlife-giant/5 | no | 0.99 | Life-like automaton on a hidden neighbourhood (knight): empty cell with [2, 4] live neighbours is born, live cell with [4, 7, 8] survives |
| lang-en-hoodlife-giant/6 | no | 1.00 | Life-like automaton on a hidden neighbourhood (diag): empty cell with [2] live neighbours is born, live cell with [0, 2, 3] survives |
| lang-en-hoodlife-giant/7 | no | 1.00 | Life-like automaton on a hidden neighbourhood (n4): empty cell with [1, 3] live neighbours is born, live cell with [0, 4] survives |
| lang-en-hoodlife-giant/8 | yes | 1.00 | Life-like automaton on a hidden neighbourhood (hline): empty cell with [2, 4] live neighbours is born, live cell with [0, 1, 4] survives |
| lang-en-hoodlife-giant/9 | yes | 1.00 | Life-like automaton on a hidden neighbourhood (n4): empty cell with [1] live neighbours is born, live cell with [0] survives |
| lang-en-life_count-giant/0 | no | 0.99 | one step of a Life-like automaton: empty cell with [2, 5, 6] live neighbours is born, live cell with [3, 5, 7, 8] survives (8 neighbours) -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->8, 2->9, 3->3, 4->5 |
| lang-en-life_count-giant/1 | no | 0.99 | one step of a Life-like automaton: empty cell with [4, 5] live neighbours is born, live cell with [0, 1, 2, 6] survives (8 neighbours) -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->7, 2->4, 3->5, 4->2 |
| lang-en-life_count-giant/2 | no | 0.99 | one step of a Life-like automaton: empty cell with [1, 5, 6] live neighbours is born, live cell with [0, 6] survives (8 neighbours) -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->8, 2->2, 3->1, 4->7 |
| lang-en-life_count-giant/3 | no | 1.00 | one step of a Life-like automaton: empty cell with [2, 7, 8] live neighbours is born, live cell with [0, 5, 7] survives (8 neighbours) -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->6, 2->2, 3->5, 4->1 |
| lang-en-life_count-giant/4 | no | 0.96 | one step of a Life-like automaton: empty cell with [3, 7] live neighbours is born, live cell with [1, 3, 6] survives (8 neighbours) -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->4, 2->8, 3->6, 4->2 |
| lang-en-life_count-giant/5 | no | 0.99 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [0, 1, 8] survives (8 neighbours) -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->2, 2->4, 3->1, 4->9 |
| lang-en-life_count-giant/6 | yes | 1.00 | one step of a Life-like automaton: empty cell with [6] live neighbours is born, live cell with [0, 1, 3, 4] survives (8 neighbours) -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->7, 2->1, 3->4, 4->6 |
| lang-en-life_count-giant/7 | no | 1.00 | one step of a Life-like automaton: empty cell with [2, 4] live neighbours is born, live cell with [1, 5, 6] survives (8 neighbours) -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->4, 2->9, 3->3, 4->7 |
| lang-en-life_count-giant/8 | no | 0.98 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [0, 2] survives (8 neighbours) -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->4, 2->1, 3->5, 4->6 |
| lang-en-life_count-giant/9 | no | 0.98 | one step of a Life-like automaton: empty cell with [1, 2, 5] live neighbours is born, live cell with [0, 2, 4] survives (8 neighbours) -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->5, 2->4, 3->8, 4->6 |
| lang-hi-fall_count-giant/0 | no | 0.99 | every coloured square falls down as far as it can; colour 7 stays where it is and blocks the others -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->9, 2->2, 3->3, 4->4 |
| lang-hi-fall_count-giant/1 | no | 1.00 | every coloured square falls up as far as it can; colour 7 stays where it is and blocks the others -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->8, 2->9, 3->5, 4->3 |
| lang-hi-fall_count-giant/2 | no | 1.00 | every coloured square falls left as far as it can; colour 2 stays where it is and blocks the others -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->7, 2->8, 3->5, 4->1 |
| lang-hi-fall_count-giant/3 | no | 1.00 | every coloured square falls right as far as it can; colour 6 stays where it is and blocks the others -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->9, 2->3, 3->8, 4->2 |
| lang-hi-fall_count-giant/4 | no | 1.00 | every coloured square falls down as far as it can; colour 3 stays where it is and blocks the others -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->6, 2->7, 3->5, 4->4 |
| lang-hi-fall_count-giant/5 | no | 1.00 | every coloured square falls down as far as it can; colour 9 stays where it is and blocks the others -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->7, 2->6, 3->4, 4->3 |
| lang-hi-fall_count-giant/6 | no | 0.99 | every coloured square falls up as far as it can; colour 5 stays where it is and blocks the others -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->2, 2->9, 3->6, 4->8 |
| lang-hi-fall_count-giant/7 | no | 1.00 | every coloured square falls left as far as it can; colour 1 stays where it is and blocks the others -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->2, 2->5, 3->8, 4->4 |
| lang-hi-fall_count-giant/8 | no | 0.99 | every coloured square falls up as far as it can; colour 3 stays where it is and blocks the others -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->9, 2->4, 3->2, 4->6 |
| lang-hi-fall_count-giant/9 | yes | 1.00 | every coloured square falls left as far as it can; colour 4 stays where it is and blocks the others -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->3, 2->5, 3->7, 4->2 |
| lang-hi-fall_size-giant/0 | yes | 1.00 | every coloured square falls right as far as it can -> recolour shapes by size: 1->3, 2->7, 3->2, 4+->1 |
| lang-hi-fall_size-giant/1 | yes | 1.00 | every coloured square falls down as far as it can -> recolour shapes by size: 1->4, 2->8, 3->7, 4->8, 5+->9 |
| lang-hi-fall_size-giant/2 | yes | 1.00 | every coloured square falls right as far as it can -> recolour shapes by size: 1->4, 2->6, 3->7, 4->7, 5+->1 |
| lang-hi-fall_size-giant/3 | no | 1.00 | every coloured square falls down as far as it can -> recolour shapes by size: 1->4, 2->9, 3->4, 4+->3 |
| lang-hi-fall_size-giant/4 | yes | 1.00 | every coloured square falls down as far as it can; colour 4 stays where it is and blocks the others -> recolour shapes by size: 1->1, 2->2, 3->8, 4+->1 |
| lang-hi-fall_size-giant/5 | yes | 1.00 | every coloured square falls right as far as it can -> recolour shapes by size: 1->7, 2->7, 3->6, 4->6, 5+->7 |
| lang-hi-fall_size-giant/6 | no | 1.00 | every coloured square falls down as far as it can; colour 8 stays where it is and blocks the others -> recolour shapes by size: 1->4, 2->4, 3->5, 4+->3 |
| lang-hi-fall_size-giant/7 | yes | 1.00 | every coloured square falls right as far as it can -> recolour shapes by size: 1->3, 2->3, 3->2, 4->3, 5+->8 |
| lang-hi-fall_size-giant/8 | no | 1.00 | every coloured square falls right as far as it can; colour 1 stays where it is and blocks the others -> recolour shapes by size: 1->9, 2->2, 3->3, 4->3, 5+->7 |
| lang-hi-fall_size-giant/9 | yes | 1.00 | every coloured square falls right as far as it can -> recolour shapes by size: 1->7, 2->1, 3->2, 4->1, 5+->6 |
| lang-hi-hoodlife-giant/0 | yes | 1.00 | Life-like automaton on a hidden neighbourhood (vline): empty cell with [3, 4] live neighbours is born, live cell with [0, 1, 2] survives |
| lang-hi-hoodlife-giant/1 | no | 1.00 | Life-like automaton on a hidden neighbourhood (diag): empty cell with [2, 3] live neighbours is born, live cell with [0, 4] survives |
| lang-hi-hoodlife-giant/2 | no | 0.99 | Life-like automaton on a hidden neighbourhood (hline): empty cell with [1, 3] live neighbours is born, live cell with [0, 2, 3] survives |
| lang-hi-hoodlife-giant/3 | no | 1.00 | Life-like automaton on a hidden neighbourhood (diag): empty cell with [1] live neighbours is born, live cell with [2, 4] survives |
| lang-hi-hoodlife-giant/4 | no | 1.00 | Life-like automaton on a hidden neighbourhood (vline): empty cell with [1, 4] live neighbours is born, live cell with [1, 2, 3] survives |
| lang-hi-hoodlife-giant/5 | no | 1.00 | Life-like automaton on a hidden neighbourhood (knight): empty cell with [2, 4] live neighbours is born, live cell with [4, 7, 8] survives |
| lang-hi-hoodlife-giant/6 | no | 1.00 | Life-like automaton on a hidden neighbourhood (diag): empty cell with [2] live neighbours is born, live cell with [0, 2, 3] survives |
| lang-hi-hoodlife-giant/7 | no | 1.00 | Life-like automaton on a hidden neighbourhood (n4): empty cell with [1, 3] live neighbours is born, live cell with [0, 4] survives |
| lang-hi-hoodlife-giant/8 | no | 1.00 | Life-like automaton on a hidden neighbourhood (hline): empty cell with [2, 4] live neighbours is born, live cell with [0, 1, 4] survives |
| lang-hi-hoodlife-giant/9 | yes | 1.00 | Life-like automaton on a hidden neighbourhood (n4): empty cell with [1] live neighbours is born, live cell with [0] survives |
| lang-hi-life_count-giant/0 | no | 0.99 | one step of a Life-like automaton: empty cell with [2, 5, 6] live neighbours is born, live cell with [3, 5, 7, 8] survives (8 neighbours) -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->8, 2->9, 3->3, 4->5 |
| lang-hi-life_count-giant/1 | no | 0.97 | one step of a Life-like automaton: empty cell with [4, 5] live neighbours is born, live cell with [0, 1, 2, 6] survives (8 neighbours) -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->7, 2->4, 3->5, 4->2 |
| lang-hi-life_count-giant/2 | no | 0.98 | one step of a Life-like automaton: empty cell with [1, 5, 6] live neighbours is born, live cell with [0, 6] survives (8 neighbours) -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->8, 2->2, 3->1, 4->7 |
| lang-hi-life_count-giant/3 | no | 0.99 | one step of a Life-like automaton: empty cell with [2, 7, 8] live neighbours is born, live cell with [0, 5, 7] survives (8 neighbours) -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->6, 2->2, 3->5, 4->1 |
| lang-hi-life_count-giant/4 | no | 0.90 | one step of a Life-like automaton: empty cell with [3, 7] live neighbours is born, live cell with [1, 3, 6] survives (8 neighbours) -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->4, 2->8, 3->6, 4->2 |
| lang-hi-life_count-giant/5 | no | 0.99 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [0, 1, 8] survives (8 neighbours) -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->2, 2->4, 3->1, 4->9 |
| lang-hi-life_count-giant/6 | yes | 1.00 | one step of a Life-like automaton: empty cell with [6] live neighbours is born, live cell with [0, 1, 3, 4] survives (8 neighbours) -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->7, 2->1, 3->4, 4->6 |
| lang-hi-life_count-giant/7 | no | 0.99 | one step of a Life-like automaton: empty cell with [2, 4] live neighbours is born, live cell with [1, 5, 6] survives (8 neighbours) -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->4, 2->9, 3->3, 4->7 |
| lang-hi-life_count-giant/8 | no | 0.98 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [0, 2] survives (8 neighbours) -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->4, 2->1, 3->5, 4->6 |
| lang-hi-life_count-giant/9 | no | 0.98 | one step of a Life-like automaton: empty cell with [1, 2, 5] live neighbours is born, live cell with [0, 2, 4] survives (8 neighbours) -> each empty cell is coloured by its number of filled side-neighbours: 0->0, 1->5, 2->4, 3->8, 4->6 |
