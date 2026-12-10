"""Form T2222 (2025) line 9 and line 10: "Line 9 ... enter the amount from box 31 of your T4
slip" and "Line 10: Line 8 minus line 9 (if negative, enter "0")".

Line 9 is an optional input (blank read as 0); line 10 is the step. The form is composed by
`tests/t2222_support.py`.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

from tests.t2222_support import amount, days, figure, steps, t2222, worksheets, zone_b_days

D = Decimal


def test_line_10_is_line_8_less_line_9_read_as_0_when_blank_and_not_below_zero() -> None:
    assert steps("t2222_line_10.yaml") == [
        {
            "name": "core/subtract_not_below_zero",
            "reference": "10",
            "unit": "ca/cad",
            "params": {"rounding": "ca/cent_rounding"},
            "consumes": {"amount": "ca/t2222_line_8", "less": "ca/t2222_line_9"},
            "blank": {"less": "0"},
            "produces": {"output": "ca/t2222_line_10"},
        }
    ]


def test_line_9_lowers_line_10_and_never_below_zero(tmp_path: Path) -> None:
    given = (*days(0, 0), *zone_b_days(200, 200))
    lowered = t2222(worksheets(tmp_path, "70000", *given, amount("ca/t2222_line_9", "500")))
    floored = t2222(worksheets(tmp_path, "70000", *given, amount("ca/t2222_line_9", "9000")))

    assert figure(lowered, "ca/t2222_line_10") == D("1700.00")
    assert figure(floored, "ca/t2222_line_10") == D("0.00")
