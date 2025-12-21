from pathlib import Path
import sys


# Make src importable without installing as a package.
ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.append(str(SRC_DIR))


from dc_flow import compute_flow_from_theta, dc_sanity_check, solve_theta_from_injection
from demo2_model import build_model
from params import read_params


TOY_CFG = Path(__file__).resolve().parent.parent / "configs" / "demo2_toy.yml"


def test_dc_forward_solve_from_injection():
    params = read_params(str(TOY_CFG))
    model = build_model(params)

    injection = {}
    for t in model.index.time_slices:
        injection[("A", t)] = 1.0
        injection[("B", t)] = 0.0
        injection[("C", t)] = -1.0

    theta = solve_theta_from_injection(model, injection=injection, ref_node="A")
    flow = compute_flow_from_theta(model, theta=theta)

    base_gen, res_gen, unserved = {}, {}, {}
    for n, node in model.nodes.items():
        cap_res = float(node["res_cap"]) * float(node["alpha"])
        cap_base = float(node["base_gen_max"])
        load = float(node["load"])

        for t in model.index.time_slices:
            target_supply = load + float(injection.get((n, t), 0.0))
            res = min(cap_res, max(0.0, target_supply))
            remaining = target_supply - res
            base = min(cap_base, max(0.0, remaining))
            unserved_val = max(0.0, target_supply - res - base)

            res_gen[(n, t)] = res
            base_gen[(n, t)] = base
            unserved[(n, t)] = unserved_val

    dc_sanity_check(
        model,
        theta=theta,
        flow=flow,
        base_gen=base_gen,
        res_gen=res_gen,
        unserved=unserved,
        ref_node="A",
    )

