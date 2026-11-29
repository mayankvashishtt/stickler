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
| l | 10 | 100% | 100% | 1.00 |

### Every task

| id | solved | cell acc | rule |
| --- | --- | --- | --- |
| sector-education/0 | yes | 1.00 | education: {'pass': {'GEN': 33, 'OBC': 30, 'SC': 28, 'ST': 28}, 'att': 75, 'grace': 5, 'a': 225, 'b': 165} |
| sector-education/1 | yes | 1.00 | education: {'pass': {'GEN': 40, 'OBC': 37, 'SC': 35, 'ST': 35}, 'att': 70, 'grace': 3, 'a': 240, 'b': 165} |
| sector-finance/0 | yes | 1.00 | finance: {'c_ind': 2, 'c_firm': 3, 'j': 10, 'i': 8, 'nopan': 20, 'th': {'194C': 20000, '194J': 40000, '194I': 50000}} |
| sector-finance/1 | yes | 1.00 | finance: {'c_ind': 1, 'c_firm': 3, 'j': 10, 'i': 12, 'nopan': 20, 'th': {'194C': 30000, '194J': 30000, '194I': 50000}} |
| sector-health/0 | yes | 1.00 | health: {'age': 12, 'child': 10, 'adult': 7, 'cap': 750, 'egfr': 45, 'cut': 50, 'step': 5} |
| sector-health/1 | yes | 1.00 | health: {'age': 14, 'child': 12, 'adult': 7, 'cap': 600, 'egfr': 60, 'cut': 75, 'step': 25} |
| sector-law/0 | yes | 1.00 | law: {'years': {'CONTRACT': 2, 'TORT': 1, 'RECOVERY': 3}, 'ext': 1} |
| sector-law/1 | yes | 1.00 | law: {'years': {'CONTRACT': 5, 'TORT': 1, 'RECOVERY': 4}, 'ext': 1} |
| sector-logistics/0 | yes | 1.00 | logistics: {'late': 18, 'crew': 3} |
| sector-logistics/1 | yes | 1.00 | logistics: {'late': 35, 'crew': 3} |
