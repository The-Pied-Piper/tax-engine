"""NU428 (2025) line 64, line 62 minus line 63, not below 0, real parts.

Form text (Form NU428, CRA 5014-c-25e.txt): "Line 64: Line 62 minus line 63 (if negative, enter "0")
=". Line 63 is an optional input a salary-only filer leaves blank, read as 0, so line 64 is line 62:
0.00 / 346.29 / 2,266.51 / 13,651.70 at $20,000 / $30,000 / $70,000 / $200,000. With a line 63 of
46.29 at $30,000 the line is 300.00; with 346.29 or 1,000.00 it floors at 0.00. The form prints no
title for the line, so the step is untitled.

The test builds the engine over the real federal parts, the real credit lines, the real lines 1 to 8
and the real parts of lines 53 to 64 through the shared `take_home_service` fixture.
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
from tax_engine.jurisdictions.ca_nu.catalog import NU428_TAX_LINE_64
from tests.jurisdictions.ca_nu.conftest import TakeHomeService
from tests.jurisdictions.ca_nu.support import nunavut_kinds
from tests.jurisdictions.ca_nu.tax_support import (
    CHAIN_64,
    HEADER,
    compute,
    form,
    value,
)
from tests.kinds import non_negative

D = Decimal
NU_PARTS = Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025"
PART_NAME = "nu428_line_64.yaml"
PARTS = CHAIN_64
OUTPUT = "ca-nu/nu428_tax_line_64"
CASES = [
    ("20000", {}, {"ca-nu/nu428_tax_line_64": "0.00"}),
    ("30000", {}, {"ca-nu/nu428_tax_line_64": "346.29"}),
    ("70000", {}, {"ca-nu/nu428_tax_line_64": "2266.51"}),
    ("200000", {}, {"ca-nu/nu428_tax_line_64": "13651.70"}),
    (
        "30000",
        {"ca-nu/nu428_territorial_foreign_tax_credit_line_63": "46.29"},
        {"ca-nu/nu428_tax_line_64": "300.00"},
    ),
    (
        "30000",
        {"ca-nu/nu428_territorial_foreign_tax_credit_line_63": "346.29"},
        {"ca-nu/nu428_tax_line_64": "0.00"},
    ),
    (
        "30000",
        {"ca-nu/nu428_territorial_foreign_tax_credit_line_63": "1000"},
        {"ca-nu/nu428_tax_line_64": "0.00"},
    ),
    (
        "70000",
        {"ca-nu/nu428_territorial_foreign_tax_credit_line_63": "66.51"},
        {"ca-nu/nu428_tax_line_64": "2200.00"},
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
    kinds = nunavut_kinds()

    (line,) = [
        t
        for t in sheet.trace
        if isinstance(t, SubtractedNotBelowZeroLine) and t.output is kinds.kind(OUTPUT)
    ]
    assert line.minuend.identifier == "ca-nu/nu428_tax_line_62"
    assert line.minuend_amount == D("346.29")
    assert line.subtrahend.identifier == "ca-nu/nu428_territorial_foreign_tax_credit_line_63"
    assert line.subtrahend_amount == D("0")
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
            "reference": "64",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nu/cent_rounding"},
            "consumes": {
                "amount": "ca-nu/nu428_tax_line_62",
                "less": "ca-nu/nu428_territorial_foreign_tax_credit_line_63",
            },
            "blank": {"less": "0"},
            "produces": {"output": "ca-nu/nu428_tax_line_64"},
        }
    ]


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = nunavut_kinds().kind(OUTPUT)

    assert kind is NU428_TAX_LINE_64
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
