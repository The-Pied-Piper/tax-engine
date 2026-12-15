"""NU479 (2025) line 11, line 5 minus line 10, not below 0.

Form text (Form NU479, CRA 5014-TC): "Line 11: Line 5 minus line 10 (if negative, enter "0")". One
core/subtract_not_below_zero step over line 5 (`amount`) and line 10 (`less`), rounded to the cent.
By hand: a salary of 70,000 has line 5 of 69,335.00 (the salary less the enhanced CPP deduction of
665.00), so line 11 is 9,335.00; a salary of 50,000 has line 5 of 49,535.00, below the base amount,
so line 11 is 0.00.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.jurisdictions.ca_nu import nu479_support as s

D = Decimal


@pytest.mark.parametrize(
    ("salary", "line_5", "expected"),
    [("70000", "69335.00", "9335.00"), ("50000", "49535.00", "0.00")],
)
def test_line_11_is_line_5_less_the_base_amount_not_below_0(
    tmp_path: Path, salary: str, line_5: str, expected: str
) -> None:
    result = s.sheet(tmp_path, salary, exports=s.SUPPLEMENT_LINES)

    assert s.figure(result, s.LINE_5) == D(line_5)
    value = s.figure(result, s.LINE_11)
    assert value == D(expected)
    assert str(value) == expected


def test_line_11_is_one_subtract_not_below_zero_step_over_lines_5_and_10() -> None:
    (step,) = s.steps(reference="11")

    assert step == {
        "name": "core/subtract_not_below_zero",
        "title": "Adjusted net income over the base amount",
        "reference": "11",
        "unit": "ca/cad",
        "params": {"rounding": s.CENT_ROUNDING},
        "consumes": {"amount": s.LINE_5, "less": s.LINE_10},
        "produces": {"output": s.LINE_11},
    }
