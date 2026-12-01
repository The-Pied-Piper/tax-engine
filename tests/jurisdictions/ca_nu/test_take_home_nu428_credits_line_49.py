"""NU428 (2025) line 49, from the salary alone, real parts.

Form text (Form NU428, CRA 5014-c-25e.txt): "Line 49: Amount from line 13 of your federal Schedule
9 multiplied by 4% = ^". Two steps: a core/record_total of the Schedule 9 export (box A), then one
core/apply_rate (box B); the printed rate is a dataset figure.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nu
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_nu.catalog import (
    NU428_DONATIONS_AMOUNT_LINE_49,
    NU428_DONATIONS_CREDIT_AT_RATE_LINE_49,
)
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_nu.conftest import TakeHomeService
from tests.jurisdictions.ca_nu.credits_support import FEDERAL_PARTS, HEADER, compute, form, value
from tests.jurisdictions.ca_nu.support import nunavut_kinds
from tests.kinds import non_negative

D = Decimal
NU_PARTS = Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-nu/nu428_donations_credit_at_rate_line_49"
AMOUNT = "ca-nu/nu428_donations_amount_line_49"
LINE_12 = "ca/donations_and_gifts_line_12"
PART_NAME = "nu428_credits_line_49.yaml"

PARTS = (
    *FEDERAL_PARTS,
    *form_part_names("schedule_9"),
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
def test_line_49_at_a_salary(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D(expected)


@pytest.mark.parametrize(
    ("amount", "expected"),
    [["1000.00", "8.00"], ["5.00", "0.20"], ["250.00", "8.00"]],
)
def test_line_49_is_the_schedule_9_line_13_amount_at_the_printed_rate(
    take_home_service: TakeHomeService, amount: str, expected: str
) -> None:
    # By hand: Schedule 9 line 13 of a donation of `amount`, times 4%, half-up to the cent.
    sheet = _sheet(take_home_service, "20000", {LINE_12: amount})

    assert value(sheet, IDENTIFIER) == D(expected)


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NU_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nu/nu428_credits"}
    return part


def test_the_part_is_a_record_total_of_the_schedule_9_export_then_one_rate_step() -> None:
    first, second = _part()["capabilities"]

    assert first == {
        "name": "core/record_total",
        "title": "Amount from line 13 of your federal Schedule 9",
        "reference": "49 box A",
        "unit": "ca/cad",
        "consumes": {"records": "ca/schedule_9.donations_and_gifts_line_13"},
        "produces": {"output": AMOUNT},
    }
    assert second == {
        "name": "core/apply_rate",
        "reference": "49 box B",
        "unit": "ca/cad",
        "params": {"rate": "ca-nu/donations_credit_rate_line_49"},
        "consumes": {"base": AMOUNT},
        "blank": {"base": "0"},
        "produces": {"output": IDENTIFIER},
    }


def test_the_kinds_are_registered_non_negative_decimal_amount_kinds() -> None:
    for identifier, expected in (
        (IDENTIFIER, NU428_DONATIONS_CREDIT_AT_RATE_LINE_49),
        (AMOUNT, NU428_DONATIONS_AMOUNT_LINE_49),
    ):
        kind = nunavut_kinds().kind(identifier)

        assert kind is expected
        assert isinstance(kind, AmountKind)
        assert kind.value_type is Decimal
        assert non_negative(kind)
