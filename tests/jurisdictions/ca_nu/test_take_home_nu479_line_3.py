"""NU479 (2025) line 3, line 1 minus line 2, not below 0.

Form text (Form NU479, CRA 5014-TC): "Line 3: Line 1 minus line 2 (if negative, enter "0")". One
core/subtract_not_below_zero step over line 1 (`amount`) and line 2 (`less`), rounded to the cent.
By hand at a salary of 30,000: line 1 is 29,735.00, line 2 is 1,000.00 + 735.00 = 1,735.00, so
line 3 is 28,000.00; with line 2 blank it is 29,735.00; with 24400 of 30,000.00 against a line 1
of 19,835.00 (salary 20,000) the difference is negative and line 3 is 0.00.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

from tests.jurisdictions.ca_nu import nu479_support as s

D = Decimal


def test_line_3_is_line_1_when_line_2_is_blank(tmp_path: Path) -> None:
    assert s.figure(s.sheet(tmp_path, "30000"), s.LINE_3) == D("29735.00")


def test_line_3_is_line_1_less_line_2(tmp_path: Path) -> None:
    result = s.sheet(tmp_path, "30000", t1_24400="1000", t1_25000="735")

    assert s.figure(result, s.LINE_3) == D("28000.00")


def test_line_3_is_0_when_line_2_exceeds_line_1(tmp_path: Path) -> None:
    value = s.figure(s.sheet(tmp_path, "20000", t1_24400="30000"), s.LINE_3)

    assert value == D("0.00")
    assert str(value) == "0.00"


def test_line_3_is_one_subtract_not_below_zero_step_over_lines_1_and_2() -> None:
    (step,) = s.steps(reference="3")

    assert step["name"] == "core/subtract_not_below_zero"
    assert step["unit"] == "ca/cad"
    assert step["params"] == {"rounding": s.CENT_ROUNDING}
    assert step["consumes"] == {"amount": s.LINE_1, "less": s.LINE_2}
    assert step["produces"] == {"output": s.LINE_3}
