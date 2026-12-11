"""NT428 (2025) line 14, the base of the amount for an eligible dependant.

Form text (Form NT428, CRA 5012-c-25e.txt): "Line 14: Base amount 17,842.00". The figure is
the `ca-nt/eligible_dependant_amount_base` dataset, claimed whole through core/credit_amount, so it
is the same at every salary.

The manifest part is loaded from the package. The header and the form's exports are made up here,
because the shared scaffold owns them.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca_nt.catalog import ELIGIBLE_DEPENDANT_AMOUNT_BASE
from tests.jurisdictions.ca_nt.conftest import TakeHomeService

D = Decimal
PART = "nt428_credits_line_14.yaml"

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
        - ca-nt/eligible_dependant_amount_base
    """)


def test_line_14_is_the_printed_base(
    take_home_service: TakeHomeService,
) -> None:
    worksheets = take_home_service(HEADER, FORM, PART).compute(
        TaxCalculationRequest(JurisdictionCode("CA-NT"), 2025)
    )
    (sheet,) = worksheets["ca-nt/nt428_credits"]

    assert sheet.get(ELIGIBLE_DEPENDANT_AMOUNT_BASE).value == D("17842.00")
