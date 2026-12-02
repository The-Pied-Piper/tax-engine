"""The Nunavut marginal rate at a few salaries, worked by hand (2025 and 2026).

See `test_return_marginal_tax_rate_extra_run.py` for the independent double-run check. By hand,
2025: the net income rate is 0.99 (T1 line 22215 takes off 1% of a further dollar of CPP); the
credit-earning contribution rate is 0.0495 + 0.0164 = 0.0659 while EI is paid and 0.0495 after the
EI maximum of $65,700, so the credit on them is 0.002636 or 0.00198. Nunavut: 4% x 0.99 - 0.002636
= 0.036964; 7% x 0.99 - 0.00198 = 0.06732 at $70,000. The brackets (NU428 line 5) change where the
taxable income passes 54,707, 109,413 and 177,881. A blank T2222 days is read as 365, so the
Northern residents deduction (T1 line 25500) is in every figure; while its 20% limit binds (net
income under 40,150) a further dollar of salary also raises the deduction by 20% of the part left
in the net income, so the federal and Nunavut rates have that slope taken off
(`ca-nu/marginal_northern_deduction_rate` times the bracket rate; the federal column rate times
the federal gate): the federal figures below are the federal rate after that slope. The
engine rounds the marginal tax rate half-up to 0.0001 like the average rate
(`ca/take_home_average_rate_rounding`); the expected values are the exact sums rounded half-up to
four places. The parts at each threshold are pinned in `test_return_marginal_tax_rate_gates.py`.

2026 (provisional): the CPP, CPP2 and EI rates are the printed ones (EI 1.63%, so the credit-earning
rate is 0.0658 and the credit on it 14% federal, 4% Nunavut) and the first brackets are 14% and 4%.
At $45,000 federal 14% x 0.99 - 14% x 0.0658 = 0.129388, Nunavut 4% x 0.99 - 4% x 0.0658 =
0.036968, contributions 0.0758: 0.242156. At $70,000 (over the EI maximum of $68,900) federal
0.19602, Nunavut 7% x 0.99 - 4% x 0.0495 = 0.06732, contributions 0.0595: 0.32284.

The fall of the Nunavut age amount in the marginal rate, worked by hand, is pinned below the rates
above, for a filer who gives a year of birth as well as the salary.

The age amount (NU428 line 10, Worksheet NU428 "Line 58080 - Age amount") is the printed maximum
of 12,303.00 less 15% (line 5) of the net income over 45,522.00 (line 3), for a filer born in 1960
or earlier. Each dollar of that fall is tax at the credit rate of 4% (NU428 line 47), and the part
of a further dollar of salary that is net income is N = 1 less the enhanced CPP rate and the second
additional CPP rate (T1 line 22215 takes both off the income). So while the net income is over
45,522.00 and the amount is still above zero:

    age term = 0.15 x N x 0.04 = 0.006 x N

and 0 otherwise. The amount, line 7 of the worksheet, is 0 from a net income of 127,542.00
(12,303.00 / 0.15 = 82,020.00 over the threshold, the "or more, enter 0" figure of the worksheet).
For 2026 the maximum is 12,550.00 and the threshold 46,432.00 (provisional): line 7 is 0 from a
net income of 130,098.67 (12,550.00 / 0.15 = 83,666.67 over the threshold); line 6 is rounded
half-up to the cent, so the cent-rounded amount is already 0.00 at 130,098.64 (0.15 x 83,666.64 =
12,549.996) and still 0.01 at 130,098.63 (0.15 x 83,666.63 = 12,549.9945).

Net income is the salary less the CPP enhanced and second additional deductions. 2025, born 1955
(the CPP is paid): 1% of the salary over 3,500 up to 71,300 (678.00 at most), and 4% of the salary
over 71,300 up to 81,200 (396.00 at most). 2025, born 1950 (75, so no CPP), and 2026, born 1955 (71
all year, so no CPP): the net income is the salary. The salaries below are worked back from the net
income wanted:

- 2025, N = 0.99 up to 71,300: net income 0.99 x salary + 35.00. 45,946.46 gives
  45,946.46 - 424.46 = 45,522.00; 45,947.47 gives 45,947.47 - 424.47 = 45,523.00; 50,000 gives
  49,535.00; 0 gives 0.
- 2025, N = 0.96 from 71,300 to 81,200: net income salary - 678.00 - 0.04 x (salary - 71,300).
  75,000 gives 75,000 - 678.00 - 148.00 = 74,174.00. N = 0.96 gives 0.006 x 0.96 = 0.00576.
- 2025, N = 1 from 81,200: net income salary - 1,074.00. 90,000 gives 88,926.00; 128,615 gives
  127,541.00 and 128,616 gives 127,542.00.
- 2026, N = 1: the term is 0.006 at every salary the amount is still claimed.

A filer born in 1980 (under 65) or with no year of birth claims no age amount, so the term is 0
whatever the net income."""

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
NUNAVUT = JurisdictionCode("CA-NU")
RETURN = "ca-nu/return"
AGE_TERM = "ca-nu/marginal_nunavut_age_credit_rate"
PROVINCIAL = "ca-nu/nunavut_marginal_rate"
LINE_4 = "ca-nu/marginal_age_income_over_threshold"
CLAIMED = "ca-nu/marginal_age_amount_claimed"


@pytest.mark.parametrize(
    ("year", "salary", "rate"),
    [
        (2025, "0", "0"),
        (2025, "2000", "1"),
        (2025, "2000.01", "1"),
        (2025, "3500", "0.0759"),
        (2025, "3500.01", "0.0759"),
        (2025, "10000", "0.0759"),
        (2025, "30000", "0.2102"),
        (2025, "45000", "0.2469"),
        (2025, "70000", "0.3226"),
        (2025, "150000", "0.3500"),
        (2025, "200000", "0.4081"),
        (2026, "2000", "1"),
        (2026, "2000.01", "1"),
        (2026, "3500", "0.0758"),
        (2026, "3500.01", "0.0758"),
        (2026, "30000", "0.2065"),
        (2026, "45000", "0.2422"),
        (2026, "70000", "0.3228"),
        (2026, "275000", "0.4450"),
    ],
)
def test_the_marginal_rate_is_the_sum_of_the_rates_that_apply_rounded_to_four_decimals(
    year: int, salary: str, rate: str
) -> None:
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(NUNAVUT, year, (Artifact(EMPLOYMENT_INCOME, D(salary)),))
    )
    (summary,) = worksheets["ca-nu/return"]

    assert summary.get(bundled_kinds().kind("ca-nu/marginal_tax_rate")).value == D(rate)


# Year, birth year, salary, then the worksheet's line 4 (net income over the threshold), the age
# amount claimed (line 7) and the term.
BORN_1955_AND_1950 = [
    # 2025, born 1955 (CPP paid): net income 0, then exactly the threshold (no effect), one dollar
    # over, mid-range.
    (2025, 1955, "0", "0.00", "12303.00", "0"),
    (2025, 1955, "45946.46", "0.00", "12303.00", "0"),
    (2025, 1955, "45947.47", "1.00", "12302.85", "0.00594"),
    (2025, 1955, "50000", "4013.00", "11701.05", "0.00594"),
    # 2025: in the second additional CPP band (N = 0.96) and above it (N = 1).
    (2025, 1955, "75000", "28652.00", "8005.20", "0.00576"),
    (2025, 1955, "90000", "43404.00", "5792.40", "0.006"),
    # 2025: the last whole dollar of net income before the amount is used up, and the first at 0.
    (2025, 1955, "128615", "82019.00", "0.15", "0.006"),
    (2025, 1955, "128616", "82020.00", "0.00", "0"),
    (2025, 1955, "140000", "93404.00", "0.00", "0"),
    # 2025, born 1950 (no CPP, the net income is the salary): no slope at 30,000, the slope at
    # 70,000 and at the four net incomes around the two ends of the phase-out.
    (2025, 1950, "30000", "0.00", "12303.00", "0"),
    (2025, 1950, "45522", "0.00", "12303.00", "0"),
    (2025, 1950, "45523", "1.00", "12302.85", "0.006"),
    (2025, 1950, "70000", "24478.00", "8631.30", "0.006"),
    (2025, 1950, "127541", "82019.00", "0.15", "0.006"),
    (2025, 1950, "127542", "82020.00", "0.00", "0"),
    # 2026: net income is the salary.
    (2026, 1955, "0", "0.00", "12550.00", "0"),
    (2026, 1955, "46432", "0.00", "12550.00", "0"),
    (2026, 1955, "46433", "1.00", "12549.85", "0.006"),
    (2026, 1955, "60000", "13568.00", "10514.80", "0.006"),
    (2026, 1955, "130098.63", "83666.63", "0.01", "0.006"),
    (2026, 1955, "130098.64", "83666.64", "0.00", "0"),
    (2026, 1955, "150000", "103568.00", "0.00", "0"),
]


def _worksheet(year: int, salary: str, birth_year: int | None) -> Worksheet:
    artifacts: list[Artifact[Decimal] | Artifact[int]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if birth_year is not None:
        artifacts.append(Artifact(BIRTH_YEAR, birth_year))
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(NUNAVUT, year, tuple(artifacts))
    )
    (summary,) = worksheets[RETURN]
    return summary


def _figure(summary: Worksheet, kind: str) -> Decimal:
    value = summary.get(bundled_kinds().kind(kind)).value
    assert isinstance(value, Decimal)
    return value


@pytest.mark.parametrize(
    ("year", "birth_year", "salary", "line_4", "claimed", "term"), BORN_1955_AND_1950
)
def test_the_age_amount_term_of_a_filer_born_in_1960_or_earlier_is_the_credit_rate_on_its_fall(
    year: int, birth_year: int, salary: str, line_4: str, claimed: str, term: str
) -> None:
    summary = _worksheet(year, salary, birth_year)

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
        (2025, "128615"),
        (2025, "128616"),
        (2026, "46433"),
        (2026, "60000"),
        (2026, "130098.63"),
        (2026, "130098.64"),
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
        ("45947.47", "0.00594"),
        ("50000", "0.00594"),
        ("75000", "0.00576"),
        ("128615", "0.006"),
        ("128616", "0"),
    ],
)
def test_in_2025_the_nunavut_rate_of_a_filer_born_in_1955_is_that_of_one_born_in_1980_plus_the_term(
    salary: str, term: str
) -> None:
    # Both pay the same CPP, so the two Nunavut rates differ by exactly the age amount term.
    born_1955 = _figure(_worksheet(2025, salary, 1955), PROVINCIAL)
    born_1980 = _figure(_worksheet(2025, salary, 1980), PROVINCIAL)

    assert born_1955 - born_1980 == D(term)


@pytest.mark.parametrize(
    ("year", "salary", "rate"),
    [
        # Born 1950 pays no CPP, so only the 1.64% (1.63% in 2026) EI premium is left at 30,000
        # and the credits cover the federal and Nunavut tax.
        (2025, "30000", "0.0164"),
        # Federal 22.675% (20.5% plus the federal age amount's fall, 14.5% x 0.15 x 1), Nunavut
        # 7% + 0.006 = 0.076, no contributions at all above the EI maximum.
        (2025, "70000", "0.3028"),
        (2026, "30000", "0.0163"),
        (2026, "70000", "0.3020"),
    ],
)
def test_the_marginal_rate_of_a_filer_born_in_1950_has_the_age_term_in_the_nunavut_part(
    year: int, salary: str, rate: str
) -> None:
    summary = _worksheet(year, salary, 1950)

    assert _figure(summary, "ca-nu/marginal_tax_rate") == D(rate)
