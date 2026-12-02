"""The Nunavut marginal rate agrees with a double run of the engine (2025 and 2026).

The marginal rate (`ca-nu/marginal_tax_rate`) is the change in the take-home deductions per extra
dollar of salary: T1 line 43500 "Total payable" plus the CPP base contribution (Schedule 8 line
25), the CPP enhanced contribution (line 12 of Part 3), the CPP2 contribution (line 22) and the EI
premium of T2204 line 16. The return calculates it from the rates of the forms and runs nothing
twice. This test is the independent check: it runs the real engine at a salary and at the salary
plus $100 and compares the change in those deductions per dollar with the rate the return
calculated at the salary. The salaries are inside one band each (no bracket, CPP, EI or tax
threshold falls inside the $100 run), and include the range where the Northern residents deduction
limit binds (net income under 40,150), where a further dollar of salary also raises the deduction.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds

D = Decimal
NUNAVUT = JurisdictionCode("CA-NU")
MARGINAL = "ca-nu/marginal_tax_rate"
TOLERANCE = D("0.001")
# The take-home deductions, as the manifest's `take_home` block names them.
DEDUCTIONS = (
    ("ca/t1_tax_and_credits", "ca/total_payable"),
    ("ca/schedule_8", "ca/schedule_8_cpp_base_contributions_on_return"),
    ("ca/schedule_8", "ca/cpp_part_3_line_12"),
    ("ca/schedule_8", "ca/cpp_part_3_line_22"),
    ("ca/t2204", "ca/t2204_line_16"),
)
SALARIES = [
    "1000",
    "2500",
    "10000",
    "24500",
    "27000",
    "30000",
    "35000",
    "39000",
    "41000",
    "45000",
    "60000",
    "64000",
    "70000",
    "100000",
    "119000",
    "150000",
    "187500",
    "200000",
    "300000",
]


def _figure(sheet: Worksheet, name: str) -> Decimal:
    kind = artifact_kinds().kind(name)
    assert isinstance(kind, AmountKind)
    return sheet.get(kind).value


def _sheets(salary: Decimal, year: int) -> dict[str, tuple[Worksheet, ...]]:
    return build_tax_computation().compute(
        TaxCalculationRequest(NUNAVUT, year, (Artifact(EMPLOYMENT_INCOME, salary),))
    )


def _deductions(salary: Decimal, year: int) -> tuple[Decimal, Decimal]:
    sheets = _sheets(salary, year)
    total = sum((_figure(sheets[form][0], kind) for form, kind in DEDUCTIONS), D(0))
    return total, _figure(sheets["ca-nu/return"][0], MARGINAL)


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize("salary", SALARIES)
def test_the_marginal_rate_is_the_change_in_the_deductions_per_dollar(
    salary: str, year: int
) -> None:
    base, rate = _deductions(D(salary), year)
    higher, _ = _deductions(D(salary) + D(100), year)

    assert abs((higher - base) / D(100) - rate) < TOLERANCE
