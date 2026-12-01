"""NU428 (2025) line 60, line 55 minus line 59, not below 0, real parts.

Form text (Form NU428, CRA 5014-c-25e.txt): "Line 60: Line 55 minus line 59 (if negative, enter "0")
=". Line 55 is 793.40 / 1,189.40 / 3,212.24 / 14,600.00 and line 59 is 816.75 / 843.11 / 945.73 /
948.30 at $20,000 / $30,000 / $70,000 / $200,000, so line 60 is 0.00 / 346.29 / 2,266.51 /
13,651.70. At $20,000 the credits exceed the tax, so the line floors at 0. At $30,000 a line 57 of
346.29 makes line 59 exactly line 55 (1,189.40), so line 60 is 0.00; 346.28 leaves 0.01 and 346.30
floors at 0.00. The form prints no title for the line, so the step is untitled.

The test builds the engine over the real federal parts, the real credit lines, the real lines 1 to 8
and the real parts of lines 53 to 60 through the shared `take_home_service` fixture.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nu
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.trace import SubtractedNotBelowZeroLine
from tax_engine.jurisdictions.ca_nu.catalog import NU428_TAX_LINE_60
from tests.jurisdictions.ca_nu.conftest import TakeHomeService
from tests.jurisdictions.ca_nu.support import nunavut_kinds
from tests.jurisdictions.ca_nu.tax_support import (
    CHAIN_60,
    HEADER,
    compute,
    form,
    value,
)
from tests.kinds import non_negative

D = Decimal
NU_PARTS = Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025"
PART_NAME = "nu428_line_60.yaml"
PARTS = CHAIN_60
OUTPUT = "ca-nu/nu428_tax_line_60"
CASES = [
    ("20000", {}, {"ca-nu/nu428_tax_line_60": "0.00"}),
    ("30000", {}, {"ca-nu/nu428_tax_line_60": "346.29"}),
    ("70000", {}, {"ca-nu/nu428_tax_line_60": "2266.51"}),
    ("200000", {}, {"ca-nu/nu428_tax_line_60": "13651.70"}),
    (
        "30000",
        {"ca-nu/nu428_dividend_tax_credit_line_57": "346.28"},
        {"ca-nu/nu428_tax_line_60": "0.01"},
    ),
    (
        "30000",
        {"ca-nu/nu428_dividend_tax_credit_line_57": "346.29"},
        {"ca-nu/nu428_tax_line_60": "0.00"},
    ),
    (
        "30000",
        {"ca-nu/nu428_dividend_tax_credit_line_57": "346.30"},
        {"ca-nu/nu428_tax_line_60": "0.00"},
    ),
    (
        "30000",
        {"ca-nu/nu428_minimum_tax_carryover_line_58": "100"},
        {"ca-nu/nu428_tax_line_60": "246.29"},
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
    kinds = nunavut_kinds()

    (line,) = [
        t
        for t in sheet.trace
        if isinstance(t, SubtractedNotBelowZeroLine) and t.output is kinds.kind(OUTPUT)
    ]
    assert line.minuend.identifier == "ca-nu/nu428_tax_line_55"
    assert line.minuend_amount == D("1189.40")
    assert line.subtrahend.identifier == "ca-nu/nu428_credits_total_line_59"
    assert line.subtrahend_amount == D("843.11")
    assert line.result == D("346.29")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NU_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nu/nu428"}
    return part


def test_the_part_is_the_step_the_form_prints() -> None:
    assert _part()["capabilities"] == [
        {
            "name": "core/subtract_not_below_zero",
            "reference": "60",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nu/cent_rounding"},
            "consumes": {
                "amount": "ca-nu/nu428_tax_line_55",
                "less": "ca-nu/nu428_credits_total_line_59",
            },
            "produces": {"output": "ca-nu/nu428_tax_line_60"},
        }
    ]


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = nunavut_kinds().kind(OUTPUT)

    assert kind is NU428_TAX_LINE_60
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
