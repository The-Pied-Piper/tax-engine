"""Schedule ON(S2) (2025) line 9, the spouse's deductions.

Form text (CRA 5006-s2-25e.txt): lines 6 to 8 are "line 58040", "line 24" and "line 58560" of
their Form ON428, each an input read as 0 when left out; line 9 is "Add lines 6 to 8." One
core/sum, to the cent. The all-blank case also pins that each input is read as 0 (inputs module).
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent
from typing import Any

import pytest
import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca_on.catalog import (
    ON428_S2_DEDUCTIONS_LINE_9,
    ON428_S2_LINE_6_INPUT,
    ON428_S2_LINE_7_INPUT,
    ON428_S2_LINE_8_INPUT,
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
        - ca-on/on428_s2_deductions_line_9
        - ca-on/on428_s2_amounts_transferred_line_11
    """)


def _line_9(take_home_service: TakeHomeService, *amounts: str | None) -> Decimal:
    kinds = (ON428_S2_LINE_6_INPUT, ON428_S2_LINE_7_INPUT, ON428_S2_LINE_8_INPUT)
    given: list[Artifact[Any]] = [
        Artifact(kind, D(amount)) for kind, amount in zip(kinds, amounts, strict=True) if amount
    ]
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca-on/on428_s2"]
    return sheet.get(ON428_S2_DEDUCTIONS_LINE_9).value


@pytest.mark.parametrize(
    ("line_6", "line_7", "line_8", "expected"),
    [
        ("1200.10", "800.20", "450.30", "2450.60"),
        ("1200.10", None, None, "1200.10"),
        (None, "800.20", None, "800.20"),
        (None, None, "450.30", "450.30"),
        (None, None, None, "0.00"),
    ],
)
def test_line_9_adds_lines_6_to_8(
    take_home_service: TakeHomeService,
    line_6: str | None,
    line_7: str | None,
    line_8: str | None,
    expected: str,
) -> None:
    assert _line_9(take_home_service, line_6, line_7, line_8) == D(expected)


def test_the_part_is_one_cent_rounded_sum_of_lines_6_to_8() -> None:
    part = yaml.safe_load((ONTARIO_PARTS / "on428_s2_line_9.yaml").read_text(encoding="utf-8"))
    (step,) = part["capabilities"]

    assert part["form"] == {"name": "ca-on/on428_s2"}
    assert {k: v for k, v in step.items() if k != "title"} == {
        "name": "core/sum",
        "reference": "9",
        "unit": "ca/cad",
        "params": {"rounding": "ca-on/cent_rounding"},
        "consumes": {
            "parts": [
                "ca-on/on428_s2_line_6_input",
                "ca-on/on428_s2_line_7_input",
                "ca-on/on428_s2_line_8_input",
            ]
        },
        "produces": {"output": "ca-on/on428_s2_deductions_line_9"},
    }
