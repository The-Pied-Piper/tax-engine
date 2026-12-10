"""Form T2222 (2025) line 8: "Line 6 plus line 7".

The form is composed by `tests/t2222_support.py`.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

from tests.t2222_support import days, figure, steps, t2222, worksheets, zone_b_days

D = Decimal


def test_line_8_is_line_6_plus_line_7() -> None:
    assert steps("t2222_line_8.yaml") == [
        {
            "name": "core/sum",
            "reference": "8",
            "unit": "ca/cad",
            "params": {"rounding": "ca/cent_rounding"},
            "consumes": {"parts": ["ca/t2222_line_6", "ca/t2222_line_7"]},
            "produces": {"output": "ca/t2222_line_8"},
        }
    ]


def test_zone_b_alone_is_5_50_a_day_for_each_of_the_two_amounts(tmp_path: Path) -> None:
    # 200 days at 5.50 is 1,100.00, twice: line 8 and line 10 are 2,200.00, and line 5 is 0.
    sheet = t2222(worksheets(tmp_path, "70000", *days(0, 0), *zone_b_days(200, 200)))

    assert figure(sheet, "ca/t2222_line_6") == D("1100.00")
    assert figure(sheet, "ca/t2222_line_7") == D("1100.00")
    assert figure(sheet, "ca/t2222_line_8") == figure(sheet, "ca/t2222_line_10") == D("2200.00")
    assert figure(sheet, "ca/t2222_line_11") == figure(sheet, "ca/t2222_line_13") == D("2200.00")
    assert figure(sheet, "ca/t2222_line_19") == D("2200.00")
