"""The Northwest Territories marginal rate at a few salaries, worked by hand.

Each figure is worked from the printed rates.

The marginal rate (`ca-nt/marginal_tax_rate`) is the extra take-home deductions on a further dollar
of salary, for a salary-only filer: the federal and Northwest Territories income tax rates and the
CPP, CPP2 and EI rates. Each figure below is the exact sum of its parts, and the parts are the
printed rates (T1 "Line 73: Rate", NT428 "Line 5: Rate", Schedule 8 lines 11, 12 and 22, T2204
lines 10 and 16), with the net income rate N = 1 - enhanced CPP rate - CPP2 rate (T1 line 22215
takes the enhanced and the second additional contributions off the income) and the credits at the
federal and the Northwest Territories credit rate (5.9%) on the CPP base and EI rates:

    federal  = bracket rate x N + BPA phase-down - federal credit rate x (CPP base + EI)
    NT       = bracket rate x N - NT credit rate x (CPP base + EI)
    marginal = federal + NT + CPP base + CPP enhanced + CPP2 + EI

The Northern residents deduction (T2222, T1 line 25500) takes 20% of a further dollar of net income
off the taxable income while the 20% cap binds (net income under $40,150), so there a further dollar
raises the taxable income by N less the deduction rate 0.2 x N, and each bracket rate applies to
that (0.8 x N); from $45,000 up the deduction is the fixed $8,030 and has no slope.

The check against an extra run of the engine is in `test_return_marginal_tax_rate_extra_run.py`.

- 2025, $10,000: CPP 4.95% + 1% and EI 1.64% = 0.0759; no income tax.
- 2025, $30,000 (the 20% cap binds, N = 0.99, deduction rate 0.198, so 0.792 of a further dollar is
  taxed; federal column 1): federal 14.5% x 0.792 - 14.5% x 0.0659 = 0.1052845; Northwest
  Territories 5.9% x 0.792 - 5.9% x 0.0659 = 0.0428399; contributions 0.0759: 0.2240244.
- 2025, $45,000 (taxable income 36,520, both in column 1): federal 14.5% x 0.99 - 14.5% x 0.0659 =
  0.1339945; Northwest Territories 5.9% x 0.99 - 5.9% x 0.0659 = 0.0545219; contributions 0.0759:
  0.2644164.
- 2025, $70,000 (over the EI maximum of $65,700; taxable income 61,305, federal column 2 and
  Northwest Territories column 2): federal 20.5% x 0.99 - 14.5% x 0.0495 = 0.1957725; NT
  8.6% x 0.99 - 5.9% x 0.0495 = 0.0822195; contributions 0.0495 + 0.01: 0.337492.
- 2025, $150,000 (above the CPP ceilings, so N = 1 and nothing is left to credit; taxable income
  140,896, federal column 3 and NT column 3): federal 26% + NT 12.2% = 0.382.
- 2025, $200,000 and $250,000 (no contributions; taxable income over 168,967): federal 29% + 14.5% x
  1,591 / 75,532 (0.0210639 to seven places) = 0.2930542655; NT 14.05%: 0.4335542655.
- 2026, $30,000 (the 20% cap binds): federal 14% x 0.792 - 14% x 0.0658 = 0.101668; NT
  5.9% x 0.792 - 5.9% x 0.0658 = 0.0428458; contributions 0.0758: 0.2203138.
- 2026, $45,000: federal 14% x 0.99 - 14% x 0.0658 = 0.129388; NT 5.9% x 0.99 - 5.9% x 0.0658 =
  0.0545278; contributions 0.0758: 0.2597158.
- 2026, $70,000 (over the EI maximum of $68,900; taxable income 61,305, NT column 2 over 53,003):
  federal 20.5% x 0.99 - 14% x 0.0495 = 0.19602; NT 0.0822195; contributions 0.0595: 0.3377395.

The engine rounds the marginal rate half-up to 0.0001 like the average rate
(`ca/take_home_average_rate_rounding`), so the expected values in the parametrization are the exact
sums derived above rounded half-up to four places (e.g. 0.2644164 is 0.2644).

The fall of the Northwest Territories age amount in the marginal rate, worked by hand, is pinned
below it, for a filer who gives a year of birth as well as the salary:

The age amount (NT428 line 10, Worksheet NT428 "Line 58080 - Age amount") is the printed maximum
of 8,727.00 less 15% (line 5) of the net income over 45,522.00 (line 3), for a filer born in 1960
or earlier. Each dollar of that fall is tax at the credit rate of 5.9% (NT428 line 51), and the
part of a further dollar of salary that is net income is N = 1 less the enhanced CPP rate and the
second additional CPP rate (T1 line 22215 takes both off the income). So while the net income is
over 45,522.00 and the amount is still above zero:

    age term = 0.15 x N x 0.059 = 0.00885 x N

and 0 otherwise. The amount, line 7 of the worksheet, is 0 from a net income of 103,702.00
(8,727.00 / 0.15 = 58,180.00 over the threshold). For 2026 the maximum is 8,902.00 and the
threshold 46,432.00 (provisional): line 7 is 0 from a net income of 105,778.67 (8,902.00 / 0.15 =
59,346.67 over the threshold); line 6 is rounded half-up to the cent, so the cent-rounded amount is
already 0.00 at 105,778.64 (0.15 x 59,346.64 = 8,901.996) and still 0.01 at 105,778.63
(0.15 x 59,346.63 = 8,901.9945).

Net income is the salary less the CPP enhanced and second additional deductions. 2025, born 1955
(the CPP is paid): 1% of the salary over 3,500 up to 71,300 (678.00 at most), and 4% of the salary
over 71,300 up to 81,200 (396.00 at most). 2026, born 1955 (71 all year, so no CPP): the net
income is the salary. The salaries below are worked back from the net income wanted:

- 2025, N = 0.99 up to 71,300: net income 0.99 x salary + 35.00. 45,946.46 gives
  45,946.46 - 424.46 = 45,522.00; 45,947.47 gives 45,947.47 - 424.47 = 45,523.00; 50,000 gives
  49,535.00; 0 gives 0.
- 2025, N = 0.96 from 71,300 to 81,200: net income salary - 678.00 - 0.04 x (salary - 71,300).
  75,000 gives 75,000 - 678.00 - 148.00 = 74,174.00. N = 0.96 gives 0.00885 x 0.96 = 0.008496.
- 2025, N = 1 from 81,200: net income salary - 1,074.00. 90,000 gives 88,926.00; 104,775 gives
  103,701.00 and 104,776 gives 103,702.00.
- 2026, N = 1: the term is 0.00885 at every salary the amount is still claimed.

A filer born in 1980 (under 65) or with no year of birth claims no age amount, so the term is 0
whatever the net income. In 2025 the filer born in 1955 pays the same CPP as the one born in 1980,
so the Northwest Territories marginal rate differs from theirs by exactly the term.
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
NORTHWEST_TERRITORIES = JurisdictionCode("CA-NT")
RETURN = "ca-nt/return"
AGE_TERM = "ca-nt/marginal_northwest_territories_age_credit_rate"
PROVINCIAL = "ca-nt/northwest_territories_marginal_rate"
LINE_4 = "ca-nt/marginal_age_income_over_threshold"
CLAIMED = "ca-nt/marginal_age_amount_claimed"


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
        (2025, "30000", "0.2240"),
        (2025, "45000", "0.2644"),
        (2025, "70000", "0.3375"),
        (2025, "150000", "0.3820"),
        (2025, "200000", "0.4336"),
        (2025, "250000", "0.4336"),
        (2026, "2000", "1"),
        (2026, "2000.01", "1"),
        (2026, "3500", "0.0758"),
        (2026, "3500.01", "0.0758"),
        (2026, "30000", "0.2203"),
        (2026, "45000", "0.2597"),
        (2026, "70000", "0.3377"),
    ],
)
def test_the_marginal_rate_is_the_sum_of_the_rates_that_apply_rounded_to_four_decimals(
    year: int, salary: str, rate: str
) -> None:
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(
            NORTHWEST_TERRITORIES, year, (Artifact(EMPLOYMENT_INCOME, D(salary)),)
        )
    )
    (summary,) = worksheets["ca-nt/return"]

    assert summary.get(bundled_kinds().kind("ca-nt/marginal_tax_rate")).value == D(rate)


# Year, salary, then the worksheet's line 4 (net income over 45,522.00), the age amount claimed
# (line 7) and the term for a filer born in 1955.
BORN_1955 = [
    # 2025: net income 0, then exactly the threshold (no effect), one dollar over, mid-range.
    (2025, "0", "0.00", "8727.00", "0"),
    (2025, "45946.46", "0.00", "8727.00", "0"),
    (2025, "45947.47", "1.00", "8726.85", "0.0087615"),
    (2025, "50000", "4013.00", "8125.05", "0.0087615"),
    # 2025: in the second additional CPP band (N = 0.96) and above it (N = 1).
    (2025, "75000", "28652.00", "4429.20", "0.008496"),
    (2025, "90000", "43404.00", "2216.40", "0.00885"),
    # 2025: the last whole dollar of net income before the amount is used up, and the first at 0.
    (2025, "104775", "58179.00", "0.15", "0.00885"),
    (2025, "104776", "58180.00", "0.00", "0"),
    (2025, "120000", "73404.00", "0.00", "0"),
    # 2026: net income is the salary.
    (2026, "0", "0.00", "8902.00", "0"),
    (2026, "46432", "0.00", "8902.00", "0"),
    (2026, "46433", "1.00", "8901.85", "0.00885"),
    (2026, "60000", "13568.00", "6866.80", "0.00885"),
    (2026, "105778.63", "59346.63", "0.01", "0.00885"),
    (2026, "105778.64", "59346.64", "0.00", "0"),
    (2026, "110000", "63568.00", "0.00", "0"),
]


def _worksheet(year: int, salary: str, birth_year: int | None) -> Worksheet:
    artifacts: list[Artifact[Decimal] | Artifact[int]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if birth_year is not None:
        artifacts.append(Artifact(BIRTH_YEAR, birth_year))
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(NORTHWEST_TERRITORIES, year, tuple(artifacts))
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
        (2025, "104775"),
        (2025, "104776"),
        (2026, "46433"),
        (2026, "60000"),
        (2026, "105778.63"),
        (2026, "105778.64"),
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
        ("45947.47", "0.0087615"),
        ("50000", "0.0087615"),
        ("75000", "0.008496"),
        ("104775", "0.00885"),
        ("104776", "0"),
    ],
)
@pytest.mark.parametrize("other_birth_year", [1980, None])
def test_the_provincial_marginal_rate_of_the_1955_filer_is_higher_by_the_term_in_2025(
    salary: str, term: str, other_birth_year: int | None
) -> None:
    older = _figure(_worksheet(2025, salary, 1955), PROVINCIAL)
    other = _figure(_worksheet(2025, salary, other_birth_year), PROVINCIAL)

    assert older - other == D(term)
