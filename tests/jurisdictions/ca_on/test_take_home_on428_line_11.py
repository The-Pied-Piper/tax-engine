"""ON428 (2025) line 11, the base of the spouse or common-law partner amount.

Form text (Form ON428, CRA 5006-c-25e.txt): "Line 11: Base amount 11,905.00". The figure is the
`ca-on/spouse_amount_base` dataset, claimed whole through core/credit_amount, so it is the same at
every salary.

The manifest part is loaded from the package. The header and the form's exports are made up here,
because the shared scaffold owns them.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca_on.catalog import SPOUSE_AMOUNT_BASE
from tests.jurisdictions.ca_on.conftest import TakeHomeService

D = Decimal
PART = "on428_line_11.yaml"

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
        - ca-on/spouse_amount_base
    """)


def test_line_11_is_the_printed_base(
    take_home_service: TakeHomeService,
) -> None:
    worksheets = take_home_service(HEADER, FORM, PART).compute(
        TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025)
    )
    (sheet,) = worksheets["ca-on/on428"]

    assert sheet.get(SPOUSE_AMOUNT_BASE).value == D("11905.00")
