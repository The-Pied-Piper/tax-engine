"""YT428 (2025) line 57, line 52 minus line 56, not below 0, real parts.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 57: Line 52 minus line 56 (if negative, enter
"0") =". Hand figures: at $20,000, 1,015.55 less 1,199.66 is negative, so 0.00; at $30,000,
1,522.43 less 1,241.84 is 280.59; at $70,000, 4,025.70 less 1,406.03 is 2,619.67 (the ticket's
69.78 / 661.20 / 3,342.37 were figured before the northern residents deduction). With a line 54 of
100.00 at $30,000 it is 180.59; with a carryover of 100.00 (44.14) it is 236.45; with a carryover
of 1,000.00 (441.40) it floors at 0.00; with a line 51 of 100.10 it is 380.69. The form prints no
title."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_yt
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.trace import SubtractedNotBelowZeroLine
from tax_engine.jurisdictions.ca_yt.catalog import YT428_TAX_LINE_57
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.jurisdictions.ca_yt.tax_support import CHAIN_57, HEADER, compute, form, value
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
PART_NAME = "yt428_line_57.yaml"
OUTPUTS = ["ca-yt/yt428_tax_line_57"]
CASES: list[tuple[str, dict[str, str], dict[str, str]]] = [
    ("20000", {}, {"ca-yt/yt428_tax_line_57": "0.00"}),
    ("30000", {}, {"ca-yt/yt428_tax_line_57": "280.59"}),
    ("70000", {}, {"ca-yt/yt428_tax_line_57": "2619.67"}),
    (
        "30000",
        {"ca-yt/yt428_dividend_tax_credit_line_54": "100.00"},
        {"ca-yt/yt428_tax_line_57": "180.59"},
    ),
    ("30000", {"ca/minimum_tax_carryover": "100.00"}, {"ca-yt/yt428_tax_line_57": "236.45"}),
    ("30000", {"ca/minimum_tax_carryover": "1000.00"}, {"ca-yt/yt428_tax_line_57": "0.00"}),
    (
        "30000",
        {"ca-yt/yt428_tax_on_split_income_line_51": "100.10"},
        {"ca-yt/yt428_tax_line_57": "380.69"},
    ),
]
KINDS: list[tuple[str, AmountKind]] = [
    ("ca-yt/yt428_tax_line_57", YT428_TAX_LINE_57),
]


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(*OUTPUTS), *CHAIN_57)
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
        and t.output is kinds.kind("ca-yt/yt428_tax_line_57")
    ]
    assert line.minuend.identifier == "ca-yt/yt428_tax_line_52"
    assert line.minuend_amount == D("1522.43")
    assert line.subtrahend.identifier == "ca-yt/yt428_credits_total_line_56"
    assert line.subtrahend_amount == D("1241.84")
    assert line.result == D("280.59")


def test_the_part_is_what_the_form_prints() -> None:
    part = yaml.safe_load((YT_PARTS / PART_NAME).read_text(encoding="utf-8"))

    assert part == {
        "form": {"name": "ca-yt/yt428"},
        "capabilities": [
            {
                "name": "core/subtract_not_below_zero",
                "reference": "57",
                "unit": "ca/cad",
                "params": {"rounding": "ca-yt/cent_rounding"},
                "consumes": {
                    "amount": "ca-yt/yt428_tax_line_52",
                    "less": "ca-yt/yt428_credits_total_line_56",
                },
                "produces": {"output": "ca-yt/yt428_tax_line_57"},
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
