"""YT428 (2025) line 67, the business investment tax credit: the lesser of lines 65 and 62, real
parts.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 66: Amount from line 62 above" and "Line 67:
Enter whichever is less: amount from line 65 or line 66. Business investment tax credit (maximum
$25,000)". Line 66 is a copy of line 62 and has no step, so the step reads line 62. The printed
$25,000 is the `ca-yt/business_investment_tax_credit_maximum` dataset, supplied by a first
`core/credit_amount` step with no title and no line number; the second step, `core/lesser_of`, is
line 67. With lines 63 and 64 blank the credit is 0.00 at every salary. With a line 63 of 100.00
it is 100.00 at $30,000 (line 62 is 280.59) and 0.00 at $20,000 (line 62 is 0.00); with 300.00 and
a line 64 of 50.00 at $30,000 it is line 62, 280.59. At $200,000 line 62 is 16,001.15, under the
maximum, which a salary-only run cannot reach; the dataset and core tests own the maximum."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_yt
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_yt.catalog import (
    YT428_BUSINESS_INVESTMENT_TAX_CREDIT_LINE_67,
    YT428_BUSINESS_INVESTMENT_TAX_CREDIT_MAXIMUM,
)
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.credits_support import S2
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.jurisdictions.ca_yt.tax_support import CHAIN_67, HEADER, compute, form, value
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
PART_NAME = "yt428_line_67.yaml"
PARTS = CHAIN_67
OUTPUT = "ca-yt/yt428_business_investment_tax_credit_line_67"
MAXIMUM = "ca-yt/yt428_business_investment_tax_credit_maximum"
L62 = "ca-yt/yt428_tax_line_62"
L65 = "ca-yt/yt428_business_investment_tax_credit_total_line_65"
L63 = "ca-yt/yt428_business_investment_tax_credit_line_63"
L64 = "ca-yt/yt428_unused_business_investment_tax_credit_line_64"
CASES: list[tuple[str, dict[str, str], str]] = [
    ("20000", {}, "0.00"),
    ("30000", {}, "0.00"),
    ("70000", {}, "0.00"),
    ("30000", {L63: "100.00"}, "100.00"),
    ("20000", {L63: "100.00"}, "0.00"),
    ("30000", {L63: "300.00", L64: "50.00"}, "280.59"),
    ("200000", {L63: "30000.00"}, "16001.15"),
]


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(OUTPUT), *PARTS, other_forms=(S2,))
    return compute(service, salary, given)


@pytest.mark.parametrize(("salary", "given", "expected"), CASES)
def test_the_line_figures(
    take_home_service: TakeHomeService,
    salary: str,
    given: dict[str, str],
    expected: str,
) -> None:
    assert value(_sheet(take_home_service, salary, given), OUTPUT) == D(expected)


def _part() -> dict[str, Any]:
    part = yaml.safe_load((YT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-yt/yt428"}
    return part


def test_the_part_is_a_credit_amount_step_then_a_lesser_of_step() -> None:
    maximum, line = _part()["capabilities"]

    assert maximum == {
        "name": "core/credit_amount",
        "title": "Business investment tax credit maximum",
        "unit": "ca/cad",
        "params": {"amount": "ca-yt/business_investment_tax_credit_maximum"},
        "produces": {"output": MAXIMUM},
    }
    assert line == {
        "name": "core/lesser_of",
        "title": "Business investment tax credit (maximum $25,000)",
        "reference": "67",
        "unit": "ca/cad",
        "consumes": {"amounts": [L65, L62, MAXIMUM]},
        "produces": {"output": OUTPUT},
    }


def test_the_kinds_are_registered_non_negative_decimal_amount_kinds() -> None:
    for identifier, expected in (
        (OUTPUT, YT428_BUSINESS_INVESTMENT_TAX_CREDIT_LINE_67),
        (MAXIMUM, YT428_BUSINESS_INVESTMENT_TAX_CREDIT_MAXIMUM),
    ):
        kind = yukon_kinds().kind(identifier)

        assert kind is expected
        assert isinstance(kind, AmountKind)
        assert kind.value_type is Decimal
        assert non_negative(kind)
