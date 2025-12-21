from pathlib import Path
import sys


# Make src importable without installing as a package.
ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.append(str(SRC_DIR))


from demo2_model import build_model
from dc_flow import compute_kcl_residuals
from params import read_params


TOY_CFG = Path(__file__).resolve().parent.parent / "configs" / "demo2_toy.yml"


def test_balance_sanity_check_toy_config():
    params = read_params(str(TOY_CFG))
    model = build_model(params)

    # Build a trivial feasible "dispatch" that ignores network (all flows are 0).
    base_gen, res_gen, unserved, flow = {}, {}, {}, {}
    for n, node in model.nodes.items():
        load = float(node["load"])
        cap_res = float(node["res_cap"]) * float(node["alpha"])
        cap_base = float(node["base_gen_max"])

        for t in model.index.time_slices:
            g_res = min(load, cap_res)
            remaining = load - g_res
            g_base = min(remaining, cap_base)
            remaining = remaining - g_base

            res_gen[(n, t)] = g_res
            base_gen[(n, t)] = g_base
            unserved[(n, t)] = max(0.0, remaining)

    residuals = compute_kcl_residuals(model, base_gen=base_gen, res_gen=res_gen, unserved=unserved, flow=flow)
    worst = max(abs(v) for v in residuals.values())
    assert worst <= 1e-9
