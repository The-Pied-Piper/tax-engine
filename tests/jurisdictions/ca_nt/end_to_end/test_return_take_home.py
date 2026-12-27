"""The Northwest Territories take-home return (2025): T1 line 167, "Refund or balance owing",
from the salary alone, with the real Northwest Territories manifest composed end to end.

The registered engine (`build_tax_computation`) runs over the real Northwest Territories 2025
manifest, with the gross salary (`ca/employment_income`) the only input and every optional input
left blank. The return sheet (`ca-nt/return`) holds T1 line 167 at salaries of $20,000, $70,000 and
$200,000: -2,042.94 / 7,556.24 / 53,433.27 (positive is a balance owing, negative a refund).

Form text (T1 General 5006-R): "Line 147 and line 42800: Provincial or territorial tax", "Line 148
and line 43500: Add lines 143 to 147. Total payable", "Line 166 and line 48200: Add lines 150 to
165. Total credits" and "Line 167: Line 149 minus line 166 ... Refund or balance owing", line 149
being "Enter the amount from line 148 of the previous page.". So line 167 is the total payable
(line 148) less the total credits (line 166); the tests tie it to the T1 form's own sheet, to NT428
line 66 (T1 line 42800) and, at $70,000, to a take-home worked from the printed CPP and EI figures.
NT479 (the cost of living tax credit) supplies T1 line 47900, after line 43500, so line 166 and
line 167 include it (409.94 at $20,000, 942.00 at $70,000 and $200,000: NT479 has its own end-to-end
test) while the take-home basis does not. The line
143 figure (net federal tax, line 42000) is read from the T1 sheet: it is pinned by the federal
tests, and it is the same figure every province's return reads at the same salaries.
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
NORTHWEST_TERRITORIES = JurisdictionCode("CA-NT")
RETURN = "ca-nt/return"
T1 = "ca/t1_tax_and_credits"
REFUND = "ca/t1_refund_or_balance_owing"
NT428 = "ca-nt/nt428"
LINE_167 = "ca/refund_or_balance_owing"
LINE_66 = "ca-nt/nt428_northwest_territories_tax_line_66"
LINE_143 = "ca/net_federal_tax"
LINE_147 = "ca/provincial_tax_line_42800"
LINE_148 = "ca/total_payable"
LINE_166 = "ca/total_credits"
LINE_45000 = "ca/ei_overpayment_line_45000"
LINE_45300 = "ca/cwb_line_45300"
LINE_47900 = "ca/provincial_credits_line_47900"
SALARIES = ["20000", "70000", "200000"]


def _figure(sheet: Worksheet, name: str) -> Decimal:
    kind = artifact_kinds().kind(name)
    assert isinstance(kind, AmountKind)
    return sheet.get(kind).value


def _worksheets(salary: str) -> dict[str, tuple[Worksheet, ...]]:
    return build_tax_computation().compute(
        TaxCalculationRequest(
            NORTHWEST_TERRITORIES, 2025, (Artifact(EMPLOYMENT_INCOME, D(salary)),)
        )
    )


@pytest.mark.parametrize(
    ("salary", "refund_or_balance_owing"),
    [
        # Line 166 is the Canada workers benefit plus NT479 line 21 (T1 line 47900): 1,633.00 +
        # 409.94, 0.00 + 942.00 and 0.00 + 942.00 (the maximum) against the tax.
        ("20000", "-2042.94"),
        ("70000", "7556.24"),
        ("200000", "53433.27"),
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
    line_143 = _figure(t1, LINE_143)
    line_147 = _figure(t1, LINE_147)
    line_148 = _figure(t1, LINE_148)
    line_166 = _figure(t1, LINE_45000) + _figure(t1, LINE_45300) + _figure(t1, LINE_47900)

    assert line_148 == line_143 + line_147
    assert _figure(worksheets[REFUND][0], LINE_166) == line_166
    assert _figure(summary, LINE_167) == line_148 - line_166


@pytest.mark.parametrize("salary", SALARIES)
def test_the_northwest_territories_form_feeds_t1_line_42800(salary: str) -> None:
    worksheets = _worksheets(salary)
    (t1,) = worksheets[T1]
    (nt428,) = worksheets[NT428]

    assert _figure(t1, LINE_147) == _figure(nt428, LINE_66)


def test_the_70000_take_home_follows_from_the_printed_figures() -> None:
    worksheets = _worksheets("70000")
    (t1,) = worksheets[T1]
    (summary,) = worksheets[RETURN]
    cpp = (D("70000") - D("3500")) * D("0.0595")
    ei = D("1077.48")
    total_payable = _figure(t1, LINE_143) + D("2558.75")
    take_home = D("70000") - cpp - ei - total_payable

    assert cpp == D("3956.75")
    # NT479 line 21 (942.00, the maximum, at the net income 69,335.00) comes off line 167.
    assert _figure(summary, LINE_167) == total_payable - D("942.00")
    assert total_payable == D("8498.24")
    assert take_home == D("56467.53")
    assert D("70000") - cpp - ei - _figure(t1, LINE_148) == take_home
