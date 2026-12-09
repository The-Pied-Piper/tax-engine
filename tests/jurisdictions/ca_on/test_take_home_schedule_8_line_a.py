"""Schedule 8 (5000-S8, 2025) Part 2 line A, the number of months that CPP applied, from the
typed months and the optional year and month of birth (`ca/birth_year`, `ca/birth_month`, the T1's
inputs).

Form text (CRA 5000-s8-25e.txt): "Enter "12" on line A below unless any of the following conditions
apply: ... a) You turned 18 years of age in 2025. Enter the number of months in the year after the
month you turned 18 on line A ... f) You turned 70 years of age in 2025 and did not elect to stop
paying CPP contributions. Enter the number of months in the year, up to and including the month you
turned 70 years of age, on line A ... g) You were 70 years of age or older for all of 2025. Enter
"0" on line A". "If more than one condition above applies to you, calculate the number of months
based on the combined conditions". The year of birth gives the whole-year cases (born in 1954 or
earlier, born in 2008 or later: 0) and, with the month of birth, the part-year cases: born in 2007
has 12 minus the month (January 11, July 5, December 0), born in 1955 has the month itself
(January 1, July 7, December 12). The typed months stand for the other conditions and, with these,
line A is the lesser of them. The form counts the months where every condition holds together, so
a filer who turns 18 or 70 in the year and gives a month of birth may not also type months other
than 12 (refused); a blank month, or a month beside a year that turns neither age, keeps the
months as typed, 12 when left out. The manifest
part is loaded from the package; the header, the form's export and the typed months input are made
up here.
"""

from __future__ import annotations

from textwrap import dedent
from typing import Any
from weakref import WeakKeyDictionary

import pytest
import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import ValidationError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.deductions import CPP_MONTHS, CPP_MONTHS_LINE_A
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_MONTH, BIRTH_YEAR
from tests.federal_forms import FEDERAL_FORMS, form_part_names
from tests.jurisdictions.ca_on.conftest import TakeHomeService

PART = "schedule_8_line_a.yaml"
PARTS = (*form_part_names("t1_lines_copied_by_provinces"), PART)
HEADER = dedent("""\
    jurisdiction: CA-ON
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    """)
FORM = dedent("""\
    form:
      name: ca/schedule_8
      required: true
      exports:
        - ca/cpp_months_line_a
    inputs:
      - name: ca/cpp_months
        required: false
        default: "12"
        basis: 'Enter "12" on line A below unless any of the following conditions apply'
    """)


# The fixture's builder writes into one temporary folder and refuses a second build there, so a
# test that asks for line A twice builds its service once and reuses it.
SERVICES: WeakKeyDictionary[TakeHomeService, TaxComputationService] = WeakKeyDictionary()


def line_a(
    take_home_service: TakeHomeService,
    months: int | None = None,
    birth_year: int | None = None,
    birth_month: int | None = None,
) -> int:
    given: list[Artifact[int]] = []
    if months is not None:
        given.append(Artifact(CPP_MONTHS, months))
    if birth_year is not None:
        given.append(Artifact(BIRTH_YEAR, birth_year))
    if birth_month is not None:
        given.append(Artifact(BIRTH_MONTH, birth_month))
    if take_home_service not in SERVICES:
        SERVICES[take_home_service] = take_home_service(HEADER, FORM, *PARTS)
    worksheets = SERVICES[take_home_service].compute(
        TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca/schedule_8"]
    return sheet.get(CPP_MONTHS_LINE_A).value


def test_line_a_is_12_when_nothing_is_given(take_home_service: TakeHomeService) -> None:
    assert line_a(take_home_service) == 12


def test_line_a_is_the_typed_months_without_a_year(take_home_service: TakeHomeService) -> None:
    assert line_a(take_home_service, months=5) == 5


@pytest.mark.parametrize("year", [1954, 1930, 2008, 2015])
def test_line_a_is_0_for_70_or_older_or_under_18_all_year(
    take_home_service: TakeHomeService, year: int
) -> None:
    assert line_a(take_home_service, birth_year=year) == 0


@pytest.mark.parametrize("year", [1955, 1956, 1990, 2007])
def test_line_a_keeps_the_typed_months_for_every_other_year_of_birth(
    take_home_service: TakeHomeService, year: int
) -> None:
    assert line_a(take_home_service, months=5, birth_year=year) == 5


@pytest.mark.parametrize("year", [1955, 1956, 1990, 2007])
def test_line_a_is_12_for_every_other_year_of_birth_with_no_months_typed(
    take_home_service: TakeHomeService, year: int
) -> None:
    assert line_a(take_home_service, birth_year=year) == 12


def test_the_combined_conditions_a_zero_from_the_year_wins_over_typed_months(
    take_home_service: TakeHomeService,
) -> None:
    assert line_a(take_home_service, months=12, birth_year=1950) == 0


# --- the month of birth ----------------------------------------------------------------------


@pytest.mark.parametrize(
    ("year", "month", "expected"),
    [
        (2007, 7, 5),
        (2007, 12, 0),
        (1955, 1, 1),
        (1955, 7, 7),
    ],
)
def test_line_a_is_the_months_from_the_month_of_birth_in_the_year_that_turns_18_or_70(
    take_home_service: TakeHomeService, year: int, month: int, expected: int
) -> None:
    assert line_a(take_home_service, birth_year=year, birth_month=month) == expected


@pytest.mark.parametrize("year", [2007, 1955])
def test_line_a_is_12_when_the_month_of_birth_is_blank(
    take_home_service: TakeHomeService, year: int
) -> None:
    assert line_a(take_home_service, birth_year=year) == 12


@pytest.mark.parametrize(("year", "month", "expected"), [(2007, 7, 5), (1955, 1, 1)])
def test_a_filer_who_turns_18_or_70_may_type_the_full_12_months(
    take_home_service: TakeHomeService, year: int, month: int, expected: int
) -> None:
    assert line_a(take_home_service, 12, year, month) == expected


@pytest.mark.parametrize(("year", "month", "months"), [(2007, 7, 9), (1955, 1, 3)])
def test_a_filer_who_turns_18_or_70_with_a_month_of_birth_cannot_type_other_months(
    take_home_service: TakeHomeService, year: int, month: int, months: int
) -> None:
    with pytest.raises(ValidationError, match="cannot also give part-year CPP months"):
        line_a(take_home_service, months, year, month)


@pytest.mark.parametrize(("year", "month"), [(1950, 7), (2008, 3)])
def test_a_whole_year_zero_wins_over_the_month_of_birth(
    take_home_service: TakeHomeService, year: int, month: int
) -> None:
    assert line_a(take_home_service, birth_year=year, birth_month=month) == 0


@pytest.mark.parametrize(
    ("year", "month"), [(2007, 0), (2007, 13), (1950, 13), (1990, 13), (2008, 13)]
)
def test_a_month_of_birth_outside_1_to_12_is_refused_naming_the_input_with_any_year(
    take_home_service: TakeHomeService, year: int, month: int
) -> None:
    with pytest.raises(
        ValidationError, match=f"ca/birth_month {month} is not a month from 1 to 12"
    ):
        line_a(take_home_service, birth_year=year, birth_month=month)


# --- the part ----------------------------------------------------------------------------------

BIRTH_RECORDS = "ca/t1_lines_copied_by_provinces"


def conditions_step(title: str, family: str, flag: str, blank: str = "pass_on") -> dict[str, Any]:
    return {
        "name": "ca/count_by_conditions",
        "title": title,
        "params": {"conditions": family},
        "consumes": {"counts": ["ca/schedule_8_birth_year"], "amounts": []},
        "blank": {"counts": blank},
        "produces": {"output": flag},
    }


def months_step(name: str, title: str, flag: str, output: str) -> dict[str, Any]:
    return {
        "name": name,
        "title": title,
        "consumes": {
            "flag": flag,
            "year": "ca/schedule_8_birth_year",
            "month": "ca/schedule_8_birth_month",
            "typed": "ca/cpp_months_checked",
        },
        "blank": {"year": "compute", "month": "compute"},
        "produces": {"output": output},
    }


def test_the_part_has_one_step_for_each_condition_and_ends_at_line_a() -> None:
    part = yaml.safe_load((FEDERAL_FORMS / "schedule_8" / PART).read_text(encoding="utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca/schedule_8"}
    assert part["capabilities"] == [
        {
            "name": "core/count_at_most_figure",
            "title": "Typed months, at most the 12 months of a year",
            "params": {"maximum": "ca/cpp_months_in_a_year"},
            "consumes": {"count": "ca/cpp_months"},
            "produces": {"output": "ca/cpp_months_checked"},
        },
        {
            "name": "core/first_record_count",
            "title": "Year of birth",
            "consumes": {"records": f"{BIRTH_RECORDS}.birth_year"},
            "blank": {"records": {"ca/birth_year": "pass_on"}},
            "produces": {"output": "ca/schedule_8_birth_year"},
        },
        {
            "name": "core/first_record_count",
            "title": "Month of birth",
            "consumes": {"records": f"{BIRTH_RECORDS}.birth_month"},
            "optional": {"records": "ca/birth_month"},
            "blank": {"records": {"ca/birth_month": "pass_on"}},
            "produces": {"output": "ca/schedule_8_birth_month"},
        },
        conditions_step(
            "Not yet 18 in any month of the year",
            "ca/cpp_not_under_18_all_year_conditions",
            "ca/cpp_not_under_18_all_year",
        ),
        conditions_step(
            "70 or older for all of the year",
            "ca/cpp_not_70_or_older_all_year_conditions",
            "ca/cpp_not_70_or_older_all_year",
        ),
        conditions_step(
            "Turned 18 in the year",
            "ca/cpp_turned_18_in_year_conditions",
            "ca/cpp_turned_18_in_year",
            blank="0",
        ),
        months_step(
            "ca/months_after_birth_month",
            "Months in the year after the month you turned 18",
            "ca/cpp_turned_18_in_year",
            "ca/cpp_months_after_birth_month",
        ),
        conditions_step(
            "Turned 70 in the year",
            "ca/cpp_turned_70_in_year_conditions",
            "ca/cpp_turned_70_in_year",
            blank="0",
        ),
        months_step(
            "ca/months_up_to_birth_month",
            "Months in the year up to and including the month you turned 70",
            "ca/cpp_turned_70_in_year",
            "ca/cpp_months_up_to_birth_month",
        ),
        {
            "name": "core/multiply_counts",
            "title": "Typed months with the whole-year conditions applied",
            "consumes": {
                "counts": [
                    "ca/cpp_months_checked",
                    "ca/cpp_not_under_18_all_year",
                    "ca/cpp_not_70_or_older_all_year",
                ]
            },
            "blank": {
                "ca/cpp_not_under_18_all_year": "1",
                "ca/cpp_not_70_or_older_all_year": "1",
            },
            "produces": {"output": "ca/cpp_months_by_whole_year_conditions"},
        },
        {
            "name": "core/lesser_of_counts",
            "title": "Number of months that CPP applied",
            "reference": "A",
            "unit": "core/months",
            "consumes": {
                "counts": [
                    "ca/cpp_months_by_whole_year_conditions",
                    "ca/cpp_months_after_birth_month",
                    "ca/cpp_months_up_to_birth_month",
                ]
            },
            "produces": {"output": "ca/cpp_months_line_a"},
        },
    ]
