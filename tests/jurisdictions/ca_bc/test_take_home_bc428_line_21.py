"""BC428 (2025) line 21, the base of the amount for an eligible dependant.

Form text (Form BC428, CRA 5010-c-25e.txt): "Line 21: Base amount 12,181.00". The figure is the
`ca-bc/eligible_dependant_amount_base` dataset, claimed whole through core/credit_amount, so it is
the same at every salary.

The manifest part is loaded from the package. The header and the form's exports are made up here,
because the shared scaffold owns them.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca_bc.catalog import ELIGIBLE_DEPENDANT_AMOUNT_BASE
from tests.jurisdictions.ca_bc.conftest import TakeHomeService

D = Decimal
PART = "bc428_line_21.yaml"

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
        - ca-bc/eligible_dependant_amount_base
    """)


def test_line_21_is_the_printed_base(
    take_home_service: TakeHomeService,
) -> None:
    worksheets = take_home_service(HEADER, FORM, PART).compute(
        TaxCalculationRequest(JurisdictionCode("CA-BC"), 2025)
    )
    (sheet,) = worksheets["ca-bc/bc428"]

    assert sheet.get(ELIGIBLE_DEPENDANT_AMOUNT_BASE).value == D("12181.00")
