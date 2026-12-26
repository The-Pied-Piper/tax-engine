"""YT428 (2025) line 43, from the salary alone, real parts.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 43 and line 58800: Line 34 plus line 42 =". One
core/sum over `yt428_credits_subtotal_line_34`, `yt428_medical_expenses_allowable_line_42`.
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
from tax_engine.jurisdictions.ca_yt.catalog import YT428_CREDITS_TOTAL_LINE_43
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.credits_support import (
    FEDERAL_PARTS,
    HEADER,
    S2,
    compute,
    form,
    value,
)
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-yt/yt428_credits_total_line_43"
PART_NAME = "yt428_credits_line_43.yaml"

PARTS = (
    *FEDERAL_PARTS,
    "yt428_credits_line_9.yaml",
    "yt428_credits_line_10.yaml",
    "yt428_credits_line_11.yaml",
    "yt428_credits_line_12.yaml",
    "yt428_credits_line_13_input.yaml",
    "yt428_credits_line_14_input.yaml",
    "yt428_credits_line_15_input.yaml",
    "yt428_credits_line_16.yaml",
    "yt428_credits_line_17.yaml",
    "yt428_credits_line_18.yaml",
    "yt428_credits_line_19.yaml",
    "yt428_credits_line_20.yaml",
    "yt428_credits_line_21.yaml",
    "yt428_credits_line_22_input.yaml",
    "yt428_credits_line_23_input.yaml",
    "yt428_credits_line_24.yaml",
    "yt428_credits_line_25_input.yaml",
    "yt428_credits_line_25.yaml",
    "yt428_credits_line_26_input.yaml",
    "yt428_credits_line_27_input.yaml",
    "yt428_credits_line_28.yaml",
    "yt428_credits_line_30.yaml",
    "yt428_credits_line_31_input.yaml",
    "yt428_credits_line_32_input.yaml",
    "yt428_credits_line_33.yaml",
    "yt428_credits_line_34.yaml",
    "yt428_credits_line_35.yaml",
    "yt428_credits_line_36.yaml",
    "yt428_credits_line_38.yaml",
    "yt428_credits_line_39.yaml",
    "yt428_credits_line_40.yaml",
    "yt428_credits_line_41.yaml",
    "yt428_credits_line_42.yaml",
    PART_NAME,
)


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS, other_forms=(S2,))
    return compute(service, salary, given)


LINES = ["ca-yt/yt428_credits_subtotal_line_34", "ca-yt/yt428_medical_expenses_allowable_line_42"]


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "18744.75"), ("30000", "19403.75"), ("70000", "21969.23")],
)
def test_line_43_at_a_salary(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D(expected)


def test_line_43_adds_the_parts_given_together(take_home_service: TakeHomeService) -> None:
    given: dict[str, str] = {"ca/other_dependants_medical_expenses": "321.09"}
    sheet = _sheet(take_home_service, "20000", given)

    assert value(sheet, IDENTIFIER) == D("19065.84")


def test_the_trace_is_one_sum_of_the_parts_in_form_order(
    take_home_service: TakeHomeService,
) -> None:
    given: dict[str, str] = {"ca/other_dependants_medical_expenses": "321.09"}
    sheet = _sheet(take_home_service, "20000", given)
    kinds = yukon_kinds()

    (line,) = [
        t for t in sheet.trace if isinstance(t, SumLine) and t.output is kinds.kind(IDENTIFIER)
    ]
    assert [(kind.identifier, amount) for kind, amount in line.parts] == [
        (LINES[0], D("18744.75")),
        (LINES[1], D("321.09")),
    ]
    assert line.total == D("19065.84")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((YT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-yt/yt428_credits"}
    return part


def test_the_part_is_one_untitled_sum_step_over_the_parts() -> None:
    (step,) = _part()["capabilities"]

    assert list(step) == ["name", "reference", "unit", "params", "consumes", "produces"]
    assert step == {
        "name": "core/sum",
        "reference": "43",
        "unit": "ca/cad",
        "params": {"rounding": "ca-yt/cent_rounding"},
        "consumes": {"parts": LINES},
        "produces": {"output": IDENTIFIER},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = yukon_kinds().kind(IDENTIFIER)

    assert kind is YT428_CREDITS_TOTAL_LINE_43
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
