"""NT428 (2025) line 13, the spouse or common-law partner amount.

Form text (Form NT428, CRA 5012-c-25e.txt): "Line 13 and line 58120: Line 11 minus line 12 (if
negative, enter "0") =". The form prints no maximum, so line 13 is line 11 less line 12, not below
0. A blank line 12 (no partner net income) is no claim, so line 13 is blank.

Hand-computed: net income 0 gives 17,842.00; 5,000.00 gives 12,842.00; 17,842.00 and more gives
0.00; a loss of 500.00 gives 18,342.00.

The manifest parts are loaded from the package, beside the real Schedule 5 and the T1 forms it
reads. The header and the form's export are made up here, because the shared scaffold owns them.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent
from typing import Any

import pytest

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca_nt.catalog import NT428_SPOUSE_OR_COMMON_LAW_PARTNER_AMOUNT_LINE_13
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
    "nt428_credits_line_11.yaml",
    "nt428_credits_line_12.yaml",
    "nt428_credits_line_13.yaml",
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
        - ca-nt/nt428_spouse_or_common_law_partner_amount_line_13
    """)


def line_13(take_home_service: TakeHomeService, partner: str | None) -> Decimal | None:
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    if partner is not None:
        given.append(Artifact(artifact_kinds().kind("ca/spouse_net_income_line_4"), D(partner)))
        given.append(
            Artifact(artifact_kinds().kind("ca/spouse_or_common_law_partner_on_december_31"), 1)
        )
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-NT"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca-nt/nt428_credits"]
    artifact = sheet.get(NT428_SPOUSE_OR_COMMON_LAW_PARTNER_AMOUNT_LINE_13)
    return None if artifact.is_blank else artifact.value


@pytest.mark.parametrize(
    ("partner", "amount"),
    [
        ("0", "17842.00"),
        ("5000", "12842.00"),
        ("17842", "0.00"),
        ("30000", "0.00"),
        ("-500", "18342.00"),
    ],
)
def test_line_13_is_line_11_less_line_12_not_below_zero(
    take_home_service: TakeHomeService, partner: str, amount: str
) -> None:
    assert line_13(take_home_service, partner) == D(amount)


def test_line_13_is_blank_when_no_partner_net_income_is_given(
    take_home_service: TakeHomeService,
) -> None:
    assert line_13(take_home_service, None) is None
