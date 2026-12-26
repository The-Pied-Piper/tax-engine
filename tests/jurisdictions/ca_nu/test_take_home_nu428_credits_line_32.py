"""NU428 (2025) line 32, from the salary alone, real parts.

Form text (Form NU428, CRA 5014-c-25e.txt): "Line 32: Add lines 29 to 31. =". One core/sum over
`nu428_credits_subtotal_line_29`, `nu428_disability_amount_for_self_line_30`,
`nu428_disability_amount_transferred_line_31`.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nu
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.trace import SumLine
from tax_engine.jurisdictions.ca_nu.catalog import NU428_CREDITS_SUBTOTAL_LINE_32
from tests.jurisdictions.ca_nu.conftest import TakeHomeService
from tests.jurisdictions.ca_nu.credits_support import (
    CHART_PARTS,
    FEDERAL_PARTS,
    HEADER,
    compute,
    form,
    value,
)
from tests.jurisdictions.ca_nu.support import nunavut_kinds
from tests.kinds import non_negative

D = Decimal
NU_PARTS = Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-nu/nu428_credits_subtotal_line_32"
PART_NAME = "nu428_credits_line_32.yaml"

PARTS = (
    *FEDERAL_PARTS,
    "nu428_credits_line_9.yaml",
    "nu428_credits_line_10_worksheet_lines_1_to_3.yaml",
    "nu428_credits_line_10_worksheet_lines_4_to_7.yaml",
    "nu428_credits_line_10.yaml",
    "nu428_credits_line_11.yaml",
    "nu428_credits_line_12.yaml",
    "nu428_credits_line_13.yaml",
    "nu428_credits_eligible_dependant.yaml",
    "nu428_credits_line_14.yaml",
    "nu428_credits_line_15.yaml",
    "nu428_credits_line_16.yaml",
    "nu428_credits_line_16_copy.yaml",
    "nu428_credits_line_16_claim_check.yaml",
    "nu428_credits_line_17_input.yaml",
    *CHART_PARTS,
    "nu428_credits_line_19.yaml",
    "nu428_credits_line_20.yaml",
    "nu428_credits_line_21.yaml",
    "nu428_credits_line_22.yaml",
    "nu428_credits_line_23.yaml",
    "nu428_credits_line_24.yaml",
    "nu428_credits_line_25.yaml",
    "nu428_credits_line_27_input.yaml",
    "nu428_credits_line_27.yaml",
    "nu428_credits_line_28_input.yaml",
    "nu428_credits_line_29.yaml",
    "nu428_credits_line_30_input.yaml",
    "nu428_credits_line_30.yaml",
    "nu428_credits_line_31_input.yaml",
    PART_NAME,
)


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, salary, given)


LINES = [
    "ca-nu/nu428_credits_subtotal_line_29",
    "ca-nu/nu428_disability_amount_for_self_line_30",
    "ca-nu/nu428_disability_amount_transferred_line_31",
]


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "20418.75"), ("30000", "21077.75"), ("70000", "23643.23"), ("200000", "23707.58")],
)
def test_line_32_at_a_salary(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D(expected)


def test_line_32_adds_the_parts_given_together(take_home_service: TakeHomeService) -> None:
    given: dict[str, str] = {
        "ca-nu/nu428_disability_amount_for_self_claimed_line_30": "1",
        "ca-nu/nu428_disability_amount_transferred_line_31": "2000.20",
    }
    sheet = _sheet(take_home_service, "20000", given)

    assert value(sheet, IDENTIFIER) == D("38823.95")


def test_the_trace_is_one_sum_of_the_parts_in_form_order_blanks_read_as_0(
    take_home_service: TakeHomeService,
) -> None:
    given: dict[str, str] = {
        "ca-nu/nu428_disability_amount_for_self_claimed_line_30": "1",
        "ca-nu/nu428_disability_amount_transferred_line_31": "2000.20",
    }
    sheet = _sheet(take_home_service, "20000", given)
    kinds = nunavut_kinds()

    (line,) = [
        t for t in sheet.trace if isinstance(t, SumLine) and t.output is kinds.kind(IDENTIFIER)
    ]
    assert [(kind.identifier, amount) for kind, amount in line.parts] == [
        (LINES[0], D("20418.75")),
        (LINES[1], D("16405.00")),
        (LINES[2], D("2000.20")),
    ]
    assert line.total == D("38823.95")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NU_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nu/nu428_credits"}
    return part


def test_the_part_is_one_untitled_sum_step_over_the_parts() -> None:
    (step,) = _part()["capabilities"]

    assert list(step) == ["name", "reference", "unit", "params", "consumes", "blank", "produces"]
    assert step == {
        "name": "core/sum",
        "reference": "32",
        "unit": "ca/cad",
        "params": {"rounding": "ca-nu/cent_rounding"},
        "consumes": {"parts": LINES},
        "blank": {LINES[2]: "0"},
        "produces": {"output": IDENTIFIER},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = nunavut_kinds().kind(IDENTIFIER)

    assert kind is NU428_CREDITS_SUBTOTAL_LINE_32
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
