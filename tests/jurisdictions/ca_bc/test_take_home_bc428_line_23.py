"""BC428 (2025) line 23, the amount for an eligible dependant.

Form text (Form BC428, CRA 5010-c-25e.txt): "Line 23 and line 58160: Line 21 minus line 22 (if
negative, enter "0") (maximum $11,073) =". Built as ON428 line 16 and NL428 line 23 are: line 21
less line 22, not below 0, then the lesser of that and the printed maximum. A blank
line 22 (no dependant net income) is no claim, so line 23 is blank.

Hand-computed: net income 0 gives 12,181.00 less 0, held to the maximum 11,073.00; 1,108.00 gives
11,073.00; 5,000.00 gives 7,181.00; 12,181.00 and more gives 0.00; a loss of 500.00 gives 12,681.00,
held to 11,073.00.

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
from tax_engine.jurisdictions.ca_bc.catalog import BC428_ELIGIBLE_DEPENDANT_AMOUNT_LINE_23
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
    "bc428_line_21.yaml",
    "bc428_line_22.yaml",
    "bc428_line_23.yaml",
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
        - ca-bc/bc428_eligible_dependant_amount_line_23
    """)


def line_23(take_home_service: TakeHomeService, dependant: str | None) -> Decimal | None:
    given = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    if dependant is not None:
        given.append(
            Artifact(artifact_kinds().kind("ca/eligible_dependant_net_income_line_4"), D(dependant))
        )
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-BC"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca-bc/bc428"]
    artifact = sheet.get(BC428_ELIGIBLE_DEPENDANT_AMOUNT_LINE_23)
    return None if artifact.is_blank else artifact.value


@pytest.mark.parametrize(
    ("dependant", "amount"),
    [
        ("0", "11073.00"),
        ("1108", "11073.00"),
        ("5000", "7181.00"),
        ("12181", "0.00"),
        ("20000", "0.00"),
        ("-500", "11073.00"),
    ],
)
def test_line_23_is_line_21_less_line_22_held_to_the_printed_maximum(
    take_home_service: TakeHomeService, dependant: str, amount: str
) -> None:
    assert line_23(take_home_service, dependant) == D(amount)


def test_line_23_is_blank_when_no_dependant_net_income_is_given(
    take_home_service: TakeHomeService,
) -> None:
    assert line_23(take_home_service, None) is None
