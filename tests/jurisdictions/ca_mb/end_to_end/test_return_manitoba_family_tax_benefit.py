"""The Manitoba family tax benefit (Schedule MB428-A lines 2, 3, 7, 8 and 9) end to end.

Manitoba, 2026, the real manifest, a $30,000 salary. 2026 carries the 2025 form figures forward
(provisional), so the figures follow the Schedule MB428-A of CRA 5007-A, 2025 (5007-a-25e.txt):
"Line 2: Amount for dependent spouse or common-law partner claimed on line 58120 of your Form MB428
Claim $2,065", "Line 3: Amount for an eligible dependant claimed on line 58160 ... Claim $2,065",
"Line 7: Number of disability claims Line 60720 multiplied by $2,752 =", "Line 9: Number of
dependent children Line 60760 multiplied by $2,752 =", "Line 10: Add lines 1 to 9.", "Line 11: Net
income from line 23600 of your return multiplied by 9% =" and "Line 12: Line 10 minus line 11 (if
negative, enter "0") Enter this amount on line 61470 of your Form MB428." Line 1 is 2,065.00.

Hand-computed. Net income (T1 line 23600) is 29,735.00, so line 11 is 29,735.00 x 9% = 2,676.15.
Manitoba tax is the tax on taxable income less the credits at 10.8%, so the benefit on line 12
lowers the tax by line 12 x 10.8% to the cent. Without the benefit the tax is 1,312.66, and 326.19
with a partner or an eligible dependant, whose amount of 9,134.00 (MB428 line 13 or 16) takes
9,134.00 x 10.8% = 986.47 off it.
- Single, nothing given: line 10 = 2,065.00, line 12 = 0.00, tax 1,312.66 (as before).
- A partner with net income 0: line 2 = 2,065.00, line 10 = 4,130.00, line 12 = 1,453.85, a credit
  of 157.02 (1,453.85 x 10.8% = 157.0158), tax 326.19 - 157.02 = 169.17.
- An eligible dependant with net income 0: line 3 = 2,065.00, then the same as the partner.
- Two dependent children: line 9 = 5,504.00, line 10 = 7,569.00, line 12 = 4,892.85, a credit of
  528.43 (528.4278), tax 1,312.66 - 528.43 = 784.23.
- One disability claim: line 7 = 2,752.00, line 10 = 4,817.00, line 12 = 2,140.85, a credit of
  231.21 (231.2118), tax 1,312.66 - 231.21 = 1,081.45.
- A partner with net income 10,000, above 9,134: MB428 line 13 is 0.00, so there is no line 2 and
  the single figures stand.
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
PARTNER_ON_DECEMBER_31 = "ca/spouse_or_common_law_partner_on_december_31"
PARTNER_NET_INCOME = "ca/spouse_net_income_line_4"
PARENT = "ca/parent_of_a_child"
DEPENDANT_NET_INCOME = "ca/eligible_dependant_net_income_line_4"
CHILDREN = "ca-mb/mb479_dependent_children_number_line_16"
DISABILITY_CLAIMS = "ca-mb/mb479_disability_claims_number_line_14"

PARTNER: dict[str, Decimal | int] = {PARTNER_ON_DECEMBER_31: 1, PARTNER_NET_INCOME: D("0")}
DEPENDANT: dict[str, Decimal | int] = {PARENT: 1, DEPENDANT_NET_INCOME: D("0")}
HIGH_INCOME_PARTNER: dict[str, Decimal | int] = {
    PARTNER_ON_DECEMBER_31: 1,
    PARTNER_NET_INCOME: D("10000"),
}


def _sheets(given: dict[str, Decimal | int]) -> TaxCalculationResult:
    kinds = artifact_kinds()
    artifacts: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("30000"))]
    artifacts += [Artifact(kinds.kind(name), value) for name, value in given.items()]
    return build_tax_computation().compute(TaxCalculationRequest(MANITOBA, 2026, tuple(artifacts)))


@pytest.mark.parametrize(
    ("given", "line_10", "line_12", "tax"),
    [
        ({}, "2065.00", "0.00", "1312.66"),
        (PARTNER, "4130.00", "1453.85", "169.17"),
        (DEPENDANT, "4130.00", "1453.85", "169.17"),
        ({CHILDREN: 2}, "7569.00", "4892.85", "784.23"),
        ({DISABILITY_CLAIMS: 1}, "4817.00", "2140.85", "1081.45"),
        (HIGH_INCOME_PARTNER, "2065.00", "0.00", "1312.66"),
    ],
    ids=["single", "partner", "dependant", "children", "disability", "partner-above-9134"],
)
def test_the_schedule_lines_reach_line_41_and_the_manitoba_tax(
    given: dict[str, Decimal | int], line_10: str, line_12: str, tax: str
) -> None:
    kinds = artifact_kinds()
    sheets = _sheets(given)
    (schedule,) = sheets["ca-mb/mb428_a"]
    (part_2,) = sheets["ca-mb/mb428_credits_part_2"]
    (mb428,) = sheets["ca-mb/mb428"]

    assert schedule.get(kinds.kind("ca-mb/mb428_a_line_10")).value == D(line_10)
    assert schedule.get(kinds.kind("ca-mb/mb428_a_line_11")).value == D("2676.15")
    assert schedule.get(kinds.kind("ca-mb/mb428_a_family_tax_benefit_line_12")).value == D(line_12)
    assert part_2.get(kinds.kind("ca-mb/mb428_family_tax_benefit_line_41")).value == D(line_12)
    assert mb428.get(kinds.kind("ca-mb/mb428_manitoba_tax_line_82")).value == D(tax)


def test_the_marginal_rate_with_children_is_what_a_hundred_dollar_raise_takes() -> None:
    # At $30,000 the two children's benefit (line 12 of 4,892.85) is being cut at 9% of net
    # income, so the rate takes in the benefit lost on top of the tax, CPP and EI.
    inputs: dict[str, Decimal | int] = {CHILDREN: 2}
    low = build_take_home().compute(
        TakeHomeRequest(MANITOBA, 2026, D("30000"), include_rates=True, inputs=inputs)
    )
    high = build_take_home().compute(TakeHomeRequest(MANITOBA, 2026, D("30100"), inputs=inputs))
    assert low.marginal_tax_rate is not None

    raise_in_deductions = (high.salary - high.take_home) - (low.salary - low.take_home)
    assert abs(raise_in_deductions / 100 - low.marginal_tax_rate.value) <= D("0.0001")
