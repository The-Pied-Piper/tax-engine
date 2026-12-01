"""NT428 (2025) line 40, from the salary alone, real parts.

Form text (Form NT428, CRA 5012-c-25e.txt): "Line 40: Line 38 multiplied by the percentage from
line 39 =". One core/apply_rate step; the printed rate is a dataset figure.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nt
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_nt.catalog import NT428_MEDICAL_EXPENSES_RATE_AMOUNT_LINE_40
from tests.jurisdictions.ca_nt.conftest import TakeHomeService
from tests.jurisdictions.ca_nt.credits_support import FEDERAL_PARTS, HEADER, compute, form, value
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds
from tests.kinds import non_negative

D = Decimal
NT_PARTS = Path(tax_engine.jurisdictions.ca_nt.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-nt/nt428_medical_expenses_rate_amount_line_40"
PART_NAME = "nt428_credits_line_40.yaml"

PARTS = (
    *FEDERAL_PARTS,
    "nt428_credits_line_38.yaml",
    PART_NAME,
)


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, salary, given)


BASE = "ca-nt/nt428_net_income_line_38"
RATE = "ca-nt/medical_expense_rate"


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "595.05"), ("30000", "892.05"), ("70000", "2080.05"), ("200000", "5967.78")],
)
def test_line_40_at_a_salary(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D(expected)


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nt/nt428_credits"}
    return part


def test_the_part_is_one_apply_rate_step_over_the_base() -> None:
    (step,) = _part()["capabilities"]

    assert step == {
        "name": "core/apply_rate",
        "reference": "40",
        "unit": "ca/cad",
        "params": {"rate": RATE},
        "consumes": {"base": BASE},
        "produces": {"output": IDENTIFIER},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = northwest_territories_kinds().kind(IDENTIFIER)

    assert kind is NT428_MEDICAL_EXPENSES_RATE_AMOUNT_LINE_40
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
