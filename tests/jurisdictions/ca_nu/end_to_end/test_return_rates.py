"""The Nunavut average and marginal tax rates (2025 and provisional 2026), through the real engine.

The average rate is the total deductions (T1 line 43500, CPP, CPP2 and EI) over the salary. The
marginal rate is the change in those deductions on the next dollar of salary: the federal rate and
the Nunavut rate (the NU428 line 5 bracket rate times the part left in the taxable income, less the
Nunavut credit rate of 4% on the CPP base and EI rates) plus the CPP and EI rates. A tax rate counts
only where its own tax is above zero, through a gate: 0 where the tax is 0.00 and 1 where it is a
cent or more. Nunavut has no tax reduction, surtax, health premium or low-income reduction, so the
Nunavut rate is the bracket rate after the credits times the gate on NU428 line 66.

A blank T2222 days is read as 365, so the Northern residents deduction (T1 line 25500) is in every
figure (see test_return_take_home.py). While its 20% limit binds (net income under 40,150) a further
dollar of salary also raises the deduction by 20% of the part left in the net income, so the
federal and Nunavut rates have that slope taken off (`ca-nu/marginal_northern_deduction_rate` times
the bracket rate; the federal column rate times the federal gate): the federal part of PARTS is the
federal rate after that slope.

By hand, 2025: the net income rate is 0.99 (T1 line 22215 takes off 1% of a further
dollar of CPP); the credit-earning contribution rate is 0.0495 + 0.0164 = 0.0659 while EI is paid
and 0.0495 after the EI maximum of $65,700, so the credit on them is 0.002636 or 0.00198.
Nunavut: 4% x 0.99 - 0.002636 = 0.036964; 7% x 0.99 - 0.00198 = 0.06732 at $70,000. The brackets
(NU428 line 5) change where the taxable income passes 54,707, 109,413 and 177,881.
The engine rounds the marginal tax rate half-up to 0.0001 like the average rate.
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
NUNAVUT = JurisdictionCode("CA-NU")
RETURN = "ca-nu/return"
FEDERAL = "ca-nu/marginal_federal_rate_after_deduction"
NUNAVUT_RATE = "ca-nu/nunavut_marginal_rate"
CONTRIBUTION = "ca-nu/marginal_contribution_rate"
MARGINAL = "ca-nu/marginal_tax_rate"
AVERAGE = "ca-nu/average_tax_rate"
LINE_66 = "ca-nu/nunavut_tax_after_credits_return"
GATE = "ca-nu/nunavut_rate_gate"


def _figure(sheet: Worksheet, name: str) -> Decimal:
    kind = artifact_kinds().kind(name)
    assert isinstance(kind, AmountKind)
    return sheet.get(kind).value


def _return(salary: str, year: int = 2025) -> Worksheet:
    sheets = build_tax_computation().compute(
        TaxCalculationRequest(NUNAVUT, year, (Artifact(EMPLOYMENT_INCOME, D(salary)),))
    )
    (summary,) = sheets[RETURN]
    return summary


# Salary, then the federal marginal rate, the Nunavut marginal rate, the contribution rate and the
# marginal tax rate (the exact sum rounded half-up to four places), worked by hand as above.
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


@pytest.mark.parametrize(("salary", "federal", "nunavut", "contribution", "marginal"), PARTS)
def test_the_marginal_rate_parts_at_the_thresholds(
    salary: str, federal: str, nunavut: str, contribution: str, marginal: str
) -> None:
    summary = _return(salary)

    assert _figure(summary, FEDERAL) == D(federal)
    assert _figure(summary, NUNAVUT_RATE) == D(nunavut)
    assert _figure(summary, CONTRIBUTION) == D(contribution)
    assert _figure(summary, MARGINAL) == D(marginal)
    total = D(federal) + D(nunavut) + D(contribution)
    assert total.quantize(D("0.0001"), rounding=ROUND_HALF_UP) == D(marginal)


@pytest.mark.parametrize(
    ("salary", "gate"),
    [("26267.52", "0"), ("26267.53", "1"), ("30000", "1"), ("200000", "1")],
)
def test_the_nunavut_gate_reads_nu428_line_66(salary: str, gate: str) -> None:
    summary = _return(salary)

    assert (_figure(summary, LINE_66) > 0) == (gate == "1")
    assert _figure(summary, GATE) == D(gate)


@pytest.mark.parametrize(
    ("salary", "average"),
    [("20000", "0.0655"), ("30000", "0.0938"), ("70000", "0.1811"), ("200000", "0.2769")],
)
def test_the_average_rate_is_the_total_deductions_over_the_salary(
    salary: str, average: str
) -> None:
    summary = _return(salary)

    assert _figure(summary, AVERAGE) == D(average)


@pytest.mark.parametrize(
    ("salary", "nunavut_tax", "average", "marginal"),
    [
        ("20000", "0.00", "0.0654", "0.0758"),
        ("30000", "93.13", "0.0908", "0.2065"),
        ("70000", "1654.37", "0.1767", "0.3228"),
        ("200000", "12532.84", "0.2743", "0.4079"),
    ],
)
def test_the_provisional_2026_year_composes_with_its_own_datasets(
    salary: str, nunavut_tax: str, average: str, marginal: str
) -> None:
    summary = _return(salary, 2026)

    assert _figure(summary, AVERAGE) == D(average)
    assert _figure(summary, MARGINAL) == D(marginal)
    assert _figure(summary, LINE_66) == D(nunavut_tax)
