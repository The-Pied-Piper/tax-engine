"""YT428 (2025) line 24 from the salary alone, real parts.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 24: Add lines 17 to 23. =".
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
from tax_engine.jurisdictions.ca_yt.catalog import YT428_CREDITS_SUBTOTAL_LINE_24
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.credits_support import FEDERAL_PARTS, HEADER, compute, form, value
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-yt/yt428_credits_subtotal_line_24"
PART_NAME = "yt428_credits_line_24.yaml"
PARTS = (
    *FEDERAL_PARTS,
    "yt428_credits_line_17.yaml",
    "yt428_credits_line_18.yaml",
    "yt428_credits_line_19.yaml",
    "yt428_credits_line_20.yaml",
    "yt428_credits_line_21.yaml",
    "yt428_credits_line_22_input.yaml",
    "yt428_credits_line_23_input.yaml",
    "yt428_credits_line_24.yaml",
)


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, salary, given)


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "2615.75"), ("30000", "3274.75"), ("70000", "5840.23")],
)
def test_line_24_at_a_salary(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D(expected)


def test_line_24_adds_an_optional_line_when_it_is_given(take_home_service: TakeHomeService) -> None:
    sheet = _sheet(
        take_home_service, "20000", {"ca-yt/yt428_childrens_arts_amount_line_22": "50.05"}
    )

    assert value(sheet, IDENTIFIER) == D("2665.80")


def test_the_part_is_one_step_that_produces_the_line() -> None:
    part = yaml.safe_load((YT_PARTS / PART_NAME).read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-yt/yt428_credits"}
    (step,) = part["capabilities"]
    assert step["reference"] == "24"
    assert step["produces"] == {"output": IDENTIFIER}


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = yukon_kinds().kind(IDENTIFIER)

    assert kind is YT428_CREDITS_SUBTOTAL_LINE_24
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
