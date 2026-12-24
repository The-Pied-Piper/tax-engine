"""NU428 (2025) line 18's chart "Details of amount for young children" (CRA 5014-C, last page), from
the real parts.

Form text (Form NU428, CRA 5014-c-25e.txt): "Details of amount for young children(if you need more
space, attach an additional page) Child's name, Relationship to you, Date of birth (Year/Month/Day),
Social insurance number (if available)"; guide 5014-pc-25e.txt line 58230: "The child was less than
6 years of age at any time in 2025; The child lived with you at the end of the year".

The chart is a column form that runs once for each child of the shared list `ca/children` (the list
NS428 line 18 reads): its fields are the date of birth, its one step gives 1 or 0 for the child
(`ca/child_under_age`) and it exports that figure. The filer lists only the children they claim and
the chart takes no name, relationship or SIN: the living-with-you and other claim conditions are the
filer's answers. The list is optional and defaults to none.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_nu
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.jurisdictions.ca_nu.conftest import TakeHomeService
from tests.jurisdictions.ca_nu.credits_support import (
    CHART_PARTS,
    DEPENDANT_PARTS,
    FEDERAL_PARTS,
    HEADER,
    children,
    form,
)
from tests.jurisdictions.ca_nu.support import nunavut_kinds

D = Decimal
NU_PARTS = Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025"
CHART = "ca-nu/young_children_chart"
COUNTED = "ca-nu/young_child_counted"
LINE_63710 = "ca-nu/nu428_young_children_number_line_63710"
BASIS = "Details of amount for young children"


def _part(name: str) -> dict[str, Any]:
    part = yaml.safe_load((NU_PARTS / name).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def counts(take_home_service: TakeHomeService, *born: tuple[int, int, int]) -> list[Decimal]:
    """The 1 or 0 of each child's column, in the caller's order."""
    service = take_home_service(
        HEADER,
        form(LINE_63710, "ca-nu/nu428_young_children_amount_line_18"),
        *FEDERAL_PARTS,
        *DEPENDANT_PARTS,
        *CHART_PARTS,
    )
    request = TaxCalculationRequest(
        JurisdictionCode("CA-NU"),
        2025,
        (Artifact(EMPLOYMENT_INCOME, D("20000")), *([children(*born)] if born else [])),
    )
    kind = nunavut_kinds().kind(COUNTED)
    assert isinstance(kind, AmountKind)
    return [sheet.get(kind).value for sheet in service.compute(request)[CHART]]


def test_the_column_form_runs_once_for_each_child_and_exports_the_count() -> None:
    assert _part("nu428_credits_line_18_chart.yaml") == {
        "form": {
            "name": CHART,
            "required": True,
            "instances": "ca/children",
            "min_instances": 0,
            "exports": [COUNTED, "ca/child_birth_year"],
            "fields": [
                {"name": "ca/child_birth_year", "title": "Year of birth", "required": True},
                {"name": "ca/child_birth_month", "title": "Month of birth", "required": True},
                {"name": "ca/child_birth_day", "title": "Day of birth", "required": True},
            ],
        },
        "capabilities": [],
    }


def test_the_input_is_an_optional_list_of_children_defaulting_to_none() -> None:
    assert _part("nu428_credits_line_18_chart_input.yaml") == {
        "form": {"name": CHART},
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


def test_each_child_is_counted_from_the_date_of_birth_and_the_tax_year() -> None:
    assert _part("nu428_credits_line_18_chart_counted.yaml") == {
        "form": {"name": CHART},
        "capabilities": [
            {
                "name": "ca/child_under_age",
                "title": "Child less than 6 years of age at any time in the year",
                "params": {"age": "ca/young_child_age_limit", "tax_year": "ca/latest_birth_year"},
                "consumes": {
                    "year": "ca/child_birth_year",
                    "month": "ca/child_birth_month",
                    "day": "ca/child_birth_day",
                },
                "produces": {"output": "ca-nu/young_child_under_age"},
            }
        ],
    }


def test_each_child_gets_1_or_0_from_their_date_of_birth(
    take_home_service: TakeHomeService,
) -> None:
    # Born 15 March 2025 is under 6. Born 2 January 2019 turns 6 on 2 January 2025, so is 5 on
    # 1 January: counted in full. Born 1 January 2019 is already 6 on 1 January 2025: 0.
    born = ((2025, 3, 15), (2019, 1, 2), (2019, 1, 1))
    assert counts(take_home_service, *born) == [D("1"), D("1"), D("0")]
