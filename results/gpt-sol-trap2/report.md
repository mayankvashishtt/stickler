# Stickler report: codex:gpt-6.2-sol

Solved 117/144 (81%).

### By depth

| depth | n | solved | pass@1 | mean cell acc |
| --- | --- | --- | --- | --- |
| conway | 24 | 92% | 92% | 1.00 |
| far | 48 | 92% | 92% | 0.98 |
| trap | 48 | 73% | 73% | 0.98 |
| traphint | 24 | 67% | 67% | 0.97 |

### By size

| size | n | solved | pass@1 | mean cell acc |
| --- | --- | --- | --- | --- |
| m | 144 | 81% | 81% | 0.98 |

### Every task

| id | solved | cell acc | rule |
| --- | --- | --- | --- |
| conway-m/0 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| conway-m/1 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| conway-m/10 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| conway-m/11 | no | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| conway-m/12 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| conway-m/13 | no | 0.96 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| conway-m/14 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| conway-m/15 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| conway-m/16 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| conway-m/17 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| conway-m/18 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| conway-m/19 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| conway-m/2 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| conway-m/20 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| conway-m/21 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| conway-m/22 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| conway-m/23 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| conway-m/3 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| conway-m/4 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| conway-m/5 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| conway-m/6 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| conway-m/7 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| conway-m/8 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| conway-m/9 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| far-m/0 | yes | 1.00 | one step of a Life-like automaton: empty cell with [5, 7] live neighbours is born, live cell with [3, 6] survives (8 neighbours) |
| far-m/1 | yes | 1.00 | one step of a Life-like automaton: empty cell with [2, 6] live neighbours is born, live cell with [3, 6] survives (8 neighbours) |
| far-m/10 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [4] survives (8 neighbours) |
| far-m/11 | yes | 1.00 | one step of a Life-like automaton: empty cell with [5, 7] live neighbours is born, live cell with [4, 6] survives (8 neighbours) |
| far-m/12 | yes | 1.00 | one step of a Life-like automaton: empty cell with [1, 6] live neighbours is born, live cell with [0, 2] survives (8 neighbours) |
| far-m/13 | yes | 1.00 | one step of a Life-like automaton: empty cell with [2] live neighbours is born, live cell with [1, 2, 3] survives (8 neighbours) |
| far-m/14 | yes | 1.00 | one step of a Life-like automaton: empty cell with [4] live neighbours is born, live cell with [0, 1, 4] survives (8 neighbours) |
| far-m/15 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [5, 6, 7] survives (8 neighbours) |
| far-m/16 | no | 0.00 | one step of a Life-like automaton: empty cell with [1] live neighbours is born, live cell with [0, 4, 5] survives (8 neighbours) |
| far-m/17 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [0, 6, 7] survives (8 neighbours) |
| far-m/18 | yes | 1.00 | one step of a Life-like automaton: empty cell with [1, 2] live neighbours is born, live cell with [3, 8] survives (8 neighbours) |
| far-m/19 | yes | 1.00 | one step of a Life-like automaton: empty cell with [1, 8] live neighbours is born, live cell with [4, 5] survives (8 neighbours) |
| far-m/2 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3, 7] live neighbours is born, live cell with [2, 8] survives (8 neighbours) |
| far-m/20 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3, 5] live neighbours is born, live cell with [5, 7] survives (8 neighbours) |
| far-m/21 | yes | 1.00 | one step of a Life-like automaton: empty cell with [5] live neighbours is born, live cell with [1, 7, 8] survives (8 neighbours) |
| far-m/22 | yes | 1.00 | one step of a Life-like automaton: empty cell with [5, 6] live neighbours is born, live cell with [2, 7] survives (8 neighbours) |
| far-m/23 | yes | 1.00 | one step of a Life-like automaton: empty cell with [4, 6] live neighbours is born, live cell with [2, 4] survives (8 neighbours) |
| far-m/24 | yes | 1.00 | one step of a Life-like automaton: empty cell with [6] live neighbours is born, live cell with [2, 4, 5] survives (8 neighbours) |
| far-m/25 | no | 0.88 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 5, 8] survives (8 neighbours) |
| far-m/26 | yes | 1.00 | one step of a Life-like automaton: empty cell with [2] live neighbours is born, live cell with [8] survives (8 neighbours) |
| far-m/27 | no | 0.99 | one step of a Life-like automaton: empty cell with [2] live neighbours is born, live cell with [1, 5, 8] survives (8 neighbours) |
| far-m/28 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3, 4] live neighbours is born, live cell with [4, 6] survives (8 neighbours) |
| far-m/29 | yes | 1.00 | one step of a Life-like automaton: empty cell with [2, 8] live neighbours is born, live cell with [1, 2] survives (8 neighbours) |
| far-m/3 | no | 0.99 | one step of a Life-like automaton: empty cell with [7] live neighbours is born, live cell with [3] survives (8 neighbours) |
| far-m/30 | yes | 1.00 | one step of a Life-like automaton: empty cell with [4, 8] live neighbours is born, live cell with [2, 8] survives (8 neighbours) |
| far-m/31 | yes | 1.00 | one step of a Life-like automaton: empty cell with [4, 5] live neighbours is born, live cell with [0, 8] survives (8 neighbours) |
| far-m/32 | yes | 1.00 | one step of a Life-like automaton: empty cell with [6] live neighbours is born, live cell with [2, 3, 5] survives (8 neighbours) |
| far-m/33 | yes | 1.00 | one step of a Life-like automaton: empty cell with [4, 5] live neighbours is born, live cell with [3, 4] survives (8 neighbours) |
| far-m/34 | yes | 1.00 | one step of a Life-like automaton: empty cell with [2, 8] live neighbours is born, live cell with [4, 8] survives (8 neighbours) |
| far-m/35 | yes | 1.00 | one step of a Life-like automaton: empty cell with [2, 3] live neighbours is born, live cell with [2, 5] survives (8 neighbours) |
| far-m/36 | yes | 1.00 | one step of a Life-like automaton: empty cell with [1, 4] live neighbours is born, live cell with [4, 7] survives (8 neighbours) |
| far-m/37 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3, 4] live neighbours is born, live cell with [5, 8] survives (8 neighbours) |
| far-m/38 | yes | 1.00 | one step of a Life-like automaton: empty cell with [1, 4] live neighbours is born, live cell with [5, 8] survives (8 neighbours) |
| far-m/39 | yes | 1.00 | one step of a Life-like automaton: empty cell with [1, 7] live neighbours is born, live cell with [4, 8] survives (8 neighbours) |
| far-m/4 | yes | 1.00 | one step of a Life-like automaton: empty cell with [4, 6] live neighbours is born, live cell with [2, 7] survives (8 neighbours) |
| far-m/40 | yes | 1.00 | one step of a Life-like automaton: empty cell with [4, 8] live neighbours is born, live cell with [1, 6] survives (8 neighbours) |
| far-m/41 | yes | 1.00 | one step of a Life-like automaton: empty cell with [2] live neighbours is born, live cell with [1] survives (8 neighbours) |
| far-m/42 | yes | 1.00 | one step of a Life-like automaton: empty cell with [7] live neighbours is born, live cell with [0, 1, 3] survives (8 neighbours) |
| far-m/43 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [1, 3, 7] survives (8 neighbours) |
| far-m/44 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [7] survives (8 neighbours) |
| far-m/45 | yes | 1.00 | one step of a Life-like automaton: empty cell with [7, 8] live neighbours is born, live cell with [0, 3] survives (8 neighbours) |
| far-m/46 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [1, 4, 7] survives (8 neighbours) |
| far-m/47 | yes | 1.00 | one step of a Life-like automaton: empty cell with [1, 4] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| far-m/5 | yes | 1.00 | one step of a Life-like automaton: empty cell with [2, 6] live neighbours is born, live cell with [3, 8] survives (8 neighbours) |
| far-m/6 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [3, 4, 6] survives (8 neighbours) |
| far-m/7 | yes | 1.00 | one step of a Life-like automaton: empty cell with [1, 6] live neighbours is born, live cell with [1, 8] survives (8 neighbours) |
| far-m/8 | yes | 1.00 | one step of a Life-like automaton: empty cell with [1] live neighbours is born, live cell with [0, 1, 3] survives (8 neighbours) |
| far-m/9 | yes | 1.00 | one step of a Life-like automaton: empty cell with [5] live neighbours is born, live cell with [4] survives (8 neighbours) |
| trap-m/0 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2] survives (8 neighbours) |
| trap-m/1 | no | 0.88 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2] survives (8 neighbours) |
| trap-m/10 | no | 0.89 | one step of a Life-like automaton: empty cell with [3, 4] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| trap-m/11 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [3] survives (8 neighbours) |
| trap-m/12 | no | 0.98 | one step of a Life-like automaton: empty cell with [2, 3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| trap-m/13 | yes | 1.00 | one step of a Life-like automaton: empty cell with [2, 3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| trap-m/14 | no | 0.99 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [3] survives (8 neighbours) |
| trap-m/15 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2] survives (8 neighbours) |
| trap-m/16 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2] survives (8 neighbours) |
| trap-m/17 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3, 4] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| trap-m/18 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3, 4] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| trap-m/19 | yes | 1.00 | one step of a Life-like automaton: empty cell with [2, 3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| trap-m/2 | yes | 1.00 | one step of a Life-like automaton: empty cell with [2, 3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| trap-m/20 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3, 4] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| trap-m/21 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3, 4] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| trap-m/22 | no | 0.90 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3, 4] survives (8 neighbours) |
| trap-m/23 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3, 4] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| trap-m/24 | yes | 1.00 | one step of a Life-like automaton: empty cell with [2, 3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| trap-m/25 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [3] survives (8 neighbours) |
| trap-m/26 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [3] survives (8 neighbours) |
| trap-m/27 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [3] survives (8 neighbours) |
| trap-m/28 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3, 4] survives (8 neighbours) |
| trap-m/29 | no | 0.90 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2] survives (8 neighbours) |
| trap-m/3 | no | 0.90 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2] survives (8 neighbours) |
| trap-m/30 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3, 4] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| trap-m/31 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [3] survives (8 neighbours) |
| trap-m/32 | no | 0.90 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2] survives (8 neighbours) |
| trap-m/33 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3, 4] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| trap-m/34 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3, 4] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| trap-m/35 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3, 4] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| trap-m/36 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3, 4] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| trap-m/37 | yes | 1.00 | one step of a Life-like automaton: empty cell with [2, 3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| trap-m/38 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3, 4] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| trap-m/39 | no | 0.89 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2] survives (8 neighbours) |
| trap-m/4 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2] survives (8 neighbours) |
| trap-m/40 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [1, 2, 3] survives (8 neighbours) |
| trap-m/41 | no | 0.99 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3, 4] survives (8 neighbours) |
| trap-m/42 | no | 0.87 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [3] survives (8 neighbours) |
| trap-m/43 | no | 0.87 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2] survives (8 neighbours) |
| trap-m/44 | yes | 1.00 | one step of a Life-like automaton: empty cell with [2, 3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| trap-m/45 | yes | 1.00 | one step of a Life-like automaton: empty cell with [2, 3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| trap-m/46 | yes | 1.00 | one step of a Life-like automaton: empty cell with [2, 3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| trap-m/47 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3, 4] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| trap-m/5 | yes | 1.00 | one step of a Life-like automaton: empty cell with [2, 3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| trap-m/6 | yes | 1.00 | one step of a Life-like automaton: empty cell with [2, 3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| trap-m/7 | no | 0.91 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2] survives (8 neighbours) |
| trap-m/8 | yes | 1.00 | one step of a Life-like automaton: empty cell with [2, 3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| trap-m/9 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3, 4] survives (8 neighbours) |
| traphint-m/0 | no | 0.88 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2] survives (8 neighbours) |
| traphint-m/1 | no | 0.88 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2] survives (8 neighbours) |
| traphint-m/10 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3, 4] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| traphint-m/11 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [3] survives (8 neighbours) |
| traphint-m/12 | yes | 1.00 | one step of a Life-like automaton: empty cell with [2, 3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| traphint-m/13 | yes | 1.00 | one step of a Life-like automaton: empty cell with [2, 3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| traphint-m/14 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [3] survives (8 neighbours) |
| traphint-m/15 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2] survives (8 neighbours) |
| traphint-m/16 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2] survives (8 neighbours) |
| traphint-m/17 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3, 4] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| traphint-m/18 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3, 4] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| traphint-m/19 | yes | 1.00 | one step of a Life-like automaton: empty cell with [2, 3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| traphint-m/2 | yes | 1.00 | one step of a Life-like automaton: empty cell with [2, 3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| traphint-m/20 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3, 4] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| traphint-m/21 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3, 4] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| traphint-m/22 | no | 0.90 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3, 4] survives (8 neighbours) |
| traphint-m/23 | no | 0.86 | one step of a Life-like automaton: empty cell with [3, 4] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| traphint-m/3 | no | 0.90 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2] survives (8 neighbours) |
| traphint-m/4 | yes | 1.00 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2] survives (8 neighbours) |
| traphint-m/5 | yes | 1.00 | one step of a Life-like automaton: empty cell with [2, 3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| traphint-m/6 | yes | 1.00 | one step of a Life-like automaton: empty cell with [2, 3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| traphint-m/7 | no | 0.91 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2] survives (8 neighbours) |
| traphint-m/8 | no | 0.98 | one step of a Life-like automaton: empty cell with [2, 3] live neighbours is born, live cell with [2, 3] survives (8 neighbours) |
| traphint-m/9 | no | 0.90 | one step of a Life-like automaton: empty cell with [3] live neighbours is born, live cell with [2, 3, 4] survives (8 neighbours) |

### Crashes

- far-m/16: TimeoutExpired(['codex', 'exec', '--json', '--skip-git-repo-check', '--ephemeral', '--ignore-user-config', '--ignore-rules', '-s', 'read-only', '-C', '/var/folders/j4/bmw357454yj8fbvhlxgclcrc0000gn/T/tmpo547lis3', '-c', 'web_search="disabled"', '--disable', 'apps', '--disable', 'browser_use', '--dis
