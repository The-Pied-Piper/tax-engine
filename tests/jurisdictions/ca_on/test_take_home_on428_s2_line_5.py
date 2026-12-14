"""Schedule ON(S2) (2025) line 5, the spouse's income.

Form text (CRA 5006-s2-25e.txt): "Enter the amount from line 26000 of their return on line 5 if it
is $52,886 or less. If it is more than $52,886, enter the result of the following calculation:
Amount from line 8 of their Form ON428 divided by 5.05%". One `ca/amount_or_divided_by_rate` step:
the amount is their line 26000, the dividend their ON428 line 8, and the threshold and rate are the
`ca-on/s2_spouse_income_limit` dataset (its figures are pinned by the dataset test; the capability's
threshold edge and rounding are pinned in core).

Hand-computed: 3,000.00 / 0.0505 = 59,405.940594..., which rounds half-up to 59,405.94.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent
from typing import Any

import pytest
import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import BlankNotAllowedError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca_on.catalog import (
    ON428_S2_SPOUSE_INCOME_LINE_5,
    ON428_S2_SPOUSE_TAX_LINE_5_INPUT,
    ON428_S2_SPOUSE_TAXABLE_INCOME_LINE_5_INPUT,
)
from tests.jurisdictions.ca_on.conftest import ONTARIO_PARTS, TakeHomeService

D = Decimal
PARTS = (
    "on428_s2_inputs.yaml",
    "on428_s2_line_2.yaml",
    "on428_s2_line_4.yaml",
    "on428_s2_line_5.yaml",
    "on428_s2_line_9.yaml",
    "on428_s2_line_10.yaml",
    "on428_s2_line_11.yaml",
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
      name: ca-on/on428_s2
      required: true
      exports:
        - ca-on/on428_s2_spouse_income_line_5
        - ca-on/on428_s2_amounts_transferred_line_11
    """)


def _line_5(
    take_home_service: TakeHomeService, taxable_income: str | None, tax: str | None
) -> Decimal:
    given: list[Artifact[Any]] = [
        Artifact(kind, D(value))
        for kind, value in (
            (ON428_S2_SPOUSE_TAXABLE_INCOME_LINE_5_INPUT, taxable_income),
            (ON428_S2_SPOUSE_TAX_LINE_5_INPUT, tax),
        )
        if value is not None
    ]
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca-on/on428_s2"]
    return sheet.get(ON428_S2_SPOUSE_INCOME_LINE_5).value


@pytest.mark.parametrize(
    ("taxable_income", "tax", "expected"),
    [
        # At or below 52,886 their line 26000 is line 5, whatever their line 8 holds.
        ("40000.00", "3000.00", "40000.00"),
        # Above it, their line 8 divided by 5.05%.
        ("70000.00", "3000.00", "59405.94"),
        # A spouse with nothing entered: 0 is at or below the threshold.
        (None, None, "0.00"),
    ],
)
def test_line_5_is_their_taxable_income_up_to_52886_and_their_tax_over_5_05_percent_above(
    take_home_service: TakeHomeService, taxable_income: str | None, tax: str | None, expected: str
) -> None:
    assert _line_5(take_home_service, taxable_income, tax) == D(expected)


@pytest.mark.parametrize(
    ("taxable_income", "tax", "left_out"),
    [
        # Over 52,886 with their line 8 left out: the transfer must not be claimed in full.
        ("70000.00", None, "on428_s2_spouse_tax_line_5_input"),
        # Their line 26000 left out with their line 8 given: which branch is unknown.
        (None, "3000.00", "on428_s2_spouse_taxable_income_line_5_input"),
    ],
)
def test_line_5_refuses_the_missing_figure_the_form_needs(
    take_home_service: TakeHomeService, taxable_income: str | None, tax: str | None, left_out: str
) -> None:
    with pytest.raises(BlankNotAllowedError, match=left_out):
        _line_5(take_home_service, taxable_income, tax)


def test_the_part_is_one_amount_or_divided_by_rate_step() -> None:
    part = yaml.safe_load((ONTARIO_PARTS / "on428_s2_line_5.yaml").read_text(encoding="utf-8"))
    (step,) = part["capabilities"]

    assert part["form"] == {"name": "ca-on/on428_s2"}
    assert {k: v for k, v in step.items() if k != "title"} == {
        "name": "ca/amount_or_divided_by_rate",
        "reference": "5",
        "unit": "ca/cad",
        "params": {"limit": "ca-on/s2_spouse_income_limit"},
        "consumes": {
            "amount": "ca-on/on428_s2_spouse_taxable_income_line_5_input",
            "dividend": "ca-on/on428_s2_spouse_tax_line_5_input",
        },
        "blank": {"amount": "compute", "dividend": "compute"},
        "produces": {"output": "ca-on/on428_s2_spouse_income_line_5"},
    }
