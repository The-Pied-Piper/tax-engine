"""Form NU428 (2025, Nunavut tax, single filer) from the salary alone: the real Nunavut manifest
composed end to end.

Every NU428 line part has its own test with its neighbours typed in. This module runs the whole
chain: the registered engine (`build_tax_computation`) over the real Nunavut 2025 manifest, with
the gross salary (`ca/employment_income`) the only input and every optional input left blank. It
asserts the Nunavut tax of NU428 line 66, the CPP and EI amounts and the take-home at salaries of
$20,000, $30,000, $70,000 and $200,000.

Form text (Form NU428, CRA 5014-C): line 66 "Line 64 minus line 65 (if negative, enter "0") Enter
this amount on line 42800 of your return. Nunavut tax =".

The line 66 figures are 0.00 / 108.41 / 1,704.41 / 12,728.25. Each is derived apart from the engine
in `test_line_66_follows_from_the_printed_figures`, from the printed form alone: the Northern
residents deduction (T2222, T1 line 25500: the lesser of 365 days at $22 and 20% of net income, the
days taken as 365 for a full-year resident living alone), the column of lines 2 to 8 that the
taxable income falls in (printed bounds, rates and constants) and the credits base (line 9, the
basic personal amount $19,274, plus the CPP and EI amounts) at the printed 4% (line 47). The net
income is the salary less the enhanced CPP of T1 line 22215 (1% of the pensionable earnings) and
the second additional CPP of T1 line 22200 (4% of the earnings from $71,300 to $81,200). The
figures are not a CRA example.

The take-home is the salary less income tax (T1 line 43500), EI, CPP and CPP2; the federal part of
T1 line 43500 is the figure of the federal chain (pinned by the federal tests), and the take-home
totals below are worked from the printed contributions and the payable tax.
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
NUNAVUT = JurisdictionCode("CA-NU")
NU428 = "ca-nu/nu428"
T1 = "ca/t1_tax_and_credits"
LINE_66 = "ca-nu/nu428_nunavut_tax_line_66"
CPP_BASE = ("ca/schedule_8", "ca/schedule_8_cpp_base_contributions_on_return")
CPP_ENHANCED = ("ca/schedule_8", "ca/cpp_part_3_line_12")
CPP2 = ("ca/schedule_8", "ca/cpp_part_3_line_22")
EI = ("ca/t2204", "ca/t2204_line_16")
TOTAL_PAYABLE = (T1, "ca/total_payable")
# Salary, line 66, CPP (base plus enhanced), CPP2, EI, T1 line 43500, take-home.
CASES = [
    ("20000", "0.00", "981.75", "0.00", "328.00", "0.00", "18690.25"),
    ("30000", "108.41", "1576.75", "0.00", "492.00", "744.13", "27187.12"),
    ("70000", "1704.41", "3956.75", "0.00", "1077.48", "7643.90", "57321.87"),
    ("200000", "12728.25", "4034.10", "396.00", "1077.48", "49867.29", "144625.13"),
]
PARAMS = ("salary", "line_66", "cpp", "cpp2", "ei", "payable", "take_home")


def _figure(worksheets: dict[str, tuple[Worksheet, ...]], form: str, name: str) -> Decimal:
    kind = artifact_kinds().kind(name)
    assert isinstance(kind, AmountKind)
    return worksheets[form][0].get(kind).value


def _worksheets(salary: str) -> dict[str, tuple[Worksheet, ...]]:
    return build_tax_computation().compute(
        TaxCalculationRequest(NUNAVUT, 2025, (Artifact(EMPLOYMENT_INCOME, D(salary)),))
    )


def _cents(amount: Decimal) -> Decimal:
    return amount.quantize(D("0.01"), ROUND_HALF_UP)


@pytest.mark.parametrize(PARAMS, CASES)
def test_the_nunavut_tax_cpp_ei_and_take_home_at_each_salary(
    salary: str, line_66: str, cpp: str, cpp2: str, ei: str, payable: str, take_home: str
) -> None:
    worksheets = _worksheets(salary)

    assert _figure(worksheets, NU428, LINE_66) == D(line_66)
    assert _figure(worksheets, *CPP_BASE) + _figure(worksheets, *CPP_ENHANCED) == D(cpp)
    assert _figure(worksheets, *CPP2) == D(cpp2)
    assert _figure(worksheets, *EI) == D(ei)
    assert _figure(worksheets, *TOTAL_PAYABLE) == D(payable)
    assert (
        D(salary)
        - _figure(worksheets, *TOTAL_PAYABLE)
        - _figure(worksheets, *EI)
        - _figure(worksheets, *CPP_BASE)
        - _figure(worksheets, *CPP_ENHANCED)
        - _figure(worksheets, *CPP2)
    ) == D(take_home)


@pytest.mark.parametrize(PARAMS, CASES)
def test_line_66_follows_from_the_printed_figures(
    salary: str, line_66: str, cpp: str, cpp2: str, ei: str, payable: str, take_home: str
) -> None:
    income = D(salary)
    pensionable = min(income, D("71300")) - D("3500")
    enhanced = _cents(pensionable * D("0.01"))
    second_additional = _cents(min(max(income - D("71300"), D(0)), D("9900")) * D("0.04"))
    net_income = income - enhanced - second_additional
    # T2222: the lesser of 365 days at $22 (line 3 as 8,030) and 20% of net income.
    deduction = min(D("8030"), _cents(net_income * D("0.20")))
    taxable_income = net_income - deduction
    # Lines 2 to 8: the column (printed lower bound, rate and constant of line 7).
    columns = [
        ("0", "0.04", "0"),
        ("54707", "0.07", "2188.28"),
        ("109413", "0.09", "6017.70"),
        ("177881", "0.115", "12179.82"),
    ]
    lower, rate, constant = [c for c in columns if D(c[0]) < taxable_income][-1]
    line_8 = _cents((taxable_income - D(lower)) * D(rate) + D(constant))
    # Line 9 plus the CPP base and EI amounts, at the printed 4% of line 47.
    base = D(cpp) - enhanced
    credits = _cents((D("19274") + base + D(ei)) * D("0.04"))
    expected = max(D("0"), line_8 - credits)

    assert expected == D(line_66)
