"""NS428 (2025) line 18's chart without the child claimed as the eligible dependant, from the real
parts.

Form text (Schedule 5, CRA 5000-S5-25E, line 30400, "Information about your dependant"): "Year of
birth". Guide 5003-PC line 58230, condition: "No one has claimed the amount for an eligible
dependant on line 58160 for the child". The dependant's year of birth is the Schedule 5 input
`ca/eligible_dependant_birth_year`, blank when no dependant is named; the claim is the provincial
line 16 (line 58160), which needs the dependant's net income
(`ca/eligible_dependant_net_income_line_4`).
In each child's column the months of `ca/months_under_age` are multiplied (`core/times_count`,
`ca-ns/exact_rounding`) by 1, or by 0 for the child born in the dependant's year while an amount is
claimed on line 58160 (`ca/child_not_eligible_dependant`); the chart export, and so line 58229, is
the product.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tax_engine.domain.errors import ValidationError
from tests.jurisdictions.ca_ns import ns428_tax_support as s

D = Decimal
DEPENDANT_YEAR = "ca/eligible_dependant_birth_year"
NET_INCOME = "ca/eligible_dependant_net_income_line_4"
CLAIMED = "ca-ns/young_children_dependant_amount_claimed"
MARCH_2022 = (2022, 3, 10)


def test_the_claim_on_line_58160_is_copied_into_the_column() -> None:
    assert s.part("ns428_line_18_chart_dependant_amount.yaml")["capabilities"] == [
        {
            "name": "core/record_total",
            "title": "Amount for an eligible dependant claimed on line 58160",
            "unit": "ca/cad",
            "consumes": {
                "records": "ca-ns/ns428_eligible_dependant.ns428_eligible_dependant_amount_line_16"
            },
            "blank": {"records": {"ca-ns/ns428_eligible_dependant_amount_line_16": "pass_on"}},
            "produces": {"output": CLAIMED},
        }
    ]


def test_the_dependant_check_is_one_step_of_the_column() -> None:
    assert s.part("ns428_line_18_chart_not_dependant.yaml") == {
        "form": {"name": s.CHART},
        "capabilities": [
            {
                "name": "ca/child_not_eligible_dependant",
                "title": "Child not claimed as the eligible dependant (line 58160)",
                "consumes": {
                    "year": "ca/child_birth_year",
                    "dependant_year": DEPENDANT_YEAR,
                    "claimed": CLAIMED,
                    "earlier_years": "ca-ns/young_children_chart.child_birth_year",
                },
                "blank": {"dependant_year": "compute", "claimed": "compute"},
                "produces": {"output": "ca-ns/young_child_not_eligible_dependant"},
            }
        ],
    }


def test_the_months_are_multiplied_by_the_check_and_exported() -> None:
    assert s.part("ns428_line_18_chart_eligible_months.yaml") == {
        "form": {"name": s.CHART},
        "capabilities": [
            {
                "name": "core/times_count",
                "title": "Number of eligible months",
                "unit": "core/months",
                "params": {"rounding": "ca-ns/exact_rounding"},
                "consumes": {
                    "amount": "ca-ns/young_children_months_under_age",
                    "count": "ca-ns/young_child_not_eligible_dependant",
                },
                "produces": {"output": s.CHART_MONTHS},
            }
        ],
    }


@pytest.mark.parametrize(
    ("given", "born", "line_58229", "line_18"),
    [
        ({}, (MARCH_2022,), "12", "1200.00"),  # no dependant year: the child counts
        ({DEPENDANT_YEAR: "2022", NET_INCOME: "0"}, (MARCH_2022,), "0", "0.00"),  # claimed
        ({DEPENDANT_YEAR: "2019", NET_INCOME: "0"}, (MARCH_2022,), "12", "1200.00"),  # other year
        # The year is named but line 58160 is not claimed: the child counts.
        ({DEPENDANT_YEAR: "2022"}, (MARCH_2022,), "12", "1200.00"),
        # Federal line 30400 and this form's line 16 differ at this income: line 16 decides.
        ({DEPENDANT_YEAR: "2022", NET_INCOME: "13000"}, (MARCH_2022,), "12", "1200.00"),
        # The child of the dependant's year drops out, the other child keeps all 12 months.
        ({DEPENDANT_YEAR: "2022", NET_INCOME: "0"}, (MARCH_2022, (2024, 5, 1)), "12", "1200.00"),
    ],
)
def test_the_child_born_in_the_dependants_year_gives_no_months_and_no_amount(
    tmp_path: Path,
    given: dict[str, str],
    born: tuple[tuple[int, int, int], ...],
    line_58229: str,
    line_18: str,
) -> None:
    assert s.line(tmp_path, "40000", s.LINE_58229, given=given, born=born) == D(line_58229)
    assert s.line(tmp_path, "40000", s.LINE_18, given=given, born=born) == D(line_18)


@pytest.mark.parametrize("given", [{DEPENDANT_YEAR: "2022", NET_INCOME: "0"}])
def test_two_children_born_in_the_dependants_year_with_line_58160_claimed_are_refused(
    tmp_path: Path, given: dict[str, str]
) -> None:
    with pytest.raises(
        ValidationError,
        match="ca/eligible_dependant_birth_year 2022 is the year of birth of more than one child",
    ):
        s.line(tmp_path, "40000", s.LINE_58229, given=given, born=(MARCH_2022, (2022, 8, 1)))


def test_two_children_born_in_the_named_year_are_not_refused_without_a_claim(
    tmp_path: Path,
) -> None:
    given = {DEPENDANT_YEAR: "2022"}
    born = (MARCH_2022, (2022, 8, 1))

    assert s.line(tmp_path, "40000", s.LINE_58229, given=given, born=born) == D("24")
