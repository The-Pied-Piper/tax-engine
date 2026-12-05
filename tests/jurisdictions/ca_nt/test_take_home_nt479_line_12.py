"""NT479 (2025) line 12, line 10 plus line 11.

Form text (Form NT479, CRA 5012-TC): "Line 12: Line 10 plus line 11 Enter this amount on line 13".
One core/sum step over line 10 and line 11, rounded to the cent through `ca-nt/cent_rounding`. The
form prints no title the ticket quotes, so the title is not pinned. By hand: 10,000 gives 258.31 +
0.00; 14,000 gives 23.69 + 312.00 = 335.69; 20,000 gives 97.94 + 312.00 = 409.94; 70,000 gives
213.35 + 762.00 = 975.35 (above the line 13 maximum).
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.jurisdictions.ca_nt import nt479_support as s

D = Decimal


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("10000", "258.31"), ("14000", "335.69"), ("20000", "409.94"), ("70000", "975.35")],
)
def test_line_12_is_line_10_plus_line_11(tmp_path: Path, salary: str, expected: str) -> None:
    assert s.derived(D(salary))[s.LINE_12] == D(expected)
    value = s.figure(s.sheet(tmp_path, salary), s.LINE_12)

    assert value == D(expected)
    assert str(value) == expected


def test_line_12_is_one_sum_step_over_lines_10_and_11() -> None:
    (step,) = s.steps(reference="12")

    s.assert_step(
        step,
        name="core/sum",
        unit="ca/cad",
        params={"rounding": s.CENT_ROUNDING},
        consumes={"parts": [s.LINE_10, s.LINE_11]},
        produces={"output": s.LINE_12},
    )
