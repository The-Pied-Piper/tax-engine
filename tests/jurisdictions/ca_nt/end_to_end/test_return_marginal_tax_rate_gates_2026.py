"""The gated Northwest Territories marginal tax rate, 2026, through the real engine.

The 2026 manifest is the 2025 one and the engine runs it on each dataset family's 2026 file, so
the gate, the credit rate and the exact rounding datasets need a 2026 file (an absent year is never
carried forward). The 2026 datasets are provisional (the 2026 forms are not published).

The territorial part is counted only while NT428 line 66 "Line 63 minus line 65 (if negative,
enter "0")" is above zero. Each boundary below is found cent by cent from the engine and checked
against the hand model of the NT428 and federal lines (the Northern residents deduction taken from
T2222 with 365 days); each rate is the hand-worked figure of
`test_return_marginal_tax_rate_values.py`. Each other salary pins the structure: the gates are 0 or
1 and open with the amounts they read, the territorial part is its gate times its rate, and the
total is the exact sum of the three parts.

- the basic federal tax is 0.00 at a salary of 24,444.75 and 0.01 at 24,444.76;
- line 66 is 0.00 at a salary of 24,782.20 and 0.01 at 24,782.21.

Below a net income of $40,150 the 20% cap of the Northern residents deduction binds and the
rate carries its slope; the sum test covers those salaries, and the values are in
`test_return_marginal_tax_rate_values.py`.

The engine rounds the marginal tax rate half-up to 0.0001 like the average rate
(`ca/take_home_average_rate_rounding`): the total is the sum of the parts rounded half-up to four
places, and the marginal values pinned below are the exact figures in the comments rounded the same
way; the parts stay exact.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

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
ROUNDING = D("0.0001")
NORTHWEST_TERRITORIES = JurisdictionCode("CA-NT")
RETURN = "ca-nt/return"
FEDERAL_FORM = "ca/take_home_marginal_rates"

BASIC_FEDERAL_TAX = "ca/marginal_basic_federal_tax"
FEDERAL_GATE = "ca/marginal_federal_gate"
FEDERAL_AFTER_CREDITS = "ca/marginal_federal_rate_after_credits"
FEDERAL_BRACKET = "ca/marginal_federal_bracket_column_rate"
LINE_66 = "ca-nt/northwest_territories_tax_return"
TAX_GATE = "ca-nt/northwest_territories_rate_gate"
NT_BRACKET = "ca-nt/northwest_territories_bracket_rate_return"
RATE_BEFORE_GATE = "ca-nt/marginal_northwest_territories_rate_before_gate"
FEDERAL = "ca-nt/marginal_federal_rate"
FEDERAL_AFTER_DEDUCTION = "ca-nt/marginal_federal_rate_after_deduction"
PROVINCIAL = "ca-nt/northwest_territories_marginal_rate"
CONTRIBUTION = "ca-nt/marginal_contribution_rate"
MARGINAL = "ca-nt/marginal_tax_rate"

SALARIES = [
    "0",
    "100",
    "2000",
    "11750",
    "24444.76",
    "24782.21",
    "30000",
    "70000",
    "275000",
]


def _summary(salary: str) -> Worksheet:
    # No fixture: the bundled Northwest Territories manifest, as the calculator loads it,
    # salary the only input.
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(
            NORTHWEST_TERRITORIES, 2026, (Artifact(EMPLOYMENT_INCOME, D(salary)),)
        )
    )
    (summary,) = worksheets[RETURN]
    return summary


def _federal(salary: str) -> Worksheet:
    # The federal form's sheet, which holds the federal gate and the federal bracket rate.
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(
            NORTHWEST_TERRITORIES, 2026, (Artifact(EMPLOYMENT_INCOME, D(salary)),)
        )
    )
    (federal,) = worksheets[FEDERAL_FORM]
    return federal


def _value(sheet: Worksheet, name: str) -> Decimal:
    value = sheet.get(bundled_kinds().kind(name)).value
    assert isinstance(value, Decimal)
    return value


@pytest.mark.parametrize("salary", SALARIES)
def test_2026_runs_and_the_total_is_the_sum_of_the_gated_parts_rounded_to_four_decimals(
    salary: str,
) -> None:
    summary = _summary(salary)
    federal_sheet = _federal(salary)
    federal = _value(summary, FEDERAL)

    assert _value(summary, MARGINAL) == (
        _value(summary, FEDERAL_AFTER_DEDUCTION)
        + _value(summary, PROVINCIAL)
        + _value(summary, CONTRIBUTION)
    ).quantize(ROUNDING, rounding=ROUND_HALF_UP)
    assert _value(federal_sheet, FEDERAL_GATE) in (D("0"), D("1"))
    assert federal == _value(federal_sheet, FEDERAL_GATE) * _value(
        federal_sheet, FEDERAL_AFTER_CREDITS
    )
    assert _value(summary, PROVINCIAL) == _value(summary, TAX_GATE) * _value(
        summary, RATE_BEFORE_GATE
    )


@pytest.mark.parametrize("salary", SALARIES)
def test_2026_each_gate_opens_with_the_amount_it_reads(salary: str) -> None:
    summary = _summary(salary)
    federal = _federal(salary)

    assert _value(federal, FEDERAL_GATE) == (
        D("1") if _value(federal, BASIC_FEDERAL_TAX) > 0 else D("0")
    )
    assert _value(summary, TAX_GATE) == (D("1") if _value(summary, LINE_66) > 0 else D("0"))


@pytest.mark.parametrize("salary", ["0", "100"])
def test_2026_the_marginal_tax_rate_is_0_where_nothing_is_paid(salary: str) -> None:
    # No income tax, and no CPP or EI yet (the EI band of T2204 line 16 starts at 2,000).
    summary = _summary(salary)

    assert _value(summary, MARGINAL) == D("0")
    assert _value(summary, FEDERAL) == D("0")
    assert _value(summary, PROVINCIAL) == D("0")
    assert _value(summary, CONTRIBUTION) == D("0")


def test_2026_the_marginal_tax_rate_at_2000_is_the_ei_dollar_for_dollar() -> None:
    # No income tax and no CPP, but the EI band of T2204 line 16 starts at 2,000 (included): the
    # dollar at 2,000 is the first that line 7 counts, so the rate is 1 there, as a cent above.
    summary = _summary("2000")

    assert _value(summary, MARGINAL) == D("1")
    assert _value(summary, FEDERAL) == D("0")
    assert _value(summary, PROVINCIAL) == D("0")
    assert _value(summary, CONTRIBUTION) == D("1")


@pytest.mark.parametrize("salary", ["0", "100", "2000", "11750", "24444.76"])
def test_2026_the_bracket_rates_are_the_first_brackets_of_the_2026_datasets(salary: str) -> None:
    summary = _summary(salary)

    assert _value(_federal(salary), FEDERAL_BRACKET) == D("0.14")
    assert _value(summary, NT_BRACKET) == D("0.059")


@pytest.mark.parametrize(("salary", "federal_gate"), [("24444.75", "0"), ("24444.76", "1")])
def test_2026_the_federal_gate_opens_where_the_basic_federal_tax_is_first_above_zero(
    salary: str, federal_gate: str
) -> None:
    assert _value(_federal(salary), FEDERAL_GATE) == D(federal_gate)


@pytest.mark.parametrize(("salary", "gate"), [("24782.20", "0"), ("24782.21", "1")])
def test_2026_the_territorial_gate_opens_where_line_66_is_first_above_zero(
    salary: str, gate: str
) -> None:
    assert _value(_summary(salary), TAX_GATE) == D(gate)


def test_2026_the_marginal_tax_rate_at_45000_is_25_97_percent() -> None:
    # Both taxes are positive and the 20% cap of the Northern residents deduction no longer binds:
    # 0.129388 + 0.0545278 + 0.0758 (CPP 4.95% + 1% and EI 1.63%).
    summary = _summary("45000")

    assert _value(summary, FEDERAL) == D("0.129388")
    assert _value(summary, PROVINCIAL) == D("0.0545278")
    assert _value(summary, CONTRIBUTION) == D("0.0758")
    assert _value(summary, MARGINAL) == D("0.2597")


def test_2026_the_marginal_tax_rate_at_70000_is_33_77_percent() -> None:
    # Both taxes are positive, over the EI maximum of 68,900 and under the CPP2 band:
    # 0.19602 + 0.0822195 + 0.0595 (CPP 4.95% + 1%).
    summary = _summary("70000")

    assert _value(summary, FEDERAL) == D("0.19602")
    assert _value(summary, PROVINCIAL) == D("0.0822195")
    assert _value(summary, CONTRIBUTION) == D("0.0595")
    assert _value(summary, MARGINAL) == D("0.3377")


def test_2026_both_gates_are_open_at_275000() -> None:
    summary = _summary("275000")

    assert _value(_federal("275000"), FEDERAL_GATE) == D("1")
    assert _value(summary, TAX_GATE) == D("1")
    assert _value(summary, FEDERAL) == D("0.33")
    assert _value(summary, MARGINAL) > D("0.33")


@pytest.mark.parametrize(
    ("salary", "line_4", "threshold_gate", "claimed", "amount_gate"),
    [
        ("46432", "0.00", "0", "8902.00", "1"),
        ("46433", "1.00", "1", "8901.85", "1"),
        ("105778.63", "59346.63", "1", "0.01", "1"),
        ("105778.64", "59346.64", "1", "0.00", "0"),
    ],
)
def test_2026_the_age_gates_open_where_line_4_and_the_amount_claimed_are_first_above_zero(
    salary: str, line_4: str, threshold_gate: str, claimed: str, amount_gate: str
) -> None:
    # A filer born in 1955 claims the age amount; the two gates read worksheet line 4 (net income
    # over 46,432.00) and the amount claimed.
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(
            NORTHWEST_TERRITORIES,
            2026,
            (Artifact(EMPLOYMENT_INCOME, D(salary)), Artifact(BIRTH_YEAR, 1955)),
        )
    )
    (summary,) = worksheets[RETURN]

    assert _value(summary, "ca-nt/marginal_age_income_over_threshold") == D(line_4)
    assert _value(summary, "ca-nt/marginal_age_threshold_gate") == D(threshold_gate)
    assert _value(summary, "ca-nt/marginal_age_amount_claimed") == D(claimed)
    assert _value(summary, "ca-nt/marginal_age_amount_gate") == D(amount_gate)
