"""The Yukon marginal rate agrees with a double run of the engine.

Checked for 2025 and 2026.

The marginal rate (`ca-yt/marginal_tax_rate`) is the change in the take-home deductions per extra
dollar of salary: T1 line 43500 "Total payable" plus the CPP base contribution (Schedule 8 line
25), the CPP enhanced contribution (line 12 of Part 3), the CPP2 contribution (line 22) and the
EI premium of T2204 line 16, for a salary-only filer. The return calculates it from the rates of
the forms and runs nothing twice. This test is the independent check: it runs the real engine at a
salary and at the salary plus $100, and compares the change in those deductions per dollar with the
rate the return calculated at the salary.

The sweep takes every salary from $1,000 to $400,000 in steps of $250 and some salaries between,
for both years, and `KNOWN_EXCEPTIONS` lists each salary where the rate changes inside the $100
run, so that the forward difference is not the derivative there. For each one the check is
repeated from the point the rate is meant for with a smaller step ($25, or $10 where the break is
within $25), where it agrees.
A break is one of two kinds:

- an exact band edge where the EI premium starts ($2,000): the published rate at the edge is the
  lower band's, which is 0, so the run is checked from one dollar above the edge. A contribution
  band that starts at its lower bound reads its own rate there, so $3,500 where the CPP starts is
  not a break: the run from $3,500 stays inside the CPP band;
- a break inside the run: where a salary-only filer first pays tax (the basic federal tax from a
  salary of 23,961.99 in 2025, YT428 line 79 from 23,961.94), the CPP ceiling, a federal or Yukon
  bracket (taxable income is the salary less the CPP enhanced and second additional deductions and
  the Northern residents deduction), and where the basic personal amount (YT428 line 9, a copy of T1
  line 30000) starts and stops falling, at a net income of 177,882 and 253,414 in 2025 (181,440 and
  258,482 in 2026).

Below a net income of $40,150 the 20% cap of the Northern residents deduction (T2222 line 12)
binds, so a further dollar raises the taxable income by 80% of the net income rate and the rate
carries that slope (the deduction rate of `ca/take_home_marginal_rates_northern_residents`); the
sweep covers those salaries like the others.

The cent rounding of the forms' lines moves a difference over a step of $1 by more than the
tolerance, which is why no step below $10 is used.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_YEAR
from tests.kinds import bundled_kinds

D = Decimal


YUKON = JurisdictionCode("CA-YT")
RETURN = "ca-yt/return"
MARGINAL = "ca-yt/marginal_tax_rate"
TOLERANCE = D("0.001")
# The take-home deductions, as the manifest's `take_home` block names them.
DEDUCTIONS = (
    ("ca/t1_tax_and_credits", "ca/total_payable"),
    ("ca/schedule_8", "ca/schedule_8_cpp_base_contributions_on_return"),
    ("ca/schedule_8", "ca/cpp_part_3_line_12"),
    ("ca/schedule_8", "ca/cpp_part_3_line_22"),
    ("ca/t2204", "ca/t2204_line_16"),
)
# Salaries in each part of the rate (no tax, the EI band, the 20% cap of the Northern residents
# deduction, the brackets, the CPP2 band, the basic personal amount's phase-down), and the salaries
# of `KNOWN_EXCEPTIONS`.
SALARIES = (
    1_500,
    2_000,
    2_020,
    3_500,
    5_000,
    10_000,
    15_000,
    20_000,
    22_750,
    23_900,
    24_400,
    25_000,
    30_000,
    35_000,
    40_500,
    41_000,
    45_000,
    50_000,
    60_000,
    65_250,
    66_000,
    67_150,
    68_811,
    70_000,
    71_250,
    75_000,
    90_000,
    106_000,
    108_000,
    113_000,
    120_000,
    123_800,
    126_150,
    141_000,
    150_000,
    178_900,
    182_500,
    186_950,
    190_500,
    200_000,
    250_000,
    254_450,
    259_550,
    262_500,
    267_600,
    283_250,
    300_000,
)
# Every $250 from $1,000 to $400,000, and the salaries above: the sweep of every year.
SWEEP = tuple(sorted({*range(1_000, 400_001, 250), *SALARIES}))
# A smaller step near a narrow band, so the extra run does not cross the band's end: the EI band of
# T2204 line 16 ($2,000 to $2,033) is narrower than $100.
NARROW_BAND_STEPS = {2_020: 10}
# (tax year, salary): why the run of $100 is not the derivative there. Each salary is run again
# over a smaller step in `SMALLER_STEPS`, from the point the rate is meant for.
KNOWN_EXCEPTIONS: dict[tuple[int, int], str] = {
    (2025, 2_000): "the EI band of T2204 line 16 starts at $2,000 and ends at $2,033",
    (2025, 23_900): "YT428 line 79 is 0.00 up to a salary of 23,961.93, the basic federal tax up "
    "to 23,961.98, and both are positive after it",
    (
        2025,
        40_500,
    ): "the 20% cap of the Northern residents deduction stops binding at net income 40,150",
    (
        2025,
        66_000,
    ): "the federal and Yukon bracket at taxable income $57,375 (salary about $65,980)",
    (2025, 71_250): "the CPP base and enhanced ceiling is $71,300",
    (2025, 123_800): "the federal and Yukon column 3 at taxable income $114,750 (salary $123,854)",
    (
        2025,
        178_900,
    ): "the basic personal amount starts to fall at net income $177,882 (salary $178,956)",
    (2025, 186_950): "the federal and Yukon column 4 at taxable income $177,882 (salary $186,986)",
    (
        2025,
        254_450,
    ): "the basic personal amount stops falling at net income $253,414 (salary $254,488)",
    (2025, 262_500): "the federal bracket at taxable income $253,414 (salary about $262,518)",
    (2026, 2_000): "the EI band of T2204 line 16 starts at $2,000 and ends at $2,033",
    (2026, 24_400): "YT428 line 79 is 0.00 up to a salary of 24,444.89, the basic federal tax up "
    "to 24,444.75, and both are positive after it",
    (
        2026,
        40_500,
    ): "the 20% cap of the Northern residents deduction stops binding at net income 40,150",
    (2026, 67_150): "the federal and Yukon column 2 at taxable income $58,523 (salary $67,191)",
    (2026, 68_811): "the EI maximum yearly insurable earnings is $68,900",
    (2026, 126_150): "the federal and Yukon column 3 at taxable income $117,045 (salary $126,202)",
    (
        2026,
        182_500,
    ): "the basic personal amount starts to fall at net income $181,440 (salary $182,567)",
    (2026, 190_500): "the federal and Yukon column 4 at taxable income $181,440 (salary $190,597)",
    (
        2026,
        259_550,
    ): "the basic personal amount stops falling at net income $258,482 (salary $259,609)",
    (2026, 267_600): "the federal column 5 at taxable income $258,482 (salary $267,639)",
}
# (tax year, salary): (salary the run starts from, step).
SMALLER_STEPS: dict[tuple[int, int], tuple[int, int]] = {
    (2025, 2_000): (2_001, 10),
    (2025, 23_900): (24_000, 25),
    (2025, 40_500): (40_600, 25),
    (2025, 66_000): (66_000, 25),
    (2025, 71_250): (71_250, 25),
    (2025, 123_800): (123_900, 25),
    (2025, 178_900): (179_000, 25),
    (2025, 186_950): (187_000, 25),
    (2025, 254_450): (254_500, 25),
    (2025, 262_500): (262_550, 25),
    (2026, 2_000): (2_001, 10),
    (2026, 24_400): (24_500, 25),
    (2026, 40_500): (40_600, 25),
    (2026, 67_150): (67_250, 25),
    (2026, 68_811): (68_901, 25),
    (2026, 126_150): (126_250, 25),
    (2026, 182_500): (182_600, 25),
    (2026, 190_500): (190_600, 25),
    (2026, 259_550): (259_650, 25),
    (2026, 267_600): (267_650, 25),
}

CASES = [
    pytest.param(year, salary, id=f"{year}-{salary}")
    for year in (2025, 2026)
    for salary in SALARIES
    if (year, salary) not in KNOWN_EXCEPTIONS
]
EXCEPTION_CASES = [
    pytest.param(year, salary, id=f"{year}-{salary}") for (year, salary) in KNOWN_EXCEPTIONS
]


def _artifacts(
    salary: Decimal, birth_year: int | None
) -> tuple[Artifact[Decimal] | Artifact[int], ...]:
    artifacts: list[Artifact[Decimal] | Artifact[int]] = [Artifact(EMPLOYMENT_INCOME, salary)]
    if birth_year is not None:
        artifacts.append(Artifact(BIRTH_YEAR, birth_year))
    return tuple(artifacts)


def _deductions(year: int, salary: Decimal, birth_year: int | None = None) -> Decimal:
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(YUKON, year, _artifacts(salary, birth_year))
    )
    kinds = bundled_kinds()
    return sum(
        (worksheets[form][0].get(kinds.kind(kind)).value for form, kind in DEDUCTIONS), D("0")
    )


def _marginal_rate(year: int, salary: Decimal, birth_year: int | None = None) -> Decimal:
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(YUKON, year, _artifacts(salary, birth_year))
    )
    value = worksheets[RETURN][0].get(bundled_kinds().kind(MARGINAL)).value
    assert isinstance(value, Decimal)
    return value


@pytest.mark.parametrize(("year", "salary"), CASES)
def test_the_marginal_rate_is_the_extra_dollar_change_in_the_take_home_deductions(
    year: int, salary: int
) -> None:
    step = NARROW_BAND_STEPS.get(salary, 100)
    extra_run = (_deductions(year, D(salary + step)) - _deductions(year, D(salary))) / step

    assert abs(_marginal_rate(year, D(salary)) - extra_run) <= TOLERANCE


@pytest.mark.parametrize("year", (2025, 2026))
@pytest.mark.parametrize("salary", (50_000, 60_000, 70_000, 75_000, 90_000, 100_000))
def test_the_marginal_rate_of_a_filer_born_in_1955_agrees_with_a_double_run_of_the_engine(
    year: int, salary: int
) -> None:
    # Born in 1955 the filer claims the age amount (YT428 line 10, a copy of T1 line 30100), whose
    # fall is in the rate; the salaries are inside the amount's fall (net income 45,522.00 to
    # 105,708.00) and past it.
    extra_run = (
        _deductions(year, D(salary + 100), 1955) - _deductions(year, D(salary), 1955)
    ) / 100

    assert abs(_marginal_rate(year, D(salary), 1955) - extra_run) <= TOLERANCE


@pytest.mark.parametrize(("year", "salary"), EXCEPTION_CASES)
def test_a_known_exception_agrees_with_a_run_that_stays_inside_the_band(
    year: int, salary: int
) -> None:
    start, step = SMALLER_STEPS[(year, salary)]
    extra_run = (_deductions(year, D(start + step)) - _deductions(year, D(start))) / step

    assert abs(_marginal_rate(year, D(start)) - extra_run) <= TOLERANCE


@pytest.mark.parametrize(("year", "salary"), EXCEPTION_CASES)
def test_the_run_of_100_dollars_crosses_the_break_of_each_known_exception(
    year: int, salary: int
) -> None:
    run = (_deductions(year, D(salary + 100)) - _deductions(year, D(salary))) / 100

    assert abs(_marginal_rate(year, D(salary)) - run) > TOLERANCE


@pytest.mark.parametrize("year", (2025, 2026))
def test_a_sweep_of_every_250_dollars_disagrees_only_at_the_known_exceptions(year: int) -> None:
    # The sweep: every $250 from $1,000 to $400,000 and the salaries above, with one engine
    # built once so that the 3,000 runs finish in reasonable time.
    engine = build_tax_computation()
    kinds = bundled_kinds()

    def run(salary: int) -> tuple[Decimal, Decimal]:
        worksheets = engine.compute(
            TaxCalculationRequest(YUKON, year, (Artifact(EMPLOYMENT_INCOME, D(salary)),))
        )
        deductions = D("0")
        for form, kind in DEDUCTIONS:
            value = worksheets[form][0].get(kinds.kind(kind)).value
            assert isinstance(value, Decimal)
            deductions += value
        marginal = worksheets[RETURN][0].get(kinds.kind(MARGINAL)).value
        assert isinstance(marginal, Decimal)
        return deductions, marginal

    disagreements = set()
    for salary in SWEEP:
        step = NARROW_BAND_STEPS.get(salary, 100)
        deductions, marginal = run(salary)
        if abs(marginal - (run(salary + step)[0] - deductions) / step) > TOLERANCE:
            disagreements.add(salary)

    assert disagreements == {salary for (y, salary) in KNOWN_EXCEPTIONS if y == year}


def test_every_known_exception_is_a_salary_of_the_sweep() -> None:
    assert {salary for _year, salary in KNOWN_EXCEPTIONS} <= set(SALARIES)


def test_every_known_exception_is_a_salary_with_a_smaller_step() -> None:
    assert set(KNOWN_EXCEPTIONS) == set(SMALLER_STEPS)
