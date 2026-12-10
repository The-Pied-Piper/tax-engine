"""Form T2222 (2025) line 1: "Enter the number of days you lived in a prescribed northern zone in
2025 multiplied by $11.00".

The part checks the days against the days of the tax year (`core/count_at_most_figure`, refused
above it, never capped), then is a `core/per_unit_amount` over the checked days and the
`ca/northern_residency_amount_per_day` dataset. A request that leaves the days out reads 365. The
form is composed by `tests/t2222_support.py` (no province imports it yet).
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tax_engine.domain.errors import InputAboveBoundError
from tests.t2222_support import days, figure, steps, t2222, worksheets

D = Decimal


def test_line_1_is_the_days_times_the_amount_per_day() -> None:
    assert steps("t2222_line_1.yaml") == [
        {
            "name": "core/count_at_most_figure",
            "title": "Days in the zone, at most the days in the tax year",
            "params": {"maximum": "ca/t2222_days_in_year"},
            "consumes": {"count": "ca/t2222_line_1_days"},
            "produces": {"output": "ca/t2222_line_1_days_checked"},
        },
        {
            "name": "core/per_unit_amount",
            "reference": "1",
            "unit": "ca/cad",
            "params": {"amount": "ca/northern_residency_amount_per_day"},
            "consumes": {"count": "ca/t2222_line_1_days_checked"},
            "produces": {"output": "ca/t2222_line_1"},
        },
    ]


@pytest.mark.parametrize(("typed", "expected"), [(365, "4015.00"), (200, "2200.00"), (0, "0.00")])
def test_line_1_is_11_dollars_a_day(tmp_path: Path, typed: int, expected: str) -> None:
    sheet = t2222(worksheets(tmp_path, "70000", *days(typed)))

    assert figure(sheet, "ca/t2222_line_1") == D(expected)


def test_line_1_with_the_days_left_out_is_365_days(tmp_path: Path) -> None:
    sheet = t2222(worksheets(tmp_path, "70000"))

    assert figure(sheet, "ca/t2222_line_1") == D("4015.00")
    assert figure(sheet, "ca/t2222_line_13") == D("8030.00")


@pytest.mark.parametrize("typed", [366, 1000])
def test_line_1_days_above_the_days_in_the_year_are_refused(tmp_path: Path, typed: int) -> None:
    with pytest.raises(
        InputAboveBoundError, match="ca/t2222_line_1_days .* is above ca/t2222_days_in_year 365"
    ):
        worksheets(tmp_path, "70000", *days(typed))
