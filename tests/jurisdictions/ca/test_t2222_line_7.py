"""Form T2222 (2025) line 7: "Enter the number of days you qualify for the additional residency
amount in 2025. multiplied by $5.50".

Line 2's construction over the line 7 days input, after a check that the days are at most the days
of line 6: more are refused, not capped. The form is composed by `tests/t2222_support.py`.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tax_engine.domain.errors import InputAboveBoundError
from tests.t2222_support import days, figure, steps, t2222, worksheets, zone_b_days

D = Decimal


def test_line_7_checks_the_days_against_line_6_then_is_the_days_times_5_50() -> None:
    assert steps("t2222_line_7.yaml") == [
        {
            "name": "core/count_at_most",
            "consumes": {"count": "ca/t2222_line_7_days", "maximum": "ca/t2222_line_6_days"},
            "produces": {"output": "ca/t2222_line_7_days_checked"},
        },
        {
            "name": "core/per_unit_amount",
            "reference": "7",
            "unit": "ca/cad",
            "params": {"amount": "ca/northern_intermediate_residency_amount_per_day"},
            "consumes": {"count": "ca/t2222_line_7_days_checked"},
            "produces": {"output": "ca/t2222_line_7"},
        },
    ]


def test_line_7_days_above_line_6_days_are_refused_and_equal_days_pass(tmp_path: Path) -> None:
    sheet = t2222(worksheets(tmp_path, "70000", *days(0, 0), *zone_b_days(100, 100)))

    assert figure(sheet, "ca/t2222_line_7") == D("550.00")
    with pytest.raises(
        InputAboveBoundError, match="ca/t2222_line_7_days 300 is above ca/t2222_line_6_days 100"
    ):
        worksheets(tmp_path, "70000", *days(0, 0), *zone_b_days(100, 300))
