"""YT428 (2025) line 56, add lines 53 to 55, real parts.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 56: Add lines 53 to 55. =". Line 54 is an
optional input read as 0 when blank and line 55 is always a figure, so a salary-only filer's line
56 is line 53: 1,199.66 / 1,241.84 / 1,406.03 at $20,000 / $30,000 / $70,000. At $30,000 with a
line 54 of 100.00 it is 1,341.84; with a carryover of 1,000.00 (line 55 is 441.40) it is 1,683.24;
with both a line 54 of 100.00 and a carryover of 100.00 (line 55 is 44.14) it is 1,385.98. The
form prints no title for the line."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_yt
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.trace import SumLine
from tax_engine.jurisdictions.ca_yt.catalog import YT428_CREDITS_TOTAL_LINE_56
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.jurisdictions.ca_yt.tax_support import CHAIN_56, HEADER, compute, form, value
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
PART_NAME = "yt428_line_56.yaml"
OUTPUTS = ["ca-yt/yt428_tax_line_52", "ca-yt/yt428_credits_total_line_56"]
CASES: list[tuple[str, dict[str, str], dict[str, str]]] = [
    ("20000", {}, {"ca-yt/yt428_credits_total_line_56": "1199.66"}),
    ("30000", {}, {"ca-yt/yt428_credits_total_line_56": "1241.84"}),
    ("70000", {}, {"ca-yt/yt428_credits_total_line_56": "1406.03"}),
    (
        "30000",
        {"ca-yt/yt428_dividend_tax_credit_line_54": "100.00"},
        {"ca-yt/yt428_credits_total_line_56": "1341.84"},
    ),
    (
        "30000",
        {"ca/minimum_tax_carryover": "1000.00"},
        {"ca-yt/yt428_credits_total_line_56": "1683.24"},
    ),
    (
        "30000",
        {"ca-yt/yt428_dividend_tax_credit_line_54": "100.00", "ca/minimum_tax_carryover": "100.00"},
        {"ca-yt/yt428_credits_total_line_56": "1385.98"},
    ),
]
KINDS: list[tuple[str, AmountKind]] = [
    ("ca-yt/yt428_credits_total_line_56", YT428_CREDITS_TOTAL_LINE_56),
]


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(*OUTPUTS), *CHAIN_56)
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
    kinds = yukon_kinds()

    (line,) = [
        t
        for t in sheet.trace
        if isinstance(t, SumLine) and t.output is kinds.kind("ca-yt/yt428_credits_total_line_56")
    ]
    assert [(kind.identifier, amount) for kind, amount in line.parts] == [
        ("ca-yt/yt428_non_refundable_credits_line_53", D("1241.84")),
        ("ca-yt/yt428_dividend_tax_credit_line_54", D("0")),
        ("ca-yt/yt428_minimum_tax_carryover_line_55", D("0.00")),
    ]
    assert line.total == D("1241.84")


def test_the_part_is_what_the_form_prints() -> None:
    part = yaml.safe_load((YT_PARTS / PART_NAME).read_text(encoding="utf-8"))

    assert part == {
        "form": {"name": "ca-yt/yt428"},
        "capabilities": [
            {
                "name": "core/sum",
                "reference": "56",
                "unit": "ca/cad",
                "params": {"rounding": "ca-yt/cent_rounding"},
                "consumes": {
                    "parts": [
                        "ca-yt/yt428_non_refundable_credits_line_53",
                        "ca-yt/yt428_dividend_tax_credit_line_54",
                        "ca-yt/yt428_minimum_tax_carryover_line_55",
                    ]
                },
                "blank": {"ca-yt/yt428_dividend_tax_credit_line_54": "0"},
                "produces": {"output": "ca-yt/yt428_credits_total_line_56"},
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
