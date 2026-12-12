"""The Prince Edward Island amount for an eligible dependant (PE428 lines 14 to 16) end to end.

Prince Edward Island, 2025, the real manifest. PE428 line 14 is the printed base 13,687.00, line 15
is the dependant's net income (Schedule 5 line 30400 line 4, asked once) and line 16 is line 14 less
line 15, not below 0, held to the printed maximum 12,443.00. Line 19 adds it to line 9, line 25
carries it on, and a blank line 15 is no claim.

Hand-computed. Dependant net income 0 and 1,244.00 both give 12,443.00 (13,687.00 less 1,244.00 is
the maximum); 5,000 gives 8,687.00; 14,000 is above the base and gives 0.00. At $70,000 line 25 is
19,019.23 + 12,443.00 = 31,462.23 and the credits at 9.5% are 2,988.91 (31,462.23 x 9.5% =
2,988.91185), against 1,806.83 on 19,019.23 alone, so the Prince Edward Island tax (line 97) falls
from 6,355.92 to 8,162.75 - 2,988.91 = 5,173.84. A dependant of 5,000: line 25 is 27,706.23,
credits 2,632.09, tax 5,530.66. The same answer also claims the federal amount for an eligible
dependant (Schedule 5 line 30400), which is the same figure as the spouse amount, so total payable
at $70,000 with a dependant of 0 is the federal-only 11,602.86 less the extra 2,988.91 - 1,806.83 =
1,182.08, 10,420.78 (from 13,941.56 with no dependant). A $200,000 salary has line 25 31,526.58 and
credits 2,995.03 (against 1,812.94), so line 97 falls from 29,633.15 to 28,451.06.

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
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds

D = Decimal
PRINCE_EDWARD_ISLAND = JurisdictionCode("CA-PE")
DEPENDANT = "ca/eligible_dependant_net_income_line_4"


def _sheets(salary: str, dependant: str | None) -> TaxCalculationResult:
    kinds = artifact_kinds()
    given = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if dependant is not None:
        given.append(Artifact(kinds.kind(DEPENDANT), D(dependant)))
    return build_tax_computation().compute(
        TaxCalculationRequest(PRINCE_EDWARD_ISLAND, 2025, tuple(given))
    )


@pytest.mark.parametrize(
    ("salary", "dependant", "line_16", "line_25", "line_97", "total_payable"),
    [
        ("70000", "0", "12443.00", "31462.23", "5173.84", "10420.78"),
        ("70000", "1244", "12443.00", "31462.23", "5173.84", "10601.16"),
        ("70000", "5000", "8687.00", "27706.23", "5530.66", "11502.60"),
        ("70000", "14000", "0.00", "19019.23", "6355.92", "13632.86"),
        ("200000", "0", "12443.00", "31526.58", "28451.06", "65644.36"),
    ],
)
def test_the_dependant_amount_reaches_line_25_and_the_prince_edward_island_tax(
    salary: str, dependant: str, line_16: str, line_25: str, line_97: str, total_payable: str
) -> None:
    kinds = artifact_kinds()
    sheets = _sheets(salary, dependant)
    (pe428,) = sheets["ca-pe/pe428"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert pe428.get(kinds.kind("ca-pe/pe428_eligible_dependant_net_income_line_15")).value == D(
        dependant
    )
    assert pe428.get(kinds.kind("ca-pe/pe428_eligible_dependant_amount_line_16")).value == D(
        line_16
    )
    assert pe428.get(kinds.kind("ca-pe/pe428_credits_subtotal_line_25")).value == D(line_25)
    assert pe428.get(kinds.kind("ca-pe/pe428_prince_edward_island_tax_line_97")).value == D(line_97)
    assert t1.get(kinds.kind("ca/total_payable")).value == D(total_payable)


def test_a_filer_with_no_dependant_net_income_claims_nothing_and_nothing_else_moves() -> None:
    kinds = artifact_kinds()
    sheets = _sheets("70000", None)
    (pe428,) = sheets["ca-pe/pe428"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert pe428.get(kinds.kind("ca-pe/pe428_eligible_dependant_amount_line_16")).is_blank
    assert pe428.get(kinds.kind("ca-pe/pe428_credits_subtotal_line_25")).value == D("19019.23")
    assert t1.get(kinds.kind("ca/total_payable")).value == D("13941.56")


@pytest.mark.parametrize("salary", ["110000", "150000", "220000"])
def test_the_marginal_rate_with_a_dependant_is_what_a_hundred_dollar_raise_takes(
    salary: str,
) -> None:
    inputs = {DEPENDANT: D("0")}
    low = build_take_home().compute(
        TakeHomeRequest(PRINCE_EDWARD_ISLAND, 2025, D(salary), include_rates=True, inputs=inputs)
    )
    high = build_take_home().compute(
        TakeHomeRequest(PRINCE_EDWARD_ISLAND, 2025, D(salary) + 100, inputs=inputs)
    )
    assert low.marginal_tax_rate is not None

    assert abs((high.income_tax - low.income_tax) / 100 - low.marginal_tax_rate.value) <= D(
        "0.0001"
    )
