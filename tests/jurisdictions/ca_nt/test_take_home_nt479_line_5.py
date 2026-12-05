"""NT479 (2025) line 5, line 3 minus line 4, not below 0: the adjusted net income.

Form text (Form NT479, CRA 5012-TC): "Line 5: Line 3 minus line 4 (if negative, enter "0")
Adjusted net income". One core/subtract_not_below_zero step over line 3 (`amount`) and line 4
(`less`), rounded to the cent. Line 6 is "Amount from line 5 (all columns)", a copy with no step.
By hand at a salary of 30,000: line 3 is 28,000.00 (24400 of 1,000 and 25000 of 735 off 29,735.00)
and line 4 is 500.00, so line 5 is 27,500.00; blank 24400, 25000 and 25600 leave 29,735.00; a
25600 of 40,000 takes it below 0 and line 5 is 0.00."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

from tests.jurisdictions.ca_nt import nt479_support as s

D = Decimal


def test_line_5_is_line_3_when_line_4_is_blank(tmp_path: Path) -> None:
    assert s.figure(s.sheet(tmp_path, "30000"), s.LINE_5) == D("29735.00")


def test_line_5_is_line_3_less_line_4(tmp_path: Path) -> None:
    result = s.sheet(tmp_path, "30000", t1_24400="1000", t1_25000="735", t1_25600="500")

    assert s.figure(result, s.LINE_5) == D("27500.00")


def test_line_5_is_0_when_line_4_exceeds_line_3(tmp_path: Path) -> None:
    value = s.figure(s.sheet(tmp_path, "30000", t1_25600="40000"), s.LINE_5)

    assert value == D("0.00")
    assert str(value) == "0.00"


def test_line_5_is_one_subtract_not_below_zero_step_over_lines_3_and_4() -> None:
    (step,) = s.steps(reference="5")

    assert step["name"] == "core/subtract_not_below_zero"
    assert step["unit"] == "ca/cad"
    assert step["params"] == {"rounding": s.CENT_ROUNDING}
    assert step["consumes"] == {"amount": s.LINE_3, "less": s.LINE_4}
    assert step["produces"] == {"output": s.LINE_5}
