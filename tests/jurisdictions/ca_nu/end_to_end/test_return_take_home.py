"""The Nunavut take-home return (2025): T1 line 167, "Refund or balance owing", from the salary
alone, with the real Nunavut manifest composed end to end.

The registered engine (`build_tax_computation`) runs over the real Nunavut 2025 manifest, with the
gross salary (`ca/employment_income`) the only input and every optional input left blank. A blank
Form T2222 line 1 and line 2 (the days) is read as 365 each: the take-home assumption of a
full-year resident living alone in their own dwelling, no trips and no special work site (owner,
1 Dec 2026), so every figure below includes the Northern residents deduction (T1 line 25500). The
last test gives 0 and 0 days to show the figures without it.

Form text (T1 General for Nunavut residents, CRA 5014-R): "Line 147 and line 42800: Provincial or
territorial tax", "Line 148 and line 43500: Add lines 143 to 147. Total payable", "Line 166 and
line 48200: Add lines 150 to 165. Total credits" and "Line 167: Line 149 minus line 166 ... Refund
or balance owing". Form NU428 line 66 "Enter this amount on line 42800 of your return." The take-
home is worked from the printed CPP and EI figures (CPP 4.95% of pensionable earnings over $3,500
to the $71,300 maximum, enhanced 1%, the second additional 4% from $71,300 to $81,200; EI 1.64% to
$65,700).

T2222 (Zone A, all of Nunavut): line 1 and line 2 are each 365 x $11.00 = 4,015.00, line 3 their
sum 8,030.00, the deduction the lesser of that and 20% of the net income (T1 line 23600), entered
on T1 line 25500. Net income is the salary less the enhanced CPP and the second additional CPP,
both entered on T1 line 22215.

By hand: net income 19,835 / 29,735 / 69,335 / 198,926; 20% is 3,967.00 / 5,947.00 (below the
8,030.00 cap) and the cap 8,030.00 at the other two. Taxable income 15,868 / 23,788 / 61,305 /
190,896. At $70,000 Nunavut: 4% of 54,707 plus 7% of 6,598 = 2,650.14 less 4% of 23,643.23
(945.73) = 1,704.41; federal: 14.5% of 57,375 plus 20.5% of 3,930 = 9,125.025 less 14.5% of
21,969.23 (3,185.54) = 5,939.49. At $30,000: Nunavut 4% of 23,788 = 951.52 less 4% of 21,077.75
(843.11) = 108.41; federal 14.5% of 23,788 = 3,449.26 less 14.5% of 19,403.75 (2,813.54) = 635.72.
At $20,000 both taxes are 0 (the credits cover them). At $200,000 the basic personal amount is
tapered to 15,685.72 for the net income of 198,926: federal 8,319.375 + 11,761.875 + 16,414.32 +
3,774.06 = 40,269.63 less 14.5% of 21,590.30 = 37,139.04."""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from typing import Any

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
REFUND = "ca/t1_refund_or_balance_owing"
NU428 = "ca-nu/nu428"
T2222 = "ca/t2222"
LINE_167 = "ca/refund_or_balance_owing"
LINE_66 = "ca-nu/nu428_nunavut_tax_line_66"
LINE_19 = "ca/t2222_line_19"
LINE_143 = "ca/net_federal_tax"
LINE_147 = "ca/provincial_tax_line_42800"
LINE_148 = "ca/total_payable"
LINE_166 = "ca/total_credits"
LINE_45000 = "ca/ei_overpayment_line_45000"
LINE_45300 = "ca/cwb_line_45300"
LINE_47900 = "ca/provincial_credits_line_47900"
SALARIES = ["20000", "30000", "70000", "200000"]
CENT = D("0.01")

# Salary, then T2222 line 19, NU428 line 66, net federal tax (T1 line 43500 less line 42800), total
# payable (T1 line 43500), T1 line 167, CPP (base plus enhanced), CPP2, EI and the take-home (salary
# less total payable, CPP, CPP2 and EI).
CASES = [
    ("20000", "3967.00", "0.00", "0.00", "0.00", "-2017.70", "981.75", "0", "328.00", "18690.25"),
    (
        "30000",
        "5947.00",
        "108.41",
        "635.72",
        "744.13",
        "-1355.45",
        "1576.75",
        "0",
        "492.00",
        "27187.12",
    ),
    (
        "70000",
        "8030.00",
        "1704.41",
        "5939.49",
        "7643.90",
        "6257.20",
        "3956.75",
        "0",
        "1077.48",
        "57321.87",
    ),
    (
        "200000",
        "8030.00",
        "12728.25",
        "37139.04",
        "49867.29",
        "48367.29",
        "4034.10",
        "396.00",
        "1077.48",
        "144625.13",
    ),
]
PARAMS = (
    "salary",
    "line_19",
    "nunavut_tax",
    "federal_tax",
    "payable",
    "line_167",
    "cpp",
    "cpp2",
    "ei",
    "take_home",
)


def _figure(sheet: Worksheet, name: str) -> Decimal:
    kind = artifact_kinds().kind(name)
    assert isinstance(kind, AmountKind)
    return sheet.get(kind).value


def _worksheets(
    salary: str, days: tuple[int, int] | None = None
) -> dict[str, tuple[Worksheet, ...]]:
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if days is not None:
        kinds = artifact_kinds()
        given += [
            Artifact(kinds.kind("ca/t2222_line_1_days"), days[0]),
            Artifact(kinds.kind("ca/t2222_line_2_days"), days[1]),
        ]
    return build_tax_computation().compute(TaxCalculationRequest(NUNAVUT, 2025, tuple(given)))


@pytest.mark.parametrize(PARAMS, CASES)
def test_the_return_with_the_northern_residents_deduction(
    salary: str,
    line_19: str,
    nunavut_tax: str,
    federal_tax: str,
    payable: str,
    line_167: str,
    cpp: str,
    cpp2: str,
    ei: str,
    take_home: str,
) -> None:
    worksheets = _worksheets(salary)
    (t1,) = worksheets[T1]
    (nu428,) = worksheets[NU428]
    (t2222,) = worksheets[T2222]
    (summary,) = worksheets[RETURN]

    assert _figure(t2222, LINE_19) == D(line_19)
    assert _figure(nu428, LINE_66) == D(nunavut_tax)
    assert _figure(t1, LINE_147) == D(nunavut_tax)  # NU428 line 66 is entered on T1 line 42800
    assert _figure(t1, LINE_143) == D(federal_tax)
    assert _figure(t1, LINE_148) == D(payable)
    assert D(payable) == D(federal_tax) + D(nunavut_tax)
    assert _figure(summary, LINE_167) == D(line_167)
    assert D(salary) - D(payable) - D(cpp) - D(cpp2) - D(ei) == D(take_home)


@pytest.mark.parametrize(
    ("salary", "refund_or_balance_owing"),
    [
        # Line 166 is the Canada workers benefit plus NU479 line 8 (T1 line 47900): 1,621.00 +
        # 396.70, 0.00 + 594.70, 0.00 + 1,386.70 and 0.00 + 1,500.00 (the maximum) against the tax.
        ("20000", "-2017.70"),
        ("30000", "-1355.45"),
        ("70000", "6257.20"),
        ("200000", "48367.29"),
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
def test_the_nunavut_form_feeds_t1_line_42800(salary: str) -> None:
    worksheets = _worksheets(salary)
    (t1,) = worksheets[T1]
    (nu428,) = worksheets[NU428]

    assert _figure(t1, LINE_147) == _figure(nu428, LINE_66)


@pytest.mark.parametrize(PARAMS, CASES)
def test_the_contributions_are_the_printed_figures(
    salary: str,
    line_19: str,
    nunavut_tax: str,
    federal_tax: str,
    payable: str,
    line_167: str,
    cpp: str,
    cpp2: str,
    ei: str,
    take_home: str,
) -> None:
    pensionable = min(D(salary), D("71300")) - D("3500")
    second = min(max(D(salary) - D("71300"), D(0)), D("9900")) * D("0.04")

    assert pensionable * D("0.0595") == D(cpp)
    assert second == D(cpp2)
    assert min(D(salary), D("65700")) * D("0.0164") == D(ei)


def test_the_70000_take_home_follows_from_the_printed_figures() -> None:
    worksheets = _worksheets("70000")
    (t1,) = worksheets[T1]
    (summary,) = worksheets[RETURN]
    cpp_base = (D("70000") - D("3500")) * D("0.0495")
    cpp = (D("70000") - D("3500")) * D("0.0595")
    ei = D("1077.48")
    # The Northern residents deduction is the cap of 8,030.00, and the enhanced CPP of 665.00 is
    # taken off on line 22215: net income 69,335, taxable income 61,305.
    taxable = D("70000") - (D("70000") - D("3500")) * D("0.01") - D("8030")
    federal = (
        D("0.145") * D("57375")
        + D("0.205") * (taxable - D("57375"))
        - D("0.145") * (D("16129") + D("1471") + cpp_base + ei)
    ).quantize(CENT, rounding=ROUND_HALF_UP)
    nunavut = (
        D("0.04") * D("54707")
        + D("0.07") * (taxable - D("54707"))
        - D("0.04") * (D("19274") + cpp_base + ei)
    ).quantize(CENT, rounding=ROUND_HALF_UP)
    total_payable = federal + nunavut
    take_home = D("70000") - cpp - ei - total_payable

    assert cpp == D("3956.75")
    assert taxable == D("61305")
    assert nunavut == D("1704.41")
    assert federal == D("5939.49")
    assert _figure(t1, LINE_143) == federal
    # NU479 line 8 (2% of the net income 69,335.00) is on T1 line 47900 and comes off line 167.
    assert _figure(summary, LINE_167) == total_payable - D("1386.70")
    assert total_payable == D("7643.90")
    assert take_home == D("57321.87")
    assert D("70000") - cpp - ei - _figure(t1, LINE_148) == take_home


# Without the deduction (0 and 0 days given), by hand at $70,000: taxable income 70,000 - 665 =
# 69,335. Federal 14.5% of 57,375 plus 20.5% of 11,960 = 10,771.175, less 14.5% of (16,129 + 1,471
# + 3,291.75 + 1,077.48 = 21,969.23) = 3,185.54 gives 7,585.64. Nunavut 4% of 54,707 plus 7% of
# 14,628 = 3,212.24, less 4% of 23,643.23 = 945.73 gives 2,266.51. At $30,000: taxable 29,735;
# federal 4,311.575 - 14.5% of 19,403.75 = 1,498.04; Nunavut 1,189.40 - 843.11 = 346.29.
# The NU479 credit does not depend on the deduction (net income is before it): line 167 falls by
# 396.70, 594.70, 1,386.70 and 1,500.00 (200,000: 2% of 198,926 is 3,978.52, capped).
@pytest.mark.parametrize(
    ("salary", "nunavut_tax", "federal_tax", "line_167"),
    [
        ("20000", "0.00", "158.09", "-1859.61"),
        ("30000", "346.29", "1498.04", "-255.25"),
        ("70000", "2266.51", "7585.64", "8465.45"),
        ("200000", "13651.70", "39467.74", "51619.44"),
    ],
)
def test_the_return_without_the_deduction_when_no_days_are_given(
    salary: str, nunavut_tax: str, federal_tax: str, line_167: str
) -> None:
    worksheets = _worksheets(salary, days=(0, 0))
    (t1,) = worksheets[T1]
    (nu428,) = worksheets[NU428]
    (summary,) = worksheets[RETURN]

    assert _figure(nu428, LINE_66) == D(nunavut_tax)
    assert _figure(t1, LINE_143) == D(federal_tax)
    assert _figure(summary, LINE_167) == D(line_167)
