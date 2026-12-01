"""YT428 (2025) line 9 from the salary alone, real parts.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 9 and line 58040: Basic personal amount
(amount from line 30000 of your return) (maximum $16,129)".
Figures hand-computed from the printed forms.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_yt
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_yt.catalog import YT428_BASIC_PERSONAL_AMOUNT_LINE_9
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.credits_support import FEDERAL_PARTS, HEADER, compute, form, value
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-yt/yt428_basic_personal_amount_line_9"
PART_NAME = "yt428_credits_line_9.yaml"
PARTS = (
    *FEDERAL_PARTS,
    "yt428_credits_line_9.yaml",
)


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, salary, given)


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "16129.00"), ("30000", "16129.00"), ("70000", "16129.00")],
)
def test_line_9_at_a_salary(take_home_service: TakeHomeService, salary: str, expected: str) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D(expected)


def _part() -> dict[str, Any]:
    part = yaml.safe_load((YT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-yt/yt428_credits"}
    return part


def test_the_part_is_one_step_exactly_as_the_form_prints_it() -> None:
    (step,) = _part()["capabilities"]

    assert step == {
        "name": "core/record_total",
        "title": "Basic personal amount (amount from line 30000 of your return) (maximum $16,129)",
        "reference": "9",
        "unit": "ca/cad",
        "consumes": {"records": "ca/t1_personal_amounts_copied_by_provinces.basic_personal_amount"},
        "produces": {"output": "ca-yt/yt428_basic_personal_amount_line_9"},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = yukon_kinds().kind(IDENTIFIER)

    assert kind is YT428_BASIC_PERSONAL_AMOUNT_LINE_9
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
