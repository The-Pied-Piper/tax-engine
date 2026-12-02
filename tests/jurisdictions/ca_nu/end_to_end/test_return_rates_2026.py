"""The Nunavut return composes for the provisional 2026 year and gives its own rates.

The 2025 manifest serves 2026 with the 2026 datasets (provisional; the Schedule 6 figures are the
2025 ones carried forward). Nunavut tax is NU428 line 66, with the Northern residents deduction
in."""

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
