"""The Ontario spouse or common-law partner amount (ON428 lines 11 to 13) end to end.

Ontario, 2025, the real manifest. ON428 line 11 is the printed base 11,905.00, line 12 is the
partner's net income (Schedule 5 line 4, asked once) and line 13 is line 11 less line 12, not below
0, held to the printed maximum 10,823.00. Line 18 adds it to lines 9 and 10, and a blank line 12 is
no claim.

Hand-computed. Partner net income 0 and 1,082.00 both give 10,823.00 (11,905.00 less 1,082.00 is
the maximum); 10,000 gives 1,905.00; 12,000 is above the base and gives 0.00. At $70,000 line 18 is
12,747.00 + 10,823.00 = 23,570.00 and the credit at 5.05% is 546.56 more than the 643.72 on line 9
alone, so line 90 falls from 3,911.45 to 3,364.89. A $300,000 salary pays the Ontario surtax on that
tax (20% and 36%), so the same 546.56 takes 546.56 x 1.56 = 852.63 off the total payable, from
113,017.67 to 112,165.04.

The rates. The amount is a printed figure, not a share of the filer's income, so it does not fall as
salary rises and the marginal rate is the one without a partner: the Ontario tax reduction and the
surtax read line 90 and the credits, so a $100 raise still takes the marginal rate of itself, give
or take the cent the tax is held to.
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
ONTARIO = JurisdictionCode("CA-ON")
PARTNER = "ca/spouse_net_income_line_4"


def _sheets(salary: str, partner: str | None) -> TaxCalculationResult:
    kinds = artifact_kinds()
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if partner is not None:
        given.append(Artifact(kinds.kind(PARTNER), D(partner)))
        given.append(Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), 1))
    return build_tax_computation().compute(TaxCalculationRequest(ONTARIO, 2025, tuple(given)))


@pytest.mark.parametrize(
    ("partner", "line_13", "line_18", "line_90"),
    [
        ("0", "10823.00", "23570.00", "3364.89"),
        ("1082", "10823.00", "23570.00", "3364.89"),
        ("10000", "1905.00", "14652.00", "3815.25"),
        ("12000", "0.00", "12747.00", "3911.45"),
    ],
)
def test_the_partner_amount_reaches_line_18_and_the_ontario_tax(
    partner: str, line_13: str, line_18: str, line_90: str
) -> None:
    kinds = artifact_kinds()
    sheets = _sheets("70000", partner)
    (on428,) = sheets["ca-on/on428"]
    (on428_tax,) = sheets["ca-on/on428_tax"]

    assert on428.get(kinds.kind("ca-on/on428_spouse_net_income_line_12")).value == D(partner)
    assert on428.get(kinds.kind("ca-on/on428_spouse_amount_line_13")).value == D(line_13)
    assert on428.get(kinds.kind("ca-on/on428_personal_amounts_subtotal_line_18")).value == D(
        line_18
    )
    assert on428_tax.get(kinds.kind("ca-on/on428_ontario_tax_line_90")).value == D(line_90)


def test_a_filer_with_no_partner_net_income_claims_nothing_and_nothing_else_moves() -> None:
    kinds = artifact_kinds()
    sheets = _sheets("70000", None)
    (on428,) = sheets["ca-on/on428"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert on428.get(kinds.kind("ca-on/on428_spouse_amount_line_13")).is_blank
    assert on428.get(kinds.kind("ca-on/on428_personal_amounts_subtotal_line_18")).value == D(
        "12747.00"
    )
    assert t1.get(kinds.kind("ca/total_payable")).value == D("11497.09")


def test_the_surtax_takes_its_share_of_the_spouse_amount_at_300000() -> None:
    kinds = artifact_kinds()
    (t1,) = _sheets("300000", "0")["ca/t1_tax_and_credits"]

    assert t1.get(kinds.kind("ca/total_payable")).value == D("112165.04")


@pytest.mark.parametrize("salary", ["110000", "150000", "220000"])
def test_the_marginal_rate_with_a_partner_is_what_a_hundred_dollar_raise_takes(
    salary: str,
) -> None:
    inputs: dict[str, Decimal | int] = {
        PARTNER: D("0"),
        "ca/spouse_or_common_law_partner_on_december_31": 1,
    }
    low = build_take_home().compute(
        TakeHomeRequest(ONTARIO, 2025, D(salary), include_rates=True, inputs=inputs)
    )
    high = build_take_home().compute(TakeHomeRequest(ONTARIO, 2025, D(salary) + 100, inputs=inputs))
    assert low.marginal_tax_rate is not None

    assert abs((high.income_tax - low.income_tax) / 100 - low.marginal_tax_rate.value) <= D(
        "0.0001"
    )
