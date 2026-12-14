"""Schedule ON(S2) (2025) line 4, the transferable amounts.

Form text (CRA 5006-s2-25e.txt): "Add lines 1 to 3." One core/sum, to the cent, over line 1 (age
amount), line 2 (the pension income amount after its maximum check) and line 3 (disability amount).
The real input parts, line 2 and line 4 are loaded under a test-local header and form.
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
    ON428_S2_AGE_AMOUNT_LINE_1,
    ON428_S2_DISABILITY_AMOUNT_LINE_3,
    ON428_S2_PENSION_INCOME_AMOUNT_LINE_2,
    ON428_S2_TRANSFERABLE_AMOUNTS_LINE_4,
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
        - ca-on/on428_s2_transferable_amounts_line_4
        - ca-on/on428_s2_amounts_transferred_line_11
    """)


def _line_4(
    take_home_service: TakeHomeService, age: str | None, pension: str | None, disability: str | None
) -> Decimal:
    given: list[Artifact[Any]] = [
        Artifact(kind, D(value))
        for kind, value in (
            (ON428_S2_AGE_AMOUNT_LINE_1, age),
            (ON428_S2_PENSION_INCOME_AMOUNT_LINE_2, pension),
            (ON428_S2_DISABILITY_AMOUNT_LINE_3, disability),
        )
        if value is not None
    ]
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca-on/on428_s2"]
    return sheet.get(ON428_S2_TRANSFERABLE_AMOUNTS_LINE_4).value


@pytest.mark.parametrize(
    ("age", "pension", "disability", "expected"),
    [
        ("1234.50", "1500.25", "2000.75", "4735.50"),
        ("1234.50", None, None, "1234.50"),
        (None, "1500.25", None, "1500.25"),
        (None, None, "2000.75", "2000.75"),
        (None, None, None, "0.00"),
    ],
)
def test_line_4_adds_lines_1_to_3(
    take_home_service: TakeHomeService,
    age: str | None,
    pension: str | None,
    disability: str | None,
    expected: str,
) -> None:
    assert _line_4(take_home_service, age, pension, disability) == D(expected)


def test_the_part_is_one_cent_rounded_sum_of_lines_1_to_3() -> None:
    part = yaml.safe_load((ONTARIO_PARTS / "on428_s2_line_4.yaml").read_text(encoding="utf-8"))
    (step,) = part["capabilities"]

    assert part["form"] == {"name": "ca-on/on428_s2"}
    assert {k: v for k, v in step.items() if k != "title"} == {
        "name": "core/sum",
        "reference": "4",
        "unit": "ca/cad",
        "params": {"rounding": "ca-on/cent_rounding"},
        "consumes": {
            "parts": [
                "ca-on/on428_s2_age_amount_line_1",
                "ca-on/on428_s2_pension_income_amount_checked_line_2",
                "ca-on/on428_s2_disability_amount_line_3",
            ]
        },
        "produces": {"output": "ca-on/on428_s2_transferable_amounts_line_4"},
    }
