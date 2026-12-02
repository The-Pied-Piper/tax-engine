"""Form NT428 (2025, Northwest Territories tax, single filer) from the salary alone: the real
Northwest Territories manifest composed end to end.

Every NT428 line part has its own test with its neighbours typed in. This module runs the whole
chain: the registered engine (`build_tax_computation`) over the real Northwest Territories 2025
manifest, with the gross salary (`ca/employment_income`) the only input and every optional input
left blank. It asserts the Northwest Territories tax of NT428 line 66, the CPP and EI amounts and
the take-home at salaries of $20,000, $30,000 and $70,000.

Form text (Form NT428, CRA 5012-C): line 66 "Line 63 minus line 65 (if negative, enter "0") Enter
this amount on line 42800 of your return. Northwest Territories tax =".

The line 66 figures are 0.00 / 244.39 / 2,558.75. Each is derived apart from the engine in
`test_line_66_follows_from_the_printed_figures`, from the printed form alone: the Northern
residents deduction (T2222, T1 line 25500: the lesser of 365 days at $22 and 20% of net income, the
days taken as 365 as the owner ruled on 1 Dec 2026), the column of lines 2 to 8 that the taxable
income falls in (printed rate and constant), and the credits base (line 9, the basic personal amount
$17,842, plus the CPP and EI amounts) at the printed 5.9%. The taxable income is the salary less the
CPP enhanced contribution (1% of the salary over $3,500) less the deduction. Without the deduction
the figures would be 50.05 / 595.27 / 3,249.33. The figures are not a CRA example.

The take-home is the salary less income tax (T1 line 43500), EI, CPP and CPP2; the federal part of
T1 line 43500 is the figure of the federal chain (pinned by the federal tests; re-derived by hand
on this ticket: 0.00 / 635.72 / 5,939.49), and the take-home totals below are worked from it: 20,000
less 0.00, 328.00 and 981.75 is 18,690.25; 30,000 less (635.72 + 244.39), 492.00 and 1,576.75 is
27,051.14; 70,000 less (5,939.49 + 2,558.75), 1,077.48 and 3,956.75 is 56,467.53.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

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
NORTHWEST_TERRITORIES = JurisdictionCode("CA-NT")
NT428 = "ca-nt/nt428"
T1 = "ca/t1_tax_and_credits"
LINE_1 = "ca-nt/nt428_taxable_income_line_1"
LINE_8 = "ca-nt/nt428_tax_on_taxable_income_line_8"
LINE_66 = "ca-nt/nt428_northwest_territories_tax_line_66"
CPP_BASE = ("ca/schedule_8", "ca/schedule_8_cpp_base_contributions_on_return")
CPP_ENHANCED = ("ca/schedule_8", "ca/cpp_part_3_line_12")
CPP2 = ("ca/schedule_8", "ca/cpp_part_3_line_22")
EI = ("ca/t2204", "ca/t2204_line_16")
TOTAL_PAYABLE = (T1, "ca/total_payable")
# Salary, line 66, CPP (base plus enhanced), EI, T1 line 43500, take-home.
CASES = [
    ("20000", "0.00", "981.75", "328.00", "0.00", "18690.25"),
    ("30000", "244.39", "1576.75", "492.00", "880.11", "27051.14"),
    ("70000", "2558.75", "3956.75", "1077.48", "8498.24", "56467.53"),
]


def _figure(worksheets: dict[str, tuple[Worksheet, ...]], form: str, name: str) -> Decimal:
    kind = artifact_kinds().kind(name)
    assert isinstance(kind, AmountKind)
    return worksheets[form][0].get(kind).value


def _worksheets(salary: str) -> dict[str, tuple[Worksheet, ...]]:
    return build_tax_computation().compute(
        TaxCalculationRequest(
            NORTHWEST_TERRITORIES, 2025, (Artifact(EMPLOYMENT_INCOME, D(salary)),)
        )
    )


def _cents(amount: Decimal) -> Decimal:
    return amount.quantize(D("0.01"), ROUND_HALF_UP)


@pytest.mark.parametrize(("salary", "line_66", "cpp", "ei", "payable", "take_home"), CASES)
def test_the_northwest_territories_tax_cpp_ei_and_take_home_at_each_salary(
    salary: str, line_66: str, cpp: str, ei: str, payable: str, take_home: str
) -> None:
    worksheets = _worksheets(salary)

    assert _figure(worksheets, NT428, LINE_66) == D(line_66)
    assert _figure(worksheets, *CPP_BASE) + _figure(worksheets, *CPP_ENHANCED) == D(cpp)
    assert _figure(worksheets, *EI) == D(ei)
    assert _figure(worksheets, *TOTAL_PAYABLE) == D(payable)
    assert _figure(worksheets, *CPP2) == D("0.00")
    assert (
        D(salary)
        - _figure(worksheets, *TOTAL_PAYABLE)
        - _figure(worksheets, *EI)
        - _figure(worksheets, *CPP_BASE)
        - _figure(worksheets, *CPP_ENHANCED)
        - _figure(worksheets, *CPP2)
    ) == D(take_home)


@pytest.mark.parametrize(("salary", "line_66", "cpp", "ei", "payable", "take_home"), CASES)
def test_line_66_follows_from_the_printed_figures(
    salary: str, line_66: str, cpp: str, ei: str, payable: str, take_home: str
) -> None:
    income = D(salary)
    enhanced = _cents((income - D("3500")) * D("0.01"))
    net_income = income - enhanced
    # T2222: the lesser of 365 days at $22 (line 5) and 20% of net income (line 12).
    deduction = min(D("8030"), _cents(net_income * D("0.20")))
    taxable_income = net_income - deduction
    # Lines 2 to 8: the column (printed lower bound, rate and constant of line 7).
    columns = [
        ("0", "0.059", "0"),
        ("51964", "0.086", "3065.88"),
        ("103930", "0.122", "7534.95"),
        ("168967", "0.1405", "15469.47"),
    ]
    lower, rate, constant = [c for c in columns if D(c[0]) < taxable_income][-1]
    line_8 = _cents((taxable_income - D(lower)) * D(rate) + D(constant))
    # Line 9 plus the CPP base and EI amounts, at the printed 5.9%.
    base = D(cpp) - enhanced
    credits = _cents((D("17842") + base + D(ei)) * D("0.059"))
    expected = max(D("0"), line_8 - credits)

    assert expected == D(line_66)
