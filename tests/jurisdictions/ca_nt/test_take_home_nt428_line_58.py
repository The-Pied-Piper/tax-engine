"""NT428 (2025) line 58, lines 55 to 57 added, real parts.

Form text (Form NT428, CRA 5012-c-25e.txt): "Line 58: Add lines 55 to 57. =". Line 55 is line 51
read across the forms. Lines 56 and 57 are optional inputs a salary-only filer leaves blank, read as
0, so line 58 is line 55 (line 51): 1,120.22 at $20,000, 1,159.10 at $30,000, 1,310.46 at $70,000
and 1,314.26 at $200,000. With a line 56 of 50.25 and a line 57 of 30.10 at $20,000 the sum is
1,200.57. The form prints no title for the line, so the step is untitled.

The test builds the engine over the real federal parts, the real credit lines, the real lines 1 to 8
and the real parts of lines 53 to 58 through the shared `take_home_service` fixture.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nt
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.trace import SumLine
from tax_engine.jurisdictions.ca_nt.catalog import NT428_CREDITS_TOTAL_LINE_58
from tests.jurisdictions.ca_nt.conftest import TakeHomeService
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds
from tests.jurisdictions.ca_nt.tax_support import (
    CHAIN_58,
    HEADER,
    compute,
    form,
    value,
)
from tests.kinds import non_negative

D = Decimal
NT_PARTS = Path(tax_engine.jurisdictions.ca_nt.__file__).parent / "manifests" / "2025"
PART_NAME = "nt428_line_58.yaml"
PARTS = CHAIN_58
OUTPUT = "ca-nt/nt428_credits_total_line_58"
EXTRA_EXPORTS = ("ca-nt/nt428_tax_line_54",)
CASES = [
    ("20000", {}, {"ca-nt/nt428_credits_total_line_58": "1120.22"}),
    ("30000", {}, {"ca-nt/nt428_credits_total_line_58": "1159.10"}),
    ("70000", {}, {"ca-nt/nt428_credits_total_line_58": "1310.46"}),
    ("200000", {}, {"ca-nt/nt428_credits_total_line_58": "1314.26"}),
    (
        "20000",
        {
            "ca-nt/nt428_dividend_tax_credit_line_56": "50.25",
            "ca-nt/nt428_minimum_tax_carryover_line_57": "30.10",
        },
        {"ca-nt/nt428_credits_total_line_58": "1200.57"},
    ),
    (
        "20000",
        {"ca-nt/nt428_dividend_tax_credit_line_56": "50.25"},
        {"ca-nt/nt428_credits_total_line_58": "1170.47"},
    ),
    (
        "20000",
        {"ca-nt/nt428_minimum_tax_carryover_line_57": "30.10"},
        {"ca-nt/nt428_credits_total_line_58": "1150.32"},
    ),
]


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(OUTPUT, *EXTRA_EXPORTS), *PARTS)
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


def test_the_trace_is_one_sum_with_the_blank_parts_read_as_0(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "30000")
    kinds = northwest_territories_kinds()

    (line,) = [t for t in sheet.trace if isinstance(t, SumLine) and t.output is kinds.kind(OUTPUT)]
    assert [(kind.identifier, amount) for kind, amount in line.parts] == [
        ("ca-nt/nt428_non_refundable_credits_line_55", D("1159.10")),
        ("ca-nt/nt428_dividend_tax_credit_line_56", D("0")),
        ("ca-nt/nt428_minimum_tax_carryover_line_57", D("0")),
    ]
    assert line.total == D("1159.10")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nt/nt428"}
    return part


def test_the_part_is_the_step_the_form_prints() -> None:
    assert _part()["capabilities"] == [
        {
            "name": "core/sum",
            "reference": "58",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nt/cent_rounding"},
            "consumes": {
                "parts": [
                    "ca-nt/nt428_non_refundable_credits_line_55",
                    "ca-nt/nt428_dividend_tax_credit_line_56",
                    "ca-nt/nt428_minimum_tax_carryover_line_57",
                ]
            },
            "blank": {
                "ca-nt/nt428_dividend_tax_credit_line_56": "0",
                "ca-nt/nt428_minimum_tax_carryover_line_57": "0",
            },
            "produces": {"output": "ca-nt/nt428_credits_total_line_58"},
        }
    ]


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = northwest_territories_kinds().kind(OUTPUT)

    assert kind is NT428_CREDITS_TOTAL_LINE_58
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
