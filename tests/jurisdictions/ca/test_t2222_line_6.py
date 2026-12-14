"""Form T2222 (2025) line 6: "Enter the number of days you lived in an intermediate zone in 2025.
multiplied by $5.50".

Line 1's construction over the line 6 days input: the days, with line 1's, are refused above the
days of the tax year (`core/count_at_most_figure_with_others`), then times the
`ca/northern_intermediate_residency_amount_per_day` dataset. A request that leaves the days out
reads 0. The form is composed by `tests/t2222_support.py`.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tax_engine.domain.errors import InputAboveBoundError
from tests.t2222_support import days, steps, worksheets, zone_b_days

D = Decimal


def test_line_6_checks_the_days_against_the_year_then_is_the_days_times_5_50() -> None:
    assert steps("t2222_line_6.yaml") == [
        {
            "name": "core/count_at_most_figure_with_others",
            "params": {"maximum": "ca/t2222_days_in_year"},
            "consumes": {
                "count": "ca/t2222_line_6_days",
                "others": ["ca/t2222_line_1_days_checked"],
            },
            "produces": {"output": "ca/t2222_line_6_days_checked"},
        },
        {
            "name": "core/per_unit_amount",
            "reference": "6",
            "unit": "ca/cad",
            "params": {"amount": "ca/northern_intermediate_residency_amount_per_day"},
            "consumes": {"count": "ca/t2222_line_6_days_checked"},
            "produces": {"output": "ca/t2222_line_6"},
        },
    ]


@pytest.mark.parametrize("typed", [366, 1000])
def test_line_6_days_above_the_days_in_the_year_are_refused(tmp_path: Path, typed: int) -> None:
    with pytest.raises(
        InputAboveBoundError, match="ca/t2222_line_6_days .* is above ca/t2222_days_in_year 365"
    ):
        worksheets(tmp_path, "70000", *days(0, 0), *zone_b_days(typed))


@pytest.mark.parametrize(("zone_a", "zone_b"), [(365, 1), (200, 166), (1, 365)])
def test_days_in_both_zones_above_the_days_in_the_year_are_refused(
    tmp_path: Path, zone_a: int, zone_b: int
) -> None:
    with pytest.raises(
        InputAboveBoundError,
        match=f"ca/t2222_line_6_days {zone_b} plus ca/t2222_line_1_days_checked {zone_a} total "
        f"{zone_a + zone_b} is above ca/t2222_days_in_year 365",
    ):
        worksheets(tmp_path, "70000", *days(zone_a, 0), *zone_b_days(zone_b))


def test_days_in_both_zones_adding_up_to_the_days_in_the_year_are_allowed(tmp_path: Path) -> None:
    worksheets(tmp_path, "70000", *days(200, 0), *zone_b_days(165))
