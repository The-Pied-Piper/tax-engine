"""NU428 (2025) line 45, from the salary alone, real parts.

Form text (Form NU428, CRA 5014-c-25e.txt): "Line 45 and line 58769: Line 43 plus line 44 =". One
core/sum over `nu428_medical_expenses_over_limit_line_43`,
`nu428_other_dependants_medical_expenses_line_44`.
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
from tax_engine.jurisdictions.ca_nu.catalog import NU428_MEDICAL_EXPENSES_ALLOWABLE_LINE_45
from tests.jurisdictions.ca_nu.conftest import TakeHomeService
from tests.jurisdictions.ca_nu.credits_support import FEDERAL_PARTS, HEADER, compute, form, value
from tests.jurisdictions.ca_nu.support import nunavut_kinds
from tests.kinds import non_negative

D = Decimal
NU_PARTS = Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-nu/nu428_medical_expenses_allowable_line_45"
PART_NAME = "nu428_credits_line_45.yaml"

PARTS = (
    *FEDERAL_PARTS,
    "nu428_credits_line_38.yaml",
    "nu428_credits_line_39.yaml",
    "nu428_credits_line_41.yaml",
    "nu428_credits_line_42.yaml",
    "nu428_credits_line_43.yaml",
    "nu428_credits_line_44.yaml",
    PART_NAME,
)


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, salary, given)


LINES = [
    "ca-nu/nu428_medical_expenses_over_limit_line_43",
    "ca-nu/nu428_other_dependants_medical_expenses_line_44",
]


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "0.00"), ("30000", "0.00"), ("70000", "0.00"), ("200000", "0.00")],
)
def test_line_45_at_a_salary(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D(expected)


def test_line_45_adds_the_parts_given_together(take_home_service: TakeHomeService) -> None:
    given: dict[str, str] = {"ca/other_dependants_medical_expenses": "321.09"}
    sheet = _sheet(take_home_service, "20000", given)

    assert value(sheet, IDENTIFIER) == D("321.09")


def test_the_trace_is_one_sum_of_the_parts_in_form_order(
    take_home_service: TakeHomeService,
) -> None:
    given: dict[str, str] = {"ca/other_dependants_medical_expenses": "321.09"}
    sheet = _sheet(take_home_service, "20000", given)
    kinds = nunavut_kinds()

    (line,) = [
        t for t in sheet.trace if isinstance(t, SumLine) and t.output is kinds.kind(IDENTIFIER)
    ]
    assert [(kind.identifier, amount) for kind, amount in line.parts] == [
        (LINES[0], D("0.00")),
        (LINES[1], D("321.09")),
    ]
    assert line.total == D("321.09")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NU_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nu/nu428_credits"}
    return part


def test_the_part_is_one_untitled_sum_step_over_the_parts() -> None:
    (step,) = _part()["capabilities"]

    assert list(step) == ["name", "reference", "unit", "params", "consumes", "produces"]
    assert step == {
        "name": "core/sum",
        "reference": "45",
        "unit": "ca/cad",
        "params": {"rounding": "ca-nu/cent_rounding"},
        "consumes": {"parts": LINES},
        "produces": {"output": IDENTIFIER},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = nunavut_kinds().kind(IDENTIFIER)

    assert kind is NU428_MEDICAL_EXPENSES_ALLOWABLE_LINE_45
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
