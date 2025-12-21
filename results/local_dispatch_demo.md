# Local Dispatch Demo (no network)

Scenario:
- Config: `configs/demo2_toy.yml`
- Time slice: t1
- Rule: each node serves its own load with RES first, then baseline gen, then unserved

Dispatch summary (MW):
| node | load | res_derated | base_gen_max | res_gen | base_gen | unserved |
| --- | --- | --- | --- | --- | --- | --- |
| A | 10.0 | 22.5 | 0.0 | 10.0 | 0.0 | 0.0 |
| B | 20.0 | 10.8 | 15.0 | 10.8 | 9.2 | 0.0 |
| C | 8.0 | 3.6 | 0.0 | 3.6 | 0.0 | 4.4 |

Totals:
- load=38.0, res_gen=24.4, base_gen=9.2, unserved=4.4

Notes:
- Net injection is zero at each node under this rule, so network flows are 0.
