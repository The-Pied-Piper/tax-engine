"""NT428 (2025) line 32, from the salary alone, real parts.

Form text (Form NT428, CRA 5012-c-25e.txt): "Line 32 and line 58520: Interest paid on your student
loans (amount from line 31900 of your return)". The line is a copy, so its one step is a
core/record_total over the export that gives it
(ca/t1_lines_copied_by_provinces.student_loan_interest_line_31900), as Newfoundland and Labrador's
line it mirrors is.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nt
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_nt.catalog import NT428_STUDENT_LOAN_INTEREST_LINE_32
from tests.jurisdictions.ca_nt.conftest import TakeHomeService
from tests.jurisdictions.ca_nt.credits_support import FEDERAL_PARTS, HEADER, compute, form, value
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds
from tests.kinds import non_negative

D = Decimal
NT_PARTS = Path(tax_engine.jurisdictions.ca_nt.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-nt/nt428_student_loan_interest_line_32"
PART_NAME = "nt428_credits_line_32.yaml"

PARTS = (
    *FEDERAL_PARTS,
    PART_NAME,
)


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, salary, given)


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "0.00"), ("30000", "0.00"), ("70000", "0.00"), ("200000", "0.00")],
)
def test_line_32_at_a_salary(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D(expected)


def test_line_32_is_the_t1_line_31900_amount_when_the_filer_has_one(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "20000", {"ca/student_loan_interest": "300.50"})

    assert value(sheet, IDENTIFIER) == D("300.50")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nt/nt428_credits"}
    return part


def test_the_part_is_one_record_total_step_over_the_export() -> None:
    (step,) = _part()["capabilities"]

    assert step == {
        "name": "core/record_total",
        "title": "Interest paid on your student loans (amount from line 31900 of your return)",
        "reference": "32",
        "unit": "ca/cad",
        "consumes": {"records": "ca/t1_lines_copied_by_provinces.student_loan_interest_line_31900"},
        "produces": {"output": IDENTIFIER},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = northwest_territories_kinds().kind(IDENTIFIER)

    assert kind is NT428_STUDENT_LOAN_INTEREST_LINE_32
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
