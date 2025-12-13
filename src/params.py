"""
Goal: load and validate Demo2 YAML parameters (3-node system) with pydantic.
Inputs: path to YAML with globals (penalty_unserved), nodes (load, res_cap, alpha, base_gen_max),
        lines (f_max, x, name as From-To), time_slices (id, weight).
Outputs: dict with parsed/validated globals, nodes, lines, time_slices (compat with previous interface).
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator


class GlobalsCfg(BaseModel):
    model_config = ConfigDict(extra="forbid")
    penalty_unserved: float = Field(..., ge=0)


class NodeCfg(BaseModel):
    model_config = ConfigDict(extra="forbid")
    load: float = Field(..., ge=0)
    alpha: float = Field(..., ge=0, le=1)
    res_cap: float = Field(..., ge=0)
    base_gen_max: float = Field(..., ge=0)


class LineCfg(BaseModel):
    model_config = ConfigDict(extra="forbid")
    f_max: float = Field(..., ge=0)
    x: float = Field(..., gt=0)


class TimeSliceCfg(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str
    weight: float = Field(..., gt=0)


class Params(BaseModel):
    model_config = ConfigDict(extra="forbid")

    globals: GlobalsCfg
    nodes: Dict[str, NodeCfg]
    lines: Dict[str, LineCfg]
    time_slices: List[TimeSliceCfg]

    @model_validator(mode="after")
    def _check_lines(self):
        node_names = set(self.nodes.keys())
        if not node_names:
            raise ValueError("nodes must be non-empty")
        if not self.lines:
            raise ValueError("lines must be non-empty")
        for line_name in self.lines:
            parts = line_name.split("-")
            if len(parts) != 2 or not all(parts):
                raise ValueError(f"Line name '{line_name}' must be 'From-To'")
            missing = [p for p in parts if p not in node_names]
            if missing:
                raise ValueError(f"Line '{line_name}' endpoints must exist in nodes: missing {missing}")
        if not self.time_slices:
            raise ValueError("time_slices must be non-empty")
        return self


def read_params(path: str) -> dict:
    """Load YAML parameters and return validated structures (dict)."""
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    params = Params.model_validate(raw)

    nodes = {name: node.model_dump() for name, node in params.nodes.items()}
    lines = []
    for line_name, cfg in params.lines.items():
        frm, to = line_name.split("-")
        line_dict = {"name": line_name, "from": frm, "to": to}
        line_dict.update(cfg.model_dump())
        lines.append(line_dict)

    time_slices = [ts.model_dump() for ts in params.time_slices]

    return {
        "globals": params.globals.model_dump(),
        "nodes": nodes,
        "lines": lines,
        "time_slices": time_slices,
    }
