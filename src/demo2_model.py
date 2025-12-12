"""Skeleton for Demo2 three-node power system model.

This placeholder maps to docs/design.md and docs/architecture.mmd.
- read_params: load YAML/CSV toy inputs (loads, lines, alphas).
- build_model: prepare balance + DC flow constraints.
- run: solve the tiny scenario and emit tables/plots (TBD).
"""

from __future__ import annotations


def read_params(path: str) -> dict:
    """Load parameter file (stub)."""
    raise NotImplementedError("Implement YAML/CSV parsing for Demo2 params")


def build_model(params: dict):
    """Prepare data structures / optimization model (stub)."""
    raise NotImplementedError("Implement balance and DC flow setup")


def run(params_path: str):
    """End-to-end runner placeholder."""
    params = read_params(params_path)
    _ = build_model(params)
    raise NotImplementedError("Connect solver and return results")


if __name__ == "__main__":
    run("configs/demo2_toy.yml")
