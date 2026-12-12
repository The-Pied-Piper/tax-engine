"""The Northwest Territories spouse or common-law partner amount (NT428 lines 11 to 13) end to end.

Northwest Territories, 2025, the real manifest. NT428 line 11 is the printed base 17,842.00, line 12
is the partner's net income (Schedule 5 line 4, asked once) and line 13 is line 11 less line 12, not
below 0; the form prints no maximum. Line 18 adds it to lines 9 and 10, and a blank line 12 is no
claim.

Hand-computed. Partner net income 0 gives 17,842.00; 10,000 gives 7,842.00; 30,000 is above the
base and gives 0.00. At $70,000 the credits at the printed 5.9% take 17,842.00 x 5.9% = 1,052.68 off
the Northwest Territories tax of 2,558.75, so line 66 is 1,506.07 (a partner of 10,000: 7,842.00 x
5.9% = 462.68 off, 2,096.07). The same partner answer also claims the federal spouse amount
(Schedule 5 line 5), which takes 2,338.70 (partner 0) or 888.70 (partner 10,000) off the federal
tax, so total payable falls from 8,498.24 by 2,338.70 + 1,052.68 = 3,391.38 to 5,106.86 (partner
10,000: by 888.70 + 462.68 = 1,351.38 to 7,146.86).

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
NORTHWEST_TERRITORIES = JurisdictionCode("CA-NT")
PARTNER = "ca/spouse_net_income_line_4"
SPOUSE = "ca/spouse_or_common_law_partner_on_december_31"


def _sheets(salary: str, partner: str | None) -> TaxCalculationResult:
    kinds = artifact_kinds()
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if partner is not None:
        given.append(Artifact(kinds.kind(PARTNER), D(partner)))
        given.append(Artifact(kinds.kind(SPOUSE), 1))
    return build_tax_computation().compute(
        TaxCalculationRequest(NORTHWEST_TERRITORIES, 2025, tuple(given))
    )


@pytest.mark.parametrize(
    ("salary", "partner", "line_13", "line_18", "line_66", "total_payable"),
    [
        ("70000", "0", "17842.00", "35684.00", "1506.07", "5106.86"),
        ("70000", "10000", "7842.00", "25684.00", "2096.07", "7146.86"),
        ("70000", "30000", "0.00", "17842.00", "2558.75", "8498.24"),
    ],
)
def test_the_partner_amount_reaches_line_18_and_the_northwest_territories_tax(
    salary: str, partner: str, line_13: str, line_18: str, line_66: str, total_payable: str
) -> None:
    kinds = artifact_kinds()
    sheets = _sheets(salary, partner)
    (credits,) = sheets["ca-nt/nt428_credits"]
    (nt428,) = sheets["ca-nt/nt428"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert credits.get(kinds.kind("ca-nt/nt428_spouse_net_income_line_12")).value == D(partner)
    assert credits.get(
        kinds.kind("ca-nt/nt428_spouse_or_common_law_partner_amount_line_13")
    ).value == D(line_13)
    assert credits.get(kinds.kind("ca-nt/nt428_credits_subtotal_line_18")).value == D(line_18)
    assert nt428.get(kinds.kind("ca-nt/nt428_northwest_territories_tax_line_66")).value == D(
        line_66
    )
    assert t1.get(kinds.kind("ca/total_payable")).value == D(total_payable)


def test_a_filer_with_no_partner_net_income_claims_nothing_and_nothing_else_moves() -> None:
    kinds = artifact_kinds()
    sheets = _sheets("70000", None)
    (credits,) = sheets["ca-nt/nt428_credits"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert credits.get(
        kinds.kind("ca-nt/nt428_spouse_or_common_law_partner_amount_line_13")
    ).is_blank
    assert credits.get(kinds.kind("ca-nt/nt428_credits_subtotal_line_18")).value == D("17842.00")
    assert t1.get(kinds.kind("ca/total_payable")).value == D("8498.24")


@pytest.mark.parametrize("salary", ["110000", "150000", "220000"])
def test_the_marginal_rate_with_a_partner_is_what_a_hundred_dollar_raise_takes(
    salary: str,
) -> None:
    inputs: dict[str, Decimal | int] = {PARTNER: D("0"), SPOUSE: 1}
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
