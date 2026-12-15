"""ON428 (2025) line 75, the printed $544 of the dependent children row, as the Ontario take-home
manifest wires it.

Form text (Form ON428, CRA 5006-C): "Number of dependent children multiplied by $544 =".
`core/credit_amount` takes the printed 544 from the `ca-on/dependent_children_amount_line_75`
dataset; it is not a line of the form, so it has no reference.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent

import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tests.jurisdictions.ca_on.conftest import ONTARIO_PARTS, TakeHomeService
from tests.kinds import bundled_kinds

LINE_75_AMOUNT = "ca-on/dependent_children_amount_line_75"
PART = "on428_line_75_amount.yaml"

HEADER = dedent("""\
    jurisdiction: CA-ON
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent(f"""\
    form:
      name: ca-on/on428_tax
      required: true
      exports:
        - {LINE_75_AMOUNT}
    """)


def test_line_75_amount_is_the_printed_figure(take_home_service: TakeHomeService) -> None:
    worksheet = take_home_service(HEADER, FORM, PART).compute(
        TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025)
    )["ca-on/on428_tax"][0]

    assert worksheet.get(bundled_kinds().kind(LINE_75_AMOUNT)).value == Decimal("544.00")


def test_the_part_is_one_credit_amount_step() -> None:
    part = yaml.safe_load((ONTARIO_PARTS / PART).read_text(encoding="utf-8"))

    assert part["capabilities"] == [
        {
            "name": "core/credit_amount",
            "title": "Amount for each dependent child",
            "unit": "ca/cad",
            "params": {"amount": LINE_75_AMOUNT},
            "produces": {"output": LINE_75_AMOUNT},
        }
    ]
