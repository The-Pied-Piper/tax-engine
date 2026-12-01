"""The Nunavut take-home return (2025): T1 line 167, "Refund or balance owing", from the salary
alone, with the real Nunavut manifest composed end to end.

The registered engine (`build_tax_computation`) runs over the real Nunavut 2025 manifest, with the
gross salary (`ca/employment_income`) the only input and every optional input left blank. The
Northern residents deduction (T1 line 25500, Form T2222) is not claimed here: the days of T2222
lines 1 and 2 are not answered yet (see the ticket), so every figure below is the no-claim figure.

Form text (T1 General 5006-R): "Line 147 and line 42800: Provincial or territorial tax", "Line 148
and line 43500: Add lines 143 to 147. Total payable", "Line 166 and line 48200: Add lines 150 to
165. Total credits" and "Line 167: Line 149 minus line 166 ... Refund or balance owing". Form
NU428 line 66 "Enter this amount on line 42800 of your return." The tests tie line 167 to the T1
form's own sheet, NU428 line 66 to T1 line 42800, and the take-home to the printed CPP and EI
figures (CPP 4.95% of pensionable earnings over $3,500 to the $71,300 maximum, enhanced 1%, the
second additional 4% from $71,300 to $81,200; EI 1.64% to $65,700)."""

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
RETURN = "ca-nu/return"
T1 = "ca/t1_tax_and_credits"
NU428 = "ca-nu/nu428"
LINE_167 = "ca/refund_or_balance_owing"
LINE_66 = "ca-nu/nu428_nunavut_tax_line_66"
LINE_143 = "ca/net_federal_tax"
LINE_147 = "ca/provincial_tax_line_42800"
LINE_148 = "ca/total_payable"
LINE_166 = "ca/total_credits"
LINE_45000 = "ca/ei_overpayment_line_45000"
LINE_45300 = "ca/cwb_line_45300"
SALARIES = ["20000", "30000", "70000", "200000"]

# Salary, then NU428 line 66, CPP (base plus enhanced), CPP2 and EI: the ticket's table, worked
# from the printed forms (Nunavut tax after the credits is 0 at $20,000 because they cover it).
NUNAVUT_TAX_CPP_EI = [
    ("20000", "0.00", "981.75", "0", "328.00"),
    ("30000", "346.29", "1576.75", "0", "492.00"),
    ("70000", "2266.51", "3956.75", "0", "1077.48"),
    ("200000", "13651.70", "4034.10", "396.00", "1077.48"),
]


def _figure(sheet: Worksheet, name: str) -> Decimal:
    kind = artifact_kinds().kind(name)
    assert isinstance(kind, AmountKind)
    return sheet.get(kind).value


def _worksheets(salary: str) -> dict[str, tuple[Worksheet, ...]]:
    return build_tax_computation().compute(
        TaxCalculationRequest(NUNAVUT, 2025, (Artifact(EMPLOYMENT_INCOME, D(salary)),))
    )


@pytest.mark.parametrize(
    ("salary", "refund_or_balance_owing"),
    [
        ("20000", "-1462.91"),
        ("30000", "339.45"),
        ("70000", "9852.15"),
        ("200000", "53119.44"),
    ],
)
def test_t1_line_167_is_the_refund_or_balance_owing(
    salary: str, refund_or_balance_owing: str
) -> None:
    (summary,) = _worksheets(salary)[RETURN]

    assert _figure(summary, LINE_167) == D(refund_or_balance_owing)


@pytest.mark.parametrize("salary", SALARIES)
def test_line_167_is_line_149_minus_line_166(salary: str) -> None:
    worksheets = _worksheets(salary)
    (summary,) = worksheets[RETURN]
    (t1,) = worksheets[T1]
    line_148 = _figure(t1, LINE_148)
    line_166 = _figure(t1, LINE_45000) + _figure(t1, LINE_45300)

    assert line_148 == _figure(t1, LINE_143) + _figure(t1, LINE_147)
    assert _figure(t1, LINE_166) == line_166
    assert _figure(summary, LINE_167) == line_148 - line_166


@pytest.mark.parametrize(("salary", "tax", "cpp", "cpp2", "ei"), NUNAVUT_TAX_CPP_EI)
def test_the_nunavut_tax_and_the_contributions_are_the_printed_figures(
    salary: str, tax: str, cpp: str, cpp2: str, ei: str
) -> None:
    worksheets = _worksheets(salary)
    (t1,) = worksheets[T1]
    (nu428,) = worksheets[NU428]
    pensionable = min(D(salary), D("71300")) - D("3500")
    second = min(max(D(salary) - D("71300"), D(0)), D("9900")) * D("0.04")

    assert _figure(nu428, LINE_66) == D(tax)
    assert _figure(t1, LINE_147) == D(tax)  # NU428 line 66 is entered on T1 line 42800
    assert pensionable * D("0.0595") == D(cpp)
    assert second == D(cpp2)
    assert min(D(salary), D("65700")) * D("0.0164") == D(ei)


# By hand at $70,000: taxable income 70,000 - 665 = 69,335. Federal 14.5% of 57,375 plus 20.5% of
# 11,960 = 10,771.175, less 14.5% of (16,129 + 1,471 + 3,291.75 + 1,077.48 = 21,969.23) = 3,185.54
# gives 7,585.64. Nunavut 4% of 54,707 plus 7% of 14,628 = 3,212.24, less 4% of (19,274 + 3,291.75
# + 1,077.48 = 23,643.23) = 945.73 gives 2,266.51. At $30,000: taxable 29,735; federal
# 4,311.575 - 14.5% of 19,403.75 = 1,498.04.
@pytest.mark.parametrize(
    ("salary", "federal_tax"),
    [("20000", "158.09"), ("30000", "1498.04"), ("70000", "7585.64"), ("200000", "39467.74")],
)
def test_the_total_payable_is_the_federal_tax_plus_the_nunavut_tax(
    salary: str, federal_tax: str
) -> None:
    worksheets = _worksheets(salary)
    (t1,) = worksheets[T1]
    (nu428,) = worksheets[NU428]

    assert _figure(t1, LINE_143) == D(federal_tax)
    assert _figure(t1, LINE_148) == D(federal_tax) + _figure(nu428, LINE_66)


@pytest.mark.parametrize(
    ("salary", "take_home"),
    [
        ("20000", "18532.16"),
        ("30000", "26086.92"),
        ("70000", "55113.62"),
        ("200000", "141372.98"),
    ],
)
def test_the_take_home_is_the_salary_less_total_payable_cpp_cpp2_and_ei(
    salary: str, take_home: str
) -> None:
    worksheets = _worksheets(salary)
    (t1,) = worksheets[T1]
    _, _, cpp, cpp2, ei = next(row for row in NUNAVUT_TAX_CPP_EI if row[0] == salary)

    got = D(salary) - _figure(t1, LINE_148) - D(cpp) - D(cpp2) - D(ei)

    assert got == D(take_home)
