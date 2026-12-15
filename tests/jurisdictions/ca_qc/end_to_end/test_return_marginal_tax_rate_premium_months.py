"""The Quebec marginal rate when months are checked on Schedule K, worked by hand.

Schedule K line 85 takes the premium for the months checked (box 62) off line 84, so a further
dollar of premium income is charged for the months not checked only: the premium slope (Schedule K
line 80, 11.76%, times the part of a salary dollar left in the taxable income, 0.99) is scaled by
(12 - box 62) / 12 (`ca-qc/marginal_premium_rate_on_income_for_months`, rounded once by
`ca/take_home_average_rate_rounding`).

2025, salary 28,000 (premium income 6,445.00, in the 11.76% column, under the premium maximum), a
group plan (line 50 yes) and the months checked:

- the other rates are the same at every month count: the marginal rate with none checked is
  0.4482 and with all twelve checked 0.3318, the premium row 11.76% x 0.99 = 0.116424 apart
  (0.4482 - 0.3318 = 0.1164 rounded); the rate is 0.3318 + 0.1164 x (12 - m) / 12 for m months.
- January to June (m = 6): 0.3318 + 0.0582 = 0.3900.
- March and September (m = 2): 0.3318 + 0.1164 x 10 / 12 = 0.3318 + 0.0970 = 0.4288.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.jurisdictions.ca_qc.schedule_k_part_b_support import MONTHS, month_id
from tests.kinds import bundled_kinds

D = Decimal
FIRST_HALF = MONTHS[:6]


@pytest.mark.parametrize(
    ("months", "rate"),
    [
        ((), "0.4482"),
        (FIRST_HALF, "0.3900"),
        (("march", "september"), "0.4288"),
        (MONTHS, "0.3318"),
    ],
    ids=["none", "January to June", "March and September", "all twelve"],
)
def test_the_premium_rate_is_scaled_by_the_months_not_checked(
    months: tuple[str, ...], rate: str
) -> None:
    kinds = bundled_kinds()
    given = (
        Artifact(EMPLOYMENT_INCOME, D("28000")),
        Artifact(kinds.kind("ca-qc/schedule_k_group_plan_covered_line_50"), 1),
        *(Artifact(kinds.kind(month_id(month)), 1) for month in months),
    )
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, given)
    )
    (summary,) = worksheets["ca-qc/return"]

    assert summary.get(kinds.kind("ca-qc/marginal_tax_rate")).value == D(rate)
