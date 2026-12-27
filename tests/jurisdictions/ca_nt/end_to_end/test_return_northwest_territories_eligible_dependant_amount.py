"""The Northwest Territories amount for an eligible dependant (NT428 lines 14 to 16) end to end.

Northwest Territories, 2025, the real manifest. NT428 line 14 is the printed base 17,842.00, line 15
is the dependant's net income (Schedule 5 line 30400 line 4, asked once) and line 16 is line 14 less
line 15, not below 0; the form prints no maximum. Line 18 adds it to lines 9 and 10, and a blank
line 15 is no claim.

Hand-computed. Dependant net income 0 gives 17,842.00; 10,000 gives 7,842.00; 30,000 is above the
base and gives 0.00. At $70,000 the credits at the printed 5.9% take 17,842.00 x 5.9% = 1,052.68 off
the Northwest Territories tax of 2,558.75, so line 66 is 1,506.07 (a dependant of 10,000: 7,842.00 x
5.9% = 462.68 off, 2,096.07). The same dependant answer also claims the federal amount for an
eligible dependant (Schedule 5 line 30400 line 5), which takes 2,338.70 (dependant 0) or 888.70
(dependant 10,000) off the federal tax, so total payable falls from 8,498.24 by 2,338.70 + 1,052.68
= 3,391.38 to 5,106.86 (dependant 10,000: by 888.70 + 462.68 = 1,351.38 to 7,146.86).

The rates. The amount is a printed figure, not a share of the filer's income, so it does not fall as
salary rises: a $100 raise still takes the marginal rate of itself, give or take the cent the tax is
held to.
"""

from __future__ import annotations

from decimal import Decimal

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
NORTHWEST_TERRITORIES = JurisdictionCode("CA-NT")
DEPENDANT = "ca/eligible_dependant_net_income_line_4"


def _sheets(salary: str, dependant: str | None) -> TaxCalculationResult:
    kinds = artifact_kinds()
    given = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if dependant is not None:
        given.append(Artifact(kinds.kind(DEPENDANT), D(dependant)))
    return build_tax_computation().compute(
        TaxCalculationRequest(NORTHWEST_TERRITORIES, 2025, tuple(given))
    )


@pytest.mark.parametrize(
    ("salary", "dependant", "line_16", "line_18", "line_66", "total_payable"),
    [
        ("70000", "0", "17842.00", "35684.00", "1506.07", "5106.86"),
        ("70000", "10000", "7842.00", "25684.00", "2096.07", "7146.86"),
        ("70000", "30000", "0.00", "17842.00", "2558.75", "8498.24"),
    ],
)
def test_the_dependant_amount_reaches_line_18_and_the_northwest_territories_tax(
    salary: str, dependant: str, line_16: str, line_18: str, line_66: str, total_payable: str
) -> None:
    kinds = artifact_kinds()
    sheets = _sheets(salary, dependant)
    (credits,) = sheets["ca-nt/nt428_credits"]
    (nt428,) = sheets["ca-nt/nt428"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert credits.get(kinds.kind("ca-nt/nt428_eligible_dependant_net_income_line_15")).value == D(
        dependant
    )
    assert credits.get(kinds.kind("ca-nt/nt428_eligible_dependant_amount_line_16")).value == D(
        line_16
    )
    assert credits.get(kinds.kind("ca-nt/nt428_credits_subtotal_line_18")).value == D(line_18)
    assert nt428.get(kinds.kind("ca-nt/nt428_northwest_territories_tax_line_66")).value == D(
        line_66
    )
    assert t1.get(kinds.kind("ca/total_payable")).value == D(total_payable)


def test_a_filer_with_no_dependant_net_income_claims_nothing_and_nothing_else_moves() -> None:
    kinds = artifact_kinds()
    sheets = _sheets("70000", None)
    (credits,) = sheets["ca-nt/nt428_credits"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert credits.get(kinds.kind("ca-nt/nt428_eligible_dependant_amount_line_16")).is_blank
    assert credits.get(kinds.kind("ca-nt/nt428_credits_subtotal_line_18")).value == D("17842.00")
    assert t1.get(kinds.kind("ca/total_payable")).value == D("8498.24")


@pytest.mark.parametrize("salary", ["110000", "150000", "220000"])
def test_the_marginal_rate_with_a_dependant_is_what_a_hundred_dollar_raise_takes(
    salary: str,
) -> None:
    inputs = {DEPENDANT: D("0")}
    low = build_take_home().compute(
        TakeHomeRequest(NORTHWEST_TERRITORIES, 2025, D(salary), include_rates=True, inputs=inputs)
    )
    high = build_take_home().compute(
        TakeHomeRequest(NORTHWEST_TERRITORIES, 2025, D(salary) + 100, inputs=inputs)
    )
    assert low.marginal_tax_rate is not None

    assert abs((high.income_tax - low.income_tax) / 100 - low.marginal_tax_rate.value) <= D(
        "0.0001"
    )


# The guide allows line 58160 only when the rules for line 30400 are met, and Schedule 5 allows
# line 30400 only with no amount on line 30300. A partner net income between the federal basic
# personal amount and the territorial base of 17,842 makes line 13 above 0 while the federal
# spouse amount is 0, so Schedule 5 alone does not catch the pair.
PARTNER = "ca/spouse_net_income_line_4"
SPOUSE = "ca/spouse_or_common_law_partner_on_december_31"


def _both_claimed(partner: str, dependant: str, lived_with: int | None = 0) -> TaxCalculationResult:
    kinds = artifact_kinds()
    given = [
        Artifact(EMPLOYMENT_INCOME, D("70000")),
        Artifact(kinds.kind(PARTNER), D(partner)),
        Artifact(kinds.kind(SPOUSE), 1),
        Artifact(kinds.kind(DEPENDANT), D(dependant)),
    ]
    # A filer who had a partner claims the dependant only if not living with them.
    if lived_with is not None:
        given.append(
            Artifact(kinds.kind("ca/partner_lived_with_supported_or_supported_by"), lived_with)
        )
    return build_tax_computation().compute(
        TaxCalculationRequest(NORTHWEST_TERRITORIES, 2025, tuple(given))
    )


@pytest.mark.parametrize("partner", ["17000", "0"])
def test_the_dependant_amount_is_refused_when_the_territorial_spouse_amount_is_claimed(
    partner: str,
) -> None:
    with pytest.raises(InputBelowBoundError, match="ca-nt/nt428_eligible_dependant_claim_allowed"):
        _both_claimed(partner, "17000")


def test_the_dependant_amount_is_credited_when_the_partner_is_above_the_territorial_base() -> None:
    kinds = artifact_kinds()
    (credits,) = _both_claimed("18000", "10000")["ca-nt/nt428_credits"]

    assert credits.get(kinds.kind("ca-nt/nt428_eligible_dependant_amount_allowed")).value == D(
        "7842.00"
    )


# Schedule 5 line 30400: "You did not have a spouse or common-law partner or, if you did, you were
# not living with them, supporting them, or being supported by them". A partner above the
# territorial base leaves line 13 at 0, and a dependant net income of 17,000 is above the federal
# basic personal amount, so only the lived-with leg refuses the territorial amount.
@pytest.mark.parametrize("lived_with", [1, None])
def test_the_dependant_amount_is_refused_beside_a_partner_lived_with(
    lived_with: int | None,
) -> None:
    with pytest.raises(InputBelowBoundError, match="ca-nt/nt428_eligible_dependant_claim_allowed"):
        _both_claimed("20000", "17000", lived_with)
