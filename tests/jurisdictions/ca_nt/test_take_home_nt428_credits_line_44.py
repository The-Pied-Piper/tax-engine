"""NT428 (2025) line 44, from the salary alone, real parts.

Form text (Form NT428, CRA 5012-c-25e.txt): "Line 44 and line 58769: Line 42 plus line 43 =". One
core/sum over `nt428_medical_expenses_over_limit_line_42`,
`nt428_other_dependants_medical_expenses_line_43`.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nt
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.trace import SumLine
from tax_engine.jurisdictions.ca_nt.catalog import NT428_MEDICAL_EXPENSES_ALLOWABLE_LINE_44
from tests.jurisdictions.ca_nt.conftest import TakeHomeService
from tests.jurisdictions.ca_nt.credits_support import FEDERAL_PARTS, HEADER, compute, form, value
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds
from tests.kinds import non_negative

D = Decimal
NT_PARTS = Path(tax_engine.jurisdictions.ca_nt.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-nt/nt428_medical_expenses_allowable_line_44"
PART_NAME = "nt428_credits_line_44.yaml"

PARTS = (
    *FEDERAL_PARTS,
    "nt428_credits_line_37.yaml",
    "nt428_credits_line_38.yaml",
    "nt428_credits_line_40.yaml",
    "nt428_credits_line_41.yaml",
    "nt428_credits_line_42.yaml",
    "nt428_credits_line_43_input.yaml",
    PART_NAME,
)


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, salary, given)


LINES = [
    "ca-nt/nt428_medical_expenses_over_limit_line_42",
    "ca-nt/nt428_other_dependants_medical_expenses_line_43",
]


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "0.00"), ("30000", "0.00"), ("70000", "0.00"), ("200000", "0.00")],
)
def test_line_44_at_a_salary(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D(expected)


def test_line_44_adds_the_parts_given_together(take_home_service: TakeHomeService) -> None:
    given: dict[str, str] = {"ca-nt/nt428_other_dependants_medical_expenses_line_43": "321.09"}
    sheet = _sheet(take_home_service, "20000", given)

    assert value(sheet, IDENTIFIER) == D("321.09")


def test_a_medical_amount_above_line_41_flows_through_line_42_into_line_44(
    take_home_service: TakeHomeService,
) -> None:
    # By hand: line 37 is 3,000.00 and line 41 is 595.05 (3% of net income 19,835), so line 42 is
    # 2,404.95; line 43 is 0.
    sheet = _sheet(take_home_service, "20000", {"ca/medical_expenses": "3000.00"})

    assert value(sheet, IDENTIFIER) == D("2404.95")


def test_the_trace_is_one_sum_of_the_parts_in_form_order(
    take_home_service: TakeHomeService,
) -> None:
    given: dict[str, str] = {"ca-nt/nt428_other_dependants_medical_expenses_line_43": "321.09"}
    sheet = _sheet(take_home_service, "20000", given)
    kinds = northwest_territories_kinds()

    (line,) = [
        t for t in sheet.trace if isinstance(t, SumLine) and t.output is kinds.kind(IDENTIFIER)
    ]
    assert [(kind.identifier, amount) for kind, amount in line.parts] == [
        (LINES[0], D("0.00")),
        (LINES[1], D("321.09")),
    ]
    assert line.total == D("321.09")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nt/nt428_credits"}
    return part


def test_the_part_is_one_untitled_sum_step_over_the_parts_blank_read_as_0() -> None:
    (step,) = _part()["capabilities"]

    assert list(step) == ["name", "reference", "unit", "params", "consumes", "blank", "produces"]
    assert step == {
        "name": "core/sum",
        "reference": "44",
        "unit": "ca/cad",
        "params": {"rounding": "ca-nt/cent_rounding"},
        "consumes": {"parts": LINES},
        "blank": {LINES[1]: "0"},
        "produces": {"output": IDENTIFIER},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = northwest_territories_kinds().kind(IDENTIFIER)

    assert kind is NT428_MEDICAL_EXPENSES_ALLOWABLE_LINE_44
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
