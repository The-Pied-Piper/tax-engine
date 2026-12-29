"""5005-R (2025) line 37 and line 20805 as the Quebec manifest part wires it.

Form text (5005-R page 4): "Line 37 and line 20805: FHSA deduction (complete Schedule 15 and attach
receipts)". The figure is Schedule 15 line 57, which the shared form exports as a record list of one
amount; the step is one core/record_total over it, output `ca/fhsa_deduction_line_20805`.

The real Schedule 15 is composed beside the salary. The header and the form's export are made up.
Expected figures are hand-computed from the printed Schedule 15 lines (not a CRA example): a blank
FHSA deduction reads as the most the form allows, so with no history the deduction is the
contributions.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent

import pytest

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME, FHSA_DEDUCTION_LINE_20805
from tax_engine.jurisdictions.ca.catalog.rrsp_fhsa import FHSA_CONTRIBUTIONS_IN_2025
from tests.jurisdictions.ca_qc.conftest import TakeHomeService
from tests.jurisdictions.ca_qc.support import T1_SALARY_PARTS

D = Decimal
PARTS = (*T1_SALARY_PARTS, "t1_taxable_income_line_20805.yaml")
HEADER = dedent("""\
    jurisdiction: CA-QC
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent("""\
    form:
      name: ca-qc/t1_taxable_income
      required: true
      exports:
        - ca/fhsa_deduction_line_20805
    capabilities: []
    """)


@pytest.mark.parametrize(("contributions", "expected"), [("5000", "5000.00"), (None, "0.00")])
def test_line_20805_is_the_schedule_15_deduction(
    take_home_service: TakeHomeService, contributions: str | None, expected: str
) -> None:
    given = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    if contributions is not None:
        given.append(Artifact(FHSA_CONTRIBUTIONS_IN_2025, D(contributions)))
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca-qc/t1_taxable_income"]

    assert sheet.get(FHSA_DEDUCTION_LINE_20805).value == D(expected)
