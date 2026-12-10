"""Form T2222 (2025) Zone B, lines 6 to 11: "Line 6: Enter the number of days you lived in an
intermediate zone in 2025. multiplied by $5.50", line 7 (the additional residency amount, $5.50),
"Line 8: Line 6 plus line 7", "Line 9: ... special work site", "Line 10: Line 8 minus line 9 (if
negative, enter "0")" and "Line 11: Line 5 plus line 10".

Each part mirrors its Zone A counterpart (lines 1, 2, 3, 5), with days left out as 0. The form is
composed by `tests/t2222_support.py`. Figures are worked by hand at salary 70,000 (the 20% limit of
13,867.00 never binds).
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tax_engine.domain.errors import InputAboveBoundError
from tests.t2222_support import amount, days, figure, steps, t2222, worksheets, zone_b_days

D = Decimal


def test_line_6_checks_the_days_against_the_year_then_is_the_days_times_5_50() -> None:
    assert steps("t2222_line_6.yaml") == [
        {
            "name": "core/count_at_most_figure",
            "params": {"maximum": "ca/t2222_days_in_year"},
            "consumes": {"count": "ca/t2222_line_6_days"},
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


def test_lines_8_10_and_11_are_the_sum_the_difference_not_below_zero_and_the_sum() -> None:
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
    assert steps("t2222_line_10.yaml") == [
        {
            "name": "core/subtract_not_below_zero",
            "reference": "10",
            "unit": "ca/cad",
            "params": {"rounding": "ca/cent_rounding"},
            "consumes": {"amount": "ca/t2222_line_8", "less": "ca/t2222_line_9"},
            "blank": {"less": "0"},
            "produces": {"output": "ca/t2222_line_10"},
        }
    ]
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


def test_zone_b_alone_is_5_50_a_day_for_each_of_the_two_amounts(tmp_path: Path) -> None:
    # 200 days at 5.50 is 1,100.00, twice: line 8 and line 10 are 2,200.00, and line 5 is 0.
    sheet = t2222(worksheets(tmp_path, "70000", *days(0, 0), *zone_b_days(200, 200)))

    assert figure(sheet, "ca/t2222_line_6") == D("1100.00")
    assert figure(sheet, "ca/t2222_line_7") == D("1100.00")
    assert figure(sheet, "ca/t2222_line_8") == figure(sheet, "ca/t2222_line_10") == D("2200.00")
    assert figure(sheet, "ca/t2222_line_11") == figure(sheet, "ca/t2222_line_13") == D("2200.00")
    assert figure(sheet, "ca/t2222_line_19") == D("2200.00")


def test_line_9_lowers_line_10_and_never_below_zero(tmp_path: Path) -> None:
    given = (*days(0, 0), *zone_b_days(200, 200))
    lowered = t2222(worksheets(tmp_path, "70000", *given, amount("ca/t2222_line_9", "500")))
    floored = t2222(worksheets(tmp_path, "70000", *given, amount("ca/t2222_line_9", "9000")))

    assert figure(lowered, "ca/t2222_line_10") == D("1700.00")
    assert figure(floored, "ca/t2222_line_10") == D("0.00")


def test_a_move_from_one_zone_to_the_other_adds_line_5_and_line_10(tmp_path: Path) -> None:
    # Zone A 100 days twice is 2,200.00; Zone B 265 days twice (1,457.50 each) is 2,915.00.
    sheet = t2222(worksheets(tmp_path, "70000", *days(100, 100), *zone_b_days(265, 265)))

    assert figure(sheet, "ca/t2222_line_5") == D("2200.00")
    assert figure(sheet, "ca/t2222_line_10") == D("2915.00")
    assert figure(sheet, "ca/t2222_line_11") == D("5115.00")


def test_line_7_days_above_line_6_days_are_refused_and_equal_days_pass(tmp_path: Path) -> None:
    sheet = t2222(worksheets(tmp_path, "70000", *days(0, 0), *zone_b_days(100, 100)))

    assert figure(sheet, "ca/t2222_line_7") == D("550.00")
    with pytest.raises(
        InputAboveBoundError, match="ca/t2222_line_7_days 300 is above ca/t2222_line_6_days 100"
    ):
        worksheets(tmp_path, "70000", *days(0, 0), *zone_b_days(100, 300))


@pytest.mark.parametrize("typed", [366, 1000])
def test_line_6_days_above_the_days_in_the_year_are_refused(tmp_path: Path, typed: int) -> None:
    with pytest.raises(
        InputAboveBoundError, match="ca/t2222_line_6_days .* is above ca/t2222_days_in_year 365"
    ):
        worksheets(tmp_path, "70000", *days(0, 0), *zone_b_days(typed))
