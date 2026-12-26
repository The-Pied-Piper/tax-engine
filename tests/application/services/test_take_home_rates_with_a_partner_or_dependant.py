"""The take-home rates stay right when a partner's or a dependant's net income is given.

Hand computation of the same return. The average rate is the total of the take-home deductions over
the salary, rounded half-up to 0.0001. The marginal rate is the extra deductions on a further
dollar of salary: a further $1,000 of salary takes $1,000 times the rate, give or take the cents
the lines are held to, so the two sides agree to 0.0001. A partner's or dependant's net income of
$0 gives the amount in full, $40,000 is above every base and gives none, and none given is no
claim. The amount is a printed figure that does not move with the filer's salary, so it must change
the average rate and leave the marginal rate where a salary-only filer has it, at the $70,000 the
second test uses. Quebec's amount starts from the basic personal amount, which tapers between
177,882 and 253,414, so inside that range a claim legitimately moves the marginal rate (the $250,000
salary is there); the first test, which compares with the extra deductions, still holds.

The salaries are high enough that the amount does not move the zero-tax step (at low salaries it
legitimately does) and away from the bracket, surtax and credit thresholds, where the rate steps and
a $1,000 window would straddle it. Quebec reads both answers on federal Schedule 5 line 4, and the
partner's also as Revenu Quebec's Schedule B family income (through the spouse's line 275, which a
Quebec partner answer needs as well), so it is checked here too. Which
provinces also read the dependant answer for their own line is not asserted: the checks hold
whichever do.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

import pytest

from tax_engine import build_take_home
from tax_engine.application.models.take_home import TakeHomeResult
from tax_engine.application.models.take_home_request import TakeHomeRequest
from tax_engine.domain.jurisdiction_code import JurisdictionCode

D = Decimal
CLAIMS = {
    "partner": "ca/spouse_net_income_line_4",
    "dependant": "ca/eligible_dependant_net_income_line_4",
}
RATE_STEP = D("0.0001")
WINDOW = D(1000)
SALARIES = ("80000", "150000", "250000")
PROVINCES = ("AB", "BC", "MB", "NB", "NL", "NS", "NT", "NU", "ON", "PE", "QC", "SK", "YT")


def _answer(
    code: str,
    year: int,
    salary: Decimal,
    claim: str,
    net_income: str | None,
    *,
    rates: bool = False,
) -> TakeHomeResult:
    inputs: dict[str, Decimal | int] = {}
    if net_income is not None:
        inputs[CLAIMS[claim]] = D(net_income)
        if claim == "partner":
            inputs["ca/spouse_or_common_law_partner_on_december_31"] = 1
            if code == "QC":
                inputs["ca-qc/spouse_net_income_line_275"] = max(D(net_income), D(0))
    request = TakeHomeRequest(
        JurisdictionCode(f"CA-{code}"), year, salary, include_rates=rates, inputs=inputs
    )
    return build_take_home().compute(request)


@pytest.mark.parametrize("claim", CLAIMS)
@pytest.mark.parametrize("salary", SALARIES)
@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize("code", PROVINCES)
def test_the_rates_match_a_hand_computation_with_a_claim_given(
    code: str, year: int, salary: str, claim: str
) -> None:
    for net_income in (None, "0", "40000"):
        low = _answer(code, year, D(salary), claim, net_income, rates=True)
        high = _answer(code, year, D(salary) + WINDOW, claim, net_income)
        where = f"{claim} {net_income}"
        assert low.average_tax_rate is not None, where
        assert low.marginal_tax_rate is not None, where

        average = (low.total_deductions / D(salary)).quantize(RATE_STEP, rounding=ROUND_HALF_UP)
        assert low.average_tax_rate.value == average, where
        extra = (high.total_deductions - low.total_deductions) / WINDOW
        assert abs(extra - low.marginal_tax_rate.value) <= RATE_STEP, where


@pytest.mark.parametrize("claim", CLAIMS)
@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize("code", PROVINCES)
def test_a_claim_with_no_income_lowers_the_average_rate_and_not_the_marginal_rate(
    code: str, year: int, claim: str
) -> None:
    alone = _answer(code, year, D(70000), claim, None, rates=True)
    with_claim = _answer(code, year, D(70000), claim, "0", rates=True)
    high_income_claim = _answer(code, year, D(70000), claim, "40000", rates=True)
    assert alone.average_tax_rate is not None and with_claim.average_tax_rate is not None
    assert alone.marginal_tax_rate is not None and with_claim.marginal_tax_rate is not None

    assert with_claim.average_tax_rate.value < alone.average_tax_rate.value
    if code == "NB":
        # A partner or dependant raises the income limit of the low-income tax reduction to
        # 75,387, so at 70,000 the filer is in the reduction's 3% phase-out and a raise also
        # shrinks the reduction: the marginal rate is higher, as the hand computation above shows.
        assert with_claim.marginal_tax_rate.value > alone.marginal_tax_rate.value
    else:
        assert with_claim.marginal_tax_rate.value == alone.marginal_tax_rate.value
    # A net income above the base claims nothing, the same return as none given.
    assert high_income_claim.total_deductions == alone.total_deductions
    assert high_income_claim.marginal_tax_rate == alone.marginal_tax_rate
