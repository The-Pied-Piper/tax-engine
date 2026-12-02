"""NT428 (2025) line 65, the political contribution tax credit, refused above its printed maximum.

Form text (Form NT428, CRA 5012-c-25e.txt): "Line 65: Northwest Territories political contribution
tax credit (use Worksheet NT428) (maximum $500)". No arithmetic is printed, so line 65 is an entry
line: the entered amount is refused above the printed maximum, not capped. The maximum is the
`ca-nt/political_contribution_tax_credit_maximum` dataset, supplied by a first `core/credit_amount`
step with no title and no line number; the second step, `core/at_most`, is line 65. A blank input is
passed on as blank.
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
from tax_engine.jurisdictions.ca_nt.catalog import (
    NT428_POLITICAL_CONTRIBUTION_TAX_CREDIT_LINE_65,
    NT428_POLITICAL_CONTRIBUTION_TAX_CREDIT_MAXIMUM,
)
from tests.jurisdictions.ca_nt.conftest import TakeHomeService
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds
from tests.jurisdictions.ca_nt.tax_support import BASE_PARTS, HEADER, compute, form
from tests.kinds import non_negative

D = Decimal
NT_PARTS = Path(tax_engine.jurisdictions.ca_nt.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-nt/nt428_political_contribution_tax_credit_line_65"
MAXIMUM = "ca-nt/nt428_political_contribution_tax_credit_maximum"
CLAIMED = "ca-nt/nt428_political_contribution_tax_credit_claimed_line_65"
PART_NAME = "nt428_line_65.yaml"
PARTS = (*BASE_PARTS, "nt428_line_65_input.yaml", PART_NAME)


def _sheet(take_home_service: TakeHomeService, given: dict[str, str] | None = None) -> Any:
    service = take_home_service(
        HEADER, form(IDENTIFIER, "ca-nt/nt428_tax_on_taxable_income_line_8"), *PARTS
    )
    return compute(service, "20000", given)


@pytest.mark.parametrize("amount", ["500", "250.50", "0"])
def test_an_amount_at_or_below_the_maximum_passes_unchanged(
    take_home_service: TakeHomeService, amount: str
) -> None:
    sheet = _sheet(take_home_service, {CLAIMED: amount})

    assert D(sheet.get(northwest_territories_kinds().kind(IDENTIFIER)).value) == D(amount)


@pytest.mark.parametrize("amount", ["500.01", "5000"])
def test_an_amount_above_the_maximum_is_refused_not_capped(
    take_home_service: TakeHomeService, amount: str
) -> None:
    with pytest.raises(InputAboveBoundError):
        _sheet(take_home_service, {CLAIMED: amount})


def test_a_salary_only_run_leaves_line_26_blank(take_home_service: TakeHomeService) -> None:
    assert _sheet(take_home_service).get(northwest_territories_kinds().kind(IDENTIFIER)).is_blank


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nt/nt428"}
    return part


def test_the_part_is_a_credit_amount_step_then_an_at_most_step() -> None:
    maximum, line = _part()["capabilities"]

    assert maximum == {
        "name": "core/credit_amount",
        "unit": "ca/cad",
        "params": {"amount": "ca-nt/political_contribution_tax_credit_maximum"},
        "produces": {"output": MAXIMUM},
    }
    assert line == {
        "name": "core/at_most",
        "title": (
            "Northwest Territories political contribution tax credit (use Worksheet NT428) "
            "(maximum $500)"
        ),
        "reference": "65",
        "unit": "ca/cad",
        "consumes": {"amount": CLAIMED, "bound": MAXIMUM},
        "blank": {"amount": "pass_on"},
        "produces": {"output": IDENTIFIER},
    }


def test_the_kinds_are_registered_non_negative_decimal_amount_kinds() -> None:
    for identifier, expected in (
        (IDENTIFIER, NT428_POLITICAL_CONTRIBUTION_TAX_CREDIT_LINE_65),
        (MAXIMUM, NT428_POLITICAL_CONTRIBUTION_TAX_CREDIT_MAXIMUM),
    ):
        kind = northwest_territories_kinds().kind(identifier)

        assert kind is expected
        assert isinstance(kind, AmountKind)
        assert kind.value_type is Decimal
        assert non_negative(kind)
