"""PE428 (2025) line 18's chart "Details of amount for young children" (CRA 5002-C, end of page 2),
from the real parts.

Form text (Form PE428, CRA 5002-c-25e.txt): "Details of amount for young children (if you need more
space, attach additional pages) Child's name, Relationship to you, Date of birth (Year/Month/Day),
Number of eligible months, Total number of eligible months for all children"; guide 5002-pc-25e.txt
line 58230: "The child was less than 6 years of age on the first day of the month".

The chart is a column form that runs once for each child of the shared list `ca/children`: its
fields are the date of birth, its one step counts the eligible months (`ca/months_under_age`, whose
own tests own the edge and invalid-date cases) and it exports them. The list is optional and
defaults to none.
"""

from __future__ import annotations

from decimal import Decimal

from tests.jurisdictions.ca_pe import pe428_young_children_support as s
from tests.jurisdictions.ca_pe.conftest import TakeHomeService

D = Decimal
BASIS = "Details of amount for young children"


def test_the_column_form_runs_once_for_each_child_and_exports_the_months() -> None:
    assert s.part("pe428_line_18_chart.yaml") == {
        "form": {
            "name": s.CHART,
            "required": True,
            "instances": "ca/children",
            "min_instances": 0,
            "exports": [s.CHART_MONTHS],
            "fields": [
                {"name": "ca/child_birth_year", "title": "Year of birth", "required": True},
                {"name": "ca/child_birth_month", "title": "Month of birth", "required": True},
                {"name": "ca/child_birth_day", "title": "Day of birth", "required": True},
            ],
        },
        "capabilities": [],
    }


def test_the_input_is_an_optional_list_of_children_defaulting_to_none() -> None:
    assert s.part("pe428_line_18_chart_input.yaml") == {
        "form": {"name": s.CHART},
        "inputs": [
            {
                "name": "ca/children",
                "title": "Children for the amount for young children",
                "required": False,
                "default": [],
                "basis": BASIS,
            }
        ],
    }


def test_each_childs_months_are_counted_from_the_date_of_birth_and_the_tax_year() -> None:
    assert s.part("pe428_line_18_chart_months.yaml") == {
        "form": {"name": s.CHART},
        "capabilities": [
            {
                "name": "ca/months_under_age",
                "title": "Number of eligible months",
                "unit": "core/months",
                "params": {"age": "ca/young_child_age_limit", "tax_year": "ca/latest_birth_year"},
                "consumes": {
                    "year": "ca/child_birth_year",
                    "month": "ca/child_birth_month",
                    "day": "ca/child_birth_day",
                },
                "produces": {"output": s.CHART_MONTHS},
            }
        ],
    }


def test_each_child_gets_the_months_of_2025_from_their_date_of_birth(
    take_home_service: TakeHomeService,
) -> None:
    # Born 15 March 2025: 1 April to 1 December, 9. Born 1 June 2019 turns 6 on 1 June 2025: 5.
    born = ((2025, 3, 15), (2019, 6, 1))

    assert s.chart_months(take_home_service, "20000", born) == [D("9"), D("5")]
