"""Plain-Python DC power flow residual checks for Demo2.

This module does not solve an optimization problem. Instead, it provides:
  - residual computations for key equations (KCL balance, DC flow equation),
  - a small forward DC solve (given net injections, compute theta/flow),
  - bound/limit violation checks,
  - a single entrypoint `dc_sanity_check(...)` used by tests.
"""

from __future__ import annotations

from typing import Mapping

from demo2_model import LineName, ModelData, NodeName, TimeSliceId


def compute_kcl_residuals(
    model: ModelData,
    base_gen: Mapping[tuple[NodeName, TimeSliceId], float],
    res_gen: Mapping[tuple[NodeName, TimeSliceId], float],
    unserved: Mapping[tuple[NodeName, TimeSliceId], float],
    flow: Mapping[tuple[LineName, TimeSliceId], float],
) -> dict[tuple[NodeName, TimeSliceId], float]:
    """Compute node balance (KCL) residuals for each (node, time_slice).

    Sign convention:
      - flow[(l,t)] is positive in the line's (from -> to) direction
      - node balance uses +inflow - outflow
    Balance equation (residual == 0):
      base_gen + res_gen + unserved + Σ_in flow - Σ_out flow - load == 0
    """

    residuals: dict[tuple[NodeName, TimeSliceId], float] = {}
    for n in model.index.nodes:
        load_n = float(model.nodes[n]["load"])
        for t in model.index.time_slices:
            inflow = sum(flow.get((l, t), 0.0) for l in model.in_lines.get(n, ()))
            outflow = sum(flow.get((l, t), 0.0) for l in model.out_lines.get(n, ()))
            residuals[(n, t)] = (
                base_gen.get((n, t), 0.0)
                + res_gen.get((n, t), 0.0)
                + unserved.get((n, t), 0.0)
                + inflow
                - outflow
                - load_n
            )
    return residuals


def compute_dc_flow_residuals(
    model: ModelData,
    theta: Mapping[tuple[NodeName, TimeSliceId], float],
    flow: Mapping[tuple[LineName, TimeSliceId], float],
) -> dict[tuple[LineName, TimeSliceId], float]:
    """Compute DC flow equation residuals for each (line, time_slice).

    For each line l: i -> j, equation is:
      flow[l,t] = (theta[i,t] - theta[j,t]) / x[l]
    Residual returned is: flow - RHS (should be ~0).
    """

    residuals: dict[tuple[LineName, TimeSliceId], float] = {}
    for ln in model.index.lines:
        line = model.lines[ln]
        i, j, x = line.frm, line.to, float(line.x)
        for t in model.index.time_slices:
            rhs = (theta.get((i, t), 0.0) - theta.get((j, t), 0.0)) / x
            residuals[(ln, t)] = flow.get((ln, t), 0.0) - rhs
    return residuals


def compute_reference_bus_residuals(
    model: ModelData,
    theta: Mapping[tuple[NodeName, TimeSliceId], float],
    ref_node: NodeName,
) -> dict[TimeSliceId, float]:
    """Compute residuals for the reference bus constraint theta[ref_node,t] == 0."""

    return {t: theta.get((ref_node, t), 0.0) for t in model.index.time_slices}


def build_laplacian(model: ModelData) -> tuple[list[list[float]], list[NodeName]]:
    """Build the DC network Laplacian L and return (L, node_order)."""

    nodes = list(model.index.nodes)
    index = {n: i for i, n in enumerate(nodes)}
    size = len(nodes)
    L = [[0.0 for _ in range(size)] for _ in range(size)]

    for ln in model.index.lines:
        line = model.lines[ln]
        i = index[line.frm]
        j = index[line.to]
        b = 1.0 / float(line.x)

        L[i][i] += b
        L[j][j] += b
        L[i][j] -= b
        L[j][i] -= b

    return L, nodes


def _solve_linear_system(matrix: list[list[float]], rhs: list[float], tol: float = 1e-12) -> list[float]:
    """Solve a dense linear system Ax=b with Gaussian elimination and partial pivoting."""

    n = len(matrix)
    if n == 0:
        return []

    A = [row[:] for row in matrix]
    b = rhs[:]

    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(A[r][col]))
        if abs(A[pivot][col]) <= tol:
            raise ValueError("Singular matrix in DC solve")
        if pivot != col:
            A[col], A[pivot] = A[pivot], A[col]
            b[col], b[pivot] = b[pivot], b[col]

        pivot_val = A[col][col]
        for j in range(col, n):
            A[col][j] /= pivot_val
        b[col] /= pivot_val

        for r in range(col + 1, n):
            factor = A[r][col]
            if factor == 0.0:
                continue
            for j in range(col, n):
                A[r][j] -= factor * A[col][j]
            b[r] -= factor * b[col]

    x = [0.0 for _ in range(n)]
    for i in range(n - 1, -1, -1):
        x[i] = b[i] - sum(A[i][j] * x[j] for j in range(i + 1, n))
    return x


def solve_theta_from_injection(
    model: ModelData,
    injection: Mapping[tuple[NodeName, TimeSliceId], float],
    ref_node: NodeName = "A",
    tol: float = 1e-9,
) -> dict[tuple[NodeName, TimeSliceId], float]:
    """Solve for theta given net injections P (sum of P must be ~0 per time slice)."""

    L, nodes = build_laplacian(model)
    if ref_node not in nodes:
        raise ValueError(f"Reference node '{ref_node}' not found in model nodes")

    n = len(nodes)
    ref_index = nodes.index(ref_node)
    keep_indices = [i for i in range(n) if i != ref_index]

    theta: dict[tuple[NodeName, TimeSliceId], float] = {}
    if n == 1:
        for t in model.index.time_slices:
            theta[(nodes[0], t)] = 0.0
        return theta

    L_reduced = [[L[i][j] for j in keep_indices] for i in keep_indices]

    for t in model.index.time_slices:
        P = [float(injection.get((node, t), 0.0)) for node in nodes]
        if abs(sum(P)) > tol:
            raise ValueError(f"Net injection must sum to 0 for time slice {t}")
        P_reduced = [P[i] for i in keep_indices]

        theta_reduced = _solve_linear_system(L_reduced, P_reduced)

        theta[(ref_node, t)] = 0.0
        for idx, val in zip(keep_indices, theta_reduced):
            theta[(nodes[idx], t)] = val

    return theta


def compute_flow_from_theta(
    model: ModelData,
    theta: Mapping[tuple[NodeName, TimeSliceId], float],
) -> dict[tuple[LineName, TimeSliceId], float]:
    """Compute line flows from theta using flow = (theta_from - theta_to) / x."""

    flow: dict[tuple[LineName, TimeSliceId], float] = {}
    for ln in model.index.lines:
        line = model.lines[ln]
        x = float(line.x)
        for t in model.index.time_slices:
            flow[(ln, t)] = (theta.get((line.frm, t), 0.0) - theta.get((line.to, t), 0.0)) / x
    return flow


def find_line_limit_violations(
    model: ModelData,
    flow: Mapping[tuple[LineName, TimeSliceId], float],
    tol: float = 1e-9,
) -> list[tuple[LineName, TimeSliceId, str, float]]:
    """Return a list of (line, time_slice, side, violation_amount) for |flow| <= f_max violations."""

    violations: list[tuple[LineName, TimeSliceId, str, float]] = []
    for ln in model.index.lines:
        f_max = float(model.lines[ln].f_max)
        for t in model.index.time_slices:
            f = float(flow.get((ln, t), 0.0))
            if f > f_max + tol:
                violations.append((ln, t, "upper", f - f_max))
            if f < -f_max - tol:
                violations.append((ln, t, "lower", (-f_max) - f))
    return violations


def find_generation_bound_violations(
    model: ModelData,
    base_gen: Mapping[tuple[NodeName, TimeSliceId], float],
    res_gen: Mapping[tuple[NodeName, TimeSliceId], float],
    unserved: Mapping[tuple[NodeName, TimeSliceId], float],
    tol: float = 1e-9,
) -> list[tuple[str, NodeName, TimeSliceId, str, float]]:
    """Return a list of violations for simple bounds on generation and unserved load."""

    violations: list[tuple[str, NodeName, TimeSliceId, str, float]] = []
    for n in model.index.nodes:
        node = model.nodes[n]
        cap_res = float(node["res_cap"]) * float(node["alpha"])
        cap_base = float(node["base_gen_max"])

        for t in model.index.time_slices:
            r = float(res_gen.get((n, t), 0.0))
            b = float(base_gen.get((n, t), 0.0))
            u = float(unserved.get((n, t), 0.0))

            if r < -tol:
                violations.append(("res_gen", n, t, "lower", -r))
            if r > cap_res + tol:
                violations.append(("res_gen", n, t, "upper", r - cap_res))
            if b < -tol:
                violations.append(("base_gen", n, t, "lower", -b))
            if b > cap_base + tol:
                violations.append(("base_gen", n, t, "upper", b - cap_base))
            if u < -tol:
                violations.append(("unserved", n, t, "lower", -u))
    return violations


def _assert_residuals_small(
    residuals: Mapping[object, float],
    tol: float,
    name: str,
) -> None:
    worst_key: object | None = None
    worst_abs = -1.0
    for k, v in residuals.items():
        av = abs(float(v))
        if av > worst_abs:
            worst_abs = av
            worst_key = k
    if worst_key is not None and worst_abs > tol:
        raise AssertionError(f"{name} violated at {worst_key}: residual={residuals[worst_key]}")


def dc_sanity_check(
    model: ModelData,
    theta: Mapping[tuple[NodeName, TimeSliceId], float],
    flow: Mapping[tuple[LineName, TimeSliceId], float],
    base_gen: Mapping[tuple[NodeName, TimeSliceId], float],
    res_gen: Mapping[tuple[NodeName, TimeSliceId], float],
    unserved: Mapping[tuple[NodeName, TimeSliceId], float],
    ref_node: NodeName = "A",
    tol: float = 1e-9,
) -> None:
    """Sanity check DC flow wiring: residuals ~0 and simple bounds satisfied."""

    kcl = compute_kcl_residuals(model, base_gen=base_gen, res_gen=res_gen, unserved=unserved, flow=flow)
    dc = compute_dc_flow_residuals(model, theta=theta, flow=flow)
    ref = compute_reference_bus_residuals(model, theta=theta, ref_node=ref_node)

    _assert_residuals_small(kcl, tol=tol, name="KCL balance")
    _assert_residuals_small(dc, tol=tol, name="DC flow equation")
    _assert_residuals_small(ref, tol=tol, name="Reference bus")

    line_viol = find_line_limit_violations(model, flow=flow, tol=tol)
    if line_viol:
        raise AssertionError(f"Line limit violated: {line_viol[0]}")

    gen_viol = find_generation_bound_violations(
        model,
        base_gen=base_gen,
        res_gen=res_gen,
        unserved=unserved,
        tol=tol,
    )
    if gen_viol:
        raise AssertionError(f"Generation bound violated: {gen_viol[0]}")
