"""YT428 (2025) line 58, the Form T691 amount times 43.9%, real parts.

Form text (Form YT428, CRA 5011-c-25e.txt): "Yukon additional tax for minimum tax purposes: / Line
58: Amount from line 14 of Part 7 of Form T691 multiplied by 43.9% =". The amount is the T691's
Part 7 line 14, which the T691 form computes from its own optional inputs; a salary-only caller
leaves them out, so line 58 is 0.00. Line 58 is one calculation: 43.9% of the amount, a printed
rate held in the `ca-yt/additional_minimum_tax_rate` dataset, rounded half-up to the cent:
1,000.00 gives 439.00, 5,000.00 gives 2,195.00 and 333.33 gives 146.3319, which is 146.33."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_yt
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_yt.catalog import (
    YT428_ADDITIONAL_TAX_MINIMUM_TAX_LINE_58,
    YT428_T691_AMOUNT_LINE_58,
)
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.credits_support import S2
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.jurisdictions.ca_yt.tax_support import CHAIN_58, HEADER, compute, form, value
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
PARTS = CHAIN_58
PART_NAME = "yt428_line_58.yaml"
OUTPUTS = ["ca-yt/yt428_tax_line_57", "ca-yt/yt428_additional_tax_minimum_tax_line_58"]
CASES: list[tuple[str, dict[str, str], dict[str, str]]] = [
    (
        "20000",
        {},
        {
            "ca-yt/yt428_t691_amount_line_58": "0.00",
            "ca-yt/yt428_additional_tax_minimum_tax_line_58": "0.00",
        },
    ),
    ("70000", {}, {"ca-yt/yt428_additional_tax_minimum_tax_line_58": "0.00"}),
    (
        "30000",
        {"ca/t691_minimum_amount": "1000.00"},
        {
            "ca-yt/yt428_t691_amount_line_58": "1000.00",
            "ca-yt/yt428_additional_tax_minimum_tax_line_58": "439.00",
        },
    ),
    (
        "30000",
        {"ca/t691_minimum_amount": "5000.00"},
        {"ca-yt/yt428_additional_tax_minimum_tax_line_58": "2195.00"},
    ),
    (
        "30000",
        {"ca/t691_minimum_amount": "333.33"},
        {"ca-yt/yt428_additional_tax_minimum_tax_line_58": "146.33"},
    ),
]
KINDS: list[tuple[str, AmountKind]] = [
    ("ca-yt/yt428_t691_amount_line_58", YT428_T691_AMOUNT_LINE_58),
    ("ca-yt/yt428_additional_tax_minimum_tax_line_58", YT428_ADDITIONAL_TAX_MINIMUM_TAX_LINE_58),
]


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(*OUTPUTS), *PARTS, other_forms=(S2,))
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
    part = yaml.safe_load((YT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-yt/yt428"}
    return part


def test_the_part_is_the_step_the_form_prints() -> None:
    assert _part()["capabilities"] == [
        {
            "name": "core/record_total",
            "title": "Amount from line 14 of Part 7 of Form T691",
            "reference": "58 box A",
            "unit": "ca/cad",
            "consumes": {
                "records": "ca/t691.t691_additional_taxes_for_minimum_tax_carryover_line_14"
            },
            "produces": {"output": "ca-yt/yt428_t691_amount_line_58"},
        },
        {
            "name": "core/apply_rate",
            "title": "Yukon additional tax for minimum tax purposes",
            "reference": "58",
            "unit": "ca/cad",
            "params": {"rate": "ca-yt/additional_minimum_tax_rate"},
            "consumes": {"base": "ca-yt/yt428_t691_amount_line_58"},
            "produces": {"output": "ca-yt/yt428_additional_tax_minimum_tax_line_58"},
        },
    ]


@pytest.mark.parametrize(("identifier", "constant"), KINDS)
def test_each_kind_is_a_registered_non_negative_decimal_amount_kind(
    identifier: str, constant: AmountKind
) -> None:
    kind = yukon_kinds().kind(identifier)

    assert kind is constant
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
