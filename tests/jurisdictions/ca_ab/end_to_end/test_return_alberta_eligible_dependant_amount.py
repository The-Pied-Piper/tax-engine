"""The Alberta amount for an eligible dependant (AB428 lines 21 to 23) end to end.

Alberta, 2025, the real manifest. AB428 line 21 is the printed base 22,323.00, line 22 is the
dependant's net income (Schedule 5 line 30400, line 4, asked once) and line 23 is line 21 less line
22, not below 0; the form prints no maximum. Line 25 adds it to lines 16 and 17, and a blank line 22
is no claim. The amount is not claimed together with line 20 (the spouse amount): the federal form
refuses both only where its own amounts are above 0, so Alberta checks lines 20 and 23 too, for a
partner whose net income is between the federal basic personal amount and the Alberta base.

Hand-computed, as the spouse amount. Dependant net income 0 gives 22,323.00; 10,000 gives 12,323.00;
30,000 is above the base and gives 0.00. At $70,000 line 25 is 22,323.00 + 22,323.00 = 44,646.00,
and the credits at 8% take 22,323.00 x 8% = 1,785.84 off the Alberta tax of 3,598.12, so line 75 is
1,812.28 (a dependant of 10,000: 12,323.00 x 8% = 985.84 off, 2,612.28). The same dependant answer
also claims the federal amount for an eligible dependant (Schedule 5 line 30400 line 5, 16,129.00),
which takes a further 2,338.70 off the federal tax, so total payable falls from 11,183.76 by
2,338.70 + 1,785.84 = 4,124.54 to 7,059.22. A $200,000 salary has the same Alberta credit, so line
75 falls from 17,680.36 to 15,894.52.

The rates. The amount is a printed figure, not a share of the filer's income, so it does not fall as
salary rises: the Alberta part of the marginal rate is the one without a dependant, and a $100 raise
still takes the marginal rate of itself, give or take the cent the tax is held to.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine import build_take_home, build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.models.calculation_result import TaxCalculationResult
from tax_engine.application.models.take_home_request import TakeHomeRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import InputBelowBoundError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds

D = Decimal
ALBERTA = JurisdictionCode("CA-AB")
DEPENDANT = "ca/eligible_dependant_net_income_line_4"
PARTNER = "ca/spouse_net_income_line_4"
SPOUSE = "ca/spouse_or_common_law_partner_on_december_31"
LIVED_WITH = "ca/partner_lived_with_supported_or_supported_by"


def _sheets(
    salary: str, dependant: str | None, partner: str | None = None, lived_with: int = 0
) -> TaxCalculationResult:
    kinds = artifact_kinds()
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if dependant is not None:
        given.append(Artifact(kinds.kind(DEPENDANT), D(dependant)))
    if partner is not None:
        given.append(Artifact(kinds.kind(PARTNER), D(partner)))
        given.append(Artifact(kinds.kind(SPOUSE), 1))
        given.append(Artifact(kinds.kind(LIVED_WITH), lived_with))
    return build_tax_computation().compute(TaxCalculationRequest(ALBERTA, 2025, tuple(given)))


@pytest.mark.parametrize(
    ("salary", "dependant", "line_23", "line_25", "line_75", "total_payable"),
    [
        ("70000", "0", "22323.00", "44646.00", "1812.28", "7059.22"),
        ("70000", "10000", "12323.00", "34646.00", "2612.28", "9309.22"),
        ("70000", "30000", "0.00", "22323.00", "3598.12", "11183.76"),
        ("200000", "0", "22323.00", "44646.00", "15894.52", "53087.82"),
    ],
)
def test_the_dependant_amount_reaches_line_25_and_the_alberta_tax(
    salary: str, dependant: str, line_23: str, line_25: str, line_75: str, total_payable: str
) -> None:
    kinds = artifact_kinds()
    sheets = _sheets(salary, dependant)
    (credits,) = sheets["ca-ab/ab428_credits"]
    (ab428,) = sheets["ca-ab/ab428"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert credits.get(kinds.kind("ca-ab/ab428_eligible_dependant_net_income_line_22")).value == D(
        dependant
    )
    assert credits.get(kinds.kind("ca-ab/ab428_eligible_dependant_amount_line_23")).value == D(
        line_23
    )
    assert credits.get(kinds.kind("ca-ab/ab428_credits_subtotal_line_25")).value == D(line_25)
    assert ab428.get(kinds.kind("ca-ab/ab428_alberta_tax_line_75")).value == D(line_75)
    assert t1.get(kinds.kind("ca/total_payable")).value == D(total_payable)


def test_a_filer_with_no_dependant_net_income_claims_nothing_and_nothing_else_moves() -> None:
    kinds = artifact_kinds()
    sheets = _sheets("70000", None)
    (credits,) = sheets["ca-ab/ab428_credits"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert credits.get(kinds.kind("ca-ab/ab428_eligible_dependant_amount_line_23")).is_blank
    assert credits.get(kinds.kind("ca-ab/ab428_credits_subtotal_line_25")).value == D("22323.00")
    assert t1.get(kinds.kind("ca/total_payable")).value == D("11183.76")


@pytest.mark.parametrize(
    ("dependant", "partner"), [("0", "17000"), ("0", "22322.99"), ("17000", "0"), ("5000", "22000")]
)
def test_an_amount_claimed_on_line_20_and_line_23_is_refused(dependant: str, partner: str) -> None:
    with pytest.raises(InputBelowBoundError, match="ca-ab/ab428_eligible_dependant_claim_allowed"):
        _sheets("80000", dependant, partner)


def test_a_partner_lived_with_refuses_the_dependant_amount_even_beside_a_partner_of_30000() -> None:
    with pytest.raises(InputBelowBoundError, match="ca-ab/ab428_eligible_dependant_claim_allowed"):
        _sheets("80000", "17000", "30000", lived_with=1)


def test_a_partner_not_lived_with_leaves_the_dependant_amount_allowed() -> None:
    kinds = artifact_kinds()
    (credits,) = _sheets("80000", "17000", "30000")["ca-ab/ab428_credits"]

    assert credits.get(kinds.kind("ca-ab/ab428_eligible_dependant_amount_allowed")).value == D(
        "5323.00"
    )


@pytest.mark.parametrize(("dependant", "partner"), [("0", "22323"), ("0", "30000")])
def test_a_partner_amount_of_nothing_leaves_line_23_allowed(dependant: str, partner: str) -> None:
    kinds = artifact_kinds()
    (credits,) = _sheets("80000", dependant, partner)["ca-ab/ab428_credits"]

    assert credits.get(kinds.kind("ca-ab/ab428_spouse_amount_line_20")).value == D("0.00")
    assert credits.get(kinds.kind("ca-ab/ab428_eligible_dependant_amount_allowed")).value == D(
        "22323.00"
    )


@pytest.mark.parametrize("salary", ["110000", "150000", "220000"])
def test_the_marginal_rate_with_a_dependant_is_what_a_hundred_dollar_raise_takes(
    salary: str,
) -> None:
    inputs = {DEPENDANT: D("0")}
    low = build_take_home().compute(
        TakeHomeRequest(ALBERTA, 2025, D(salary), include_rates=True, inputs=inputs)
    )
    high = build_take_home().compute(TakeHomeRequest(ALBERTA, 2025, D(salary) + 100, inputs=inputs))
    assert low.marginal_tax_rate is not None

    assert abs((high.income_tax - low.income_tax) / 100 - low.marginal_tax_rate.value) <= D(
        "0.0001"
    )
