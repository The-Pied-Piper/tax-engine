"""NU428 (2025) line 15, the eligible dependant's net income.

Form text (Form NU428, CRA 5014-c-25e.txt): "Line 15: Your eligible dependant's net
income from line 23600 of their return". It is the figure Schedule 5 line 30400 line 4 asks for, so
line 15 reads Schedule 5's export (`ca/schedule_5.eligible_dependant_net_income_line_4`) and never
asks again. It is signed, and a request that gives no figure leaves it blank.

The manifest part is loaded from the package, beside the real Schedule 5 and the T1 forms it reads.
The header and the form's export are made up here, because the shared scaffold owns them.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent

import pytest

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca_nu.catalog import NU428_ELIGIBLE_DEPENDANT_NET_INCOME_LINE_15
from tax_engine.registrations import artifact_kinds
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_nu.conftest import TakeHomeService

D = Decimal
PARTS = (
    *form_part_names(
        "schedule_5",
        "schedule_8",
        "t2204",
        "t1_employment_income",
        "t1_taxable_income",
        "t1_lines_copied_by_provinces",
        "schedule_9",
    ),
    "nu428_credits_eligible_dependant.yaml",
    "nu428_credits_line_14.yaml",
    "nu428_credits_line_15.yaml",
    "nu428_credits_line_16.yaml",
    "nu428_credits_line_16_copy.yaml",
)

HEADER = dedent("""\
    jurisdiction: CA-NU
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent("""\
    form:
      name: ca-nu/nu428_credits
      required: true
      exports:
        - ca-nu/nu428_eligible_dependant_amount_copied_line_16
    """)


def line_15(take_home_service: TakeHomeService, dependant: str | None) -> Decimal | None:
    given = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    if dependant is not None:
        given.append(
            Artifact(artifact_kinds().kind("ca/eligible_dependant_net_income_line_4"), D(dependant))
        )
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-NU"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca-nu/nu428_eligible_dependant"]
    artifact = sheet.get(NU428_ELIGIBLE_DEPENDANT_NET_INCOME_LINE_15)
    return None if artifact.is_blank else artifact.value


@pytest.mark.parametrize("dependant", ["0", "20000.50", "-500"])
def test_line_15_is_the_dependant_net_income_schedule_5_holds(
    take_home_service: TakeHomeService, dependant: str
) -> None:
    assert line_15(take_home_service, dependant) == D(dependant)


def test_line_15_is_blank_when_no_dependant_net_income_is_given(
    take_home_service: TakeHomeService,
) -> None:
    assert line_15(take_home_service, None) is None
