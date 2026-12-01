"""The Nunavut average and marginal tax rates (2025 and provisional 2026), through the real engine.

The average rate is the total deductions (T1 line 43500, CPP, CPP2 and EI) over the salary. The
marginal rate is the change in those deductions on the next dollar of salary: the federal rate and
the Nunavut rate (the NU428 line 5 bracket rate times the part left in the taxable income, less the
Nunavut credit rate of 4% on the CPP base and EI rates) plus the CPP and EI rates. A tax rate counts
only where its own tax is above zero, through a gate: 0 where the tax is 0.00 and 1 where it is a
cent or more. Nunavut has no tax reduction, surtax, health premium or low-income reduction, so the
Nunavut rate is the bracket rate after the credits times the gate on NU428 line 66.

The Northern residents deduction is not claimed here (see test_return_take_home.py).

By hand, 2025, no deduction: the net income rate is 0.99 (T1 line 22215 takes off 1% of a further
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
FEDERAL = "ca-nu/marginal_federal_rate"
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
    # Contributions only: CPP 4.95% + 1% and EI 1.64%, no basic federal tax yet.
    ("18820.26", "0", "0", "0.0759", "0.0759"),
    # Basic federal tax is first positive: 14.5% x 0.99 - 14.5% x 0.0659 = 0.1339945.
    ("18820.27", "0.1339945", "0", "0.0759", "0.2099"),
    # The credits cover the Nunavut tax (NU428 line 66 is 0.00) up to 20,631.94.
    ("20000", "0.1339945", "0", "0.0759", "0.2099"),
    ("20631.94", "0.1339945", "0", "0.0759", "0.2099"),
    # NU428 line 66 is first positive: 4% x 0.99 - 4% x 0.0659 = 0.036964.
    ("20631.95", "0.1339945", "0.036964", "0.0759", "0.2469"),
    ("30000", "0.1339945", "0.036964", "0.0759", "0.2469"),
    # Taxable income is 54,707.00 at 55,224.24 (column 1, 4%), a cent more of salary is column 2
    # (7%): 7% x 0.99 - 0.002636 = 0.066664.
    ("55224.24", "0.1339945", "0.036964", "0.0759", "0.2469"),
    ("55224.25", "0.1339945", "0.066664", "0.0759", "0.2766"),
    # Above the EI maximum of 65,700: CPP 4.95% + 1% only, so the credit is 4% x 0.0495.
    ("70000", "0.1957725", "0.06732", "0.0595", "0.3226"),
    # Taxable income is 109,413.00 at 110,487.00, past the CPP maximums: 7%, then 9%.
    ("110487", "0.205", "0.07", "0", "0.2750"),
    ("110487.01", "0.205", "0.09", "0", "0.2950"),
    # Taxable income is 177,881.00 at 178,955.00: 9%, then 11.5% (the federal 26% band ends at
    # 177,882, so the federal rate is still 26% at both).
    ("178955", "0.26", "0.09", "0", "0.3500"),
    ("178955.01", "0.26", "0.115", "0", "0.3750"),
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
    [("20631.94", "0"), ("20631.95", "1"), ("30000", "1"), ("200000", "1")],
)
def test_the_nunavut_gate_reads_nu428_line_66(salary: str, gate: str) -> None:
    summary = _return(salary)

    assert (_figure(summary, LINE_66) > 0) == (gate == "1")
    assert _figure(summary, GATE) == D(gate)


@pytest.mark.parametrize(
    ("salary", "average"),
    [("20000", "0.0734"), ("30000", "0.1304"), ("70000", "0.2127"), ("200000", "0.2931")],
)
def test_the_average_rate_is_the_total_deductions_over_the_salary(
    salary: str, average: str
) -> None:
    summary = _return(salary)

    assert _figure(summary, AVERAGE) == D(average)


@pytest.mark.parametrize(
    ("salary", "nunavut_tax", "average", "marginal"),
    [
        ("20000", "0.00", "0.0706", "0.2052"),
        ("30000", "331.01", "0.1265", "0.2422"),
        ("70000", "2216.47", "0.2082", "0.3228"),
        ("200000", "13456.29", "0.2905", "0.4079"),
    ],
)
def test_the_provisional_2026_year_composes_with_its_own_datasets(
    salary: str, nunavut_tax: str, average: str, marginal: str
) -> None:
    summary = _return(salary, 2026)

    assert _figure(summary, AVERAGE) == D(average)
    assert _figure(summary, MARGINAL) == D(marginal)
    assert _figure(summary, LINE_66) == D(nunavut_tax)
