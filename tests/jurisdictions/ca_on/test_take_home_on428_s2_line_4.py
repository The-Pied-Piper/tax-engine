"""Schedule ON(S2) (2025) line 4, the transferable amounts.

Form text (CRA 5006-s2-25e.txt): "Add lines 1 to 3." One core/sum, to the cent, over line 1 (age
amount), line 2 (the pension income amount after its maximum check) and line 3 (disability amount).
A second step, not a line of the form, refuses a sum above 0 when both figures line 5 reads were
left out (they read 0 there, which would transfer the whole sum) and passes it on otherwise.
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
from tax_engine.domain.errors import BlankNotAllowedError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca_on.catalog import (
    ON428_S2_AGE_AMOUNT_LINE_1,
    ON428_S2_DISABILITY_AMOUNT_LINE_3,
    ON428_S2_LINE_6_INPUT,
    ON428_S2_LINE_7_INPUT,
    ON428_S2_LINE_8_INPUT,
    ON428_S2_PENSION_INCOME_AMOUNT_LINE_2,
    ON428_S2_SPOUSE_TAX_LINE_5_INPUT,
    ON428_S2_SPOUSE_TAXABLE_INCOME_LINE_5_INPUT,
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
    take_home_service: TakeHomeService,
    age: str | None,
    pension: str | None,
    disability: str | None,
    line_26000: str | None = None,
    line_8: str | None = None,
) -> Decimal:
    given: list[Artifact[Any]] = [
        Artifact(kind, D(value))
        for kind, value in (
            (ON428_S2_AGE_AMOUNT_LINE_1, age),
            (ON428_S2_PENSION_INCOME_AMOUNT_LINE_2, pension),
            (ON428_S2_DISABILITY_AMOUNT_LINE_3, disability),
            (ON428_S2_SPOUSE_TAXABLE_INCOME_LINE_5_INPUT, line_26000),
            (ON428_S2_SPOUSE_TAX_LINE_5_INPUT, line_8),
            # Lines 6 to 8 are given as 0 so a line 4 above 0 is not refused for want of them.
            (ON428_S2_LINE_6_INPUT, "0"),
            (ON428_S2_LINE_7_INPUT, "0"),
            (ON428_S2_LINE_8_INPUT, "0"),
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
    # Their line 26000 is given, so the sum needs nothing more.
    assert _line_4(take_home_service, age, pension, disability, "40000.00") == D(expected)


def test_line_4_above_zero_is_kept_when_their_line_26000_is_given_without_their_line_8(
    take_home_service: TakeHomeService,
) -> None:
    assert _line_4(take_home_service, "1234.50", None, None, "40000.00", None) == D("1234.50")


def test_line_4_above_zero_is_refused_when_both_figures_line_5_reads_are_left_out(
    take_home_service: TakeHomeService,
) -> None:
    with pytest.raises(
        BlankNotAllowedError, match="taxable_income_line_5_input.*tax_line_5_input.*line 26000"
    ):
        _line_4(take_home_service, "1234.50", None, None)


def test_the_part_is_the_sum_of_lines_1_to_3_then_the_figure_check() -> None:
    part = yaml.safe_load((ONTARIO_PARTS / "on428_s2_line_4.yaml").read_text(encoding="utf-8"))
    first, second = part["capabilities"]

    assert part["form"] == {"name": "ca-on/on428_s2"}
    # Titles are wording; every other key is pinned.
    assert {k: v for k, v in first.items() if k != "title"} == {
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
    assert "reference" not in second
    assert {k: v for k, v in second.items() if k != "title"} == {
        "name": "ca-on/amount_needing_a_figure",
        "unit": "ca/cad",
        "consumes": {
            "amount": "ca-on/on428_s2_transferable_amounts_line_4",
            "first": "ca-on/on428_s2_spouse_taxable_income_line_5_input",
            "second": "ca-on/on428_s2_spouse_tax_line_5_input",
        },
        "blank": {"first": "compute", "second": "compute"},
        "produces": {"output": "ca-on/on428_s2_transferable_amounts_checked_line_4"},
    }
