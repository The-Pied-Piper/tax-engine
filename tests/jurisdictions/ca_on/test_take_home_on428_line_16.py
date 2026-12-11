"""ON428 (2025) line 16, the amount for an eligible dependant.

Form text (Form ON428, CRA 5006-c-25e.txt): "Line 16 and line 58160: Line 14 minus line 15 (if
negative, enter "0") (maximum $10,823) =". Built as NL428 line 23 is: line 14 less line 15, not
below 0, then the lesser of that and the printed maximum. A blank line 15 (no dependant net income)
is no claim, so line 16 is blank.

Hand-computed: net income 0 gives 11,905.00 less 0, held to the maximum 10,823.00; 1,082.00 gives
10,823.00; 5,000.00 gives 6,905.00; 11,905.00 and more gives 0.00; a loss of 500.00 gives 12,405.00,
held to 10,823.00.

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
from tax_engine.jurisdictions.ca_on.catalog import ON428_ELIGIBLE_DEPENDANT_AMOUNT_LINE_16
from tax_engine.registrations import artifact_kinds
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_on.conftest import TakeHomeService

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
    "on428_line_14.yaml",
    "on428_line_15.yaml",
    "on428_line_16.yaml",
)

HEADER = dedent("""\
    jurisdiction: CA-ON
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent("""\
    form:
      name: ca-on/on428
      required: true
      exports:
        - ca-on/on428_eligible_dependant_amount_line_16
    """)


def line_16(take_home_service: TakeHomeService, dependant: str | None) -> Decimal | None:
    given = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    if dependant is not None:
        given.append(
            Artifact(artifact_kinds().kind("ca/eligible_dependant_net_income_line_4"), D(dependant))
        )
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca-on/on428"]
    artifact = sheet.get(ON428_ELIGIBLE_DEPENDANT_AMOUNT_LINE_16)
    return None if artifact.is_blank else artifact.value


@pytest.mark.parametrize(
    ("dependant", "amount"),
    [
        ("0", "10823.00"),
        ("1082", "10823.00"),
        ("5000", "6905.00"),
        ("11905", "0.00"),
        ("20000", "0.00"),
        ("-500", "10823.00"),
    ],
)
def test_line_16_is_line_14_less_line_15_held_to_the_printed_maximum(
    take_home_service: TakeHomeService, dependant: str, amount: str
) -> None:
    assert line_16(take_home_service, dependant) == D(amount)


def test_line_16_is_blank_when_no_dependant_net_income_is_given(
    take_home_service: TakeHomeService,
) -> None:
    assert line_16(take_home_service, None) is None
