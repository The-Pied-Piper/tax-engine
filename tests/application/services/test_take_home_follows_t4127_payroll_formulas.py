"""The take-home service agrees with CRA's payroll deductions formulas (T4127), annualized.

The engine follows the T1 return and its schedules, line by line. T4127's formulas, at one pay
period a year, are an independent route to the same year's CPP, EI and income tax of a salary, so
they check the engine's whole chain for a salary-only return in every province and territory T4127
covers, for each year. The formulas are in `tests/t4127_payroll_support.py`.

Expected gaps, each one a credit the return claims and the payroll formulas leave out (T4127 has
the basic personal amount and the CPP, EI and Canada employment credits only):
- Manitoba: the family tax benefit, MB428 line 41.
- New Brunswick: the low-income tax reduction, NB428 line 86.
- Newfoundland and Labrador: the low-income tax reduction, NL428 line 95.
- Nova Scotia: the low-income tax reduction, NS428 line 71.
- Ontario: the low-income individuals and families tax (LIFT) credit, ON428-A line 85.
- Prince Edward Island: the low-income tax reduction, PE428 line 75.
Each is a non-refundable credit that ends by a salary, so below `ceiling` the engine's tax is less
than the payroll tax and at or above it the two agree.

Any other difference is rounding: the return rounds each line to the cent, the payroll formulas do
not.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

import pytest

from tax_engine import build_take_home
from tax_engine.application.models.take_home_request import TakeHomeRequest
from tax_engine.application.services.take_home import TakeHomeService
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tests.t4127_payroll_support import JURISDICTIONS, YEARS, annual_payroll_deductions

SALARIES = tuple(
    Decimal(s)
    for s in (
        15_000,
        20_000,
        25_000,
        35_000,
        45_000,
        60_000,
        80_000,
        120_000,
        150_000,
        200_000,
        300_000,
        500_000,
    )
)
ROUNDING = Decimal("1.25")


@dataclass(frozen=True)
class CreditOutsidePayroll:
    """A credit of the return that T4127 does not have: where it ends, and the form line."""

    ceiling: Decimal
    line: str


CREDITS_OUTSIDE_PAYROLL = {
    "MB": CreditOutsidePayroll(Decimal(25_000), "MB428 line 41, the family tax benefit"),
    "NB": CreditOutsidePayroll(Decimal(55_000), "NB428 line 86, the low-income tax reduction"),
    "NL": CreditOutsidePayroll(Decimal(35_000), "NL428 line 95, the low-income tax reduction"),
    "NS": CreditOutsidePayroll(Decimal(25_000), "NS428 line 71, the low-income tax reduction"),
    "ON": CreditOutsidePayroll(Decimal(55_000), "ON428-A line 85, the LIFT credit"),
    "PE": CreditOutsidePayroll(Decimal(35_000), "PE428 line 75, the low-income tax reduction"),
}


@pytest.fixture(scope="module")
def service() -> TakeHomeService:
    return build_take_home()


def _engine(
    service: TakeHomeService, year: int, province: str, salary: Decimal
) -> dict[str, Decimal]:
    result = service.compute(TakeHomeRequest(JurisdictionCode(f"CA-{province}"), year, salary))
    return {figure.name: figure.amount for figure in result.figures}


@pytest.mark.parametrize("salary", SALARIES, ids=str)
@pytest.mark.parametrize("province", JURISDICTIONS)
@pytest.mark.parametrize("year", YEARS)
def test_salary_only_return_matches_payroll_formulas(
    service: TakeHomeService, year: int, province: str, salary: Decimal
) -> None:
    engine = _engine(service, year, province, salary)
    payroll = annual_payroll_deductions(year, province, salary)

    assert engine["cpp_base"] + engine["cpp_enhanced"] == payroll.cpp
    assert engine["cpp2"] == payroll.cpp2
    assert engine["ei"] == payroll.ei

    credit = CREDITS_OUTSIDE_PAYROLL.get(province)
    if credit is not None and salary < credit.ceiling:
        # The engine claims the credit and the payroll formulas leave it out.
        assert engine["income_tax"] <= payroll.income_tax + ROUNDING, credit.line
    else:
        assert abs(engine["income_tax"] - payroll.income_tax) <= ROUNDING


@pytest.mark.parametrize("province", CREDITS_OUTSIDE_PAYROLL)
@pytest.mark.parametrize("year", YEARS)
def test_each_credit_outside_payroll_lowers_the_engine_tax(
    service: TakeHomeService, year: int, province: str
) -> None:
    credit = CREDITS_OUTSIDE_PAYROLL[province]
    gaps = [
        annual_payroll_deductions(year, province, salary).income_tax
        - _engine(service, year, province, salary)["income_tax"]
        for salary in SALARIES
        if salary < credit.ceiling
    ]

    assert max(gaps) > ROUNDING, credit.line
