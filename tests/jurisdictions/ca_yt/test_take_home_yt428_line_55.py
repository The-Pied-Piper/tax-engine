"""YT428 (2025) line 55, the minimum tax carryover times 44.14%, real parts.

Form text (Form YT428, CRA 5011-c-25e.txt): "Yukon minimum tax carryover: / Line 55: Amount from
line 40427 of your return multiplied by 44.14% =". The amount is the T1's line 40427, which the T1
owns as an optional input; a salary-only caller leaves it out, so line 55 is 0.00. Line 55 is one
calculation: 44.14% of the amount, a printed rate held in the `ca-yt/minimum_tax_carryover_rate`
dataset, rounded half-up to the cent: 1,000.00 gives 441.40, 100.00 gives 44.14 and 10.10 gives
4.45814, which is 4.46."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_yt
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_yt.catalog import (
    YT428_MINIMUM_TAX_CARRYOVER_AMOUNT_LINE_55,
    YT428_MINIMUM_TAX_CARRYOVER_LINE_55,
)
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.credits_support import S2
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.jurisdictions.ca_yt.tax_support import CHAIN_55, HEADER, compute, form, value
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
PARTS = CHAIN_55
PART_NAME = "yt428_line_55.yaml"
OUTPUTS = [
    "ca-yt/yt428_tax_line_52",
    "ca-yt/yt428_non_refundable_credits_line_53",
    "ca-yt/yt428_minimum_tax_carryover_line_55",
]
CASES: list[tuple[str, dict[str, str], dict[str, str]]] = [
    (
        "20000",
        {},
        {
            "ca-yt/yt428_minimum_tax_carryover_amount_line_55": "0.00",
            "ca-yt/yt428_minimum_tax_carryover_line_55": "0.00",
        },
    ),
    ("70000", {}, {"ca-yt/yt428_minimum_tax_carryover_line_55": "0.00"}),
    (
        "30000",
        {"ca/minimum_tax_carryover": "1000.00"},
        {
            "ca-yt/yt428_minimum_tax_carryover_amount_line_55": "1000.00",
            "ca-yt/yt428_minimum_tax_carryover_line_55": "441.40",
        },
    ),
    (
        "30000",
        {"ca/minimum_tax_carryover": "100.00"},
        {"ca-yt/yt428_minimum_tax_carryover_line_55": "44.14"},
    ),
    (
        "30000",
        {"ca/minimum_tax_carryover": "10.10"},
        {"ca-yt/yt428_minimum_tax_carryover_line_55": "4.46"},
    ),
]
KINDS: list[tuple[str, AmountKind]] = [
    (
        "ca-yt/yt428_minimum_tax_carryover_amount_line_55",
        YT428_MINIMUM_TAX_CARRYOVER_AMOUNT_LINE_55,
    ),
    ("ca-yt/yt428_minimum_tax_carryover_line_55", YT428_MINIMUM_TAX_CARRYOVER_LINE_55),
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
            "title": "Amount from line 40427 of your return",
            "reference": "55 box A",
            "unit": "ca/cad",
            "consumes": {
                "records": "ca/t1_lines_copied_by_provinces.minimum_tax_carryover_line_40427"
            },
            "produces": {"output": "ca-yt/yt428_minimum_tax_carryover_amount_line_55"},
        },
        {
            "name": "core/apply_rate",
            "title": "Yukon minimum tax carryover",
            "reference": "55",
            "unit": "ca/cad",
            "params": {"rate": "ca-yt/minimum_tax_carryover_rate"},
            "consumes": {"base": "ca-yt/yt428_minimum_tax_carryover_amount_line_55"},
            "produces": {"output": "ca-yt/yt428_minimum_tax_carryover_line_55"},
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
