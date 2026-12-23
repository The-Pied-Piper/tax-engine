"""NU428 (2025) line 18's chart without the child claimed as the eligible dependant, from the real
parts.

Form text (Schedule 5, CRA 5000-S5-25E, line 30400, "Information about your dependant"): "Year of
birth". Guide 5014-PC line 58230: "Note You cannot claim this amount if anyone made a claim for
this child as an eligible dependant on line 58160." The dependant's year of birth is the Schedule 5
input `ca/eligible_dependant_birth_year`, blank when no dependant is named. In each child's column
the 1 or 0 of `ca/child_under_age` is multiplied (`core/times_count`, `ca-nu/exact_rounding`) by 1,
or by 0 for the child born in the dependant's year (`ca/child_not_eligible_dependant`); the chart
export, and so line 63710, is the product.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tests.jurisdictions.ca_nu.conftest import TakeHomeService
from tests.jurisdictions.ca_nu.credits_support import (
    CHART_PARTS,
    FEDERAL_PARTS,
    HEADER,
    compute,
    form,
    value,
)
from tests.jurisdictions.ca_nu.test_take_home_nu428_credits_line_18_chart import COUNTED, _part

D = Decimal
LINE_18 = "ca-nu/nu428_young_children_amount_line_18"
LINE_63710 = "ca-nu/nu428_young_children_number_line_63710"
DEPENDANT_YEAR = "ca/eligible_dependant_birth_year"
MARCH_2022 = (2022, 3, 10)


def test_the_dependant_check_is_one_step_of_the_column() -> None:
    assert _part("nu428_credits_line_18_chart_not_dependant.yaml") == {
        "form": {"name": "ca-nu/young_children_chart"},
        "capabilities": [
            {
                "name": "ca/child_not_eligible_dependant",
                "title": "Child not claimed as the eligible dependant (line 58160)",
                "consumes": {"year": "ca/child_birth_year", "dependant_year": DEPENDANT_YEAR},
                "blank": {"dependant_year": "compute"},
                "produces": {"output": "ca-nu/young_child_not_eligible_dependant"},
            }
        ],
    }


def test_the_under_6_count_is_multiplied_by_the_check_and_exported() -> None:
    assert _part("nu428_credits_line_18_chart_eligible.yaml") == {
        "form": {"name": "ca-nu/young_children_chart"},
        "capabilities": [
            {
                "name": "core/times_count",
                "title": "Child less than 6 years of age at any time in the year",
                "params": {"rounding": "ca-nu/exact_rounding"},
                "consumes": {
                    "amount": "ca-nu/young_child_under_age",
                    "count": "ca-nu/young_child_not_eligible_dependant",
                },
                "produces": {"output": COUNTED},
            }
        ],
    }


def sheet_of(
    take_home_service: TakeHomeService,
    given: dict[str, str],
    born: tuple[tuple[int, int, int], ...],
) -> object:
    service = take_home_service(HEADER, form(LINE_63710, LINE_18), *FEDERAL_PARTS, *CHART_PARTS)
    return compute(service, "40000", given, born)


@pytest.mark.parametrize(
    ("given", "born", "line_63710", "line_18"),
    [
        ({}, (MARCH_2022,), "1", "1200.00"),  # no dependant year: the child counts
        ({DEPENDANT_YEAR: "2022"}, (MARCH_2022,), "0", "0.00"),  # the dependant's year
        ({DEPENDANT_YEAR: "2019"}, (MARCH_2022,), "1", "1200.00"),  # another year
        # The child of the dependant's year drops out, the other child counts.
        ({DEPENDANT_YEAR: "2022"}, (MARCH_2022, (2024, 5, 1)), "1", "1200.00"),
    ],
)
def test_the_child_born_in_the_dependants_year_is_not_counted_and_gives_no_amount(
    take_home_service: TakeHomeService,
    given: dict[str, str],
    born: tuple[tuple[int, int, int], ...],
    line_63710: str,
    line_18: str,
) -> None:
    sheet = sheet_of(take_home_service, given, born)

    assert value(sheet, LINE_63710) == D(line_63710)
    assert value(sheet, LINE_18) == D(line_18)
