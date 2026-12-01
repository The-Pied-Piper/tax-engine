"""YT428 (2025) line 62, line 60 minus line 61, not below 0, real parts.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 60: Amount from line 59 of the previous page"
and "Line 62: Line 60 minus line 61 (if negative, enter "0") =". Line 60 is a copy of line 59 and
has no step, so the subtraction reads line 59. Line 61 is an optional claim a salary-only filer
leaves blank, read as 0, so line 62 is line 59: 0.00 / 280.59 / 2,619.67 at $20,000 / $30,000 /
$70,000. With a line 61 of 100.00 at $30,000 it is 180.59; with 500.00 it floors at 0.00; at
$70,000 with 1,000.00 it is 1,619.67; with a T691 amount of 1,000.00 and a line 61 of 100.00 at
$30,000 it is 619.59. The form prints no title for the line."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_yt
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.trace import SubtractedNotBelowZeroLine
from tax_engine.jurisdictions.ca_yt.catalog import YT428_TAX_LINE_62
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.jurisdictions.ca_yt.tax_support import CHAIN_62, HEADER, compute, form, value
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
PART_NAME = "yt428_line_62.yaml"
OUTPUTS = ["ca-yt/yt428_tax_line_62"]
CASES: list[tuple[str, dict[str, str], dict[str, str]]] = [
    ("20000", {}, {"ca-yt/yt428_tax_line_62": "0.00"}),
    ("30000", {}, {"ca-yt/yt428_tax_line_62": "280.59"}),
    ("70000", {}, {"ca-yt/yt428_tax_line_62": "2619.67"}),
    (
        "30000",
        {"ca-yt/yt428_territorial_foreign_tax_credit_line_61": "100.00"},
        {"ca-yt/yt428_tax_line_62": "180.59"},
    ),
    (
        "30000",
        {"ca-yt/yt428_territorial_foreign_tax_credit_line_61": "500.00"},
        {"ca-yt/yt428_tax_line_62": "0.00"},
    ),
    (
        "70000",
        {"ca-yt/yt428_territorial_foreign_tax_credit_line_61": "1000.00"},
        {"ca-yt/yt428_tax_line_62": "1619.67"},
    ),
    (
        "30000",
        {
            "ca/t691_minimum_amount": "1000.00",
            "ca-yt/yt428_territorial_foreign_tax_credit_line_61": "100.00",
        },
        {"ca-yt/yt428_tax_line_62": "619.59"},
    ),
]
KINDS: list[tuple[str, AmountKind]] = [
    ("ca-yt/yt428_tax_line_62", YT428_TAX_LINE_62),
]


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(*OUTPUTS), *CHAIN_62)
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


def test_the_trace_is_one_floored_subtraction(take_home_service: TakeHomeService) -> None:
    sheet = _sheet(take_home_service, "30000")
    kinds = yukon_kinds()

    (line,) = [
        t
        for t in sheet.trace
        if isinstance(t, SubtractedNotBelowZeroLine)
        and t.output is kinds.kind("ca-yt/yt428_tax_line_62")
    ]
    assert line.minuend.identifier == "ca-yt/yt428_tax_line_59"
    assert line.minuend_amount == D("280.59")
    assert line.subtrahend.identifier == "ca-yt/yt428_territorial_foreign_tax_credit_line_61"
    assert line.subtrahend_amount == D("0")
    assert line.result == D("280.59")


def test_the_part_is_what_the_form_prints() -> None:
    part = yaml.safe_load((YT_PARTS / PART_NAME).read_text(encoding="utf-8"))

    assert part == {
        "form": {"name": "ca-yt/yt428"},
        "capabilities": [
            {
                "name": "core/subtract_not_below_zero",
                "reference": "62",
                "unit": "ca/cad",
                "params": {"rounding": "ca-yt/cent_rounding"},
                "consumes": {
                    "amount": "ca-yt/yt428_tax_line_59",
                    "less": "ca-yt/yt428_territorial_foreign_tax_credit_line_61",
                },
                "blank": {"less": "0"},
                "produces": {"output": "ca-yt/yt428_tax_line_62"},
            }
        ],
    }


@pytest.mark.parametrize(("identifier", "constant"), KINDS)
def test_each_kind_is_a_registered_non_negative_decimal_amount_kind(
    identifier: str, constant: AmountKind
) -> None:
    kind = yukon_kinds().kind(identifier)

    assert kind is constant
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
