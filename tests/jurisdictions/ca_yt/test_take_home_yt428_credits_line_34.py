"""YT428 (2025) line 34, from the salary alone, real parts.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 34: Add lines 29 to 33. =". Line 33 is read from a
Schedule YT(S2) declared apart whose line 13 is an input and an export (`S2`). One core/sum over
`yt428_credits_subtotal_line_28`, `yt428_student_loan_interest_line_30`,
`yt428_tuition_education_and_textbook_amounts_line_31`,
`yt428_tuition_amount_transferred_from_child_or_grandchild_line_32`,
`yt428_amounts_transferred_from_spouse_or_partner_line_33`.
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
from tax_engine.jurisdictions.ca_yt.catalog import YT428_CREDITS_SUBTOTAL_LINE_34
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
IDENTIFIER = "ca-yt/yt428_credits_subtotal_line_34"
PART_NAME = "yt428_credits_line_34.yaml"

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
    PART_NAME,
)


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS, other_forms=(S2,))
    return compute(service, salary, given)


LINES = [
    "ca-yt/yt428_credits_subtotal_line_28",
    "ca-yt/yt428_student_loan_interest_line_30",
    "ca-yt/yt428_tuition_education_and_textbook_amounts_line_31",
    "ca-yt/yt428_tuition_amount_transferred_from_child_or_grandchild_line_32",
    "ca-yt/yt428_amounts_transferred_from_spouse_or_partner_line_33",
]


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "18744.75"), ("30000", "19403.75"), ("70000", "21969.23")],
)
def test_line_34_at_a_salary(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D(expected)


def test_line_34_adds_the_parts_given_together(take_home_service: TakeHomeService) -> None:
    given: dict[str, str] = {
        "ca-yt/yt428_tuition_education_and_textbook_amounts_line_31": "1000.10",
        "ca-yt/yt428_tuition_amount_transferred_from_child_or_grandchild_line_32": "2000.20",
        "ca-yt/yt428_s2_amounts_transferred_line_13": "3000.30",
        "ca/student_loan_interest": "300.50",
    }
    sheet = _sheet(take_home_service, "20000", given)

    assert value(sheet, IDENTIFIER) == D("25045.85")


def test_the_trace_is_one_sum_of_the_parts_in_form_order_blanks_read_as_0(
    take_home_service: TakeHomeService,
) -> None:
    given: dict[str, str] = {
        "ca-yt/yt428_tuition_education_and_textbook_amounts_line_31": "1000.10",
        "ca-yt/yt428_tuition_amount_transferred_from_child_or_grandchild_line_32": "2000.20",
        "ca-yt/yt428_s2_amounts_transferred_line_13": "3000.30",
        "ca/student_loan_interest": "300.50",
    }
    sheet = _sheet(take_home_service, "20000", given)
    kinds = yukon_kinds()

    (line,) = [
        t for t in sheet.trace if isinstance(t, SumLine) and t.output is kinds.kind(IDENTIFIER)
    ]
    assert [(kind.identifier, amount) for kind, amount in line.parts] == [
        (LINES[0], D("18744.75")),
        (LINES[1], D("300.50")),
        (LINES[2], D("1000.10")),
        (LINES[3], D("2000.20")),
        (LINES[4], D("3000.30")),
    ]
    assert line.total == D("25045.85")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((YT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-yt/yt428_credits"}
    return part


def test_the_part_is_one_untitled_sum_step_over_the_parts() -> None:
    (step,) = _part()["capabilities"]

    assert list(step) == ["name", "reference", "unit", "params", "consumes", "blank", "produces"]
    assert step == {
        "name": "core/sum",
        "reference": "34",
        "unit": "ca/cad",
        "params": {"rounding": "ca-yt/cent_rounding"},
        "consumes": {"parts": LINES},
        "blank": {LINES[2]: "0", LINES[3]: "0"},
        "produces": {"output": IDENTIFIER},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = yukon_kinds().kind(IDENTIFIER)

    assert kind is YT428_CREDITS_SUBTOTAL_LINE_34
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
