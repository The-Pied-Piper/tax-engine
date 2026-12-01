"""NT428 (2025) line 42, from the salary alone, real parts.

Form text (Form NT428, CRA 5012-c-25e.txt): "Line 42: Line 37 minus line 41 (if negative, enter
"0") =". One core/subtract_not_below_zero step.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nt
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_nt.catalog import NT428_MEDICAL_EXPENSES_OVER_LIMIT_LINE_42
from tests.jurisdictions.ca_nt.conftest import TakeHomeService
from tests.jurisdictions.ca_nt.credits_support import FEDERAL_PARTS, HEADER, compute, form, value
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds
from tests.kinds import non_negative

D = Decimal
NT_PARTS = Path(tax_engine.jurisdictions.ca_nt.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-nt/nt428_medical_expenses_over_limit_line_42"
PART_NAME = "nt428_credits_line_42.yaml"

PARTS = (
    *FEDERAL_PARTS,
    "nt428_credits_line_37.yaml",
    "nt428_credits_line_38.yaml",
    "nt428_credits_line_40.yaml",
    "nt428_credits_line_41.yaml",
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
def test_line_42_at_a_salary(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D(expected)


def test_line_42_is_line_37_less_line_41_when_line_37_is_larger(
    take_home_service: TakeHomeService,
) -> None:
    # Net income 19,835 gives line 41 = 595.05; line 37 is 1,000.00, so line 42 is 404.95.
    sheet = _sheet(take_home_service, "20000", {"ca/medical_expenses": "1000.00"})

    assert value(sheet, "ca-nt/nt428_medical_expenses_line_37") == D("1000.00")
    assert value(sheet, "ca-nt/nt428_medical_expenses_limited_amount_line_41") == D("595.05")
    assert value(sheet, IDENTIFIER) == D("404.95")


def test_line_42_is_0_when_line_37_is_less_than_line_41(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "20000", {"ca/medical_expenses": "100.00"})

    assert value(sheet, IDENTIFIER) == D("0.00")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nt/nt428_credits"}
    return part


def test_the_part_is_one_subtract_not_below_zero_step() -> None:
    (step,) = _part()["capabilities"]

    assert step == {
        "name": "core/subtract_not_below_zero",
        "reference": "42",
        "unit": "ca/cad",
        "params": {"rounding": "ca-nt/cent_rounding"},
        "consumes": {
            "amount": "ca-nt/nt428_medical_expenses_line_37",
            "less": "ca-nt/nt428_medical_expenses_limited_amount_line_41",
        },
        "produces": {"output": IDENTIFIER},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = northwest_territories_kinds().kind(IDENTIFIER)

    assert kind is NT428_MEDICAL_EXPENSES_OVER_LIMIT_LINE_42
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
