"""NT479 (2025) line 19, line 17 plus line 18.

Form text (Form NT479, CRA 5012-TC): "Line 17: Enter the basic credit for self from line 13.",
"Line 18 and line 62480: ... enter the basic credit for self from their Form NT479. If not, enter
"0"." and "Line 19: Line 17 plus line 18 =". Line 17 is a copy of line 13 and has no step: one
core/sum step over line 13 and line 18 (the gated figure, never blank), rounded to the cent. By hand
at a salary of 10,000: line 13 is 258.31, so line 19 is 258.31 with line 18 blank or 0 and 516.62
with a spouse (line 15 answer 1) and a line 18 of 258.31. A line 18 amount given without the line 15
answer is not line 18 (see test_take_home_nt479_line_18.py), so line 19 is line 13 only.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.jurisdictions.ca_nt import nt479_support as s

D = Decimal


@pytest.mark.parametrize(
    ("line_15", "line_18", "expected"),
    [
        (None, None, "258.31"),
        (1, None, "258.31"),
        (1, "0", "258.31"),
        (1, "258.31", "516.62"),
        (None, "258.31", "258.31"),
        (0, "258.31", "258.31"),
    ],
)
def test_line_19_is_line_13_plus_the_gated_line_18(
    tmp_path: Path, line_15: int | None, line_18: str | None, expected: str
) -> None:
    value = s.figure(s.sheet(tmp_path, "10000", line_15=line_15, line_18=line_18), s.LINE_19)

    assert value == D(expected)
    assert str(value) == expected


def test_line_19_is_one_sum_step_over_lines_13_and_18() -> None:
    (step,) = s.steps(reference="19")

    s.assert_step(
        step,
        name="core/sum",
        unit="ca/cad",
        params={"rounding": s.CENT_ROUNDING},
        consumes={"parts": [s.LINE_13, s.LINE_18]},
        produces={"output": s.LINE_19},
    )
    assert "blank" not in step
