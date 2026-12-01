"""YT428 (2025) line 39, from the salary alone, real parts.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 39: Enter whichever is less: $2,834 or the
amount on line 38.". One core/capped_amount step; the printed $2,834 is a dataset figure.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_yt
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_yt.catalog import YT428_MEDICAL_EXPENSES_LIMITED_AMOUNT_LINE_39
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.credits_support import FEDERAL_PARTS, HEADER, compute, form, value
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-yt/yt428_medical_expenses_limited_amount_line_39"
PART_NAME = "yt428_credits_line_39.yaml"

PARTS = (
    *FEDERAL_PARTS,
    "yt428_credits_line_36.yaml",
    "yt428_credits_line_38.yaml",
    PART_NAME,
)


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, salary, given)


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "595.05"), ("30000", "892.05"), ("70000", "2080.05")],
)
def test_line_39_at_a_salary(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D(expected)


def test_line_39_is_line_41_when_it_is_just_under_the_cap(
    take_home_service: TakeHomeService,
) -> None:
    # Net income 94,466 gives line 38 = 2,833.98, under the cap.
    sheet = _sheet(take_home_service, "95540")

    assert value(sheet, "ca-yt/yt428_net_income_line_36") == D("94466.00")
    assert value(sheet, "ca-yt/yt428_medical_expenses_rate_amount_line_38") == D("2833.98")
    assert value(sheet, IDENTIFIER) == D("2833.98")


def test_line_39_is_the_cap_when_line_41_is_just_over_it(
    take_home_service: TakeHomeService,
) -> None:
    # Net income 94,467 gives line 38 = 2,834.01, over the cap.
    sheet = _sheet(take_home_service, "95541")

    assert value(sheet, "ca-yt/yt428_net_income_line_36") == D("94467.00")
    assert value(sheet, "ca-yt/yt428_medical_expenses_rate_amount_line_38") == D("2834.01")
    assert value(sheet, IDENTIFIER) == D("2834.00")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((YT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-yt/yt428_credits"}
    return part


def test_the_part_is_one_capped_amount_step_over_line_41() -> None:
    (step,) = _part()["capabilities"]

    assert step == {
        "name": "core/capped_amount",
        "reference": "39",
        "unit": "ca/cad",
        "params": {"cap": "ca-yt/medical_expenses_maximum"},
        "consumes": {"base": "ca-yt/yt428_medical_expenses_rate_amount_line_38"},
        "produces": {"output": IDENTIFIER},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = yukon_kinds().kind(IDENTIFIER)

    assert kind is YT428_MEDICAL_EXPENSES_LIMITED_AMOUNT_LINE_39
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
