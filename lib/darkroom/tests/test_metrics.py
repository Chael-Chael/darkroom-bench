"""CIEDE2000 against pairs from Sharma, Wu & Dalal (2005), Table 1."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from metrics import de2000  # noqa: E402


@pytest.mark.parametrize("lab1,lab2,expected", [
    ((50, 2.6772, -79.7751), (50, 0, -82.7485), 2.0425),
    ((50, 0, 0), (50, -1, 2), 2.3669),
    ((50, 2.5, 0), (73, 25, -18), 27.1492),
    ((60.2574, -34.0099, 36.2677), (60.4626, -34.1751, 39.4387), 1.2644),
])
def test_sharma_pairs(lab1, lab2, expected):
    assert de2000(np.array(lab1, float), np.array(lab2, float)) == pytest.approx(expected, abs=1e-4)
