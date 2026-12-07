"""pack.py must produce the same bytes as darktable's own encoder.

The expected blobs come from darktable-mcp `encode_params` (darktable 5.7 nightly).
modules.json describes darktable 5.6.2, whose sigmoid struct (v3) lacks the last
field of the nightly's v4, so the sigmoid blobs are cut to their first 56 bytes.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pack import LookError, MODULES, pack, unpack  # noqa: E402

DEFAULTS = {
    "exposure": "00000000000000000000000000004842000080c00000000001000000",
    "grain": "020000006d26f0400000c8410000c842",
    "sigmoid": "0000c03f000000000000c8426c09793c000000000000c842000000000000000000000000000000000000000000000000000000000000000001000000"[:112],
}
CASES = [
    ("colorbalancergb",
     {"shadows_H": 210, "shadows_C": 0.12, "highlights_H": 45, "highlights_C": 0.08, "contrast": 0.2,
      "saturation_formula": "DT_COLORBALANCE_SATURATION_JZAZBZ"},
     "000000008fc2f53d00005243000000000000000000000000000000000ad7a33d00003442000000000000000000000000"
     "0000803f000000000000803f000000000000000000000000000000000000000000000000000000000000000000000000"
     "0000000000000000000000000000000091ed3c3e0000000091ed3c3ecdcc4c3e00000000"),
    ("sigmoid",
     {"middle_grey_contrast": 2.1, "color_processing": 1, "base_primaries": "DT_SIGMOID_REC2020",
     },
     "66660640000000000000c8426c09793c010000000000c842000000000000000000000000000000000000000000000000000000000100000000000000"[:112]),
]


@pytest.mark.parametrize("op", sorted(DEFAULTS))
def test_defaults_match_darktable(op):
    assert pack(op, {}).hex() == DEFAULTS[op]


@pytest.mark.parametrize("op,params,blob", CASES)
def test_values_match_darktable(op, params, blob):
    assert pack(op, params).hex() == blob


@pytest.mark.parametrize("op", sorted(MODULES))
def test_round_trip(op):
    assert pack(op, unpack(op, pack(op, {}))) == pack(op, {})


@pytest.mark.parametrize("op,params", [
    ("lut3d", {}),
    ("exposure", {"exposre": 1}),
    ("exposure", {"exposure": 40}),
    ("exposure", {"mode": "NOPE"}),
    ("exposure", {"exposure": "1"}),
])
def test_rejects_bad_input(op, params):
    with pytest.raises(LookError):
        pack(op, params)
