"""NU428 (2025) line 58, the minimum tax carryover times 45%, real parts.

Form text (Form NU428, CRA 5014-c-25e.txt): "Nunavut minimum tax carryover: / Line 58 and line
61540: Amount from line 40427 of your return multiplied by 45% =". The amount is the T1's line
40427, which the T1 owns as an optional input; a salary-only caller leaves it out, so line 58
is 0.00. Line 58 is one calculation: 45% of the amount, a printed rate held in the
`ca-nu/minimum_tax_carryover_rate` dataset, rounded half-up to the cent: 1,000.00 gives 450.00,
100.00 gives 45.00 and 10.10 gives 4.545, which is 4.55."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nu
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_nu.catalog import (
    NU428_MINIMUM_TAX_CARRYOVER_AMOUNT_LINE_58,
    NU428_MINIMUM_TAX_CARRYOVER_LINE_58,
)
from tests.jurisdictions.ca_nu.conftest import TakeHomeService
from tests.jurisdictions.ca_nu.support import nunavut_kinds
from tests.jurisdictions.ca_nu.tax_support import CHAIN_58, HEADER, compute, form, value
from tests.kinds import non_negative

D = Decimal
NU_PARTS = Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025"
PARTS = CHAIN_58
PART_NAME = "nu428_line_58.yaml"
OUTPUTS = [
    "ca-nu/nu428_tax_line_55",
    "ca-nu/nu428_non_refundable_credits_line_56",
    "ca-nu/nu428_minimum_tax_carryover_line_58",
]
CASES: list[tuple[str, dict[str, str], dict[str, str]]] = [
    (
        "20000",
        {},
        {
            "ca-nu/nu428_minimum_tax_carryover_amount_line_58": "0.00",
            "ca-nu/nu428_minimum_tax_carryover_line_58": "0.00",
        },
    ),
    ("70000", {}, {"ca-nu/nu428_minimum_tax_carryover_line_58": "0.00"}),
    (
        "30000",
        {"ca/minimum_tax_carryover": "1000.00"},
        {
            "ca-nu/nu428_minimum_tax_carryover_amount_line_58": "1000.00",
            "ca-nu/nu428_minimum_tax_carryover_line_58": "450.00",
        },
    ),
    (
        "30000",
        {"ca/minimum_tax_carryover": "100.00"},
        {"ca-nu/nu428_minimum_tax_carryover_line_58": "45.00"},
    ),
    (
        "30000",
        {"ca/minimum_tax_carryover": "10.10"},
        {"ca-nu/nu428_minimum_tax_carryover_line_58": "4.55"},
    ),
]
KINDS: list[tuple[str, AmountKind]] = [
    (
        "ca-nu/nu428_minimum_tax_carryover_amount_line_58",
        NU428_MINIMUM_TAX_CARRYOVER_AMOUNT_LINE_58,
    ),
    ("ca-nu/nu428_minimum_tax_carryover_line_58", NU428_MINIMUM_TAX_CARRYOVER_LINE_58),
]


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(*OUTPUTS), *PARTS)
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


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NU_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nu/nu428"}
    return part


def test_the_part_is_the_step_the_form_prints() -> None:
    assert _part()["capabilities"] == [
        {
            "name": "core/record_total",
            "title": "Amount from line 40427 of your return",
            "reference": "58 box A",
            "unit": "ca/cad",
            "consumes": {
                "records": "ca/t1_lines_copied_by_provinces.minimum_tax_carryover_line_40427"
            },
            "produces": {"output": "ca-nu/nu428_minimum_tax_carryover_amount_line_58"},
        },
        {
            "name": "core/apply_rate",
            "title": "Nunavut minimum tax carryover",
            "reference": "58",
            "unit": "ca/cad",
            "params": {"rate": "ca-nu/minimum_tax_carryover_rate"},
            "consumes": {"base": "ca-nu/nu428_minimum_tax_carryover_amount_line_58"},
            "produces": {"output": "ca-nu/nu428_minimum_tax_carryover_line_58"},
        },
    ]


@pytest.mark.parametrize(("identifier", "constant"), KINDS)
def test_each_kind_is_a_registered_non_negative_decimal_amount_kind(
    identifier: str, constant: AmountKind
) -> None:
    kind = nunavut_kinds().kind(identifier)

    assert kind is constant
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
