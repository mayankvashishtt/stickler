# Stickler report: codex:gpt-6.2-astra

Solved 1/12 (8%).

### By depth

| depth | n | solved | pass@1 | mean cell acc |
| --- | --- | --- | --- | --- |
| k01 | 4 | 25% | 25% | 0.75 |
| k03 | 4 | 0% | 0% | 0.94 |
| k08 | 4 | 0% | 0% | 0.24 |

### By size

| size | n | solved | pass@1 | mean cell acc |
| --- | --- | --- | --- | --- |
| xxl | 12 | 8% | 8% | 0.64 |

### Every task

| id | solved | cell acc | rule |
| --- | --- | --- | --- |
| curve-k01-xxl/0 | yes | 1.00 | Life-like automaton on a hidden neighbourhood (n4): empty cell with [1, 3] live neighbours is born, live cell with [3] survives |
| curve-k01-xxl/1 | no | 1.00 | Life-like automaton on a hidden neighbourhood (vline): empty cell with [1, 3] live neighbours is born, live cell with [0, 1, 2] survives |
| curve-k01-xxl/2 | no | 0.00 | Life-like automaton on a hidden neighbourhood (knight): empty cell with [1, 8] live neighbours is born, live cell with [4] survives |
| curve-k01-xxl/3 | no | 1.00 | Life-like automaton on a hidden neighbourhood (knight): empty cell with [2, 8] live neighbours is born, live cell with [5, 6, 8] survives |
| curve-k03-xxl/0 | no | 0.98 | Life-like automaton on a hidden neighbourhood (n4): empty cell with [1, 3] live neighbours is born, live cell with [3] survives (applied 3 times) |
| curve-k03-xxl/1 | no | 0.96 | Life-like automaton on a hidden neighbourhood (vline): empty cell with [1, 3] live neighbours is born, live cell with [0, 1, 2] survives (applied 3 times) |
| curve-k03-xxl/2 | no | 0.97 | Life-like automaton on a hidden neighbourhood (knight): empty cell with [1, 8] live neighbours is born, live cell with [4] survives (applied 3 times) |
| curve-k03-xxl/3 | no | 0.87 | Life-like automaton on a hidden neighbourhood (knight): empty cell with [2, 8] live neighbours is born, live cell with [5, 6, 8] survives (applied 3 times) |
| curve-k08-xxl/0 | no | 0.94 | Life-like automaton on a hidden neighbourhood (n4): empty cell with [1, 3] live neighbours is born, live cell with [3] survives (applied 8 times) |
| curve-k08-xxl/1 | no | 0.00 | Life-like automaton on a hidden neighbourhood (vline): empty cell with [1, 3] live neighbours is born, live cell with [0, 1, 2] survives (applied 8 times) |
| curve-k08-xxl/2 | no | 0.00 | Life-like automaton on a hidden neighbourhood (knight): empty cell with [1, 8] live neighbours is born, live cell with [4] survives (applied 8 times) |
| curve-k08-xxl/3 | no | 0.00 | Life-like automaton on a hidden neighbourhood (knight): empty cell with [2, 8] live neighbours is born, live cell with [5, 6, 8] survives (applied 8 times) |

### Crashes

- curve-k01-xxl/2: TimeoutExpired(['codex', 'exec', '--json', '--skip-git-repo-check', '--ephemeral', '--ignore-user-config', '--ignore-rules', '-s', 'read-only', '-C', '/var/folders/j4/bmw357454yj8fbvhlxgclcrc0000gn/T/tmpesniqt6p', '-c', 'web_search="disabled"', '--disable', 'apps', '--disable', 'browser_use', '--dis
- curve-k08-xxl/1: TimeoutExpired(['codex', 'exec', '--json', '--skip-git-repo-check', '--ephemeral', '--ignore-user-config', '--ignore-rules', '-s', 'read-only', '-C', '/var/folders/j4/bmw357454yj8fbvhlxgclcrc0000gn/T/tmpqphn1qe4', '-c', 'web_search="disabled"', '--disable', 'apps', '--disable', 'browser_use', '--dis
- curve-k08-xxl/2: TimeoutExpired(['codex', 'exec', '--json', '--skip-git-repo-check', '--ephemeral', '--ignore-user-config', '--ignore-rules', '-s', 'read-only', '-C', '/var/folders/j4/bmw357454yj8fbvhlxgclcrc0000gn/T/tmpluqjjqju', '-c', 'web_search="disabled"', '--disable', 'apps', '--disable', 'browser_use', '--dis
- curve-k08-xxl/3: TimeoutExpired(['codex', 'exec', '--json', '--skip-git-repo-check', '--ephemeral', '--ignore-user-config', '--ignore-rules', '-s', 'read-only', '-C', '/var/folders/j4/bmw357454yj8fbvhlxgclcrc0000gn/T/tmp13tpayfo', '-c', 'web_search="disabled"', '--disable', 'apps', '--disable', 'browser_use', '--dis
