# Forward DC Demo (toy injection)

Scenario:
- Config: `configs/demo2_toy.yml`
- Time slice: t1
- Net injection: A=+1.0, B=0.0, C=-1.0
- Reference node: A (theta=0)

Theta (relative):
| node | theta |
| --- | --- |
| A | 0.0 |
| B | -0.05 |
| C | -0.1 |

Line flows (from->to, MW):
| line | from->to | flow |
| --- | --- | --- |
| A-B | A->B | 0.5 |
| B-C | B->C | 0.5 |
| A-C | A->C | 0.5 |

