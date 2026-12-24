"""NS428 (2025) line 18's chart "Details of amount for young children" (CRA 5003-C, last page), from
the real parts.

Form text (Form NS428, CRA 5003-C): "Details of amount for young children (If you need more
space, attach a separate piece of paper.) Child's name, Relationship to you, Date of birth
(Year/Month/Day), Number of eligible months, Total number of eligible months for all children";
guide 5003-PC line 58230: "The child was less than 6 years of age and living with you on the first
day of the month".

The chart is a column form that runs once for each child of the shared list `ca/children`: its
fields are the date of birth, its one step counts the eligible months (`ca/months_under_age`), and
it exports them. The filer lists only the children they claim, and the chart takes no name,
relationship or other claim condition: those are the filer's answers. The list is optional and
defaults to none.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

import tax_engine.jurisdictions.ca_ns.catalog as ns_catalog
from tax_engine.domain.errors import InputAboveBoundError, ValidationError
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_ns import ns428_tax_support as s
from tests.jurisdictions.ca_ns.support import nova_scotia_kinds
from tests.kinds import non_negative

D = Decimal
BASIS = "Details of amount for young children"


def months(tmp_path: Path, *born: tuple[int, int, int]) -> list[Decimal]:
    """The eligible months of each child's column, in the caller's order."""
    worksheets = s.service(tmp_path, (s.LINE_58229, s.LINE_64)).compute(
        s.request("20000", born=born)
    )
    kind = nova_scotia_kinds().kind(s.CHART_MONTHS)
    assert isinstance(kind, AmountKind)
    return [sheet.get(kind).value for sheet in worksheets[s.CHART]]


def test_the_column_form_runs_once_for_each_child_and_exports_the_months() -> None:
    assert s.part("ns428_line_18_chart.yaml") == {
        "form": {
            "name": s.CHART,
            "required": True,
            "instances": "ca/children",
            "min_instances": 0,
            "exports": [s.CHART_MONTHS, "ca/child_birth_year"],
            "fields": [
                {"name": "ca/child_birth_year", "title": "Year of birth", "required": True},
                {"name": "ca/child_birth_month", "title": "Month of birth", "required": True},
                {"name": "ca/child_birth_day", "title": "Day of birth", "required": True},
            ],
        },
        "capabilities": [],
    }


def test_the_input_is_an_optional_list_of_children_defaulting_to_none() -> None:
    assert s.part("ns428_line_18_chart_input.yaml") == {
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
    assert s.part("ns428_line_18_chart_months.yaml") == {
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
                "produces": {"output": "ca-ns/young_children_months_under_age"},
            }
        ],
    }


def test_each_child_gets_the_months_of_2025_from_their_date_of_birth(tmp_path: Path) -> None:
    # Born 15 March 2020: 1 April to 1 December, 9. Born 31 January 2024: 1 February on, 11.
    # Born 1 June 2019 turns 6 on 1 June 2025: 1 January to 1 May, 5.
    assert months(tmp_path, (2025, 3, 15), (2025, 1, 31), (2019, 6, 1)) == [D("9"), D("11"), D("5")]


@pytest.mark.parametrize(
    ("born", "message"),
    [
        ((2020, 13, 1), "ca/child_birth_month 13 is not a month from 1 to 12"),
        ((2021, 2, 29), "ca/child_birth_day 29 is not a day of month 2 of 2021"),
    ],
)
def test_an_invalid_date_of_birth_is_refused_not_read_as_zero(
    tmp_path: Path, born: tuple[int, int, int], message: str
) -> None:
    with pytest.raises(ValidationError, match=message):
        months(tmp_path, born)


def test_a_year_of_birth_after_the_tax_year_is_refused(tmp_path: Path) -> None:
    with pytest.raises(InputAboveBoundError, match="ca/child_birth_year 2026 is above"):
        months(tmp_path, (2026, 1, 1))


def test_the_months_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = nova_scotia_kinds().kind(s.CHART_MONTHS)

    assert kind is ns_catalog.NS428_YOUNG_CHILDREN_ELIGIBLE_MONTHS
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
