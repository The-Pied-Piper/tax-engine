"""YT428 (2025) line 28 from the salary alone, real parts.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 28: Add lines 16, and 24 to 27. =".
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
from tax_engine.domain.trace import SumLine
from tax_engine.jurisdictions.ca_yt.catalog import YT428_CREDITS_SUBTOTAL_LINE_28
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.credits_support import FEDERAL_PARTS, HEADER, compute, form, value
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-yt/yt428_credits_subtotal_line_28"
PART_NAME = "yt428_credits_line_28.yaml"
PARTS = (
    *FEDERAL_PARTS,
    "yt428_credits_line_10_input.yaml",
    "yt428_credits_line_11_input.yaml",
    "yt428_credits_line_12_input.yaml",
    "yt428_credits_line_13_input.yaml",
    "yt428_credits_line_14_input.yaml",
    "yt428_credits_line_15_input.yaml",
    "yt428_credits_line_17.yaml",
    "yt428_credits_line_18.yaml",
    "yt428_credits_line_19.yaml",
    "yt428_credits_line_20.yaml",
    "yt428_credits_line_21.yaml",
    "yt428_credits_line_22_input.yaml",
    "yt428_credits_line_23_input.yaml",
    "yt428_credits_line_9.yaml",
    "yt428_credits_line_25_input.yaml",
    "yt428_credits_line_25.yaml",
    "yt428_credits_line_26_input.yaml",
    "yt428_credits_line_27_input.yaml",
    "yt428_credits_line_16.yaml",
    "yt428_credits_line_24.yaml",
    "yt428_credits_line_28.yaml",
)


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, salary, given)


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "18744.75"), ("30000", "19403.75"), ("70000", "21969.23")],
)
def test_line_28_at_a_salary(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D(expected)


def test_line_28_adds_an_optional_line_when_it_is_given(take_home_service: TakeHomeService) -> None:
    sheet = _sheet(
        take_home_service, "20000", {"ca-yt/yt428_pension_income_amount_claimed_line_25": "2000.00"}
    )

    assert value(sheet, IDENTIFIER) == D("20744.75")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((YT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-yt/yt428_credits"}
    return part


def test_the_part_is_one_step_exactly_as_the_form_prints_it() -> None:
    (step,) = _part()["capabilities"]

    assert step == {
        "name": "core/sum",
        "reference": "28",
        "unit": "ca/cad",
        "params": {"rounding": "ca-yt/cent_rounding"},
        "consumes": {
            "parts": [
                "ca-yt/yt428_credits_subtotal_line_16",
                "ca-yt/yt428_credits_subtotal_line_24",
                "ca-yt/yt428_pension_income_amount_line_25",
                "ca-yt/yt428_disability_amount_for_self_line_26",
                "ca-yt/yt428_disability_amount_transferred_from_a_dependant_line_27",
            ]
        },
        "blank": {
            "ca-yt/yt428_pension_income_amount_line_25": "0",
            "ca-yt/yt428_disability_amount_for_self_line_26": "0",
            "ca-yt/yt428_disability_amount_transferred_from_a_dependant_line_27": "0",
        },
        "produces": {"output": "ca-yt/yt428_credits_subtotal_line_28"},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = yukon_kinds().kind(IDENTIFIER)

    assert kind is YT428_CREDITS_SUBTOTAL_LINE_28
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)


def test_the_trace_is_one_sum_in_form_order_blanks_read_as_0(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "20000")
    kinds = yukon_kinds()

    (line,) = [
        t for t in sheet.trace if isinstance(t, SumLine) and t.output is kinds.kind(IDENTIFIER)
    ]
    assert [kind.identifier for kind, _ in line.parts] == _part()["capabilities"][0]["consumes"][
        "parts"
    ]
    assert line.total == value(sheet, IDENTIFIER)
