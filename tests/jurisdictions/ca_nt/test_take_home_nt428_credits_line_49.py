"""NT428 (2025) line 49, from the salary alone, real parts.

Form text (Form NT428, CRA 5012-c-25e.txt): "Line 49: Amount from line 14 of your federal Schedule
9 multiplied by 14.05% = ^". Two steps: a core/record_total of the Schedule 9 export (box A), then
one core/apply_rate (box B); the printed rate is a dataset figure.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nt
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_nt.catalog import (
    NT428_DONATIONS_AMOUNT_LINE_49,
    NT428_DONATIONS_CREDIT_AT_RATE_LINE_49,
)
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_nt.conftest import TakeHomeService
from tests.jurisdictions.ca_nt.credits_support import FEDERAL_PARTS, HEADER, compute, form, value
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds
from tests.kinds import non_negative

D = Decimal
NT_PARTS = Path(tax_engine.jurisdictions.ca_nt.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-nt/nt428_donations_credit_at_rate_line_49"
AMOUNT = "ca-nt/nt428_donations_amount_line_49"
LINE_12 = "ca/donations_and_gifts_line_12"
PART_NAME = "nt428_credits_line_49.yaml"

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
    [["1000.00", "112.40"], ["5.00", "0.00"], ["250.00", "7.03"]],
)
def test_line_49_is_the_schedule_9_line_14_amount_at_the_printed_rate(
    take_home_service: TakeHomeService, amount: str, expected: str
) -> None:
    # By hand: Schedule 9 line 14 of a donation of `amount`, times 14.05%, half-up to the cent.
    sheet = _sheet(take_home_service, "20000", {LINE_12: amount})

    assert value(sheet, IDENTIFIER) == D(expected)


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nt/nt428_credits"}
    return part


def test_the_part_is_a_record_total_of_the_schedule_9_export_then_one_rate_step() -> None:
    first, second = _part()["capabilities"]

    assert first == {
        "name": "core/record_total",
        "title": "Amount from line 14 of your federal Schedule 9",
        "reference": "49 box A",
        "unit": "ca/cad",
        "consumes": {"records": "ca/schedule_9.donations_and_gifts_line_14"},
        "produces": {"output": AMOUNT},
    }
    assert second == {
        "name": "core/apply_rate",
        "reference": "49 box B",
        "unit": "ca/cad",
        "params": {"rate": "ca-nt/donations_credit_rate_line_49"},
        "consumes": {"base": AMOUNT},
        "blank": {"base": "0"},
        "produces": {"output": IDENTIFIER},
    }


def test_the_kinds_are_registered_non_negative_decimal_amount_kinds() -> None:
    for identifier, expected in (
        (IDENTIFIER, NT428_DONATIONS_CREDIT_AT_RATE_LINE_49),
        (AMOUNT, NT428_DONATIONS_AMOUNT_LINE_49),
    ):
        kind = northwest_territories_kinds().kind(identifier)

        assert kind is expected
        assert isinstance(kind, AmountKind)
        assert kind.value_type is Decimal
        assert non_negative(kind)
