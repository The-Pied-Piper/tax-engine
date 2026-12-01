"""NU428 (2025) line 42, from the salary alone, real parts.

Form text (Form NU428, CRA 5014-c-25e.txt): "Line 42: Enter whichever is less: $2,834 or the
amount on line 41.". One core/capped_amount step; the printed $2,834 is a dataset figure.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nu
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_nu.catalog import NU428_MEDICAL_EXPENSES_LIMITED_AMOUNT_LINE_42
from tests.jurisdictions.ca_nu.conftest import TakeHomeService
from tests.jurisdictions.ca_nu.credits_support import FEDERAL_PARTS, HEADER, compute, form, value
from tests.jurisdictions.ca_nu.support import nunavut_kinds
from tests.kinds import non_negative

D = Decimal
NU_PARTS = Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-nu/nu428_medical_expenses_limited_amount_line_42"
PART_NAME = "nu428_credits_line_42.yaml"

PARTS = (
    *FEDERAL_PARTS,
    "nu428_credits_line_39.yaml",
    "nu428_credits_line_41.yaml",
    PART_NAME,
)


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, salary, given)


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "595.05"), ("30000", "892.05"), ("70000", "2080.05"), ("200000", "2834.00")],
)
def test_line_42_at_a_salary(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D(expected)


def test_line_42_is_line_41_when_it_is_just_under_the_cap(
    take_home_service: TakeHomeService,
) -> None:
    # Net income 94,466 gives line 41 = 2,833.98, under the cap.
    sheet = _sheet(take_home_service, "95540")

    assert value(sheet, "ca-nu/nu428_net_income_line_39") == D("94466.00")
    assert value(sheet, "ca-nu/nu428_medical_expenses_rate_amount_line_41") == D("2833.98")
    assert value(sheet, IDENTIFIER) == D("2833.98")


def test_line_42_is_the_cap_when_line_41_is_just_over_it(
    take_home_service: TakeHomeService,
) -> None:
    # Net income 94,467 gives line 41 = 2,834.01, over the cap.
    sheet = _sheet(take_home_service, "95541")

    assert value(sheet, "ca-nu/nu428_net_income_line_39") == D("94467.00")
    assert value(sheet, "ca-nu/nu428_medical_expenses_rate_amount_line_41") == D("2834.01")
    assert value(sheet, IDENTIFIER) == D("2834.00")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NU_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nu/nu428_credits"}
    return part


def test_the_part_is_one_capped_amount_step_over_line_41() -> None:
    (step,) = _part()["capabilities"]

    assert step == {
        "name": "core/capped_amount",
        "reference": "42",
        "unit": "ca/cad",
        "params": {"cap": "ca-nu/medical_expenses_maximum"},
        "consumes": {"base": "ca-nu/nu428_medical_expenses_rate_amount_line_41"},
        "produces": {"output": IDENTIFIER},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = nunavut_kinds().kind(IDENTIFIER)

    assert kind is NU428_MEDICAL_EXPENSES_LIMITED_AMOUNT_LINE_42
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
