# Stickler report: codex:gpt-6.2-astra

Solved 10/10 (100%).

### By depth

| depth | n | solved | pass@1 | mean cell acc |
| --- | --- | --- | --- | --- |
| education | 2 | 100% | 100% | 1.00 |
| finance | 2 | 100% | 100% | 1.00 |
| health | 2 | 100% | 100% | 1.00 |
| law | 2 | 100% | 100% | 1.00 |
| logistics | 2 | 100% | 100% | 1.00 |

### By size

| size | n | solved | pass@1 | mean cell acc |
| --- | --- | --- | --- | --- |
| xl | 10 | 100% | 100% | 1.00 |

### Every task

| id | solved | cell acc | rule |
| --- | --- | --- | --- |
| sector-education/0 | yes | 1.00 | education: {'pass': {'GEN': 40, 'OBC': 37, 'SC': 35, 'ST': 35}, 'grace': 5, 'limit': 24, 'pwd_age': 10, 'cutoff': '2026-01-01'} |
| sector-education/1 | yes | 1.00 | education: {'pass': {'GEN': 33, 'OBC': 30, 'SC': 28, 'ST': 28}, 'grace': 5, 'limit': 26, 'pwd_age': 5, 'cutoff': '2026-01-01'} |
| sector-finance/0 | yes | 1.00 | finance: {'nopan': 20, 'ldc': 2, 'window': 60} |
| sector-finance/1 | yes | 1.00 | finance: {'nopan': 25, 'ldc': 2, 'window': 45} |
| sector-health/0 | yes | 1.00 | health: {'age': 14, 'egfr': 45, 'cut': 75, 'step': 25, 'min': 150} |
| sector-health/1 | yes | 1.00 | health: {'age': 14, 'egfr': 30, 'cut': 50, 'step': 25, 'min': 150} |
| sector-law/0 | yes | 1.00 | law: {'days': {'CONTRACT': 730, 'TORT': 1000, 'RECOVERY': 365}, 'ext': 365} |
| sector-law/1 | yes | 1.00 | law: {'days': {'CONTRACT': 1095, 'TORT': 730, 'RECOVERY': 1000}, 'ext': 180} |
| sector-logistics/0 | yes | 1.00 | logistics: {'crew': 3, 'very': 10} |
| sector-logistics/1 | yes | 1.00 | logistics: {'crew': 5, 'very': 10} |
