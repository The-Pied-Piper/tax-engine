"""NU428 (2025) line 37, from the salary alone, real parts.

Form text (Form NU428, CRA 5014-c-25e.txt): "Line 37: Add lines 32 to 36. =". One core/sum over
`nu428_credits_subtotal_line_32`, `nu428_student_loan_interest_line_33`,
`nu428_tuition_education_and_textbook_amounts_line_34`,
`nu428_tuition_education_and_textbook_amounts_transferred_line_35`,
`nu428_amounts_transferred_from_spouse_or_partner_line_36`.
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
from tax_engine.jurisdictions.ca_nu.catalog import NU428_CREDITS_SUBTOTAL_LINE_37
from tests.jurisdictions.ca_nu.conftest import TakeHomeService
from tests.jurisdictions.ca_nu.credits_support import (
    CHART_PARTS,
    FEDERAL_PARTS,
    HEADER,
    NU428_S2_PARTS,
    SPOUSE_TRANSFER_OF_3000_30,
    compute,
    form,
    value,
)
from tests.jurisdictions.ca_nu.support import nunavut_kinds
from tests.kinds import non_negative

D = Decimal
NU_PARTS = Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-nu/nu428_credits_subtotal_line_37"
PART_NAME = "nu428_credits_line_37.yaml"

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
    "nu428_credits_line_32.yaml",
    "nu428_credits_line_33.yaml",
    "nu428_credits_line_34_input.yaml",
    "nu428_credits_line_35_input.yaml",
    "nu428_credits_line_36.yaml",
    *NU428_S2_PARTS,
    PART_NAME,
)


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, salary, given)


LINES = [
    "ca-nu/nu428_credits_subtotal_line_32",
    "ca-nu/nu428_student_loan_interest_line_33",
    "ca-nu/nu428_tuition_education_and_textbook_amounts_line_34",
    "ca-nu/nu428_tuition_education_and_textbook_amounts_transferred_line_35",
    "ca-nu/nu428_amounts_transferred_from_spouse_or_partner_line_36",
]


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "20418.75"), ("30000", "21077.75"), ("70000", "23643.23"), ("200000", "23707.58")],
)
def test_line_37_at_a_salary(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D(expected)


def test_line_37_adds_the_parts_given_together(take_home_service: TakeHomeService) -> None:
    given: dict[str, str] = {
        "ca-nu/nu428_tuition_education_and_textbook_amounts_line_34": "1000.10",
        "ca-nu/nu428_tuition_education_and_textbook_amounts_transferred_line_35": "2000.20",
        **SPOUSE_TRANSFER_OF_3000_30,
        "ca/student_loan_interest": "300.50",
    }
    sheet = _sheet(take_home_service, "20000", given)

    assert value(sheet, IDENTIFIER) == D("26719.85")


def test_the_trace_is_one_sum_of_the_parts_in_form_order_blanks_read_as_0(
    take_home_service: TakeHomeService,
) -> None:
    given: dict[str, str] = {
        "ca-nu/nu428_tuition_education_and_textbook_amounts_line_34": "1000.10",
        "ca-nu/nu428_tuition_education_and_textbook_amounts_transferred_line_35": "2000.20",
        **SPOUSE_TRANSFER_OF_3000_30,
        "ca/student_loan_interest": "300.50",
    }
    sheet = _sheet(take_home_service, "20000", given)
    kinds = nunavut_kinds()

    (line,) = [
        t for t in sheet.trace if isinstance(t, SumLine) and t.output is kinds.kind(IDENTIFIER)
    ]
    assert [(kind.identifier, amount) for kind, amount in line.parts] == [
        (LINES[0], D("20418.75")),
        (LINES[1], D("300.50")),
        (LINES[2], D("1000.10")),
        (LINES[3], D("2000.20")),
        (LINES[4], D("3000.30")),
    ]
    assert line.total == D("26719.85")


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
        "reference": "37",
        "unit": "ca/cad",
        "params": {"rounding": "ca-nu/cent_rounding"},
        "consumes": {"parts": LINES},
        "blank": {LINES[2]: "0", LINES[3]: "0"},
        "produces": {"output": IDENTIFIER},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = nunavut_kinds().kind(IDENTIFIER)

    assert kind is NU428_CREDITS_SUBTOTAL_LINE_37
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
