# geo2grid-demo / Demo2

Demo2 is a minimal 3-node (A-B-C) DC power flow toy model. It shows how
resource quality (alpha) derates RES capacity and affects balance/flows.

## Quickstart

```bash
conda env create -f environment.yml
conda activate geo2grid-demo
```

## Run

```bash
python src/demo2_model.py --params configs/demo2_toy.yml
```

## Forward DC demo

```bash
python src/demo2_model.py --forward-dc --injection-mw 1.0 --ref-node A
```

## Results

This repo includes two tiny result snapshots to ground the toy model:
- Forward DC toy injection: `results/forward_dc_demo.md` (shows theta/flow for a simple net-injection case)
- Local dispatch (no network): `results/local_dispatch_demo.md` (shows RES/base/unserved using only local supply)

Quick summary:
| snapshot | file | focus |
| --- | --- | --- |
| Forward DC injection | `results/forward_dc_demo.md` | Theta and line flows for a single net-injection case |
| Local dispatch (no network) | `results/local_dispatch_demo.md` | Rule-based local balance (RES/base/unserved), no flows |

## Scope and Limitations

This Demo2 repository is deliberately physics-first: it implements KCL, DC flow, line limits, and basic sanity checks as a transparent modeling baseline. Optimization is intentionally excluded to keep the focus on interpretability and to avoid coupling the demo to a solver or economic objective. Any dispatch-like behavior is rule-based and illustrative rather than optimal.

## Future Work

- Optimization layer (economic dispatch / OPF) built on top of the existing physics
- AC extensions (voltage magnitudes, reactive power, and AC power flow)

## Tests

```bash
pytest -q
```

## Inputs

`configs/demo2_toy.yml` fields:
- `globals.penalty_unserved`
- `nodes.*.load`, `nodes.*.res_cap`, `nodes.*.alpha`, `nodes.*.base_gen_max`
- `lines.*.f_max`, `lines.*.x` (line name is `From-To`)
- `time_slices.*.id`, `time_slices.*.weight`

Notes:
- `res_derated = res_cap * alpha`; higher alpha means more usable RES.
