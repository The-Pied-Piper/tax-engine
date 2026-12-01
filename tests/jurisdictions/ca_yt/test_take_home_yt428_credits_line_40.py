"""YT428 (2025) line 40, from the salary alone, real parts.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 40: Line 35 minus line 39 (if negative, enter
"0") =". One core/subtract_not_below_zero step.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_yt
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_yt.catalog import YT428_MEDICAL_EXPENSES_OVER_LIMIT_LINE_40
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.credits_support import FEDERAL_PARTS, HEADER, compute, form, value
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-yt/yt428_medical_expenses_over_limit_line_40"
PART_NAME = "yt428_credits_line_40.yaml"

PARTS = (
    *FEDERAL_PARTS,
    "yt428_credits_line_35.yaml",
    "yt428_credits_line_36.yaml",
    "yt428_credits_line_38.yaml",
    "yt428_credits_line_39.yaml",
    PART_NAME,
)


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, salary, given)


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "0.00"), ("30000", "0.00"), ("70000", "0.00")],
)
def test_line_40_at_a_salary(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D(expected)


def test_line_40_is_line_38_less_line_42_when_line_38_is_larger(
    take_home_service: TakeHomeService,
) -> None:
    # Net income 19,835 gives line 39 = 595.05; line 35 is 1,000.00, so line 40 is 404.95.
    sheet = _sheet(take_home_service, "20000", {"ca/medical_expenses": "1000.00"})

    assert value(sheet, "ca-yt/yt428_medical_expenses_line_35") == D("1000.00")
    assert value(sheet, "ca-yt/yt428_medical_expenses_limited_amount_line_39") == D("595.05")
    assert value(sheet, IDENTIFIER) == D("404.95")


def test_line_40_is_0_when_line_38_is_less_than_line_42(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "20000", {"ca/medical_expenses": "100.00"})

    assert value(sheet, IDENTIFIER) == D("0.00")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((YT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-yt/yt428_credits"}
    return part


def test_the_part_is_one_subtract_not_below_zero_step() -> None:
    (step,) = _part()["capabilities"]

    assert step == {
        "name": "core/subtract_not_below_zero",
        "reference": "40",
        "unit": "ca/cad",
        "params": {"rounding": "ca-yt/cent_rounding"},
        "consumes": {
            "amount": "ca-yt/yt428_medical_expenses_line_35",
            "less": "ca-yt/yt428_medical_expenses_limited_amount_line_39",
        },
        "produces": {"output": IDENTIFIER},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = yukon_kinds().kind(IDENTIFIER)

    assert kind is YT428_MEDICAL_EXPENSES_OVER_LIMIT_LINE_40
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
