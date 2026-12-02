"""NT428 (2025) line 29, the disability amount for self, from the salary alone, real parts.

Form text (Form NT428, CRA 5012-c-25e.txt): "Line 29 and line 58440: Disability amount for self
(claim $14,469, or if you were under 18 years of age, use Worksheet NT428)". Three steps, as
Newfoundland and Labrador's line 40 for a filer 18 or older: the claim checked (a blank read as 0,
refused above 1), the printed $14,469 from the `ca-nt/disability_amount_self` dataset, and the
amount times the claim. The under-18 alternative, Worksheet NT428, is not built.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nt
from tax_engine.domain.errors import InputAboveBoundError
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_nt.catalog import NT428_DISABILITY_AMOUNT_FOR_SELF_LINE_29
from tests.jurisdictions.ca_nt.conftest import TakeHomeService
from tests.jurisdictions.ca_nt.credits_support import FEDERAL_PARTS, HEADER, compute, form, value
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds
from tests.kinds import non_negative

D = Decimal
NT_PARTS = Path(tax_engine.jurisdictions.ca_nt.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-nt/nt428_disability_amount_for_self_line_29"
CLAIMED = "ca-nt/nt428_disability_amount_for_self_claimed_line_29"
CHECKED = "ca-nt/nt428_disability_amount_for_self_claimed_checked_line_29"
AMOUNT = "ca-nt/disability_amount_self"
PART_NAME = "nt428_credits_line_29.yaml"
PARTS = (*FEDERAL_PARTS, "nt428_credits_line_29_input.yaml", PART_NAME)


def _sheet(take_home_service: TakeHomeService, given: dict[str, str] | None = None) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, "20000", given)


@pytest.mark.parametrize(
    ("given", "expected"),
    [({}, "0.00"), ({CLAIMED: "0"}, "0.00"), ({CLAIMED: "1"}, "14469.00")],
)
def test_line_29_is_14469_when_claimed_and_0_otherwise(
    take_home_service: TakeHomeService, given: dict[str, str], expected: str
) -> None:
    assert value(_sheet(take_home_service, given), IDENTIFIER) == D(expected)


def test_a_claim_above_1_is_refused(take_home_service: TakeHomeService) -> None:
    with pytest.raises(InputAboveBoundError):
        _sheet(take_home_service, {CLAIMED: "2"})


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nt/nt428_credits"}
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
        "title": (
            "Disability amount for self (claim $14,469, or if you were under 18 years of age, "
            "use Worksheet NT428)"
        ),
        "reference": "29",
        "unit": "ca/cad",
        "params": {"rounding": "ca-nt/cent_rounding"},
        "consumes": {"amount": AMOUNT, "count": CHECKED},
        "produces": {"output": IDENTIFIER},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = northwest_territories_kinds().kind(IDENTIFIER)

    assert kind is NT428_DISABILITY_AMOUNT_FOR_SELF_LINE_29
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
