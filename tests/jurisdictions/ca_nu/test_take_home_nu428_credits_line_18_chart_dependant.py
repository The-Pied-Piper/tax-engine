"""NU428 (2025) line 18's chart without the child claimed as the eligible dependant, from the real
parts.

Form text (Schedule 5, CRA 5000-S5-25E, line 30400, "Information about your dependant"): "Year of
birth". Guide 5014-PC line 58230: "Note You cannot claim this amount if anyone made a claim for
this child as an eligible dependant on line 58160." The dependant's year of birth is the Schedule 5
input `ca/eligible_dependant_birth_year`, blank when no dependant is named; the claim is the
provincial line 16 (line 58160), which needs the dependant's net income
(`ca/eligible_dependant_net_income_line_4`). In each child's column the 1 or 0 of
`ca/child_under_age` is multiplied (`core/times_count`, `ca-nu/exact_rounding`) by 1, or by 0 for
the child born in the dependant's year while an amount is claimed on line 58160
(`ca/child_not_eligible_dependant`); the chart export, and so line 63710, is the product.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.domain.errors import ValidationError
from tests.jurisdictions.ca_nu.conftest import TakeHomeService
from tests.jurisdictions.ca_nu.credits_support import (
    CHART_PARTS,
    DEPENDANT_PARTS,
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
NET_INCOME = "ca/eligible_dependant_net_income_line_4"
CLAIMED = "ca-nu/young_children_dependant_amount_claimed"
MARCH_2022 = (2022, 3, 10)


def test_the_claim_on_line_58160_is_copied_into_the_column() -> None:
    assert _part("nu428_credits_line_18_chart_dependant_amount.yaml")["capabilities"] == [
        {
            "name": "core/record_total",
            "title": "Amount for an eligible dependant claimed on line 58160",
            "unit": "ca/cad",
            "consumes": {
                "records": "ca-nu/nu428_eligible_dependant.nu428_eligible_dependant_amount_line_16"
            },
            "blank": {"records": {"ca-nu/nu428_eligible_dependant_amount_line_16": "pass_on"}},
            "produces": {"output": CLAIMED},
        }
    ]


def test_the_dependant_check_is_one_step_of_the_column() -> None:
    assert _part("nu428_credits_line_18_chart_not_dependant.yaml") == {
        "form": {"name": "ca-nu/young_children_chart"},
        "capabilities": [
            {
                "name": "ca/child_not_eligible_dependant",
                "title": "Child not claimed as the eligible dependant (line 58160)",
                "consumes": {
                    "year": "ca/child_birth_year",
                    "dependant_year": DEPENDANT_YEAR,
                    "claimed": CLAIMED,
                    "earlier_years": "ca-nu/young_children_chart.child_birth_year",
                },
                "blank": {"dependant_year": "compute", "claimed": "compute"},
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
    service = take_home_service(
        HEADER, form(LINE_63710, LINE_18), *FEDERAL_PARTS, *DEPENDANT_PARTS, *CHART_PARTS
    )
    return compute(service, "40000", given, born)


@pytest.mark.parametrize(
    ("given", "born", "line_63710", "line_18"),
    [
        ({}, (MARCH_2022,), "1", "1200.00"),  # no dependant year: the child counts
        ({DEPENDANT_YEAR: "2022", NET_INCOME: "0"}, (MARCH_2022,), "0", "0.00"),  # claimed
        ({DEPENDANT_YEAR: "2019", NET_INCOME: "0"}, (MARCH_2022,), "1", "1200.00"),  # other year
        # The year is named but line 58160 is not claimed: the child counts.
        ({DEPENDANT_YEAR: "2022"}, (MARCH_2022,), "1", "1200.00"),
        ({DEPENDANT_YEAR: "2022", NET_INCOME: "50000"}, (MARCH_2022,), "1", "1200.00"),
        # Federal line 30400 and this form's line 16 differ at this income: line 16 decides.
        ({DEPENDANT_YEAR: "2022", NET_INCOME: "19000"}, (MARCH_2022,), "0", "0.00"),
        # The child of the dependant's year drops out, the other child counts.
        ({DEPENDANT_YEAR: "2022", NET_INCOME: "0"}, (MARCH_2022, (2024, 5, 1)), "1", "1200.00"),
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


def test_two_children_born_in_the_dependants_year_with_line_58160_claimed_are_refused(
    take_home_service: TakeHomeService,
) -> None:
    given = {DEPENDANT_YEAR: "2022", NET_INCOME: "0"}
    with pytest.raises(
        ValidationError,
        match="ca/eligible_dependant_birth_year 2022 is the year of birth of more than one child",
    ):
        sheet_of(take_home_service, given, (MARCH_2022, (2022, 8, 1)))


def test_two_children_born_in_the_named_year_are_not_refused_without_a_claim(
    take_home_service: TakeHomeService,
) -> None:
    sheet = sheet_of(take_home_service, {DEPENDANT_YEAR: "2022"}, (MARCH_2022, (2022, 8, 1)))

    assert value(sheet, LINE_63710) == D("2")
