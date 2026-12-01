"""Form T2222 (2025) line 4 and line 5: "Line 4 ...: If you worked at a special work site, enter the
amount from box 31 of your T4 slip" and "Line 5: Line 3 minus line 4 (if negative, enter "0")".

Line 4 is an optional input (blank read as 0); line 5 is the step. The form is composed by
`tests/t2222_support.py`.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.t2222_support import amount, days, figure, steps, t1, t2222, worksheets

D = Decimal


def test_line_5_is_line_3_less_line_4_read_as_0_when_blank_and_not_below_zero() -> None:
    assert steps("t2222_line_5.yaml") == [
        {
            "name": "core/subtract_not_below_zero",
            "reference": "5",
            "unit": "ca/cad",
            "params": {"rounding": "ca/cent_rounding"},
            "consumes": {"amount": "ca/t2222_line_3", "less": "ca/t2222_line_4"},
            "blank": {"less": "0"},
            "produces": {"output": "ca/t2222_line_5"},
        }
    ]


@pytest.mark.parametrize(
    ("line_4", "expected"),
    [(None, "8030.00"), ("1500", "6530.00"), ("8030", "0.00"), ("9000", "0.00")],
)
def test_line_5_is_line_3_less_line_4_and_never_below_zero(
    tmp_path: Path, line_4: str | None, expected: str
) -> None:
    given = () if line_4 is None else (amount("ca/t2222_line_4", line_4),)
    sheet = t2222(worksheets(tmp_path, "70000", *days(365, 365), *given))

    assert figure(sheet, "ca/t2222_line_5") == D(expected)


def test_line_4_typed_in_lowers_the_t1_taxable_income_deduction(tmp_path: Path) -> None:
    # Net income 69,335.00; line 19 is line 13, which is line 5 (6,530.00); line 26000 is
    # 69,335.00 less 6,530.00.
    sheets = worksheets(tmp_path, "70000", *days(365, 365), amount("ca/t2222_line_4", "1500"))

    assert figure(t2222(sheets), "ca/t2222_line_19") == D("6530.00")
    assert figure(t1(sheets), "ca/taxable_income") == D("62805.00")
