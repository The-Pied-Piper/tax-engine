"""NT428 (2025) line 63, line 61 minus line 62, not below 0, real parts.

Form text (Form NT428, CRA 5012-c-25e.txt): "Line 63: Line 61 minus line 62 (if negative, enter "0")
=". Line 62 is an optional input a salary-only filer leaves blank, read as 0, so line 63 is line 61:
50.05 / 595.27 / 3,249.33 / 18,364.45 at $20,000 / $30,000 / $70,000 / $200,000. With a line 62 of
45.27 at $30,000 the line is 550.00; with 50.05 at $20,000, 595.27 at $30,000 or 1,000.00 it floors
at 0.00. The form prints no title for the line, so the step is untitled.

The test builds the engine over the real federal parts, the real credit lines, the real lines 1 to 8
and the real parts of lines 53 to 63 through the shared `take_home_service` fixture.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nt
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.trace import SubtractedNotBelowZeroLine
from tax_engine.jurisdictions.ca_nt.catalog import NT428_TAX_LINE_63
from tests.jurisdictions.ca_nt.conftest import TakeHomeService
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds
from tests.jurisdictions.ca_nt.tax_support import (
    CHAIN_63,
    HEADER,
    compute,
    form,
    value,
)
from tests.kinds import non_negative

D = Decimal
NT_PARTS = Path(tax_engine.jurisdictions.ca_nt.__file__).parent / "manifests" / "2025"
PART_NAME = "nt428_line_63.yaml"
PARTS = CHAIN_63
OUTPUT = "ca-nt/nt428_tax_line_63"
CASES = [
    ("20000", {}, {"ca-nt/nt428_tax_line_63": "50.05"}),
    ("30000", {}, {"ca-nt/nt428_tax_line_63": "595.27"}),
    ("70000", {}, {"ca-nt/nt428_tax_line_63": "3249.33"}),
    ("200000", {}, {"ca-nt/nt428_tax_line_63": "18364.45"}),
    (
        "30000",
        {"ca-nt/nt428_territorial_foreign_tax_credit_line_62": "45.27"},
        {"ca-nt/nt428_tax_line_63": "550.00"},
    ),
    (
        "20000",
        {"ca-nt/nt428_territorial_foreign_tax_credit_line_62": "50.05"},
        {"ca-nt/nt428_tax_line_63": "0.00"},
    ),
    (
        "30000",
        {"ca-nt/nt428_territorial_foreign_tax_credit_line_62": "595.27"},
        {"ca-nt/nt428_tax_line_63": "0.00"},
    ),
    (
        "30000",
        {"ca-nt/nt428_territorial_foreign_tax_credit_line_62": "1000"},
        {"ca-nt/nt428_tax_line_63": "0.00"},
    ),
    (
        "70000",
        {"ca-nt/nt428_territorial_foreign_tax_credit_line_62": "49.33"},
        {"ca-nt/nt428_tax_line_63": "3200.00"},
    ),
]


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(OUTPUT), *PARTS)
    return compute(service, salary, given)


@pytest.mark.parametrize(("salary", "given", "expected"), CASES)
def test_the_line_figures(
    take_home_service: TakeHomeService,
    salary: str,
    given: dict[str, str],
    expected: dict[str, str],
) -> None:
    sheet = _sheet(take_home_service, salary, given)

    for identifier, amount in expected.items():
        assert value(sheet, identifier) == D(amount)


def test_the_trace_is_one_floored_subtraction_with_the_blank_line_read_as_0(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "30000")
    kinds = northwest_territories_kinds()

    (line,) = [
        t
        for t in sheet.trace
        if isinstance(t, SubtractedNotBelowZeroLine) and t.output is kinds.kind(OUTPUT)
    ]
    assert line.minuend.identifier == "ca-nt/nt428_tax_line_61"
    assert line.minuend_amount == D("595.27")
    assert line.subtrahend.identifier == "ca-nt/nt428_territorial_foreign_tax_credit_line_62"
    assert line.subtrahend_amount == D("0")
    assert line.result == D("595.27")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nt/nt428"}
    return part


def test_the_part_is_the_step_the_form_prints() -> None:
    assert _part()["capabilities"] == [
        {
            "name": "core/subtract_not_below_zero",
            "reference": "63",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nt/cent_rounding"},
            "consumes": {
                "amount": "ca-nt/nt428_tax_line_61",
                "less": "ca-nt/nt428_territorial_foreign_tax_credit_line_62",
            },
            "blank": {"less": "0"},
            "produces": {"output": "ca-nt/nt428_tax_line_63"},
        }
    ]


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = northwest_territories_kinds().kind(OUTPUT)

    assert kind is NT428_TAX_LINE_63
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
