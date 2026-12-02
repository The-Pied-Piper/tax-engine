"""NU428 (2025) line 61, the Form T691 amount times 45%, real parts.

Form text (Form NU428, CRA 5014-c-25e.txt): "Nunavut additional tax for minimum tax purposes: /
Line 61: Amount from line 14 of Part 7 of Form T691 multiplied by 45% =". The amount is the T691's
Part 7 line 14, which the T691 form computes from its own optional inputs; a salary-only caller
leaves them out, so line 61 is 0.00. Line 61 is one calculation: 45% of the amount, a printed
rate held in the `ca-nu/additional_minimum_tax_rate` dataset, rounded half-up to the cent:
1,000.00 gives 450.00, 5,000.00 gives 2,250.00 and 333.33 gives 149.9985, which is 150.00."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nu
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_nu.catalog import (
    NU428_ADDITIONAL_TAX_MINIMUM_TAX_LINE_61,
    NU428_T691_AMOUNT_LINE_61,
)
from tests.jurisdictions.ca_nu.conftest import TakeHomeService
from tests.jurisdictions.ca_nu.support import nunavut_kinds
from tests.jurisdictions.ca_nu.tax_support import CHAIN_61, HEADER, compute, form, value
from tests.kinds import non_negative

D = Decimal
NU_PARTS = Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025"
PARTS = CHAIN_61
PART_NAME = "nu428_line_61.yaml"
OUTPUTS = ["ca-nu/nu428_tax_line_60", "ca-nu/nu428_additional_tax_minimum_tax_line_61"]
CASES: list[tuple[str, dict[str, str], dict[str, str]]] = [
    (
        "20000",
        {},
        {
            "ca-nu/nu428_t691_amount_line_61": "0.00",
            "ca-nu/nu428_additional_tax_minimum_tax_line_61": "0.00",
        },
    ),
    ("70000", {}, {"ca-nu/nu428_additional_tax_minimum_tax_line_61": "0.00"}),
    (
        "30000",
        {"ca/t691_minimum_amount": "1000.00"},
        {
            "ca-nu/nu428_t691_amount_line_61": "1000.00",
            "ca-nu/nu428_additional_tax_minimum_tax_line_61": "450.00",
        },
    ),
    (
        "30000",
        {"ca/t691_minimum_amount": "5000.00"},
        {"ca-nu/nu428_additional_tax_minimum_tax_line_61": "2250.00"},
    ),
    (
        "30000",
        {"ca/t691_minimum_amount": "333.33"},
        {"ca-nu/nu428_additional_tax_minimum_tax_line_61": "150.00"},
    ),
]
KINDS: list[tuple[str, AmountKind]] = [
    ("ca-nu/nu428_t691_amount_line_61", NU428_T691_AMOUNT_LINE_61),
    ("ca-nu/nu428_additional_tax_minimum_tax_line_61", NU428_ADDITIONAL_TAX_MINIMUM_TAX_LINE_61),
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
            "title": "Amount from line 14 of Part 7 of Form T691",
            "reference": "61 box A",
            "unit": "ca/cad",
            "consumes": {
                "records": "ca/t691.t691_additional_taxes_for_minimum_tax_carryover_line_14"
            },
            "produces": {"output": "ca-nu/nu428_t691_amount_line_61"},
        },
        {
            "name": "core/apply_rate",
            "title": "Nunavut additional tax for minimum tax purposes",
            "reference": "61",
            "unit": "ca/cad",
            "params": {"rate": "ca-nu/additional_minimum_tax_rate"},
            "consumes": {"base": "ca-nu/nu428_t691_amount_line_61"},
            "produces": {"output": "ca-nu/nu428_additional_tax_minimum_tax_line_61"},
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
