"""The Manitoba basic credit for a spouse or common-law partner (MB479 line 9) through the return.

Manitoba, 2025 and 2026, the real manifest. Line 9 is the printed 195.00 when the T1's spouse or
common-law partner answer is yes (guide 5007-PC: "Claim $195 if you had a spouse or common-law
partner at the end of the year"), else 0.00; line 12 adds it and line 17 adds line 12.

Hand-computed at $10,000. Line 17 is 195.00 (line 7) alone and 390.00 with the answer; the credits
are cut by 1% of the family income less CPP and EI (99.35), so line 81 is 95.65 and 290.65.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.models.calculation_result import TaxCalculationResult
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds

D = Decimal
MANITOBA = JurisdictionCode("CA-MB")
SPOUSE = "ca/spouse_or_common_law_partner_on_december_31"


def _sheets(year: int, spouse: int | None) -> TaxCalculationResult:
    given: list[Artifact[Decimal] | Artifact[int]] = [Artifact(EMPLOYMENT_INCOME, D("10000"))]
    if spouse is not None:
        given.append(Artifact(artifact_kinds().kind(SPOUSE), spouse))
        given.append(Artifact(artifact_kinds().kind("ca/spouse_net_income_line_4"), D(0)))
    return build_tax_computation().compute(TaxCalculationRequest(MANITOBA, year, tuple(given)))


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize(
    ("spouse", "line_9", "line_17", "line_81"),
    [
        (None, "0.00", "195.00", "95.65"),
        (0, "0.00", "195.00", "95.65"),
        (1, "195.00", "390.00", "290.65"),
    ],
)
def test_the_spouse_answer_claims_line_9_and_reaches_the_manitoba_credits(
    year: int, spouse: int | None, line_9: str, line_17: str, line_81: str
) -> None:
    kinds = artifact_kinds()
    (mb479,) = _sheets(year, spouse)["ca-mb/mb479"]

    assert mb479.get(kinds.kind("ca-mb/mb479_basic_credit_spouse_line_9")).value == D(line_9)
    assert mb479.get(kinds.kind("ca-mb/mb479_spouse_credits_line_12")).value == D(line_9)
    assert mb479.get(kinds.kind("ca-mb/mb479_total_credits_line_17")).value == D(line_17)
    assert mb479.get(kinds.kind("ca-mb/mb479_manitoba_credits_line_81")).value == D(line_81)
