"""The Quebec work premium and solidarity tax credit are paid from age 18, or under 18 with a
spouse or a child, over the real Quebec 2025 manifest.

Form text (confirmed 10 Dec 2026 from the Revenu Quebec PDFs; no .txt published): work premium,
guide TP-1.G-V (2025-12), line 456, "Basic requirements": "You were born before January 1, 2008
(or you were born after December 31, 2007, and one of the following applies to your situation: you
had a spouse on December 31; you were the father or mother of a child who lived with you; or you
were recognized as an emancipated minor ...)". Solidarity credit, Schedule D (TP-1.D.D-V,
2025-12), eligibility requirements: "You were 18 or older or, if you were younger than 18, you:
had a spouse; were the mother or father of a child who lived with you; or ...". The emancipated
minor case has no input and is not modelled. At $20,000 with no answers a filer 18 or older gets
a work premium of 584.02 and a solidarity credit of 363.00.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.other_inputs import (
    PARENT_OF_A_CHILD,
    SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31,
)
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_YEAR
from tax_engine.jurisdictions.ca_qc.catalog import (
    SOLIDARITY_CREDIT,
    TP1_WORK_PREMIUM_TAX_CREDITS_LINE_456,
)

D = Decimal
QUEBEC = JurisdictionCode("CA-QC")
WORK_PREMIUM = D("584.02")
SOLIDARITY = D("363.00")


def _paid(
    birth_year: int | None, spouse: int | None = None, parent: int | None = None
) -> tuple[Decimal, Decimal]:
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("20000"))]
    if birth_year is not None:
        given.append(Artifact(BIRTH_YEAR, birth_year))
    if spouse is not None:
        given.append(Artifact(SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31, spouse))
    if parent is not None:
        given.append(Artifact(PARENT_OF_A_CHILD, parent))
    worksheets = build_tax_computation().compute(TaxCalculationRequest(QUEBEC, 2025, tuple(given)))
    sheets = {form: sheet[0] for form, sheet in worksheets.items()}
    premium = sheets["ca-qc/tp1_totals"].get(TP1_WORK_PREMIUM_TAX_CREDITS_LINE_456).value
    solidarity = sheets["ca-qc/return"].get(SOLIDARITY_CREDIT).value
    return premium, solidarity


@pytest.mark.parametrize("birth_year", [2007, 1990, None])
def test_a_filer_18_or_older_or_with_no_year_is_paid(birth_year: int | None) -> None:
    assert _paid(birth_year) == (WORK_PREMIUM, SOLIDARITY)


def test_a_filer_under_18_with_no_answers_is_paid_neither() -> None:
    assert _paid(2008) == (D("0.00"), D("0.00"))


@pytest.mark.parametrize(("spouse", "parent"), [(1, None), (None, 1), (1, 1)])
def test_a_filer_under_18_with_a_spouse_or_a_child_is_paid(
    spouse: int | None, parent: int | None
) -> None:
    # The answers also change the work premium itself (567.52 at $20,000), so the figure is the one
    # a filer born in 2007 gets with the same answers.
    assert _paid(2008, spouse, parent) == _paid(2007, spouse, parent)
    assert _paid(2008, spouse, parent)[0] > D("0.00")
    assert _paid(2008, spouse, parent)[1] > D("0.00")
