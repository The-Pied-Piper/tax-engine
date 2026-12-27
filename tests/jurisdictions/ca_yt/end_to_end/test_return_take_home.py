"""The Yukon take-home return (2025): T1 line 167, "Refund or balance owing",
from the salary alone, with the real Yukon manifest composed end to end.

The registered engine (`build_tax_computation`) runs over the real Yukon 2025
manifest, with the gross salary (`ca/employment_income`) the only input and every optional input
left blank. The return sheet (`ca-yt/return`) holds T1 line 167 at salaries of $20,000, $70,000 and
$200,000: -1,633.00 / 8,559.16 / 53,140.19 (positive is a balance owing, negative a refund).

Form text (T1 General 5006-R): "Line 147 and line 42800: Provincial or territorial tax", "Line 148
and line 43500: Add lines 143 to 147. Total payable", "Line 166 and line 48200: Add lines 150 to
165. Total credits" and "Line 167: Line 149 minus line 166 ... Refund or balance owing", line 149
being "Enter the amount from line 148 of the previous page.". So line 167 is the total payable
(line 148) less the total credits (line 166); the tests tie it to the T1 form's own sheet, to YT428
line 79 (T1 line 42800) and, at $70,000, to a take-home worked from the printed CPP and EI figures.
No Yukon credits form is built (YT479 is not), so T1 line 47900 is blank. The line
143 figure (net federal tax, line 42000) is read from the T1 sheet: it is pinned by the federal
tests, and it is the same figure every province's return reads at the same salaries.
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
YUKON = JurisdictionCode("CA-YT")
RETURN = "ca-yt/return"
T1 = "ca/t1_tax_and_credits"
REFUND = "ca/t1_refund_or_balance_owing"
YT428 = "ca-yt/yt428"
LINE_167 = "ca/refund_or_balance_owing"
LINE_79 = "ca-yt/yt428_yukon_tax_line_79"
LINE_143 = "ca/net_federal_tax"
LINE_147 = "ca/provincial_tax_line_42800"
LINE_148 = "ca/total_payable"
LINE_166 = "ca/total_credits"
LINE_45000 = "ca/ei_overpayment_line_45000"
LINE_45300 = "ca/cwb_line_45300"
SALARIES = ["20000", "70000", "200000"]


def _figure(sheet: Worksheet, name: str) -> Decimal:
    kind = artifact_kinds().kind(name)
    assert isinstance(kind, AmountKind)
    return sheet.get(kind).value


def _worksheets(salary: str) -> dict[str, tuple[Worksheet, ...]]:
    return build_tax_computation().compute(
        TaxCalculationRequest(YUKON, 2025, (Artifact(EMPLOYMENT_INCOME, D(salary)),))
    )


@pytest.mark.parametrize(
    ("salary", "refund_or_balance_owing"),
    [("20000", "-1633.00"), ("70000", "8559.16"), ("200000", "53140.19")],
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
    line_143 = _figure(t1, LINE_143)
    line_147 = _figure(t1, LINE_147)
    line_148 = _figure(t1, LINE_148)
    line_166 = _figure(t1, LINE_45000) + _figure(t1, LINE_45300)

    assert line_148 == line_143 + line_147
    assert _figure(worksheets[REFUND][0], LINE_166) == line_166
    assert _figure(summary, LINE_167) == line_148 - line_166


@pytest.mark.parametrize("salary", SALARIES)
def test_the_yukon_form_feeds_t1_line_42800(salary: str) -> None:
    worksheets = _worksheets(salary)
    (t1,) = worksheets[T1]
    (yt428,) = worksheets[YT428]

    assert _figure(t1, LINE_147) == _figure(yt428, LINE_79)


def test_the_70000_take_home_follows_from_the_printed_figures() -> None:
    worksheets = _worksheets("70000")
    (t1,) = worksheets[T1]
    (summary,) = worksheets[RETURN]
    cpp = (D("70000") - D("3500")) * D("0.0595")
    ei = D("1077.48")
    # Net income: 70,000 less the enhanced CPP (1% of 66,500 = 665). The Northern residents
    # deduction (T2222, 365 + 365 days at $11) is 8,030, below 20% of the net income, so the
    # taxable income is 69,335 - 8,030 = 61,305.
    taxable = D("70000") - D("665") - D("8030")
    assert taxable == D("61305")
    # Federal (hand-worked): 14.5% to 57,375 (8,319.38 as the form's line 7 prints it) and 20.5%
    # over it; credits at 14.5% on the basic personal amount 16,129, the base CPP (4.95% of
    # 66,500 = 3,291.75), EI and the Canada employment amount 1,471.
    federal_before = D("8319.38") + D("805.65")
    federal_credits = _cents((D("16129") + D("3291.75") + ei + D("1471")) * D("0.145"))
    federal = federal_before - federal_credits
    # Yukon (hand-worked): column 2 (over 57,375: 9% plus 3,672.00), credits at 6.4% on the same
    # amounts.
    yukon_before = D("3672.00") + _cents((taxable - D("57375")) * D("0.09"))
    yukon_credits = _cents((D("16129") + D("3291.75") + ei + D("1471")) * D("0.064"))
    yukon = yukon_before - yukon_credits
    total_payable = federal + yukon
    take_home = D("70000") - cpp - ei - total_payable

    assert cpp == D("3956.75")
    assert federal == D("5939.49")
    assert _figure(t1, LINE_143) == federal
    assert yukon == D("2619.67")
    assert _figure(summary, LINE_167) == total_payable
    assert total_payable == D("8559.16")
    assert take_home == D("56406.61")
    assert D("70000") - cpp - ei - _figure(summary, LINE_167) == take_home


def _cents(amount: Decimal) -> Decimal:
    return amount.quantize(D("0.01"), ROUND_HALF_UP)
