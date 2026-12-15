"""The Manitoba spouse or common-law partner amount (MB428 lines 11 to 13) end to end.

Manitoba, 2025, the real manifest. MB428 line 11 is the printed base 9,134.00, line 12 is the
partner's net income (Schedule 5 line 4, asked once) and line 13 is line 11 less line 12, not below
0; the form prints no maximum. Line 18 adds it to lines 9 and 10, and a blank line 12 is no claim.

Hand-computed. Partner net income 0 gives 9,134.00, 5,000 gives 4,134.00, and 9,134 or more gives
0.00. At $70,000 line 18 is 15,780.00 + 9,134.00 = 24,914.00, and the credit at 10.8% takes 986.47
(9,134.00 x 0.108 = 986.472) off the Manitoba tax, so line 57 rises from 2,176.12 to 3,162.59. The
same partner answer also claims the federal spouse amount (2,338.70 at this salary), so total
payable falls from 13,333.23 to 13,333.23 - 2,338.70 - 986.47 = 10,008.06. A $300,000 salary has
its basic personal amount cut to 7,974.74 at line 18, and the spouse amount is not cut.

The rates. The amount is a printed figure, not a share of the filer's income, so it does not fall
as salary rises and the marginal rate is the one without a partner at these salaries. A $100 raise
takes the marginal rate of itself (tax, CPP and EI), give or take the cent the tax is held to.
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
MANITOBA = JurisdictionCode("CA-MB")
PARTNER = "ca/spouse_net_income_line_4"


def _sheets(salary: str, partner: str | None) -> TaxCalculationResult:
    kinds = artifact_kinds()
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if partner is not None:
        given.append(Artifact(kinds.kind(PARTNER), D(partner)))
        given.append(Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), 1))
    return build_tax_computation().compute(TaxCalculationRequest(MANITOBA, 2025, tuple(given)))


@pytest.mark.parametrize(
    ("partner", "line_13", "line_18", "line_57"),
    [
        ("0", "9134.00", "24914.00", "3162.59"),
        ("5000", "4134.00", "19914.00", "2622.59"),
        ("9134", "0.00", "15780.00", "2176.12"),
        ("10000", "0.00", "15780.00", "2176.12"),
    ],
)
def test_the_partner_amount_reaches_line_18_and_the_manitoba_credits(
    partner: str, line_13: str, line_18: str, line_57: str
) -> None:
    kinds = artifact_kinds()
    sheets = _sheets("70000", partner)
    (mb428,) = sheets["ca-mb/mb428_credits"]
    (part_2,) = sheets["ca-mb/mb428_credits_part_2"]

    assert mb428.get(kinds.kind("ca-mb/mb428_spouse_net_income_line_12")).value == D(partner)
    assert mb428.get(kinds.kind("ca-mb/mb428_spouse_amount_line_13")).value == D(line_13)
    assert mb428.get(kinds.kind("ca-mb/mb428_credits_subtotal_line_18")).value == D(line_18)
    assert part_2.get(kinds.kind("ca-mb/mb428_non_refundable_credits_line_57")).value == D(line_57)


def test_a_filer_with_no_partner_net_income_claims_nothing_and_nothing_else_moves() -> None:
    kinds = artifact_kinds()
    sheets = _sheets("70000", None)
    (mb428,) = sheets["ca-mb/mb428_credits"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert mb428.get(kinds.kind("ca-mb/mb428_spouse_amount_line_13")).is_blank
    assert mb428.get(kinds.kind("ca-mb/mb428_credits_subtotal_line_18")).value == D("15780.00")
    assert t1.get(kinds.kind("ca/total_payable")).value == D("13333.23")


def test_the_partner_answer_lowers_the_total_payable_by_the_federal_and_manitoba_amounts() -> None:
    kinds = artifact_kinds()
    (t1,) = _sheets("70000", "0")["ca/t1_tax_and_credits"]

    assert t1.get(kinds.kind("ca/total_payable")).value == D("10008.06")


def test_the_spouse_amount_is_not_cut_at_300000() -> None:
    kinds = artifact_kinds()
    (mb428,) = _sheets("300000", "0")["ca-mb/mb428_credits"]

    assert mb428.get(kinds.kind("ca-mb/mb428_spouse_amount_line_13")).value == D("9134.00")
    assert mb428.get(kinds.kind("ca-mb/mb428_credits_subtotal_line_18")).value == D("17108.74")


@pytest.mark.parametrize("salary", ["30000", "70000", "150000"])
def test_the_marginal_rate_with_a_partner_is_what_a_hundred_dollar_raise_takes(
    salary: str,
) -> None:
    inputs: dict[str, Decimal | int] = {
        PARTNER: D("0"),
        "ca/spouse_or_common_law_partner_on_december_31": 1,
    }
    low = build_take_home().compute(
        TakeHomeRequest(MANITOBA, 2025, D(salary), include_rates=True, inputs=inputs)
    )
    high = build_take_home().compute(
        TakeHomeRequest(MANITOBA, 2025, D(salary) + 100, inputs=inputs)
    )
    assert low.marginal_tax_rate is not None

    raise_in_deductions = (high.salary - high.take_home) - (low.salary - low.take_home)
    assert abs(raise_in_deductions / 100 - low.marginal_tax_rate.value) <= D("0.0001")
