"""The Yukon marginal rate at a few salaries, worked by hand.

Each figure is worked from the printed rates.

The marginal rate (`ca-yt/marginal_tax_rate`) is the extra take-home deductions on a further dollar
of salary, for a salary-only filer: the federal and Yukon income tax rates and the
CPP, CPP2 and EI rates. Each figure below is the exact sum of its parts, and the parts are the
printed rates (T1 "Line 73: Rate", YT428 "Line 5: Rate", Schedule 8 lines 11, 12 and 22, T2204
lines 10 and 16), with the net income rate N = 1 - enhanced CPP rate - CPP2 rate (T1 line 22215
takes the enhanced and the second additional contributions off the income) and the credits at the
federal and the Yukon credit rate (6.4%) on the CPP base and EI rates:

    federal  = bracket rate x N + BPA phase-down - federal credit rate x (CPP base + EI)
    Yukon    = bracket rate x N + BPA phase-down - Yukon credit rate x (CPP base + EI)
    marginal = federal + Yukon + CPP base + CPP enhanced + CPP2 + EI

The Northern residents deduction (T2222, T1 line 25500) takes 20% of a further dollar of net income
off the taxable income while the 20% cap binds (net income under $40,150), so there a further dollar
raises the taxable income by N less the deduction rate 0.2 x N, and each bracket rate applies to
that (0.8 x N); from $45,000 up the deduction is the fixed $8,030 and has no slope.

Yukon has no low-income reduction, surtax or health premium. Its basic personal amount (YT428 line
9) and age amount (line 10) are copies of the T1 amounts (lines 30000 and 30100), so they fall as
the federal ones do: the basic personal amount by 1,591 / 75,532 of a dollar for each dollar of net
income between 177,882 and 253,414 (2025), and each dollar of the fall is tax at 6.4%.

The check against an extra run of the engine is in `test_return_marginal_tax_rate_extra_run.py`.

- 2025, $10,000: CPP 4.95% + 1% and EI 1.64% = 0.0759; no income tax.
- 2025, $30,000 (the 20% cap binds, N = 0.99, deduction rate 0.198, so 0.792 of a further dollar is
  taxed; federal column 1, Yukon column 1): federal 14.5% x 0.792 - 14.5% x 0.0659 = 0.1052845;
  Yukon 6.4% x 0.792 - 6.4% x 0.0659 = 0.0464704; contributions 0.0759: 0.2276549.
- 2025, $45,000 (taxable income 36,520, both in column 1): federal 14.5% x 0.99 - 14.5% x 0.0659 =
  0.1339945; Yukon 6.4% x 0.99 - 6.4% x 0.0659 = 0.0591424; contributions 0.0759: 0.2690369.
- 2025, $70,000 (over the EI maximum of $65,700; taxable income 61,305, federal column 2 and
  Yukon column 2): federal 20.5% x 0.99 - 14.5% x 0.0495 = 0.1957725; Yukon
  9% x 0.99 - 6.4% x 0.0495 = 0.085932; contributions 0.0495 + 0.01: 0.3412045.
- 2025, $150,000 (above the CPP ceilings, so N = 1 and nothing is left to credit; taxable income
  140,896, federal column 3 and Yukon column 3): federal 26% + Yukon 10.9% = 0.369.
- 2025, $200,000 and $250,000 (no contributions; taxable income 190,896 and 241,896, federal
  column 4 and Yukon column 4; net income inside the basic personal amount's fall): federal 29% +
  14.5% x 1,591 / 75,532 (0.0210639 to seven places) = 0.2930542655; Yukon 12.8% + 6.4% x
  0.0210639 = 0.1293480896; 0.4224023551.
- 2026, $30,000 (the 20% cap binds): federal 14% x 0.792 - 14% x 0.0658 = 0.101668; Yukon
  6.4% x 0.792 - 6.4% x 0.0658 = 0.0464768; contributions 0.0758: 0.2239448.
- 2026, $45,000: federal 14% x 0.99 - 14% x 0.0658 = 0.129388; Yukon 6.4% x 0.99 - 6.4% x 0.0658 =
  0.0591488; contributions 0.0758: 0.2643368.
- 2026, $70,000 (over the EI maximum of $68,900; taxable income 61,305, Yukon column 2 over
  58,523): federal 20.5% x 0.99 - 14% x 0.0495 = 0.19602; Yukon 0.085932; contributions 0.0595:
  0.341452.

The engine rounds the marginal rate half-up to 0.0001 like the average rate
(`ca/take_home_average_rate_rounding`), so the expected values in the parametrization are the exact
sums derived above rounded half-up to four places (e.g. 0.2690369 is 0.2690).

The fall of the Yukon age amount in the marginal rate, worked by hand, is pinned
below it, for a filer who gives a year of birth as well as the salary:

The age amount (YT428 line 10, a copy of T1 line 30100, Federal Worksheet 5000-D1 "Line 30100 -
Age amount") is the printed maximum of 9,028.00 less 15% (line 5) of the net income over
45,522.00 (line 3), for a filer born in 1960 or earlier. Each dollar of that fall is tax at the
credit rate of 6.4% (YT428 line 44), and the part of a further dollar of salary that is net income
is N = 1 less the enhanced CPP rate and the second additional CPP rate (T1 line 22215 takes both
off the income). So while the net income is over 45,522.00 and the amount is still above zero:

    age term = 0.15 x N x 0.064 = 0.0096 x N

and 0 otherwise. The amount, line 7 of the worksheet, is 0 from a net income of 105,708.67
(9,028.00 / 0.15 = 60,186.67 over the threshold); line 6 is rounded half-up to the cent, so the
cent-rounded amount is already 0.00 at 105,709.00 (0.15 x 60,187 = 9,028.05) and still 0.10 at
105,708.00 (0.15 x 60,186 = 9,027.90). For 2026 the maximum is 9,208.00 and the
threshold 46,432.00 (provisional): the amount is 0.10 at a net income of 107,818.00 (9,208.00 /
0.15 = 61,386.67 over the threshold; 0.15 x 61,386 = 9,207.90) and 0.00 at 107,819.00
(0.15 x 61,387 = 9,208.05).

Net income is the salary less the CPP enhanced and second additional deductions. 2025, born 1955
(the CPP is paid): 1% of the salary over 3,500 up to 71,300 (678.00 at most), and 4% of the salary
over 71,300 up to 81,200 (396.00 at most). 2026, born 1955 (71 all year, so no CPP): the net
income is the salary. The salaries below are worked back from the net income wanted:

- 2025, N = 0.99 up to 71,300: net income 0.99 x salary + 35.00. 45,946.46 gives
  45,946.46 - 424.46 = 45,522.00; 45,947.47 gives 45,947.47 - 424.47 = 45,523.00; 50,000 gives
  49,535.00; 0 gives 0.
- 2025, N = 0.96 from 71,300 to 81,200: net income salary - 678.00 - 0.04 x (salary - 71,300).
  75,000 gives 75,000 - 678.00 - 148.00 = 74,174.00. N = 0.96 gives 0.0096 x 0.96 = 0.009216.
- 2025, N = 1 from 81,200: net income salary - 1,074.00. 90,000 gives 88,926.00; 106,782 gives
  105,708.00 and 106,783 gives 105,709.00.
- 2026, N = 1: the term is 0.0096 at every salary the amount is still claimed.

A filer born in 1980 (under 65) or with no year of birth claims no age amount, so the term is 0
whatever the net income. In 2025 the filer born in 1955 pays the same CPP as the one born in 1980,
so the Yukon marginal rate differs from theirs by exactly the term.

The fall of the basic personal amount is pinned in `BASIC_PERSONAL_AMOUNT_FALL` below, for every
filer: 0 up to a net income of 177,882.00 and from 253,414.00 (2025; 181,440.00 and 258,482.00 in
2026) and 6.4% x 0.0210639 x N inside, with N = 1 there.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_YEAR
from tests.kinds import bundled_kinds

D = Decimal
YUKON = JurisdictionCode("CA-YT")
RETURN = "ca-yt/return"
AGE_TERM = "ca-yt/marginal_yukon_age_credit_rate"
BPA_TERM = "ca-yt/marginal_yukon_bpa_credit_rate"
PROVINCIAL = "ca-yt/yukon_marginal_rate"
LINE_4 = "ca-yt/marginal_age_income_over_threshold"
CLAIMED = "ca-yt/marginal_age_amount_claimed"


@pytest.mark.parametrize(
    ("year", "salary", "rate"),
    [
        (2025, "0", "0"),
        (2025, "2020", "1"),
        (2025, "2000", "1"),
        (2025, "2000.01", "1"),
        (2025, "3500", "0.0759"),
        (2025, "3500.01", "0.0759"),
        (2025, "10000", "0.0759"),
        (2025, "30000", "0.2277"),
        (2025, "45000", "0.2690"),
        (2025, "70000", "0.3412"),
        (2025, "150000", "0.3690"),
        (2025, "200000", "0.4224"),
        (2025, "250000", "0.4224"),
        (2026, "2000", "1"),
        (2026, "2000.01", "1"),
        (2026, "3500", "0.0758"),
        (2026, "3500.01", "0.0758"),
        (2026, "30000", "0.2239"),
        (2026, "45000", "0.2643"),
        (2026, "70000", "0.3415"),
    ],
)
def test_the_marginal_rate_is_the_sum_of_the_rates_that_apply_rounded_to_four_decimals(
    year: int, salary: str, rate: str
) -> None:
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(YUKON, year, (Artifact(EMPLOYMENT_INCOME, D(salary)),))
    )
    (summary,) = worksheets["ca-yt/return"]

    assert summary.get(bundled_kinds().kind("ca-yt/marginal_tax_rate")).value == D(rate)


# Year, salary, then the worksheet's line 4 (net income over 45,522.00), the age amount claimed
# (line 7) and the term for a filer born in 1955.
BORN_1955 = [
    # 2025: net income 0, then exactly the threshold (no effect), one dollar over, mid-range.
    (2025, "0", "0.00", "9028.00", "0"),
    (2025, "45946.46", "0.00", "9028.00", "0"),
    (2025, "45947.47", "1.00", "9027.85", "0.009504"),
    (2025, "50000", "4013.00", "8426.05", "0.009504"),
    # 2025: in the second additional CPP band (N = 0.96) and above it (N = 1).
    (2025, "75000", "28652.00", "4730.20", "0.009216"),
    (2025, "90000", "43404.00", "2517.40", "0.0096"),
    # 2025: the last whole dollar of net income before the amount is used up, and the first at 0.
    (2025, "106782", "60186.00", "0.10", "0.0096"),
    (2025, "106783", "60187.00", "0.00", "0"),
    (2025, "120000", "73404.00", "0.00", "0"),
    # 2026: net income is the salary.
    (2026, "0", "0.00", "9208.00", "0"),
    (2026, "46432", "0.00", "9208.00", "0"),
    (2026, "46433", "1.00", "9207.85", "0.0096"),
    (2026, "60000", "13568.00", "7172.80", "0.0096"),
    (2026, "107818", "61386.00", "0.10", "0.0096"),
    (2026, "107819", "61387.00", "0.00", "0"),
    (2026, "110000", "63568.00", "0.00", "0"),
]


def _worksheet(year: int, salary: str, birth_year: int | None) -> Worksheet:
    artifacts: list[Artifact[Decimal] | Artifact[int]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if birth_year is not None:
        artifacts.append(Artifact(BIRTH_YEAR, birth_year))
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(YUKON, year, tuple(artifacts))
    )
    (summary,) = worksheets[RETURN]
    return summary


def _figure(summary: Worksheet, kind: str) -> Decimal:
    value = summary.get(bundled_kinds().kind(kind)).value
    assert isinstance(value, Decimal)
    return value


@pytest.mark.parametrize(("year", "salary", "line_4", "claimed", "term"), BORN_1955)
def test_the_age_amount_term_of_a_filer_born_in_1955_is_the_credit_rate_on_its_fall(
    year: int, salary: str, line_4: str, claimed: str, term: str
) -> None:
    summary = _worksheet(year, salary, 1955)

    assert _figure(summary, LINE_4) == D(line_4)
    assert _figure(summary, CLAIMED) == D(claimed)
    assert _figure(summary, AGE_TERM) == D(term)


@pytest.mark.parametrize("birth_year", [1980, None])
@pytest.mark.parametrize(
    ("year", "salary"),
    [
        (2025, "0"),
        (2025, "45946.46"),
        (2025, "45947.47"),
        (2025, "50000"),
        (2025, "106782"),
        (2025, "106783"),
        (2026, "46433"),
        (2026, "60000"),
        (2026, "107818"),
        (2026, "107819"),
    ],
)
def test_a_filer_born_in_1980_or_with_no_year_of_birth_has_no_age_amount_term(
    birth_year: int | None, year: int, salary: str
) -> None:
    summary = _worksheet(year, salary, birth_year)

    assert _figure(summary, CLAIMED) == D("0")
    assert _figure(summary, AGE_TERM) == D("0")


@pytest.mark.parametrize(
    ("salary", "term"),
    [
        ("45946.46", "0"),
        ("45947.47", "0.009504"),
        ("50000", "0.009504"),
        ("75000", "0.009216"),
        ("106782", "0.0096"),
        ("106783", "0"),
    ],
)
@pytest.mark.parametrize("other_birth_year", [1980, None])
def test_the_provincial_marginal_rate_of_the_1955_filer_is_higher_by_the_term_in_2025(
    salary: str, term: str, other_birth_year: int | None
) -> None:
    older = _figure(_worksheet(2025, salary, 1955), PROVINCIAL)
    other = _figure(_worksheet(2025, salary, other_birth_year), PROVINCIAL)

    assert older - other == D(term)


# Year, salary, then the term of the fall of the basic personal amount (YT428 line 9, a copy of T1
# line 30000): 6.4% x the federal fall per dollar of net income (1,591 / 75,532 in 2025 and
# 1,623 / 77,042 in 2026, each rounded to seven places) x N, which is 1 above the CPP ceilings.
# Net income is the salary less 1,074.00 (2025: 678.00 CPP enhanced + 396.00 CPP2) or less 1,127.00
# (2026: 711.00 + 416.00). The fall runs over a net income above 177,882.00 (181,440.00) and up to
# and including 253,414.00 (258,482.00): a net income exactly at the start is outside and one
# exactly at the end is inside, as a bracket at its edge reads the band below.
BASIC_PERSONAL_AMOUNT_FALL = [
    (2025, "100000", "0"),
    (2025, "178956", "0"),
    (2025, "178957", "0.0013480896"),
    (2025, "200000", "0.0013480896"),
    (2025, "254488", "0.0013480896"),
    (2025, "254489", "0"),
    (2025, "300000", "0"),
    (2026, "100000", "0"),
    (2026, "182567", "0"),
    (2026, "182568", "0.0013482496"),
    (2026, "200000", "0.0013482496"),
    (2026, "259609", "0.0013482496"),
    (2026, "259610", "0"),
]


@pytest.mark.parametrize(("year", "salary", "term"), BASIC_PERSONAL_AMOUNT_FALL)
@pytest.mark.parametrize("birth_year", [1980, None])
def test_the_basic_personal_amount_term_is_the_credit_rate_on_its_fall(
    year: int, salary: str, term: str, birth_year: int | None
) -> None:
    summary = _worksheet(year, salary, birth_year)

    assert _figure(summary, BPA_TERM) == D(term)
