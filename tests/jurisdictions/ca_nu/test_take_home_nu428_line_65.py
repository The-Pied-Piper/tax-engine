"""NU428 (2025) line 65, the volunteer firefighters and search and rescue credit, real parts.

Form text (Form NU428, CRA 5014-c-25e.txt): "Line 65 and line 62290: Tax credit for volunteer
firefighters and search and rescue volunteers Claim $722". Three steps, as line 30: the claim
checked (a blank read as 0, refused above 1), the printed $722 from the
`ca-nu/volunteer_firefighters_and_search_and_rescue_credit` dataset, and the amount times the claim.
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
    NU428_VOLUNTEER_FIREFIGHTERS_AND_SEARCH_AND_RESCUE_CREDIT_LINE_65,
)
from tests.jurisdictions.ca_nu.conftest import TakeHomeService
from tests.jurisdictions.ca_nu.support import nunavut_kinds
from tests.jurisdictions.ca_nu.tax_support import CHAIN_64, HEADER, compute, form, value
from tests.kinds import non_negative

D = Decimal
NU_PARTS = Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025"
PREFIX = "ca-nu/nu428_volunteer_firefighters_and_search_and_rescue_credit"
IDENTIFIER = f"{PREFIX}_line_65"
CLAIMED = f"{PREFIX}_claimed_line_65"
CHECKED = f"{PREFIX}_claimed_checked_line_65"
AMOUNT = "ca-nu/volunteer_firefighters_and_search_and_rescue_credit"
PART_NAME = "nu428_line_65.yaml"
PARTS = (*CHAIN_64, "nu428_line_65_input.yaml", PART_NAME)


def _sheet(take_home_service: TakeHomeService, given: dict[str, str] | None = None) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, "20000", given)


@pytest.mark.parametrize(
    ("given", "expected"),
    [({}, "0.00"), ({CLAIMED: "0"}, "0.00"), ({CLAIMED: "1"}, "722.00")],
)
def test_line_65_is_722_when_claimed_and_0_otherwise(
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
    assert part["form"] == {"name": "ca-nu/nu428"}
    return part


def test_the_part_is_a_yes_or_no_count_a_credit_amount_and_a_times_count_step() -> None:
    claim, amount, line = _part()["capabilities"]

    assert claim == {
        "name": "ca/yes_or_no_count",
        "title": "Volunteer firefighters and search and rescue volunteers credit claimed",
        "consumes": {"count": CLAIMED},
        "blank": {"count": "0"},
        "produces": {"output": CHECKED},
    }
    assert amount == {
        "name": "core/credit_amount",
        "title": "Volunteer firefighters and search and rescue volunteers credit before the claim",
        "params": {"amount": AMOUNT},
        "produces": {"output": AMOUNT},
    }
    assert line == {
        "name": "core/times_count",
        "title": "Tax credit for volunteer firefighters and search and rescue volunteers",
        "reference": "65",
        "unit": "ca/cad",
        "params": {"rounding": "ca-nu/cent_rounding"},
        "consumes": {"amount": AMOUNT, "count": CHECKED},
        "produces": {"output": IDENTIFIER},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = nunavut_kinds().kind(IDENTIFIER)

    assert kind is NU428_VOLUNTEER_FIREFIGHTERS_AND_SEARCH_AND_RESCUE_CREDIT_LINE_65
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
