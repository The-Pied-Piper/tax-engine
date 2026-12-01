"""YT428 (2025) line 21 from the salary alone, real parts.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 21 and line 58310: Canada employment amount".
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
from tax_engine.jurisdictions.ca_yt.catalog import YT428_CANADA_EMPLOYMENT_AMOUNT_LINE_21
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.credits_support import FEDERAL_PARTS, HEADER, compute, form, value
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-yt/yt428_canada_employment_amount_line_21"
PART_NAME = "yt428_credits_line_21.yaml"
PARTS = (
    *FEDERAL_PARTS,
    "yt428_credits_line_21.yaml",
)


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, salary, given)


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "1471.00"), ("30000", "1471.00"), ("70000", "1471.00")],
)
def test_line_21_at_a_salary(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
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
        "title": "Canada employment amount",
        "reference": "21",
        "unit": "ca/cad",
        "consumes": {
            "records": "ca/t1_personal_amounts_copied_by_provinces.canada_employment_amount"
        },
        "produces": {"output": "ca-yt/yt428_canada_employment_amount_line_21"},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = yukon_kinds().kind(IDENTIFIER)

    assert kind is YT428_CANADA_EMPLOYMENT_AMOUNT_LINE_21
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
