"""The Quebec marginal rate when months are checked on Schedule K, worked by hand.

Schedule K line 85 takes the premium for the months checked (box 62) off line 84, so a further
dollar of premium income is charged for the months not checked only: the premium slope (Schedule K
line 80, 11.76%, times the part of a salary dollar left in the taxable income, 0.99) is scaled by
(12 - box 62) / 12 (`ca-qc/marginal_premium_rate_on_income_times_months_not_checked`, divided by 12
once, in the marginal rate, which `ca/take_home_average_rate_rounding` rounds once).

2025, salary 28,000 (premium income 6,445.00, in the 11.76% column, under the premium maximum), a
group plan (line 50 yes) and the months checked:

- the other rates are the same at every month count: the marginal rate with none checked is
  0.4482 and with all twelve checked 0.3318, the premium row 11.76% x 0.99 = 0.116424 apart
  (0.4482 - 0.3318 = 0.1164 rounded); the rate is 0.3318 + 0.1164 x (12 - m) / 12 for m months.
- January to June (m = 6): 0.3318 + 0.0582 = 0.3900.
- March and September (m = 2): 0.3318 + 0.1164 x 10 / 12 = 0.3318 + 0.0970 = 0.4288.

Salary 25,000 puts premium income in the 7.84% column (slope 0.0784 x 0.99 = 0.077616) and the
rate with all twelve checked is 0.331782, so the exact rate is 0.331782 + 0.077616 x (12 - m) / 12:
- January to April (m = 4): 0.383526, so 0.3835, where scaling the rate already rounded to four
  places gave 0.3836.
- January to July (m = 7): 0.364122, so 0.3641, where that gave 0.3642.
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


def _marginal_rate(year: int, salary: str, months: tuple[str, ...]) -> Decimal:
    kinds = bundled_kinds()
    given = (
        Artifact(EMPLOYMENT_INCOME, D(salary)),
        # The months are checked with the group plan situation (line 50); no months, no situation.
        *(
            (Artifact(kinds.kind("ca-qc/schedule_k_group_plan_covered_line_50"), 1),)
            if months
            else ()
        ),
        *(Artifact(kinds.kind(month_id(month)), 1) for month in months),
    )
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-QC"), year, given)
    )
    (summary,) = worksheets["ca-qc/return"]
    rate: Decimal = summary.get(kinds.kind("ca-qc/marginal_tax_rate")).value
    return rate


@pytest.mark.parametrize(
    ("year", "months"),
    [
        (2025, MONTHS[:8]),
        (2026, FIRST_HALF),
    ],
    ids=["2025 January to August", "2026 January to June"],
)
def test_no_premium_term_while_line_84_is_at_its_maximum(
    year: int, months: tuple[str, ...]
) -> None:
    """At salary 70,000 line 84 is the printed maximum, so a further dollar of salary changes no
    line of the premium: the rate is the one with every month checked (no premium term), however
    close line 86 comes to line 89 (2025 January to August: 255.33 and 255.34; 2026 January to
    June: 394.50 and 394.52)."""
    assert _marginal_rate(year, "70000", months) == _marginal_rate(year, "70000", MONTHS)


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
    assert _marginal_rate(2025, "28000", months) == D(rate)


def test_no_premium_term_where_the_sum_of_lines_81_and_82_equals_line_83_maximum() -> None:
    """At salary 29,752.80 the sum of lines 81 and 82 is exactly the printed maximum of line 83
    (766.00), so a further dollar raises no line (the marginal-rate edge convention reads 0 at the
    upper edge of a band): the rate is the one just above the maximum, and below the one at salary
    29,752.00, where the sum is 765.91 and the premium term still counts (January to August checked,
    so line 86 is still under line 89 and only line 83's maximum shuts the term off)."""
    at_maximum = _marginal_rate(2025, "29752.80", MONTHS[:8])

    assert at_maximum == _marginal_rate(2025, "29753.50", MONTHS[:8])
    assert at_maximum < _marginal_rate(2025, "29752.00", MONTHS[:8])


@pytest.mark.parametrize(
    ("months", "rate"),
    [(MONTHS[:4], "0.3835"), (MONTHS[:7], "0.3641")],
    ids=["January to April", "January to July"],
)
def test_the_premium_rate_is_divided_by_12_once(months: tuple[str, ...], rate: str) -> None:
    assert _marginal_rate(2025, "25000", months) == D(rate)
