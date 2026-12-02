"""The gated Nunavut marginal tax rate, 2025, through the real engine.

The salary-only case, 2025. Nunavut has no low-income tax reduction, so the territorial part opens
as soon as NU428 line 66 is above zero, and the federal part as soon as the basic federal tax is.

A tax rate counts only where its own tax is above zero, through a gate: 0 where the tax is 0.00
and 1 where it is a cent or more. The territorial part is counted only while NU428 line 66 "Line
64 minus line 65 (if negative, enter "0")" is above zero (`ca-nu/nunavut_tax_after_credits_return`).
Each boundary below is found cent by cent from the engine and checked against the hand model of
the NU428 and federal lines (the Northern residents deduction taken from T2222 with 365 days, so
the deduction is 20% of net income at these salaries); each rate is the hand-worked figure of
`test_return_marginal_tax_rate_values.py`. Each other salary pins the structure: the gates are 0
or 1 and open with the amounts they read, the territorial part is its gate times its rate, and
the total is the exact sum of the three parts.

- the basic federal tax is 0.00 at a salary of 23,961.98 and 0.01 at 23,961.99;
- line 66 is 0.00 at a salary of 26,267.52 and 0.01 at 26,267.53, where the credits stop covering
  the Nunavut tax.

Below a net income of $40,150 the 20% cap of the Northern residents deduction binds and the
rate carries its slope; the federal part of PARTS is the federal rate after that slope, and the
values are in `test_return_marginal_tax_rate_values.py`.

The engine rounds the marginal tax rate half-up to 0.0001 like the average rate
(`ca/take_home_average_rate_rounding`), so the marginal column of PARTS is the exact sum of the
parts, kept in the comments, rounded half-up to four places; the parts themselves stay exact.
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
NUNAVUT = JurisdictionCode("CA-NU")
YEAR = 2025
RETURN = "ca-nu/return"
FEDERAL_FORM = "ca/take_home_marginal_rates"

BASIC_FEDERAL_TAX = "ca/marginal_basic_federal_tax"
FEDERAL_GATE = "ca/marginal_federal_gate"
LINE_66 = "ca-nu/nunavut_tax_after_credits_return"
TAX_GATE = "ca-nu/nunavut_rate_gate"
FEDERAL = "ca-nu/marginal_federal_rate_after_deduction"
PROVINCIAL = "ca-nu/nunavut_marginal_rate"
CONTRIBUTION = "ca-nu/marginal_contribution_rate"
MARGINAL = "ca-nu/marginal_tax_rate"

# Salary, then the federal marginal rate, the Nunavut marginal rate, the contribution rate and the
# marginal tax rate (the exact sum rounded half-up to four places), worked by hand from the printed
# rates and the gates (see `test_return_marginal_tax_rate_values.py`).
PARTS = [
    # No tax and no contribution: every part is 0 although the bracket rate is 4%.
    ("100", "0", "0", "0", "0.0000"),
    # T2204 line 16 rises 1 for 1 between 2,000 and 2,033: the EI rate is 1.
    ("2001", "0", "0", "1", "1.0000"),
    # Contributions only: CPP 4.95% + 1% and EI 1.64%. The deduction (T1 line 25500) keeps the
    # basic federal tax at 0 until 23,961.98 (the 20% limit of T2222 line 12 binds below net income
    # 40,150).
    ("20000", "0", "0", "0.0759", "0.0759"),
    ("23961.98", "0", "0", "0.0759", "0.0759"),
    # Basic federal tax is first positive: 14.5% x 0.99 - 14.5% x 0.0659 = 0.1339945 before the
    # deduction, less the deduction's slope 14.5% x 0.2 x 0.99 = 0.02871 gives 0.1052845.
    ("23961.99", "0.1052845", "0", "0.0759", "0.1812"),
    # The credits cover the Nunavut tax (NU428 line 66 is 0.00) up to 26,267.52.
    ("26267.52", "0.1052845", "0", "0.0759", "0.1812"),
    # NU428 line 66 is first positive: 4% x 0.99 - 4% x 0.0659 = 0.036964, less the slope
    # 4% x 0.2 x 0.99 = 0.00792 gives 0.029044.
    ("26267.53", "0.1052845", "0.029044", "0.0759", "0.2102"),
    ("30000", "0.1052845", "0.029044", "0.0759", "0.2102"),
    # The 20% limit stops binding where the net income is 40,150 (T2222 line 12 = line 5 = 8,030):
    # the slope is gone a cent above 40,520.17.
    ("40520.17", "0.1052845", "0.029044", "0.0759", "0.2102"),
    ("40520.18", "0.1339945", "0.036964", "0.0759", "0.2469"),
    # Taxable income is 54,707.00 at 63,335.35 (column 1, 4%), a cent more of salary is column 2
    # (7%): 7% x 0.99 - 0.002636 = 0.066664.
    ("63335.35", "0.1339945", "0.036964", "0.0759", "0.2469"),
    ("63335.36", "0.1339945", "0.066664", "0.0759", "0.2766"),
    # Above the EI maximum of 65,700: CPP 4.95% + 1% only, so the credit is 4% x 0.0495.
    ("70000", "0.1957725", "0.06732", "0.0595", "0.3226"),
    # Taxable income is 109,413.00 at 118,517.00, past the CPP maximums: 7%, then 9%.
    ("118517", "0.205", "0.07", "0", "0.2750"),
    ("118517.01", "0.205", "0.09", "0", "0.2950"),
    # Taxable income is 177,881.00 at 186,985.00: 9%, then 11.5% (the federal rate there is 26%
    # plus the basic personal amount's taper, 14.5% x 1,591 / 75,532 = 0.0030545).
    ("186985", "0.2630542655", "0.09", "0", "0.3531"),
    ("186985.01", "0.2630542655", "0.115", "0", "0.3781"),
    ("200000", "0.2930542655", "0.115", "0", "0.4081"),
]


def _summary(salary: str) -> Worksheet:
    # No fixture: the bundled Nunavut manifest, as the calculator loads it, salary the only input.
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(NUNAVUT, YEAR, (Artifact(EMPLOYMENT_INCOME, D(salary)),))
    )
    (summary,) = worksheets[RETURN]
    return summary


def _federal(salary: str) -> Worksheet:
    # The federal form's sheet, which holds the federal gate.
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(NUNAVUT, YEAR, (Artifact(EMPLOYMENT_INCOME, D(salary)),))
    )
    (federal,) = worksheets[FEDERAL_FORM]
    return federal


def _value(sheet: Worksheet, name: str) -> Decimal:
    value = sheet.get(bundled_kinds().kind(name)).value
    assert isinstance(value, Decimal)
    return value


@pytest.mark.parametrize(("salary", "federal", "provincial", "contribution", "marginal"), PARTS)
def test_each_part_and_the_total_of_the_marginal_tax_rate(
    salary: str, federal: str, provincial: str, contribution: str, marginal: str
) -> None:
    summary = _summary(salary)

    assert _value(summary, FEDERAL) == D(federal)
    assert _value(summary, PROVINCIAL) == D(provincial)
    assert _value(summary, CONTRIBUTION) == D(contribution)
    assert _value(summary, MARGINAL) == D(marginal)


@pytest.mark.parametrize(
    ("salary", "basic_federal_tax", "federal_gate"),
    [
        ("23961.98", "0.00", "0"),
        ("23961.99", "0.01", "1"),
    ],
)
def test_the_federal_gate_opens_where_the_basic_federal_tax_is_first_above_zero(
    salary: str, basic_federal_tax: str, federal_gate: str
) -> None:
    federal = _federal(salary)

    assert _value(federal, BASIC_FEDERAL_TAX) == D(basic_federal_tax)
    assert _value(federal, FEDERAL_GATE) == D(federal_gate)


@pytest.mark.parametrize(
    ("salary", "line_66", "provincial_gate"),
    [
        ("26267.52", "0.00", "0"),
        ("26267.53", "0.01", "1"),
    ],
)
def test_the_provincial_gate_opens_where_line_66_is_first_above_zero(
    salary: str, line_66: str, provincial_gate: str
) -> None:
    summary = _summary(salary)

    assert _value(summary, LINE_66) == D(line_66)
    assert _value(summary, TAX_GATE) == D(provincial_gate)


@pytest.mark.parametrize(
    ("salary", "line_4", "threshold_gate", "claimed", "amount_gate"),
    [
        ("45946.46", "0.00", "0", "12303.00", "1"),
        ("45947.47", "1.00", "1", "12302.85", "1"),
        ("128615", "82019.00", "1", "0.15", "1"),
        ("128616", "82020.00", "1", "0.00", "0"),
    ],
)
def test_2025_the_age_gates_open_where_line_4_and_the_amount_claimed_are_first_above_zero(
    salary: str, line_4: str, threshold_gate: str, claimed: str, amount_gate: str
) -> None:
    # A filer born in 1955 claims the age amount; the two gates read worksheet line 4 (net income
    # over 45,522.00) and the amount claimed.
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(
            NUNAVUT,
            YEAR,
            (Artifact(EMPLOYMENT_INCOME, D(salary)), Artifact(BIRTH_YEAR, 1955)),
        )
    )
    (summary,) = worksheets[RETURN]

    assert _value(summary, "ca-nu/marginal_age_income_over_threshold") == D(line_4)
    assert _value(summary, "ca-nu/marginal_age_threshold_gate") == D(threshold_gate)
    assert _value(summary, "ca-nu/marginal_age_amount_claimed") == D(claimed)
    assert _value(summary, "ca-nu/marginal_age_amount_gate") == D(amount_gate)
