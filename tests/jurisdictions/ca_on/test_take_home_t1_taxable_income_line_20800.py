"""T1 (5006-R, 2025) line 20800 as the Ontario take-home manifest part wires it.

Form text (5006-R page 4): "Line 36 and line 20800: RRSP deduction (complete Schedule 7 and attach
receipts)". The figure is Schedule 7 line 20, which the shared form exports as a record list of one
amount; the step is one core/record_total over it, output `ca/rrsp_deduction_line_20800`.

The real Schedule 7 parts are composed beside the salary, so the figure comes from the contributions
through the real engine. The header and the form's export are made up here. Expected figures are
hand-computed from the printed Schedule 7 lines (not a CRA example): a blank deduction limit reads
as "the contributions fit", so the deduction is the contributions.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME, RRSP_DEDUCTION_LINE_20800
from tax_engine.jurisdictions.ca.catalog.rrsp_fhsa import RRSP_CONTRIBUTIONS_MARCH_TO_DECEMBER
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_on.conftest import TakeHomeService

D = Decimal
PARTS = (
    *form_part_names("schedule_7"),
    *form_part_names("t1_employment_income"),
    "t1_taxable_income_line_20800.yaml",
)
HEADER = """\
jurisdiction: CA-ON
version: 1
valid_from_tax_year: 2025
outputs: []
capabilities: []
"""
FORM = """\
form:
  name: ca/t1_taxable_income
  required: true
  exports:
    - ca/rrsp_deduction_line_20800
capabilities: []
"""


@pytest.mark.parametrize(
    ("contributions", "expected"),
    [
        # Contributed 5,000 with no limit given: all of it is deducted.
        ("5000", "5000.00"),
        # Nothing contributed: no deduction.
        (None, "0.00"),
    ],
)
def test_line_20800_is_the_schedule_7_deduction(
    take_home_service: TakeHomeService, contributions: str | None, expected: str
) -> None:
    given = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    if contributions is not None:
        given.append(Artifact(RRSP_CONTRIBUTIONS_MARCH_TO_DECEMBER, D(contributions)))
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca/t1_taxable_income"]

    assert sheet.get(RRSP_DEDUCTION_LINE_20800).value == D(expected)
