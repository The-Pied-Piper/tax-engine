"""The Nunavut average tax rate (2025), through the real engine.

The average rate is the total deductions (T1 line 43500, CPP, CPP2 and EI) over the salary,
rounded half-up to 0.0001 (`ca/take_home_average_rate_rounding`). By hand at $70,000 (with the
Northern residents deduction): (7,643.90 + 3,956.75 + 1,077.48) / 70,000 = 0.18111."""

from __future__ import annotations

from decimal import Decimal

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


@pytest.mark.parametrize(
    ("salary", "average"),
    [("20000", "0.0655"), ("30000", "0.0938"), ("70000", "0.1811"), ("200000", "0.2769")],
)
def test_the_average_rate_is_the_total_deductions_over_the_salary(
    salary: str, average: str
) -> None:
    summary = _return(salary)

    assert _figure(summary, AVERAGE) == D(average)
