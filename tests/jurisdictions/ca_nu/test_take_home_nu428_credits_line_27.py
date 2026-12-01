"""NU428 (2025) line 27, the pension income amount, refused above its printed maximum.

Form text (Form NU428, CRA 5014-c-25e.txt): "Line 27 and line 58360: Pension income amount (amount
from line 31400 of your return) (maximum $2,000)". No arithmetic is printed, so line 27 is an entry
line: the entered amount is refused above the printed maximum, not capped. The maximum is the
`ca-nu/pension_income_amount_maximum` dataset, supplied by a first `core/credit_amount` step with no
title and no line number; the second step, `core/at_most`, is line 27. A blank input is passed on as
blank.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nu
from tax_engine.domain.errors import InputAboveBoundError
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_nu.catalog import (
    NU428_PENSION_INCOME_AMOUNT_LINE_27,
    NU428_PENSION_INCOME_AMOUNT_MAXIMUM,
)
from tests.jurisdictions.ca_nu.conftest import TakeHomeService
from tests.jurisdictions.ca_nu.credits_support import FEDERAL_PARTS, HEADER, compute, form
from tests.jurisdictions.ca_nu.support import nunavut_kinds
from tests.kinds import non_negative

D = Decimal
NU_PARTS = Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-nu/nu428_pension_income_amount_line_27"
MAXIMUM = "ca-nu/nu428_pension_income_amount_maximum"
CLAIMED = "ca-nu/nu428_pension_income_amount_claimed_line_27"
PART_NAME = "nu428_credits_line_27.yaml"
PARTS = (*FEDERAL_PARTS, "nu428_credits_line_27_input.yaml", PART_NAME)


def _sheet(take_home_service: TakeHomeService, given: dict[str, str] | None = None) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, "20000", given)


@pytest.mark.parametrize("amount", ["2000", "250.50", "0"])
def test_an_amount_at_or_below_the_maximum_passes_unchanged(
    take_home_service: TakeHomeService, amount: str
) -> None:
    sheet = _sheet(take_home_service, {CLAIMED: amount})

    assert D(sheet.get(nunavut_kinds().kind(IDENTIFIER)).value) == D(amount)


@pytest.mark.parametrize("amount", ["2000.01", "5000"])
def test_an_amount_above_the_maximum_is_refused_not_capped(
    take_home_service: TakeHomeService, amount: str
) -> None:
    with pytest.raises(InputAboveBoundError):
        _sheet(take_home_service, {CLAIMED: amount})


def test_a_salary_only_run_leaves_line_27_blank(take_home_service: TakeHomeService) -> None:
    assert _sheet(take_home_service).get(nunavut_kinds().kind(IDENTIFIER)).is_blank


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NU_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nu/nu428_credits"}
    return part


def test_the_part_is_a_credit_amount_step_then_an_at_most_step() -> None:
    maximum, line = _part()["capabilities"]

    assert maximum == {
        "name": "core/credit_amount",
        "unit": "ca/cad",
        "params": {"amount": "ca-nu/pension_income_amount_maximum"},
        "produces": {"output": MAXIMUM},
    }
    assert line == {
        "name": "core/at_most",
        "title": "Pension income amount (amount from line 31400 of your return) (maximum $2,000)",
        "reference": "27",
        "unit": "ca/cad",
        "consumes": {"amount": CLAIMED, "bound": MAXIMUM},
        "blank": {"amount": "pass_on"},
        "produces": {"output": IDENTIFIER},
    }


def test_the_kinds_are_registered_non_negative_decimal_amount_kinds() -> None:
    for identifier, expected in (
        (IDENTIFIER, NU428_PENSION_INCOME_AMOUNT_LINE_27),
        (MAXIMUM, NU428_PENSION_INCOME_AMOUNT_MAXIMUM),
    ):
        kind = nunavut_kinds().kind(identifier)

        assert kind is expected
        assert isinstance(kind, AmountKind)
        assert kind.value_type is Decimal
        assert non_negative(kind)
