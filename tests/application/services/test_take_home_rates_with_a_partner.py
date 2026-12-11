"""The take-home rates stay right when a partner's net income is given.

Hand computation of the same return. The average rate is the total of the take-home deductions over
the salary, rounded half-up to 0.0001. The marginal rate is the extra deductions on a further dollar
of salary: a further $1,000 of salary takes $1,000 times the rate, give or take the cents the lines
are held to, so the two sides agree to 0.0001. A partner's net income of $0 gives the spouse amount
in full, $40,000 is above every base and gives none, and none given is no claim. The partner amount
is a printed figure that does not move with the filer's salary, so it must change the average rate
and leave the marginal rate where a salary-only filer has it. The salaries are high enough that the
partner amount does not move the zero-tax step (at low salaries it legitimately does) and away from
the bracket, surtax and credit thresholds, where the rate steps and a $1,000 window would straddle
it. Quebec reads no partner answer yet, and a dependant is not an input yet.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

import pytest

from tax_engine import build_take_home
from tax_engine.application.models.take_home import TakeHomeResult
from tax_engine.application.models.take_home_request import TakeHomeRequest
from tax_engine.domain.jurisdiction_code import JurisdictionCode

D = Decimal
PARTNER = "ca/spouse_net_income_line_4"
RATE_STEP = D("0.0001")
WINDOW = D(1000)
SALARIES = ("80000", "150000", "250000")
PROVINCES = ("AB", "BC", "MB", "NB", "NL", "NS", "NT", "NU", "ON", "PE", "SK", "YT")


def _answer(
    code: str, year: int, salary: Decimal, partner: str | None, *, rates: bool = False
) -> TakeHomeResult:
    inputs = {} if partner is None else {PARTNER: D(partner)}
    request = TakeHomeRequest(
        JurisdictionCode(f"CA-{code}"), year, salary, include_rates=rates, inputs=inputs
    )
    return build_take_home().compute(request)


@pytest.mark.parametrize("salary", SALARIES)
@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize("code", PROVINCES)
def test_the_rates_match_a_hand_computation_with_a_partner_given(
    code: str, year: int, salary: str
) -> None:
    for partner in (None, "0", "40000"):
        low = _answer(code, year, D(salary), partner, rates=True)
        high = _answer(code, year, D(salary) + WINDOW, partner)
        where = f"partner {partner}"
        assert low.average_tax_rate is not None, where
        assert low.marginal_tax_rate is not None, where

        average = (low.total_deductions / D(salary)).quantize(RATE_STEP, rounding=ROUND_HALF_UP)
        assert low.average_tax_rate.value == average, where
        extra = (high.total_deductions - low.total_deductions) / WINDOW
        assert abs(extra - low.marginal_tax_rate.value) <= RATE_STEP, where


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize("code", PROVINCES)
def test_a_partner_with_no_income_lowers_the_average_rate_and_not_the_marginal_rate(
    code: str, year: int
) -> None:
    alone = _answer(code, year, D(70000), None, rates=True)
    with_partner = _answer(code, year, D(70000), "0", rates=True)
    high_income_partner = _answer(code, year, D(70000), "40000", rates=True)
    assert alone.average_tax_rate is not None and with_partner.average_tax_rate is not None
    assert alone.marginal_tax_rate is not None and with_partner.marginal_tax_rate is not None

    assert with_partner.average_tax_rate.value < alone.average_tax_rate.value
    assert with_partner.marginal_tax_rate.value == alone.marginal_tax_rate.value
    # A partner net income above the base claims nothing, the same return as none given.
    assert high_income_partner.total_deductions == alone.total_deductions
    assert high_income_partner.marginal_tax_rate == alone.marginal_tax_rate
