"""Skeleton for Demo2 three-node power system model.

This placeholder maps to docs/design.md and docs/architecture.mmd.
- read_params: load YAML toy inputs (handled in params.py).
- build_model: prepare balance + DC flow constraints.
- run: solve the tiny scenario and emit tables/plots (TBD).
"""

from __future__ import annotations

from params import read_params

# Tiny step goal/IO (per dev guidelines):
# Goal: use parsed params to prepare DC balance structures (next steps).
# Inputs: path to YAML parsed via params.read_params.
# Outputs: placeholder for model structures; solver hookup pending.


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
