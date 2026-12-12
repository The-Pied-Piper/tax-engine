"""The federal spouse or common-law partner amount (Schedule 5 lines 1 to 5, T1 line 79) end to end.

Ontario, 2025, the real manifest. Schedule 5 (5000-S5) line 30300: line 1 is the basic personal
amount (T1 line 30000), line 3 is line 1 (line 2, the caregiver supplement, is left blank), line 4
is the partner's net income and line 5 is line 3 less line 4, not below 0. T1 line 79 is line 5 and
line 84 adds it to lines 77 and 78. A blank line 4 is no claim.

Hand-computed. A $70,000 salary has a net income of 69,335.00, below the threshold, so the basic
personal amount is 16,129.00. Partner net income 0: line 5 is 16,129.00, line 84 is 32,258.00 and
line 98 is 32,258.00 + 5,840.23 = 38,098.23, credits of 38,098.23 x 14.5% = 5,524.24 against
3,185.54 before, so the federal total falls by 2,338.70. The same partner answer also claims the
Ontario spouse amount (ON428 line 13, 10,823.00, see `test_return_ontario_spouse_amount.py`), which
takes a further 546.56 off the Ontario tax, so total payable falls from 11,497.09 to 8,611.83.
Partner net income 10,000: line 5 is 6,129.00 and total payable 10,512.19. A partner net income of
20,000 is above both bases, so line 5 is 0.00 and nothing else moves. A $300,000 salary has a net
income of 298,926.00, over 253,414.00, so the base is 14,538.00 and line 5 is 14,538.00; total
payable 112,165.04.

The rates. The spouse amount starts from the basic personal amount, so inside the taper (net income
177,882 to 253,414) it falls with each dollar of salary at the same rate, 1,591 / 75,532, and each
dollar of that fall is tax at 14.5%: a $200,000 salary with a partner of 0 has a marginal rate
0.0030 above the one without (0.4858 against 0.4828), and a $100 raise takes 48.58% of itself.
At $70,000 the amount does not fall, so the marginal rate stays 0.3434, and the average rate is
(70,000 - 56,353.94) / 70,000 = 0.1949.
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
    ("salary", "partner", "line_5", "line_84", "total_payable"),
    [
        ("70000", "0", "16129.00", "32258.00", "8611.83"),
        ("70000", "10000", "6129.00", "22258.00", "10512.19"),
        ("70000", "20000", "0.00", "16129.00", "11497.09"),
        ("300000", "0", "14538.00", "29076.00", "112165.04"),
    ],
)
def test_the_partner_amount_reaches_t1_line_84_and_the_total_payable(
    salary: str, partner: str, line_5: str, line_84: str, total_payable: str
) -> None:
    kinds = artifact_kinds()
    sheets = _sheets(salary, partner)
    (schedule_5,) = sheets["ca/schedule_5"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert schedule_5.get(kinds.kind("ca/spouse_amount_line_30300")).value == D(line_5)
    assert t1.get(kinds.kind("ca/spouse_amount_line_79")).value == D(line_5)
    assert t1.get(kinds.kind("ca/credit_amounts_line_84")).value == D(line_84)
    assert t1.get(kinds.kind("ca/total_payable")).value == D(total_payable)


def test_a_filer_with_no_partner_net_income_claims_nothing_and_nothing_else_moves() -> None:
    kinds = artifact_kinds()
    sheets = _sheets("70000", None)
    (schedule_5,) = sheets["ca/schedule_5"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert schedule_5.get(kinds.kind("ca/spouse_amount_line_30300")).is_blank
    assert t1.get(kinds.kind("ca/spouse_amount_line_79")).value == D("0.00")
    assert t1.get(kinds.kind("ca/credit_amounts_line_84")).value == D("16129.00")
    assert t1.get(kinds.kind("ca/total_payable")).value == D("11497.09")


def test_a_partner_net_income_that_is_a_loss_is_added_to_the_basic_personal_amount() -> None:
    kinds = artifact_kinds()
    (schedule_5,) = _sheets("70000", "-500")["ca/schedule_5"]

    assert schedule_5.get(kinds.kind("ca/spouse_amount_line_30300")).value == D("16629.00")


def _rates(salary: str, partner: str | None) -> tuple[Decimal, Decimal]:
    inputs: dict[str, Decimal | int] = (
        {}
        if partner is None
        else {PARTNER: D(partner), "ca/spouse_or_common_law_partner_on_december_31": 1}
    )
    answer = build_take_home().compute(
        TakeHomeRequest(ONTARIO, 2025, D(salary), include_rates=True, inputs=inputs)
    )
    assert answer.average_tax_rate is not None
    assert answer.marginal_tax_rate is not None
    return answer.average_tax_rate.value, answer.marginal_tax_rate.value


def test_the_rates_at_70000_with_a_partner_of_zero() -> None:
    assert _rates("70000", "0") == (D("0.1949"), D("0.3434"))


def test_the_marginal_rate_counts_the_fall_of_the_spouse_amount_inside_the_taper() -> None:
    assert _rates("200000", None)[1] == D("0.4828")
    assert _rates("200000", "0")[1] == D("0.4858")


def test_the_marginal_rate_with_a_partner_is_what_a_hundred_dollar_raise_takes() -> None:
    low = build_take_home().compute(
        TakeHomeRequest(
            ONTARIO,
            2025,
            D("200000"),
            inputs={PARTNER: D("0"), "ca/spouse_or_common_law_partner_on_december_31": 1},
        )
    )
    high = build_take_home().compute(
        TakeHomeRequest(
            ONTARIO,
            2025,
            D("200100"),
            inputs={PARTNER: D("0"), "ca/spouse_or_common_law_partner_on_december_31": 1},
        )
    )

    # The tax is in whole cents, so a $100 raise can differ from the rate by one in 10,000.
    assert abs((high.income_tax - low.income_tax) / 100 - D("0.4858")) <= D("0.0001")
