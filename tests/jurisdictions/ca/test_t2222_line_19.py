"""Form T2222 (2025) line 17, line 18 and line 19: "Line 17: Enter the amount from line 13 in Step
2. Line 18: Enter the amount from line 16 in Step 3. Line 19: Line 17 plus line 18 Enter this amount
on line 25500 of your return".

Lines 17 and 18 print another line unchanged, so they have no part: line 19 adds lines 13 and 16.
The form is composed by `tests/t2222_support.py`.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.t2222_support import amount, days, figure, steps, t2222, worksheets

D = Decimal

TABLE = [("20000", "3967.00"), ("30000", "5947.00"), ("70000", "8030.00"), ("200000", "8030.00")]


def test_line_19_adds_line_13_as_line_17_and_line_16_as_line_18() -> None:
    assert steps("t2222_line_19.yaml") == [
        {
            "name": "core/sum",
            "reference": "19",
            "unit": "ca/cad",
            "params": {"rounding": "ca/cent_rounding"},
            "consumes": {"parts": ["ca/t2222_line_13", "ca/t2222_line_16"]},
            "produces": {"output": "ca/t2222_line_19"},
        }
    ]


@pytest.mark.parametrize(("salary", "line_13"), TABLE)
def test_line_17_is_line_13_and_with_no_travel_line_19_is_line_13(
    tmp_path: Path, salary: str, line_13: str
) -> None:
    sheet = t2222(worksheets(tmp_path, salary, *days(365, 365)))

    assert figure(sheet, "ca/t2222_line_19") == D(line_13)


def test_line_18_is_line_16_added_to_line_17(tmp_path: Path) -> None:
    # Line 17 is 8,030.00 (salary 70,000); line 16 is 1,200.00 plus 50% of 1,200.00.
    given = (amount("ca/t2222_line_14", "1200"), amount("ca/t2222_box_b_total", "1200"))
    sheet = t2222(worksheets(tmp_path, "70000", *days(365, 365), *given))

    assert figure(sheet, "ca/t2222_line_16") == D("1800.00")
    assert figure(sheet, "ca/t2222_line_19") == D("9830.00")
