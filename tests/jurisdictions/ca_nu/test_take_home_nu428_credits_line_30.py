"""NU428 (2025) line 30, the disability amount for self, from the salary alone, real parts.

Form text (Form NU428, CRA 5014-c-25e.txt): "Line 30 and line 58440: Disability amount for self
(claim $16,405 or, if you were under 18 years of age, use Worksheet NU428)". Three steps, as
Newfoundland and Labrador's line 40 for a filer 18 or older: the claim checked (a blank read as 0,
refused above 1), the printed $16,405 from the `ca-nu/disability_amount_self` dataset, and the
amount times the claim. The under-18 alternative, Worksheet NU428, is not built.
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
from tax_engine.jurisdictions.ca_nu.catalog import NU428_DISABILITY_AMOUNT_FOR_SELF_LINE_30
from tests.jurisdictions.ca_nu.conftest import TakeHomeService
from tests.jurisdictions.ca_nu.credits_support import FEDERAL_PARTS, HEADER, compute, form, value
from tests.jurisdictions.ca_nu.support import nunavut_kinds
from tests.kinds import non_negative

D = Decimal
NU_PARTS = Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-nu/nu428_disability_amount_for_self_line_30"
CLAIMED = "ca-nu/nu428_disability_amount_for_self_claimed_line_30"
CHECKED = "ca-nu/nu428_disability_amount_for_self_claimed_checked_line_30"
AMOUNT = "ca-nu/disability_amount_self"
PART_NAME = "nu428_credits_line_30.yaml"
PARTS = (*FEDERAL_PARTS, "nu428_credits_line_30_input.yaml", PART_NAME)


def _sheet(take_home_service: TakeHomeService, given: dict[str, str] | None = None) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, "20000", given)


@pytest.mark.parametrize(
    ("given", "expected"),
    [({}, "0.00"), ({CLAIMED: "0"}, "0.00"), ({CLAIMED: "1"}, "16405.00")],
)
def test_line_30_is_16405_when_claimed_and_0_otherwise(
    take_home_service: TakeHomeService, given: dict[str, str], expected: str
) -> None:
    assert value(_sheet(take_home_service, given), IDENTIFIER) == D(expected)


def test_a_claim_above_1_is_refused(take_home_service: TakeHomeService) -> None:
    with pytest.raises(InputAboveBoundError):
        _sheet(take_home_service, {CLAIMED: "2"})


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NU_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nu/nu428_credits"}
    return part


def test_the_part_is_a_yes_or_no_count_a_credit_amount_and_a_times_count_step() -> None:
    claim, amount, line = _part()["capabilities"]

    assert claim == {
        "name": "ca/yes_or_no_count",
        "title": "Disability amount for self claimed",
        "consumes": {"count": CLAIMED},
        "blank": {"count": "0"},
        "produces": {"output": CHECKED},
    }
    assert amount == {
        "name": "core/credit_amount",
        "title": "Disability amount for self before the claim",
        "params": {"amount": AMOUNT},
        "produces": {"output": AMOUNT},
    }
    assert line == {
        "name": "core/times_count",
        "title": "Disability amount for self",
        "reference": "30",
        "unit": "ca/cad",
        "params": {"rounding": "ca-nu/cent_rounding"},
        "consumes": {"amount": AMOUNT, "count": CHECKED},
        "produces": {"output": IDENTIFIER},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = nunavut_kinds().kind(IDENTIFIER)

    assert kind is NU428_DISABILITY_AMOUNT_FOR_SELF_LINE_30
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
