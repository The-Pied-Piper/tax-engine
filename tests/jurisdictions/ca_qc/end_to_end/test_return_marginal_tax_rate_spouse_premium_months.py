"""The Quebec marginal rate when the spouse's months are checked on Schedule K, worked by hand.

Schedule K line 92 takes the spouse's premium for the months checked (box 76) off line 91, so a
further dollar of premium income is charged to the spouse for the months not checked only: the
premium slope (the with-a-spouse column rate of line 80, 5.89%, times the part of a salary dollar
left in the taxable income, 0.99, which is 0.058311) is scaled by (12 - box 76) / 12
(`ca-qc/marginal_spouse_premium_rate_on_income_times_months_not_checked`, divided by 12 once, in the
marginal rate, which `ca/take_home_average_rate_rounding` rounds once). Mirrors the filer's months
(`test_return_marginal_tax_rate_premium_months.py`).

2025, salary 40,000, a spouse on December 31 with no net income, the choice to pay the spouse's
premium, line 83 253.93 (the 5.89% column, under the premium maximum), the spouse's group plan
(line 64 yes) and the months checked, the filer checking none:

- the filer's own premium term is 0.058311 whatever the spouse's months, and the other rates are
  0.331782007 (the rate with the filer's term, 0.390093007, less 0.058311).
- none checked (m = 0): 0.331782007 + 2 x 0.058311 = 0.448404007, so 0.4484.
- March and September (m = 2): 0.331782007 + 0.058311 x (1 + 10 / 12) = 0.438685507, so 0.4387.
- January to March (m = 3): 0.331782007 + 0.058311 x (1 + 9 / 12) = 0.433826257, so 0.4338, where
  scaling the rate already rounded to four places gave 0.4339.
- January to June (m = 6): 0.331782007 + 0.058311 x (1 + 6 / 12) = 0.419248507, so 0.4192, where
  that gave 0.4193.
- January to July (m = 7): 0.331782007 + 0.058311 x (1 + 5 / 12) = 0.414389257, so 0.4144, where
  that gave 0.4143.
- all twelve (m = 12): 0.331782007 + 0.058311 = 0.390093007, so 0.3901.

At salary 70,000 line 83 is at the printed maximum, so a further dollar of salary changes no line
of the spouse's premium: the rate is 0.4194 at every month count.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.jurisdictions.ca_qc.schedule_k_part_b_support import MONTHS
from tests.kinds import bundled_kinds

D = Decimal


def _marginal_rate(salary: str, months: tuple[str, ...]) -> Decimal:
    kinds = bundled_kinds()
    given = (
        Artifact(EMPLOYMENT_INCOME, D(salary)),
        Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), 1),
        Artifact(kinds.kind("ca/spouse_net_income_line_4"), D(0)),
        Artifact(kinds.kind("ca-qc/spouse_net_income_line_275"), D(0)),
        Artifact(kinds.kind("ca-qc/schedule_k_pays_spouse_premium"), 1),
        # The months are checked with the group plan situation (line 64); no months, no situation.
        *(
            (Artifact(kinds.kind("ca-qc/schedule_k_spouse_group_plan_covered_line_64"), 1),)
            if months
            else ()
        ),
        *(Artifact(kinds.kind(f"ca-qc/schedule_k_spouse_month_{m}"), 1) for m in months),
    )
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, given)
    )
    (summary,) = worksheets["ca-qc/return"]
    rate: Decimal = summary.get(kinds.kind("ca-qc/marginal_tax_rate")).value
    return rate


@pytest.mark.parametrize(
    ("months", "rate"),
    [
        ((), "0.4484"),
        (MONTHS[:3], "0.4338"),
        (MONTHS[:6], "0.4192"),
        (MONTHS[:7], "0.4144"),
        (("march", "september"), "0.4387"),
        (MONTHS, "0.3901"),
    ],
    ids=[
        "none",
        "January to March",
        "January to June",
        "January to July",
        "March and September",
        "all twelve",
    ],
)
def test_the_spouse_premium_rate_is_scaled_by_the_months_not_checked(
    months: tuple[str, ...], rate: str
) -> None:
    assert _marginal_rate("40000", months) == D(rate)


def test_no_spouse_premium_term_while_line_83_is_at_its_maximum() -> None:
    assert {_marginal_rate("70000", months) for months in ((), MONTHS[:6], MONTHS)} == {D("0.4194")}
