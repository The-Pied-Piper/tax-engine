"""`schedule_5_line_4_inputs.yaml`: what the part declares, as the form prints it."""

from __future__ import annotations

from decimal import Decimal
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

PART = FEDERAL_FORMS / "schedule_5" / "schedule_5_line_4_inputs.yaml"


def test_the_part_declares_the_form_line() -> None:
    part: Any = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca/schedule_5"}
    assert part["inputs"] == [
        {
            "name": "ca/spouse_net_income_line_4",
            "title": (
                "Your spouse's or common-law partner's net income from line 23600 of their return"
            ),
            "reference": "4",
            "unit": "ca/cad",
            "required": False,
            "default": None,
            "whole_cents": True,
            "basis": (
                "Line 4: Your spouse's or common-law partner's net income from line 23600 of "
                "their return (Note 1)"
            ),
        }
    ]

    assert list(part["inputs"][0]) == [
        "name",
        "title",
        "reference",
        "unit",
        "required",
        "default",
        "whole_cents",
        "basis",
    ]


HEADER = dedent("""\
    jurisdiction: CA-ON
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent("""\
    form:
      name: ca/schedule_5
      required: true
      exports:
        - ca/spouse_net_income_line_4
    """)


@pytest.mark.parametrize("figure", ["10000.004", "-5000.005"])
def test_a_figure_with_a_fraction_of_a_cent_is_refused(
    take_home_service: TakeHomeService, figure: str
) -> None:
    given = Artifact(artifact_kinds().kind("ca/spouse_net_income_line_4"), Decimal(figure))

    with pytest.raises(
        SubCentAmountError, match="ca/spouse_net_income_line_4 must be in whole cents"
    ):
        take_home_service(HEADER, FORM, "schedule_5_line_4_inputs.yaml").compute(
            TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025, (given,))
        )
