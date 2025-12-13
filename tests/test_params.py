from pathlib import Path
import sys

import pytest

# Make src importable without installing as a package.
ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.append(str(SRC_DIR))

from params import read_params

# Fixture path to the toy config used for smoke testing.
TOY_CFG = Path(__file__).resolve().parent.parent / "configs" / "demo2_toy.yml"


def test_read_params_smoke_valid():
    params = read_params(str(TOY_CFG))

    assert set(params.keys()) == {"globals", "nodes", "lines", "time_slices"}
    assert params["globals"]["penalty_unserved"] >= 0
    assert len(params["nodes"]) == 3
    assert {"A", "B", "C"} <= set(params["nodes"].keys())
    assert len(params["lines"]) == 3
    assert len(params["time_slices"]) >= 1


def test_read_params_invalid_line_endpoint(tmp_path: Path):
    bad_cfg = tmp_path / "bad.yml"
    bad_cfg.write_text(
        """
globals:
  penalty_unserved: 1
nodes:
  A:
    load: 1
    alpha: 0.5
    res_cap: 1
    base_gen_max: 0
lines:
  A-D:
    f_max: 1
    x: 0.1
time_slices:
  - id: t1
    weight: 1.0
""",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="endpoints"):
        read_params(str(bad_cfg))
