"""Schedule ON(S2) (2025) line 10, the spouse's adjusted income.

Form text (CRA 5006-s2-25e.txt): "Line 5 minus line 9 (if negative, enter 0)". One
core/subtract_not_below_zero, to the cent. Lines 5 and 9 are test-local starting inputs because
their own parts have their own modules.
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
    ON428_S2_DEDUCTIONS_LINE_9,
    ON428_S2_SPOUSE_INCOME_LINE_5,
)
from tests.jurisdictions.ca_on.conftest import ONTARIO_PARTS, TakeHomeService

D = Decimal
PART = "on428_s2_line_10.yaml"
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
        - ca-on/on428_s2_adjusted_income_line_10
    inputs:
      - name: ca-on/on428_s2_spouse_income_line_5
        required: true
      - name: ca-on/on428_s2_deductions_line_9
        required: true
    """)


@pytest.mark.parametrize(
    ("line_5", "line_9", "expected"),
    [
        ("59405.94", "4500.50", "54905.44"),
        # Line 9 above line 5: negative, so 0.
        ("3000.00", "4500.50", "0.00"),
    ],
)
def test_line_10_is_line_5_minus_line_9_not_below_zero(
    take_home_service: TakeHomeService, line_5: str, line_9: str, expected: str
) -> None:
    worksheets = take_home_service(HEADER, FORM, PART).compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-ON"),
            2025,
            (
                Artifact(ON428_S2_SPOUSE_INCOME_LINE_5, D(line_5)),
                Artifact(ON428_S2_DEDUCTIONS_LINE_9, D(line_9)),
            ),
        )
    )
    (sheet,) = worksheets["ca-on/on428_s2"]

    assert sheet.get(ON428_S2_ADJUSTED_INCOME_LINE_10).value == D(expected)


def test_the_part_is_one_subtract_not_below_zero_step() -> None:
    part = yaml.safe_load((ONTARIO_PARTS / PART).read_text(encoding="utf-8"))
    (step,) = part["capabilities"]

    assert part["form"] == {"name": "ca-on/on428_s2"}
    assert {k: v for k, v in step.items() if k != "title"} == {
        "name": "core/subtract_not_below_zero",
        "reference": "10",
        "unit": "ca/cad",
        "params": {"rounding": "ca-on/cent_rounding"},
        "consumes": {
            "amount": "ca-on/on428_s2_spouse_income_line_5",
            "less": "ca-on/on428_s2_deductions_line_9",
        },
        "produces": {"output": "ca-on/on428_s2_adjusted_income_line_10"},
    }
