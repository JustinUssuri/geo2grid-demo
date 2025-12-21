from pathlib import Path
import sys


# Make src importable without installing as a package.
ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.append(str(SRC_DIR))


from dc_flow import dc_sanity_check, find_line_limit_violations
from demo2_model import build_model
from params import read_params


TOY_CFG = Path(__file__).resolve().parent.parent / "configs" / "demo2_toy.yml"


def test_dc_sanity_check_trivial_solution_toy_config():
    params = read_params(str(TOY_CFG))
    model = build_model(params)

    # Trivial feasible assignment:
    # - theta is all zeros (with reference bus A implied)
    # - flow is all zeros, satisfying DC flow equations and line limits
    # - each node meets its own load with RES first, then baseline gen, then unserved
    theta, flow = {}, {}
    base_gen, res_gen, unserved = {}, {}, {}

    for t in model.index.time_slices:
        for n in model.index.nodes:
            theta[(n, t)] = 0.0
        for ln in model.index.lines:
            flow[(ln, t)] = 0.0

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

    dc_sanity_check(
        model,
        theta=theta,
        flow=flow,
        base_gen=base_gen,
        res_gen=res_gen,
        unserved=unserved,
        ref_node="A",
    )


def test_line_limit_violation_detected():
    params = read_params(str(TOY_CFG))
    model = build_model(params)

    flow = {}
    for t in model.index.time_slices:
        for ln in model.index.lines:
            flow[(ln, t)] = 0.0

    ln = model.index.lines[0]
    t0 = model.index.time_slices[0]
    f_max = float(model.lines[ln].f_max)
    flow[(ln, t0)] = f_max + 1.0

    violations = find_line_limit_violations(model, flow=flow)
    assert violations
    assert violations[0][0] == ln
