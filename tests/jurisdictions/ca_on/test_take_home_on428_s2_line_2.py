"""Schedule ON(S2) (2025) line 2, the pension income amount, refused above its printed maximum.

Form text (CRA 5006-s2-25e.txt): "line 58360 of their Form ON428. (maximum $1,762)". As on ON428
line 27, no arithmetic is printed: the first step, core/credit_amount, supplies the printed maximum
from the `ca-on/s2_pension_income_amount_maximum` dataset (not a line of the form, so no
reference); the second, core/at_most, is line 2: the entered amount passed on unchanged, refused
(not capped) above the maximum. The input is read as 0 when left out (on428_s2_inputs.yaml).

The real input part and `on428_s2_line_2.yaml` are loaded under a test-local header and form.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from textwrap import dedent
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_on
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import InputAboveBoundError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca_on.catalog import (
    ON428_S2_LINE_6_INPUT,
    ON428_S2_LINE_7_INPUT,
    ON428_S2_LINE_8_INPUT,
    ON428_S2_PENSION_INCOME_AMOUNT_CHECKED_LINE_2,
    ON428_S2_PENSION_INCOME_AMOUNT_LINE_2,
    ON428_S2_SPOUSE_TAXABLE_INCOME_LINE_5_INPUT,
)
from tests.jurisdictions.ca_on.conftest import TakeHomeService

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
PART = "on428_s2_line_2.yaml"

MAXIMUM = "ca-on/on428_s2_pension_income_amount_maximum_line_2"
INPUT = "ca-on/on428_s2_pension_income_amount_line_2"
CHECKED = "ca-on/on428_s2_pension_income_amount_checked_line_2"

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
        - ca-on/on428_s2_pension_income_amount_checked_line_2
        - ca-on/on428_s2_amounts_transferred_line_11
    """)


def _line_2(take_home_service: TakeHomeService, pension: str | None = None) -> Decimal:
    # Their line 26000 is given so a pension above 0 is not refused for want of line 5's figures.
    # Lines 6 to 8 are given as 0 for the same reason.
    given: list[Artifact[Any]] = [
        Artifact(ON428_S2_SPOUSE_TAXABLE_INCOME_LINE_5_INPUT, D("40000")),
        *(
            Artifact(kind, D("0"))
            for kind in (ON428_S2_LINE_6_INPUT, ON428_S2_LINE_7_INPUT, ON428_S2_LINE_8_INPUT)
        ),
    ]
    if pension is not None:
        given.append(Artifact(ON428_S2_PENSION_INCOME_AMOUNT_LINE_2, D(pension)))
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca-on/on428_s2"]
    return sheet.get(ON428_S2_PENSION_INCOME_AMOUNT_CHECKED_LINE_2).value


@pytest.mark.parametrize(
    ("pension", "expected"),
    [("1762", "1762.00"), ("1500.25", "1500.25"), (None, "0")],
)
def test_an_amount_up_to_the_maximum_passes_unchanged_and_a_blank_reads_0(
    take_home_service: TakeHomeService, pension: str | None, expected: str
) -> None:
    assert _line_2(take_home_service, pension) == D(expected)


def test_one_cent_above_the_maximum_is_refused_not_capped(
    take_home_service: TakeHomeService,
) -> None:
    with pytest.raises(InputAboveBoundError):
        _line_2(take_home_service, "1762.01")


def test_the_part_is_the_maximum_step_then_line_2() -> None:
    part = yaml.safe_load(
        (
            Path(tax_engine.jurisdictions.ca_on.__file__).parent / "manifests" / "2025" / PART
        ).read_text(encoding="utf-8")
    )
    first, second = part["capabilities"]

    assert part["form"] == {"name": "ca-on/on428_s2"}
    # Titles are wording; every other key is pinned.
    assert "reference" not in first
    assert {k: v for k, v in first.items() if k != "title"} == {
        "name": "core/credit_amount",
        "unit": "ca/cad",
        "params": {"amount": "ca-on/s2_pension_income_amount_maximum"},
        "produces": {"output": MAXIMUM},
    }
    assert {k: v for k, v in second.items() if k != "title"} == {
        "name": "core/at_most",
        "reference": "2",
        "unit": "ca/cad",
        "consumes": {"amount": INPUT, "bound": MAXIMUM},
        "produces": {"output": CHECKED},
    }
