"""The gated Northwest Territories marginal tax rate, 2025, through the real engine.

The salary-only case, 2025. Northwest Territories has no low-income tax reduction, so the
territorial part opens as soon as NT428 line 66 is above zero, and the federal part as soon as the
basic federal tax is.

The territorial part is counted only while NT428 line 66 "Line 63 minus line 65 (if negative,
enter "0")" is above zero. Each boundary below is found cent by cent from the engine and checked
against the hand model of the NT428 and federal lines (the Northern residents deduction taken from
T2222 with 365 days, so the deduction is 20% of net income at these salaries); each rate is the
hand-worked figure of `test_return_marginal_tax_rate_values.py`. Each other salary pins the
structure: the gates are 0 or 1 and open with the amounts they read, the territorial part is its
gate times its rate, and the total is the exact sum of the three parts.

- the basic federal tax is 0.00 at a salary of 23,961.98 and 0.01 at 23,961.99;
- line 66 is 0.00 at a salary of 24,295.34 and 0.01 at 24,295.35.

The rate below $40,556 changes where the 20% cap of the Northern residents deduction binds; that
slope is not in the rate yet, so the rates in this file are pinned from $45,000 up and below it only
the gates are pinned.

The engine rounds the marginal tax rate half-up to 0.0001 like the average rate
(`ca/take_home_average_rate_rounding`), so the marginal column of PARTS is the exact sum of the
parts, kept in the comments, rounded half-up to four places (e.g. 0.2644164 is 0.2644); the parts
themselves stay exact.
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
YEAR = 2025
RETURN = "ca-nt/return"
FEDERAL_FORM = "ca/take_home_marginal_rates"

BASIC_FEDERAL_TAX = "ca/marginal_basic_federal_tax"
FEDERAL_GATE = "ca/marginal_federal_gate"
LINE_66 = "ca-nt/northwest_territories_tax_return"
TAX_GATE = "ca-nt/northwest_territories_rate_gate"
FEDERAL = "ca-nt/marginal_federal_rate"
PROVINCIAL = "ca-nt/northwest_territories_marginal_rate"
CONTRIBUTION = "ca-nt/marginal_contribution_rate"
MARGINAL = "ca-nt/marginal_tax_rate"

# Salary, then the federal marginal rate, the Northwest Territories marginal rate, the
# contribution rate and the marginal tax rate, worked by hand from the printed rates and the gates.
PARTS = [
    # No tax and no contribution: every part is 0 although the bracket rates are 14.5% and 5.9%.
    ("100", "0", "0", "0", "0"),
    # T2204 line 16 rises 1 for 1 between 2,000 and 2,033: the EI rate is 1.
    ("2001", "0", "0", "1", "1"),
    # Contributions only: CPP 4.95% + 1% and EI 1.64%, no basic federal tax yet.
    ("10000", "0", "0", "0.0759", "0.0759"),
    # Both gates open and the 20% cap of the Northern residents deduction no longer binds:
    # federal 14.5% x 0.99 - 14.5% x 0.0659 = 0.1339945, NT 5.9% x 0.99 - 5.9% x 0.0659 =
    # 0.0545219.
    ("45000", "0.1339945", "0.0545219", "0.0759", "0.2644"),
    # Above the EI maximum of 65,700: CPP 4.95% + 1% only; federal 20.5% x 0.99 - 14.5% x 0.0495
    # and 8.6% x 0.99 - 5.9% x 0.0495 for Northwest Territories.
    ("70000", "0.1957725", "0.0822195", "0.0595", "0.3375"),
    # Above the CPP ceilings: the net income rate is 1 and no contribution is left.
    ("150000", "0.26", "0.122", "0", "0.3820"),
]


def _summary(salary: str) -> Worksheet:
    # No fixture: the bundled Northwest Territories manifest, as the calculator loads it,
    # salary the only input.
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(
            NORTHWEST_TERRITORIES, YEAR, (Artifact(EMPLOYMENT_INCOME, D(salary)),)
        )
    )
    (summary,) = worksheets[RETURN]
    return summary


def _federal(salary: str) -> Worksheet:
    # The federal form's sheet, which holds the federal gate.
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(
            NORTHWEST_TERRITORIES, YEAR, (Artifact(EMPLOYMENT_INCOME, D(salary)),)
        )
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
        ("24295.34", "0.00", "0"),
        ("24295.35", "0.01", "1"),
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
        ("45946.46", "0.00", "0", "8727.00", "1"),
        ("45947.47", "1.00", "1", "8726.85", "1"),
        ("104775", "58179.00", "1", "0.15", "1"),
        ("104776", "58180.00", "1", "0.00", "0"),
    ],
)
def test_2025_the_age_gates_open_where_line_4_and_the_amount_claimed_are_first_above_zero(
    salary: str, line_4: str, threshold_gate: str, claimed: str, amount_gate: str
) -> None:
    # A filer born in 1955 claims the age amount; the two gates read worksheet line 4 (net income
    # over 45,522.00) and the amount claimed.
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(
            NORTHWEST_TERRITORIES,
            YEAR,
            (Artifact(EMPLOYMENT_INCOME, D(salary)), Artifact(BIRTH_YEAR, 1955)),
        )
    )
    (summary,) = worksheets[RETURN]

    assert _value(summary, "ca-nt/marginal_age_income_over_threshold") == D(line_4)
    assert _value(summary, "ca-nt/marginal_age_threshold_gate") == D(threshold_gate)
    assert _value(summary, "ca-nt/marginal_age_amount_claimed") == D(claimed)
    assert _value(summary, "ca-nt/marginal_age_amount_gate") == D(amount_gate)
