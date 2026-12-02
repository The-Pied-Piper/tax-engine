"""The Nunavut rate gate reads NU428 line 66 (2026, provisional), through the real engine.

A tax rate counts only where its own tax is above zero, through a gate: 0 where the tax is 0.00
and 1 where it is a cent or more. The Nunavut gate reads NU428 line 66 "Line 64 minus line 65 (if
negative, enter "0")" (`ca-nu/nunavut_tax_after_credits_return`). With the Northern residents
deduction in, the federal tax (T1 line 42900) is first positive at 24,444.76 and line 66 at
26,794.04 (0.00 at 26,794.03), on the provisional 2026 datasets."""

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


def _return(salary: str, year: int = 2026) -> Worksheet:
    sheets = build_tax_computation().compute(
        TaxCalculationRequest(NUNAVUT, year, (Artifact(EMPLOYMENT_INCOME, D(salary)),))
    )
    (summary,) = sheets[RETURN]
    return summary


@pytest.mark.parametrize(
    ("salary", "gate"),
    [("26794.03", "0"), ("26794.04", "1"), ("30000", "1"), ("200000", "1")],
)
def test_the_nunavut_gate_reads_nu428_line_66(salary: str, gate: str) -> None:
    summary = _return(salary)

    assert (_figure(summary, LINE_66) > 0) == (gate == "1")
    assert _figure(summary, GATE) == D(gate)
