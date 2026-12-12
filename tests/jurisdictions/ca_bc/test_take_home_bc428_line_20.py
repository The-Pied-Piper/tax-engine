"""BC428 (2025) line 20, the spouse or common-law partner amount.

Form text (Form BC428, CRA 5010-c-25e.txt): "Line 20 and line 58120: Line 18 minus line 19 (if
negative, enter "0") (maximum $11,073) =". Built as ON428 line 13 and NL428 line 23 are: line 18
less line 19, not below 0, then the lesser of that and the printed maximum. A blank
line 19 (no partner net income) is no claim, so line 20 is blank.

Hand-computed: net income 0 gives 12,181.00 less 0, held to the maximum 11,073.00; 1,108.00 gives
11,073.00; 5,000.00 gives 7,181.00; 12,181.00 and more gives 0.00; a loss of 500.00 gives 12,681.00,
held to 11,073.00.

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
from tax_engine.jurisdictions.ca_bc.catalog import BC428_SPOUSE_AMOUNT_LINE_20
from tax_engine.registrations import artifact_kinds
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_bc.conftest import TakeHomeService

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
    "bc428_line_18.yaml",
    "bc428_line_19.yaml",
    "bc428_line_20.yaml",
)

HEADER = dedent("""\
    jurisdiction: CA-BC
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent("""\
    form:
      name: ca-bc/bc428
      required: true
      exports:
        - ca-bc/bc428_spouse_amount_line_20
    """)


def line_20(take_home_service: TakeHomeService, partner: str | None) -> Decimal | None:
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    if partner is not None:
        given.append(Artifact(artifact_kinds().kind("ca/spouse_net_income_line_4"), D(partner)))
        given.append(
            Artifact(artifact_kinds().kind("ca/spouse_or_common_law_partner_on_december_31"), 1)
        )
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-BC"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca-bc/bc428"]
    artifact = sheet.get(BC428_SPOUSE_AMOUNT_LINE_20)
    return None if artifact.is_blank else artifact.value


@pytest.mark.parametrize(
    ("partner", "amount"),
    [
        ("0", "11073.00"),
        ("1108", "11073.00"),
        ("5000", "7181.00"),
        ("12181", "0.00"),
        ("20000", "0.00"),
        ("-500", "11073.00"),
    ],
)
def test_line_20_is_line_18_less_line_19_held_to_the_printed_maximum(
    take_home_service: TakeHomeService, partner: str, amount: str
) -> None:
    assert line_20(take_home_service, partner) == D(amount)


def test_line_20_is_blank_when_no_partner_net_income_is_given(
    take_home_service: TakeHomeService,
) -> None:
    assert line_20(take_home_service, None) is None
