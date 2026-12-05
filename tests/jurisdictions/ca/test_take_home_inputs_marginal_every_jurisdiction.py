"""The marginal rate of a take-home answer given optional inputs agrees with an extra run.

For every jurisdiction with a take-home declaration, the rate the service answers at $70,000 with a
birth year (1955 and 1980) or with northern days other than 365 is compared with the change in the
total taken off (income tax, CPP and EI) per dollar between $70,000 and $70,100, both through
`TakeHomeService`. The step is $100 like the per-province extra-run tests, which pin the same
rate over a salary sweep for a salary-only filer; a mismatch here is its own bug ticket.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_take_home
from tax_engine.application.models.take_home_request import TakeHomeRequest
from tax_engine.application.services.take_home import TakeHomeService
from tax_engine.domain.jurisdiction_code import JurisdictionCode

D = Decimal
SALARY = D(70_000)
STEP = D(100)
TOLERANCE = D("0.001")
CODES = ("AB", "BC", "MB", "NB", "NL", "NS", "NT", "NU", "ON", "PE", "QC", "SK", "YT")
NORTH = ("NT", "NU", "YT")


@pytest.fixture(scope="module")
def service() -> TakeHomeService:
    return build_take_home()


def _check(service: TakeHomeService, code: str, inputs: dict[str, int]) -> None:
    def run(salary: Decimal) -> tuple[Decimal, Decimal]:
        got = service.compute(
            TakeHomeRequest(
                JurisdictionCode(f"CA-{code}"), 2025, salary, include_rates=True, inputs=inputs
            )
        )
        assert got.marginal_tax_rate is not None
        return got.total_deductions, got.marginal_tax_rate.value

    base, rate = run(SALARY)
    more, _ = run(SALARY + STEP)
    assert abs(rate - (more - base) / STEP) <= TOLERANCE


@pytest.mark.parametrize("birth_year", [1955, 1980])
@pytest.mark.parametrize("code", CODES)
def test_marginal_rate_with_a_birth_year_is_the_extra_dollar_change(
    service: TakeHomeService, code: str, birth_year: int
) -> None:
    _check(service, code, {"ca/birth_year": birth_year})


@pytest.mark.parametrize("code", NORTH)
def test_marginal_rate_with_northern_days_is_the_extra_dollar_change(
    service: TakeHomeService, code: str
) -> None:
    _check(service, code, {"ca/t2222_line_1_days": 200, "ca/t2222_line_2_days": 200})
