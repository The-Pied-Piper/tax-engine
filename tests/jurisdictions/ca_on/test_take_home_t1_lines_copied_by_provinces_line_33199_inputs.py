"""T1 line 33199 part of the lines the provinces copy: its optional input."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from textwrap import dedent
from typing import Any

import pytest
import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import SubCentAmountError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.registrations import artifact_kinds
from tests.federal_forms import FEDERAL_FORMS
from tests.jurisdictions.ca_on.conftest import TakeHomeService

T1 = FEDERAL_FORMS / "t1_lines_copied_by_provinces"

LINE = "33199"
NAME = "ca/other_dependants_medical_expenses"
OUTPUT = "ca/other_dependants_medical_expenses_line_33199"
BASIC = (
    "Line 111 and line 33199: Allowable amount of medical expenses for other dependants (use "
    "Federal Worksheet)"
)
TITLE = "Allowable amount of medical expenses for other dependants (use Federal Worksheet)"


def _part(path: Path) -> dict[str, Any]:
    part = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_t1_line_has_an_optional_input_left_blank_by_a_salary_only_caller() -> None:
    part = _part(T1 / f"t1_lines_copied_by_provinces_line_{LINE}_inputs.yaml")

    assert part["form"] == {"name": "ca/t1_lines_copied_by_provinces"}
    (declaration,) = part["inputs"]
    assert declaration == {
        "name": NAME,
        "title": TITLE,
        "reference": LINE,
        "unit": "ca/cad",
        "required": False,
        "default": None,
        "whole_cents": True,
        "basis": BASIC,
    }


HEADER = dedent("""\
    jurisdiction: CA-ON
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent("""\
    form:
      name: ca/t1_lines_copied_by_provinces
      required: true
      exports:
        - ca/other_dependants_medical_expenses
    """)


@pytest.mark.parametrize("figure", ["1000.005", "5000.004"])
def test_a_figure_with_a_fraction_of_a_cent_is_refused(
    take_home_service: TakeHomeService, figure: str
) -> None:
    given = Artifact(artifact_kinds().kind(NAME), Decimal(figure))

    with pytest.raises(SubCentAmountError, match=f"{NAME} must be in whole cents"):
        take_home_service(
            HEADER, FORM, f"t1_lines_copied_by_provinces_line_{LINE}_inputs.yaml"
        ).compute(TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025, (given,)))
