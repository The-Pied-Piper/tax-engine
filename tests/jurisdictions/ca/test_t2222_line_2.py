"""Form T2222 (2025) line 2: "Enter the number of days you qualify for the additional residency
amount in 2025 multiplied by $11.00".

Same construction as line 1, over the line 2 days input. The form is composed by
`tests/t2222_support.py`.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.t2222_support import days, figure, steps, t2222, worksheets

D = Decimal


def test_line_2_is_the_additional_days_times_the_amount_per_day() -> None:
    assert steps("t2222_line_2.yaml") == [
        {
            "name": "core/per_unit_amount",
            "reference": "2",
            "unit": "ca/cad",
            "params": {"amount": "ca/northern_residency_amount_per_day"},
            "consumes": {"count": "ca/t2222_line_2_days"},
            "produces": {"output": "ca/t2222_line_2"},
        }
    ]


@pytest.mark.parametrize(("typed", "expected"), [(365, "4015.00"), (100, "1100.00"), (0, "0.00")])
def test_line_2_is_11_dollars_a_day(tmp_path: Path, typed: int, expected: str) -> None:
    sheet = t2222(worksheets(tmp_path, "70000", *days(0, typed)))

    assert figure(sheet, "ca/t2222_line_2") == D(expected)
