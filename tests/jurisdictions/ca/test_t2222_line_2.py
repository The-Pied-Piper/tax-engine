"""Form T2222 (2025) line 2: "Enter the number of days you qualify for the additional residency
amount in 2025 multiplied by $11.00".

Line 1's construction over the line 2 days input, after a check that the days are at most the
days of line 1: the guide says the additional residency amount is claimed "for the days you used
to calculate your basic residency amount", so more days than line 1's are refused, not capped. The
form is composed by `tests/t2222_support.py`.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tax_engine.domain.errors import InputAboveBoundError
from tests.t2222_support import days, figure, steps, t2222, worksheets

D = Decimal


def test_line_2_is_the_additional_days_times_the_amount_per_day() -> None:
    assert steps("t2222_line_2.yaml") == [
        {
            "name": "core/count_at_most",
            "consumes": {"count": "ca/t2222_line_2_days", "maximum": "ca/t2222_line_1_days"},
            "produces": {"output": "ca/t2222_line_2_days_checked"},
        },
        {
            "name": "core/per_unit_amount",
            "reference": "2",
            "unit": "ca/cad",
            "params": {"amount": "ca/northern_residency_amount_per_day"},
            "consumes": {"count": "ca/t2222_line_2_days_checked"},
            "produces": {"output": "ca/t2222_line_2"},
        },
    ]


@pytest.mark.parametrize(("typed", "expected"), [(365, "4015.00"), (100, "1100.00"), (0, "0.00")])
def test_line_2_is_11_dollars_a_day(tmp_path: Path, typed: int, expected: str) -> None:
    sheet = t2222(worksheets(tmp_path, "70000", *days(365, typed)))

    assert figure(sheet, "ca/t2222_line_2") == D(expected)


def test_line_2_days_equal_to_line_1_days_are_accepted(tmp_path: Path) -> None:
    sheet = t2222(worksheets(tmp_path, "70000", *days(100, 100)))

    assert figure(sheet, "ca/t2222_line_2") == D("1100.00")


def test_line_2_days_above_line_1_days_are_refused(tmp_path: Path) -> None:
    with pytest.raises(
        InputAboveBoundError, match="ca/t2222_line_2_days 300 is above ca/t2222_line_1_days 100"
    ):
        worksheets(tmp_path, "70000", *days(100, 300))


def test_line_2_days_above_a_line_1_left_at_365_are_refused(tmp_path: Path) -> None:
    with pytest.raises(InputAboveBoundError):
        worksheets(tmp_path, "70000", *days(365, 366))
