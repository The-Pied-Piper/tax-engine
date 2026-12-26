"""Form NS428 (2025 and 2026) lines 65 to 85 when the partner claims the low-income tax reduction:
the real Nova Scotia manifest composed end to end, the salary and the optional answer the only
inputs.

The Nova Scotia guide, CRA 5003-PC: "If you had a spouse or common-law partner on December 31,
2025, you and your spouse or common-law partner need to decide who will claim the low-income tax
reduction". Answer yes (the partner is claiming it) and line 84 is 0.00; no or blank is unchanged.
The 2026 dataset is provisional (the 2026 guide is not yet published).
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca_ns.catalog import NS428_SPOUSE_CLAIMING_REDUCTION
from tax_engine.registrations import artifact_kinds

D = Decimal
LINE_84 = "ca-ns/ns428_low_income_reduction_line_84"


def _line_84(year: int, answer: int | None) -> Decimal:
    artifacts: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("18000"))]
    if answer is not None:
        artifacts.append(Artifact(NS428_SPOUSE_CLAIMING_REDUCTION, answer))
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-NS"), year, tuple(artifacts))
    )
    (ns428,) = worksheets["ca-ns/ns428"]
    kind = artifact_kinds().kind(LINE_84)
    assert isinstance(kind, AmountKind)
    return ns428.get(kind).value


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_reduction_is_0_when_the_partner_claims_it(year: int) -> None:
    assert _line_84(year, 1) == D("0.00")


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize("answer", [0, None])
def test_the_reduction_is_unchanged_when_the_partner_does_not_or_the_answer_is_blank(
    year: int, answer: int | None
) -> None:
    assert _line_84(year, answer) > D("0.00")
