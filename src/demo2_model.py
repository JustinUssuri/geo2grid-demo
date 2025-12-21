"""Skeleton for Demo2 three-node power system model.

This placeholder maps to docs/design.md and docs/architecture.mmd.
- read_params: load YAML toy inputs (handled in params.py).
- build_model: prepare balance + DC flow constraints.
- run: solve the tiny scenario and emit tables/plots (TBD).
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import DefaultDict, Iterable, List, Mapping, Tuple

from params import read_params

# Tiny step goal/IO (per dev guidelines):
# Goal: use parsed params to prepare DC balance structures (next steps).
# Inputs: path to YAML parsed via params.read_params.
# Outputs: placeholder for model structures; solver hookup pending.


NodeName = str
LineName = str
TimeSliceId = str


@dataclass(frozen=True)
class ModelIndex:
    nodes: Tuple[NodeName, ...]
    lines: Tuple[LineName, ...]
    time_slices: Tuple[TimeSliceId, ...]


@dataclass(frozen=True)
class Line:
    name: LineName
    frm: NodeName
    to: NodeName
    f_max: float
    x: float


@dataclass(frozen=True)
class ModelData:
    index: ModelIndex
    nodes: Mapping[NodeName, Mapping[str, float]]
    lines: Mapping[LineName, Line]
    in_lines: Mapping[NodeName, Tuple[LineName, ...]]
    out_lines: Mapping[NodeName, Tuple[LineName, ...]]


def _build_in_out_maps(lines: Iterable[Line]) -> tuple[dict[NodeName, tuple[LineName, ...]], dict[NodeName, tuple[LineName, ...]]]:
    in_lines: DefaultDict[NodeName, List[LineName]] = defaultdict(list)
    out_lines: DefaultDict[NodeName, List[LineName]] = defaultdict(list)
    for line in lines:
        out_lines[line.frm].append(line.name)
        in_lines[line.to].append(line.name)
    return (
        {n: tuple(v) for n, v in in_lines.items()},
        {n: tuple(v) for n, v in out_lines.items()},
    )


def build_model(params: dict) -> ModelData:
    """Prepare plain-Python model indices + wiring for node balance checks."""

    nodes: dict[NodeName, Mapping[str, float]] = params["nodes"]
    line_objs: list[Line] = [
        Line(
            name=l["name"],
            frm=l["from"],
            to=l["to"],
            f_max=float(l["f_max"]),
            x=float(l["x"]),
        )
        for l in params["lines"]
    ]

    time_slices = tuple(ts["id"] for ts in params["time_slices"])
    index = ModelIndex(
        nodes=tuple(nodes.keys()),
        lines=tuple(l.name for l in line_objs),
        time_slices=time_slices,
    )

    in_lines, out_lines = _build_in_out_maps(line_objs)
    lines_by_name = {l.name: l for l in line_objs}

    return ModelData(
        index=index,
        nodes=nodes,
        lines=lines_by_name,
        in_lines=in_lines,
        out_lines=out_lines,
    )


def _print_summary(model: ModelData) -> None:
    print("=== Demo2: model summary ===")
    print(f"nodes: {', '.join(model.index.nodes)}")
    print(f"lines: {', '.join(model.index.lines)}")
    print(f"time_slices: {', '.join(model.index.time_slices)}")
    print("")
    print("nodes:")
    for n in model.index.nodes:
        nd = model.nodes[n]
        res_derated = float(nd["res_cap"]) * float(nd["alpha"])
        print(
            f"  {n}: load={nd['load']} base_gen_max={nd['base_gen_max']} "
            f"res_cap={nd['res_cap']} alpha={nd['alpha']} res_derated={res_derated}"
        )
    print("")
    print("lines (from->to):")
    for ln in model.index.lines:
        l = model.lines[ln]
        print(f"  {l.name}: {l.frm}->{l.to} f_max={l.f_max} x={l.x}")


def _build_toy_injection(model: ModelData, magnitude: float) -> dict[tuple[NodeName, TimeSliceId], float]:
    """Create a minimal net-injection pattern for forward DC checks."""

    injection: dict[tuple[NodeName, TimeSliceId], float] = {}
    nodes = model.index.nodes
    if not nodes:
        return injection
    if len(nodes) == 1:
        for t in model.index.time_slices:
            injection[(nodes[0], t)] = 0.0
        return injection

    src = nodes[0]
    sink = nodes[-1]
    for t in model.index.time_slices:
        for n in nodes:
            injection[(n, t)] = 0.0
        injection[(src, t)] = magnitude
        injection[(sink, t)] = -magnitude
    return injection


def _print_forward_dc(
    model: ModelData,
    injection_mw: float,
    ref_node: NodeName | None,
) -> None:
    from dc_flow import compute_flow_from_theta, solve_theta_from_injection

    if not model.index.nodes:
        return
    anchor = ref_node or model.index.nodes[0]
    injection = _build_toy_injection(model, magnitude=injection_mw)
    theta = solve_theta_from_injection(model, injection=injection, ref_node=anchor)
    flow = compute_flow_from_theta(model, theta=theta)

    print("")
    print("forward DC demo (toy net injection):")
    print(f"  ref_node: {anchor}")
    print(f"  injection_mw: {injection_mw}")
    for t in model.index.time_slices:
        print(f"  time_slice: {t}")
        print("    injections:")
        for n in model.index.nodes:
            print(f"      {n}: {injection.get((n, t), 0.0)}")
        print("    theta:")
        for n in model.index.nodes:
            print(f"      {n}: {theta.get((n, t), 0.0)}")
        print("    flow (from->to):")
        for ln in model.index.lines:
            l = model.lines[ln]
            print(f"      {l.name}: {flow.get((ln, t), 0.0)}")


def run(
    params_path: str,
    forward_dc: bool = False,
    injection_mw: float = 1.0,
    ref_node: NodeName | None = None,
):
    """End-to-end plain-Python runner: build wiring and print a summary."""
    params = read_params(params_path)
    model = build_model(params)
    _print_summary(model)
    if forward_dc:
        _print_forward_dc(model, injection_mw=injection_mw, ref_node=ref_node)
    return model


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Demo2 plain-Python wiring + forward DC demo.")
    parser.add_argument("--params", default="configs/demo2_toy.yml", help="Path to YAML params.")
    parser.add_argument("--forward-dc", action="store_true", help="Run a toy forward DC solve and print theta/flow.")
    parser.add_argument("--injection-mw", type=float, default=1.0, help="Toy injection magnitude for forward DC.")
    parser.add_argument("--ref-node", default=None, help="Reference node for forward DC (defaults to first node).")
    args = parser.parse_args()
    run(
        args.params,
        forward_dc=args.forward_dc,
        injection_mw=args.injection_mw,
        ref_node=args.ref_node,
    )
