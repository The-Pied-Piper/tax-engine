"""The Nunavut spouse or common-law partner amount (NU428 lines 11 to 13) end to end.

Nunavut, 2025, the real manifest. NU428 line 11 is the printed base 19,274.00, line 12
is the partner's net income (Schedule 5 line 4, asked once) and line 13 is line 11 less line 12, not
below 0; the form prints no maximum. Line 19 adds it to lines 9 and 10, and a blank line 12 is no
claim.

Hand-computed. Partner net income 0 gives 19,274.00; 10,000 gives 9,274.00; 30,000 is above the
base and gives 0.00. At $70,000 the credits at the printed 4% take 19,274.00 x 4% = 770.96 off the
Nunavut tax of 1,704.41, so line 66 is 933.45 (a partner of 10,000: 9,274.00 x 4% = 370.96 off,
1,333.45). The same partner answer also claims the federal spouse amount (Schedule 5 line 5), which
takes 2,338.70 (partner 0) or 888.70 (partner 10,000) off the federal tax, so total payable falls
from 7,643.90 by 2,338.70 + 770.96 = 3,109.66 to 4,534.24 (partner 10,000: by 888.70 + 370.96 =
1,259.66 to 6,384.24).

The rates. The amount is a printed figure, not a share of the filer's income, so it does not fall as
salary rises: a $100 raise still takes the marginal rate of itself, give or take the cent the tax is
held to.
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
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds

D = Decimal
NUNAVUT = JurisdictionCode("CA-NU")
PARTNER = "ca/spouse_net_income_line_4"
SPOUSE = "ca/spouse_or_common_law_partner_on_december_31"


def _sheets(salary: str, partner: str | None) -> TaxCalculationResult:
    kinds = artifact_kinds()
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if partner is not None:
        given.append(Artifact(kinds.kind(PARTNER), D(partner)))
        given.append(Artifact(kinds.kind(SPOUSE), 1))
    return build_tax_computation().compute(TaxCalculationRequest(NUNAVUT, 2025, tuple(given)))


@pytest.mark.parametrize(
    ("salary", "partner", "line_13", "line_19", "line_66", "total_payable"),
    [
        ("70000", "0", "19274.00", "38548.00", "933.45", "4534.24"),
        ("70000", "10000", "9274.00", "28548.00", "1333.45", "6384.24"),
        ("70000", "30000", "0.00", "19274.00", "1704.41", "7643.90"),
    ],
)
def test_the_partner_amount_reaches_line_19_and_the_nunavut_tax(
    salary: str, partner: str, line_13: str, line_19: str, line_66: str, total_payable: str
) -> None:
    kinds = artifact_kinds()
    sheets = _sheets(salary, partner)
    (credits,) = sheets["ca-nu/nu428_credits"]
    (nu428,) = sheets["ca-nu/nu428"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert credits.get(kinds.kind("ca-nu/nu428_spouse_net_income_line_12")).value == D(partner)
    assert credits.get(
        kinds.kind("ca-nu/nu428_spouse_or_common_law_partner_amount_line_13")
    ).value == D(line_13)
    assert credits.get(kinds.kind("ca-nu/nu428_credits_subtotal_line_19")).value == D(line_19)
    assert nu428.get(kinds.kind("ca-nu/nu428_nunavut_tax_line_66")).value == D(line_66)
    assert t1.get(kinds.kind("ca/total_payable")).value == D(total_payable)


def test_a_filer_with_no_partner_net_income_claims_nothing_and_nothing_else_moves() -> None:
    kinds = artifact_kinds()
    sheets = _sheets("70000", None)
    (credits,) = sheets["ca-nu/nu428_credits"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert credits.get(
        kinds.kind("ca-nu/nu428_spouse_or_common_law_partner_amount_line_13")
    ).is_blank
    assert credits.get(kinds.kind("ca-nu/nu428_credits_subtotal_line_19")).value == D("19274.00")
    assert t1.get(kinds.kind("ca/total_payable")).value == D("7643.90")


@pytest.mark.parametrize("salary", ["110000", "150000", "220000"])
def test_the_marginal_rate_with_a_partner_is_what_a_hundred_dollar_raise_takes(
    salary: str,
) -> None:
    inputs: dict[str, Decimal | int] = {PARTNER: D("0"), SPOUSE: 1}
    low = build_take_home().compute(
        TakeHomeRequest(NUNAVUT, 2025, D(salary), include_rates=True, inputs=inputs)
    )
    high = build_take_home().compute(TakeHomeRequest(NUNAVUT, 2025, D(salary) + 100, inputs=inputs))
    assert low.marginal_tax_rate is not None

    assert abs((high.income_tax - low.income_tax) / 100 - low.marginal_tax_rate.value) <= D(
        "0.0001"
    )
