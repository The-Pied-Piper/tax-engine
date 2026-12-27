"""The Nunavut amount for an eligible dependant (NU428 lines 14 to 16) end to end.

Nunavut, 2025, the real manifest. NU428 line 14 is the printed base 19,274.00, line 15 is the
dependant's net income (Schedule 5 line 30400 line 4, asked once) and line 16 is line 14 less line
15, not below 0; the form prints no maximum. Line 19 adds it to lines 9 and 10, and a blank line 15
is no claim. An amount on line 13 and on line 16 together is refused: Schedule 5 compares only the
federal amounts, so the territorial pair has its own check.

Hand-computed, as the spouse amount: dependant net income 0 gives 19,274.00; 10,000 gives 9,274.00;
30,000 is above the base and gives 0.00. At $70,000 the credits at the printed 4% take 19,274.00 x
4% = 770.96 off the Nunavut tax of 1,704.41, so line 66 is 933.45 (10,000: 9,274.00 x 4% = 370.96
off, 1,333.45). The total payable also falls by the federal eligible dependant amount, whose
figures the federal tests own; they are the values pinned below.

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
NUNAVUT = JurisdictionCode("CA-NU")
DEPENDANT = "ca/eligible_dependant_net_income_line_4"


def _sheets(salary: str, dependant: str | None) -> TaxCalculationResult:
    kinds = artifact_kinds()
    given = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if dependant is not None:
        given.append(Artifact(kinds.kind(DEPENDANT), D(dependant)))
    return build_tax_computation().compute(TaxCalculationRequest(NUNAVUT, 2025, tuple(given)))


@pytest.mark.parametrize(
    ("salary", "dependant", "line_16", "line_19", "line_66", "total_payable"),
    [
        ("70000", "0", "19274.00", "38548.00", "933.45", "4534.24"),
        ("70000", "10000", "9274.00", "28548.00", "1333.45", "6384.24"),
        ("70000", "30000", "0.00", "19274.00", "1704.41", "7643.90"),
    ],
)
def test_the_dependant_amount_reaches_line_19_and_the_nunavut_tax(
    salary: str, dependant: str, line_16: str, line_19: str, line_66: str, total_payable: str
) -> None:
    kinds = artifact_kinds()
    sheets = _sheets(salary, dependant)
    (credits,) = sheets["ca-nu/nu428_credits"]
    (dependant_form,) = sheets["ca-nu/nu428_eligible_dependant"]
    (nu428,) = sheets["ca-nu/nu428"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert dependant_form.get(
        kinds.kind("ca-nu/nu428_eligible_dependant_net_income_line_15")
    ).value == D(dependant)
    assert credits.get(
        kinds.kind("ca-nu/nu428_eligible_dependant_amount_copied_line_16")
    ).value == D(line_16)
    assert credits.get(kinds.kind("ca-nu/nu428_credits_subtotal_line_19")).value == D(line_19)
    assert nu428.get(kinds.kind("ca-nu/nu428_nunavut_tax_line_66")).value == D(line_66)
    assert t1.get(kinds.kind("ca/total_payable")).value == D(total_payable)


def test_a_filer_with_no_dependant_net_income_claims_nothing_and_nothing_else_moves() -> None:
    kinds = artifact_kinds()
    sheets = _sheets("70000", None)
    (credits,) = sheets["ca-nu/nu428_credits"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert credits.get(kinds.kind("ca-nu/nu428_eligible_dependant_amount_copied_line_16")).is_blank
    assert credits.get(kinds.kind("ca-nu/nu428_credits_subtotal_line_19")).value == D("19274.00")
    assert t1.get(kinds.kind("ca/total_payable")).value == D("7643.90")


@pytest.mark.parametrize("salary", ["110000", "150000", "220000"])
def test_the_marginal_rate_with_a_dependant_is_what_a_hundred_dollar_raise_takes(
    salary: str,
) -> None:
    inputs = {DEPENDANT: D("0")}
    low = build_take_home().compute(
        TakeHomeRequest(NUNAVUT, 2025, D(salary), include_rates=True, inputs=inputs)
    )
    high = build_take_home().compute(TakeHomeRequest(NUNAVUT, 2025, D(salary) + 100, inputs=inputs))
    assert low.marginal_tax_rate is not None

    assert abs((high.income_tax - low.income_tax) / 100 - low.marginal_tax_rate.value) <= D(
        "0.0001"
    )


# The guide allows line 58160 only when the rules for line 30400 are met, and Schedule 5 allows
# line 30400 only with no amount on line 30300. A partner net income between the federal basic
# personal amount and the territorial base of 19,274 makes line 13 above 0 while the federal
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
    return build_tax_computation().compute(TaxCalculationRequest(NUNAVUT, 2025, tuple(given)))


@pytest.mark.parametrize(
    ("partner", "dependant"), [("17000", "17000"), ("19273.99", "17000"), ("17000", "-100")]
)
def test_the_dependant_amount_is_refused_when_the_territorial_spouse_amount_is_claimed(
    partner: str, dependant: str
) -> None:
    with pytest.raises(InputBelowBoundError, match="ca-nu/nu428_eligible_dependant_claim_allowed"):
        _both_claimed(partner, dependant)


def test_the_dependant_amount_is_credited_when_the_partner_is_above_the_territorial_base() -> None:
    kinds = artifact_kinds()
    (credits,) = _both_claimed("20000", "10000")["ca-nu/nu428_credits"]

    assert credits.get(kinds.kind("ca-nu/nu428_eligible_dependant_amount_allowed")).value == D(
        "9274.00"
    )


# Schedule 5 line 30400: "You did not have a spouse or common-law partner or, if you did, you were
# not living with them, supporting them, or being supported by them". A partner above the
# territorial base leaves line 13 at 0, and a dependant net income of 17,000 is above the federal
# basic personal amount, so only the lived-with leg refuses the territorial amount.
@pytest.mark.parametrize("lived_with", [1, None])
def test_the_dependant_amount_is_refused_beside_a_partner_lived_with(
    lived_with: int | None,
) -> None:
    with pytest.raises(InputBelowBoundError, match="ca-nu/nu428_eligible_dependant_claim_allowed"):
        _both_claimed("20000", "17000", lived_with)
