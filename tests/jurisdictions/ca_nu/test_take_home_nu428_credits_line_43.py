"""NU428 (2025) line 43, from the salary alone, real parts.

Form text (Form NU428, CRA 5014-c-25e.txt): "Line 43: Line 38 minus line 42 (if negative, enter
"0") =". One core/subtract_not_below_zero step.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nu
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_nu.catalog import NU428_MEDICAL_EXPENSES_OVER_LIMIT_LINE_43
from tests.jurisdictions.ca_nu.conftest import TakeHomeService
from tests.jurisdictions.ca_nu.credits_support import FEDERAL_PARTS, HEADER, compute, form, value
from tests.jurisdictions.ca_nu.support import nunavut_kinds
from tests.kinds import non_negative

D = Decimal
NU_PARTS = Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-nu/nu428_medical_expenses_over_limit_line_43"
PART_NAME = "nu428_credits_line_43.yaml"

PARTS = (
    *FEDERAL_PARTS,
    "nu428_credits_line_38.yaml",
    "nu428_credits_line_39.yaml",
    "nu428_credits_line_41.yaml",
    "nu428_credits_line_42.yaml",
    PART_NAME,
)


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, salary, given)


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "0.00"), ("30000", "0.00"), ("70000", "0.00"), ("200000", "0.00")],
)
def test_line_43_at_a_salary(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D(expected)


def test_line_43_is_line_38_less_line_42_when_line_38_is_larger(
    take_home_service: TakeHomeService,
) -> None:
    # Net income 19,835 gives line 42 = 595.05; line 38 is 1,000.00, so line 43 is 404.95.
    sheet = _sheet(take_home_service, "20000", {"ca/medical_expenses": "1000.00"})

    assert value(sheet, "ca-nu/nu428_medical_expenses_line_38") == D("1000.00")
    assert value(sheet, "ca-nu/nu428_medical_expenses_limited_amount_line_42") == D("595.05")
    assert value(sheet, IDENTIFIER) == D("404.95")


def test_line_43_is_0_when_line_38_is_less_than_line_42(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "20000", {"ca/medical_expenses": "100.00"})

    assert value(sheet, IDENTIFIER) == D("0.00")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NU_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nu/nu428_credits"}
    return part


def test_the_part_is_one_subtract_not_below_zero_step() -> None:
    (step,) = _part()["capabilities"]

    assert step == {
        "name": "core/subtract_not_below_zero",
        "reference": "43",
        "unit": "ca/cad",
        "params": {"rounding": "ca-nu/cent_rounding"},
        "consumes": {
            "amount": "ca-nu/nu428_medical_expenses_line_38",
            "less": "ca-nu/nu428_medical_expenses_limited_amount_line_42",
        },
        "produces": {"output": IDENTIFIER},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = nunavut_kinds().kind(IDENTIFIER)

    assert kind is NU428_MEDICAL_EXPENSES_OVER_LIMIT_LINE_43
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
