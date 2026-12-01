"""YT428 (2025) line 38, from the salary alone, real parts.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 38: Line 36 multiplied by the percentage from
line 37 =". One core/apply_rate step; the printed rate is a dataset figure.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_yt
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_yt.catalog import YT428_MEDICAL_EXPENSES_RATE_AMOUNT_LINE_38
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.credits_support import FEDERAL_PARTS, HEADER, compute, form, value
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-yt/yt428_medical_expenses_rate_amount_line_38"
PART_NAME = "yt428_credits_line_38.yaml"

PARTS = (
    *FEDERAL_PARTS,
    "yt428_credits_line_36.yaml",
    PART_NAME,
)


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, salary, given)


BASE = "ca-yt/yt428_net_income_line_36"
RATE = "ca-yt/medical_expense_rate"


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "595.05"), ("30000", "892.05"), ("70000", "2080.05")],
)
def test_line_38_at_a_salary(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D(expected)


def _part() -> dict[str, Any]:
    part = yaml.safe_load((YT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-yt/yt428_credits"}
    return part


def test_the_part_is_one_apply_rate_step_over_the_base() -> None:
    (step,) = _part()["capabilities"]

    assert step == {
        "name": "core/apply_rate",
        "reference": "38",
        "unit": "ca/cad",
        "params": {"rate": RATE},
        "consumes": {"base": BASE},
        "produces": {"output": IDENTIFIER},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = yukon_kinds().kind(IDENTIFIER)

    assert kind is YT428_MEDICAL_EXPENSES_RATE_AMOUNT_LINE_38
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
