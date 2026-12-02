"""NT428 (2025) line 59, line 54 minus line 58, not below 0, real parts.

Form text (Form NT428, CRA 5012-c-25e.txt): "Line 59: Line 54 minus line 58 (if negative, enter "0")
=". Line 54 is 1,170.27 / 1,754.37 / 4,559.79 / 19,678.71 and line 58 is 1,120.22 / 1,159.10 /
1,310.46 / 1,314.26 at $20,000 / $30,000 / $70,000 / $200,000, so line 59 is 50.05 / 595.27 /
3,249.33 / 18,364.45. At $30,000 a line 56 of 595.26 leaves 0.01, 595.27 makes line 58 exactly line
54 and 595.28 floors at 0.00. Born in 1950 the age amount raises line 58 above line 54 at $20,000
(1,180.00 less 1,586.92), so the line floors at 0.00, and at $30,000 and $70,000 it is 173.40 and
3,202.47. The form prints no title for the line, so the step is untitled.

The test builds the engine over the real federal parts, the real credit lines, the real lines 1 to 8
and the real parts of lines 53 to 59 through the shared `take_home_service` fixture.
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
from tax_engine.jurisdictions.ca_nt.catalog import NT428_TAX_LINE_59
from tests.jurisdictions.ca_nt.conftest import TakeHomeService
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds
from tests.jurisdictions.ca_nt.tax_support import (
    CHAIN_59,
    HEADER,
    compute,
    form,
    value,
)
from tests.kinds import non_negative

D = Decimal
NT_PARTS = Path(tax_engine.jurisdictions.ca_nt.__file__).parent / "manifests" / "2025"
PART_NAME = "nt428_line_59.yaml"
PARTS = CHAIN_59
OUTPUT = "ca-nt/nt428_tax_line_59"
CASES = [
    ("20000", {}, {"ca-nt/nt428_tax_line_59": "50.05"}),
    ("30000", {}, {"ca-nt/nt428_tax_line_59": "595.27"}),
    ("70000", {}, {"ca-nt/nt428_tax_line_59": "3249.33"}),
    ("200000", {}, {"ca-nt/nt428_tax_line_59": "18364.45"}),
    (
        "30000",
        {"ca-nt/nt428_dividend_tax_credit_line_56": "595.26"},
        {"ca-nt/nt428_tax_line_59": "0.01"},
    ),
    (
        "30000",
        {"ca-nt/nt428_dividend_tax_credit_line_56": "595.27"},
        {"ca-nt/nt428_tax_line_59": "0.00"},
    ),
    (
        "30000",
        {"ca-nt/nt428_dividend_tax_credit_line_56": "595.28"},
        {"ca-nt/nt428_tax_line_59": "0.00"},
    ),
    (
        "30000",
        {"ca-nt/nt428_minimum_tax_carryover_line_57": "100"},
        {"ca-nt/nt428_tax_line_59": "495.27"},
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


def test_the_trace_is_one_floored_subtraction(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "30000")
    kinds = northwest_territories_kinds()

    (line,) = [
        t
        for t in sheet.trace
        if isinstance(t, SubtractedNotBelowZeroLine) and t.output is kinds.kind(OUTPUT)
    ]
    assert line.minuend.identifier == "ca-nt/nt428_tax_line_54"
    assert line.minuend_amount == D("1754.37")
    assert line.subtrahend.identifier == "ca-nt/nt428_credits_total_line_58"
    assert line.subtrahend_amount == D("1159.10")
    assert line.result == D("595.27")


def test_born_in_1950_the_age_amount_makes_the_credits_exceed_the_tax_and_the_line_floors_at_0(
    take_home_service: TakeHomeService,
) -> None:
    service = take_home_service(
        HEADER, form(OUTPUT, "ca-nt/nt428_tax_line_54", "ca-nt/nt428_credits_total_line_58"), *PARTS
    )

    sheet = compute(service, "20000", None, 1950)

    assert value(sheet, "ca-nt/nt428_tax_line_54") == D("1180.00")
    assert value(sheet, "ca-nt/nt428_credits_total_line_58") == D("1586.92")
    assert value(sheet, OUTPUT) == D("0.00")


@pytest.mark.parametrize(("salary", "expected"), [("30000", "173.40"), ("70000", "3202.47")])
def test_born_in_1950_the_line_is_the_tax_less_the_larger_credits(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    service = take_home_service(HEADER, form(OUTPUT), *PARTS)

    assert value(compute(service, salary, None, 1950), OUTPUT) == D(expected)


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
            "reference": "59",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nt/cent_rounding"},
            "consumes": {
                "amount": "ca-nt/nt428_tax_line_54",
                "less": "ca-nt/nt428_credits_total_line_58",
            },
            "produces": {"output": "ca-nt/nt428_tax_line_59"},
        }
    ]


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = northwest_territories_kinds().kind(OUTPUT)

    assert kind is NT428_TAX_LINE_59
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
