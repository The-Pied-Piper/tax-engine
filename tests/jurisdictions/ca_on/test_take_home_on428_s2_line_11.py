"""Schedule ON(S2) (2025) line 11, the amounts transferred, the form's export.

Form text (CRA 5006-s2-25e.txt): "Line 4 minus line 10 (if negative, enter 0)", entered on line
58640 of Form ON428. One core/subtract_not_below_zero, to the cent. Lines 4 (as checked by its own
part) and 10 are test-local starting inputs because their own parts have their own modules.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent

import pytest
import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca_on.catalog import (
    ON428_S2_ADJUSTED_INCOME_LINE_10,
    ON428_S2_AMOUNTS_TRANSFERRED_LINE_11,
    ON428_S2_TRANSFERABLE_AMOUNTS_CHECKED_LINE_4,
)
from tests.jurisdictions.ca_on.conftest import ONTARIO_PARTS, TakeHomeService

D = Decimal
PART = "on428_s2_line_11.yaml"
HEADER = dedent("""\
    jurisdiction: CA-ON
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent("""\
    form:
      name: ca-on/on428_s2
      required: true
      exports:
        - ca-on/on428_s2_amounts_transferred_line_11
    inputs:
      - name: ca-on/on428_s2_transferable_amounts_checked_line_4
        required: true
      - name: ca-on/on428_s2_adjusted_income_line_10
        required: true
    """)


@pytest.mark.parametrize(
    ("line_4", "line_10", "expected"),
    [
        ("4735.50", "1234.25", "3501.25"),
        # Line 10 above line 4: negative, so 0.
        ("4735.50", "6000.00", "0.00"),
        # Line 10 of 0 passes line 4 on whole.
        ("4735.50", "0.00", "4735.50"),
    ],
)
def test_line_11_is_line_4_minus_line_10_not_below_zero(
    take_home_service: TakeHomeService, line_4: str, line_10: str, expected: str
) -> None:
    worksheets = take_home_service(HEADER, FORM, PART).compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-ON"),
            2025,
            (
                Artifact(ON428_S2_TRANSFERABLE_AMOUNTS_CHECKED_LINE_4, D(line_4)),
                Artifact(ON428_S2_ADJUSTED_INCOME_LINE_10, D(line_10)),
            ),
        )
    )
    (sheet,) = worksheets["ca-on/on428_s2"]

    assert sheet.get(ON428_S2_AMOUNTS_TRANSFERRED_LINE_11).value == D(expected)


def test_the_part_is_one_subtract_not_below_zero_step() -> None:
    part = yaml.safe_load((ONTARIO_PARTS / PART).read_text(encoding="utf-8"))
    (step,) = part["capabilities"]

    assert part["form"] == {"name": "ca-on/on428_s2"}
    assert {k: v for k, v in step.items() if k != "title"} == {
        "name": "core/subtract_not_below_zero",
        "reference": "11",
        "unit": "ca/cad",
        "params": {"rounding": "ca-on/cent_rounding"},
        "consumes": {
            "amount": "ca-on/on428_s2_transferable_amounts_checked_line_4",
            "less": "ca-on/on428_s2_adjusted_income_line_10",
        },
        "produces": {"output": "ca-on/on428_s2_amounts_transferred_line_11"},
    }
