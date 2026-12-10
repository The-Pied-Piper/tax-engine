"""Form T2222 (2025) line 11: "Line 5 plus line 10".

The form is composed by `tests/t2222_support.py`.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

from tests.t2222_support import days, figure, steps, t2222, worksheets, zone_b_days

D = Decimal


def test_line_11_is_line_5_plus_line_10() -> None:
    assert steps("t2222_line_11.yaml") == [
        {
            "name": "core/sum",
            "reference": "11",
            "unit": "ca/cad",
            "params": {"rounding": "ca/cent_rounding"},
            "consumes": {"parts": ["ca/t2222_line_5", "ca/t2222_line_10"]},
            "produces": {"output": "ca/t2222_line_11"},
        }
    ]


def test_a_return_with_no_zone_b_days_has_zone_b_lines_of_0_and_line_11_is_line_5(
    tmp_path: Path,
) -> None:
    sheet = t2222(worksheets(tmp_path, "70000"))

    assert [figure(sheet, f"ca/t2222_line_{n}") for n in (6, 7, 8, 10)] == [D("0.00")] * 4
    assert figure(sheet, "ca/t2222_line_11") == figure(sheet, "ca/t2222_line_5") == D("8030.00")


def test_a_move_from_one_zone_to_the_other_adds_line_5_and_line_10(tmp_path: Path) -> None:
    # Zone A 100 days twice is 2,200.00; Zone B 265 days twice (1,457.50 each) is 2,915.00.
    sheet = t2222(worksheets(tmp_path, "70000", *days(100, 100), *zone_b_days(265, 265)))

    assert figure(sheet, "ca/t2222_line_5") == D("2200.00")
    assert figure(sheet, "ca/t2222_line_10") == D("2915.00")
    assert figure(sheet, "ca/t2222_line_11") == D("5115.00")
