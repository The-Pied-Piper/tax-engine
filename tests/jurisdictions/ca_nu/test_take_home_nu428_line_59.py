"""NU428 (2025) line 59, line 56 plus lines 57 and 58, real parts.

Form text (Form NU428, CRA 5014-c-25e.txt): "Line 59: Add lines 56 to 58. =". Line 56 is line 52
read across the forms. Lines 57 and 58 are optional inputs a salary-only filer leaves blank, read as
0, so line 59 is line 56 (line 52): 816.75 at $20,000, 843.11 at $30,000, 945.73 at $70,000 and
948.30 at $200,000. With a line 57 of 50.25 and a line 58 of 30.10 at $20,000 the sum is 897.10. The
form prints no title for the line, so the step is untitled.

The test builds the engine over the real federal parts, the real credit lines, the real lines 1 to 8
and the real parts of lines 53 to 59 through the shared `take_home_service` fixture.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nu
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.trace import SumLine
from tax_engine.jurisdictions.ca_nu.catalog import NU428_CREDITS_TOTAL_LINE_59
from tests.jurisdictions.ca_nu.conftest import TakeHomeService
from tests.jurisdictions.ca_nu.support import nunavut_kinds
from tests.jurisdictions.ca_nu.tax_support import (
    CHAIN_59,
    HEADER,
    compute,
    form,
    value,
)
from tests.kinds import non_negative

D = Decimal
NU_PARTS = Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025"
PART_NAME = "nu428_line_59.yaml"
PARTS = CHAIN_59
OUTPUT = "ca-nu/nu428_credits_total_line_59"
EXTRA_EXPORTS = ("ca-nu/nu428_tax_line_55",)
CASES = [
    ("20000", {}, {"ca-nu/nu428_credits_total_line_59": "816.75"}),
    ("30000", {}, {"ca-nu/nu428_credits_total_line_59": "843.11"}),
    ("70000", {}, {"ca-nu/nu428_credits_total_line_59": "945.73"}),
    ("200000", {}, {"ca-nu/nu428_credits_total_line_59": "948.30"}),
    (
        "20000",
        {
            "ca-nu/nu428_dividend_tax_credit_line_57": "50.25",
            "ca-nu/nu428_minimum_tax_carryover_line_58": "30.10",
        },
        {"ca-nu/nu428_credits_total_line_59": "897.10"},
    ),
    (
        "20000",
        {"ca-nu/nu428_dividend_tax_credit_line_57": "50.25"},
        {"ca-nu/nu428_credits_total_line_59": "867.00"},
    ),
    (
        "20000",
        {"ca-nu/nu428_minimum_tax_carryover_line_58": "30.10"},
        {"ca-nu/nu428_credits_total_line_59": "846.85"},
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
    kinds = nunavut_kinds()

    (line,) = [t for t in sheet.trace if isinstance(t, SumLine) and t.output is kinds.kind(OUTPUT)]
    assert [(kind.identifier, amount) for kind, amount in line.parts] == [
        ("ca-nu/nu428_non_refundable_credits_line_56", D("843.11")),
        ("ca-nu/nu428_dividend_tax_credit_line_57", D("0")),
        ("ca-nu/nu428_minimum_tax_carryover_line_58", D("0")),
    ]
    assert line.total == D("843.11")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NU_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nu/nu428"}
    return part


def test_the_part_is_the_step_the_form_prints() -> None:
    assert _part()["capabilities"] == [
        {
            "name": "core/sum",
            "reference": "59",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nu/cent_rounding"},
            "consumes": {
                "parts": [
                    "ca-nu/nu428_non_refundable_credits_line_56",
                    "ca-nu/nu428_dividend_tax_credit_line_57",
                    "ca-nu/nu428_minimum_tax_carryover_line_58",
                ]
            },
            "blank": {
                "ca-nu/nu428_dividend_tax_credit_line_57": "0",
                "ca-nu/nu428_minimum_tax_carryover_line_58": "0",
            },
            "produces": {"output": "ca-nu/nu428_credits_total_line_59"},
        }
    ]


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = nunavut_kinds().kind(OUTPUT)

    assert kind is NU428_CREDITS_TOTAL_LINE_59
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
