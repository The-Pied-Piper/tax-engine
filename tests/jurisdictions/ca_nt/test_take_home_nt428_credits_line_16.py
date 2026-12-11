"""NT428 (2025) line 16, the amount for an eligible dependant.

Form text (Form NT428, CRA 5012-c-25e.txt): "Line 16 and line 58160: Line 14 minus line 15 (if
negative, enter "0") =". The form prints no maximum, so line 16 is line 14 less line 15, not below
0. A blank line 15 (no dependant net income) is no claim, so line 16 is blank.

Hand-computed: net income 0 gives 17,842.00; 5,000.00 gives 12,842.00; 17,842.00 and more gives
0.00; a loss of 500.00 gives 18,342.00.

The manifest parts are loaded from the package, beside the real Schedule 5 and the T1 forms it
reads. The header and the form's export are made up here, because the shared scaffold owns them.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent

import pytest

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca_nt.catalog import NT428_ELIGIBLE_DEPENDANT_AMOUNT_LINE_16
from tax_engine.registrations import artifact_kinds
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_nt.conftest import TakeHomeService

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
    "nt428_credits_line_14.yaml",
    "nt428_credits_line_15.yaml",
    "nt428_credits_line_16.yaml",
)

HEADER = dedent("""\
    jurisdiction: CA-NT
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent("""\
    form:
      name: ca-nt/nt428_credits
      required: true
      exports:
        - ca-nt/nt428_eligible_dependant_amount_line_16
    """)


def line_16(take_home_service: TakeHomeService, dependant: str | None) -> Decimal | None:
    given = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    if dependant is not None:
        given.append(
            Artifact(artifact_kinds().kind("ca/eligible_dependant_net_income_line_4"), D(dependant))
        )
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-NT"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca-nt/nt428_credits"]
    artifact = sheet.get(NT428_ELIGIBLE_DEPENDANT_AMOUNT_LINE_16)
    return None if artifact.is_blank else artifact.value


@pytest.mark.parametrize(
    ("dependant", "amount"),
    [
        ("0", "17842.00"),
        ("5000", "12842.00"),
        ("17842", "0.00"),
        ("30000", "0.00"),
        ("-500", "18342.00"),
    ],
)
def test_line_16_is_line_11_less_line_12_not_below_zero(
    take_home_service: TakeHomeService, dependant: str, amount: str
) -> None:
    assert line_16(take_home_service, dependant) == D(amount)


def test_line_16_is_blank_when_no_dependant_net_income_is_given(
    take_home_service: TakeHomeService,
) -> None:
    assert line_16(take_home_service, None) is None
