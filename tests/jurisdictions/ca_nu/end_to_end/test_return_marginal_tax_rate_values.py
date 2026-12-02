"""The Nunavut marginal rate at a few salaries, worked by hand (2025 and 2026).

See `test_return_marginal_tax_rate_extra_run.py` for the independent double-run check. By hand,
2025: the net income rate is 0.99 (T1 line 22215 takes off 1% of a further dollar of CPP); the
credit-earning contribution rate is 0.0495 + 0.0164 = 0.0659 while EI is paid and 0.0495 after the
EI maximum of $65,700, so the credit on them is 0.002636 or 0.00198. Nunavut: 4% x 0.99 - 0.002636
= 0.036964; 7% x 0.99 - 0.00198 = 0.06732 at $70,000. The brackets (NU428 line 5) change where the
taxable income passes 54,707, 109,413 and 177,881. A blank T2222 days is read as 365, so the
Northern residents deduction (T1 line 25500) is in every figure; while its 20% limit binds (net
income under 40,150) a further dollar of salary also raises the deduction by 20% of the part left
in the net income, so the federal and Nunavut rates have that slope taken off
(`ca-nu/marginal_northern_deduction_rate` times the bracket rate; the federal column rate times
the federal gate): the federal figures below are the federal rate after that slope. The
engine rounds the marginal tax rate half-up to 0.0001 like the average rate
(`ca/take_home_average_rate_rounding`); the expected values are the exact sums rounded half-up to
four places. The parts at each threshold are pinned in `test_return_marginal_tax_rate_gates.py`.

2026 (provisional): the CPP, CPP2 and EI rates are the printed ones (EI 1.63%, so the credit-earning
rate is 0.0658 and the credit on it 14% federal, 4% Nunavut) and the first brackets are 14% and 4%.
At $45,000 federal 14% x 0.99 - 14% x 0.0658 = 0.129388, Nunavut 4% x 0.99 - 4% x 0.0658 =
0.036968, contributions 0.0758: 0.242156. At $70,000 (over the EI maximum of $68,900) federal
0.19602, Nunavut 7% x 0.99 - 4% x 0.0495 = 0.06732, contributions 0.0595: 0.32284."""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.kinds import bundled_kinds

D = Decimal
NUNAVUT = JurisdictionCode("CA-NU")


@pytest.mark.parametrize(
    ("year", "salary", "rate"),
    [
        (2025, "0", "0"),
        (2025, "2000", "1"),
        (2025, "2000.01", "1"),
        (2025, "3500", "0.0759"),
        (2025, "3500.01", "0.0759"),
        (2025, "10000", "0.0759"),
        (2025, "30000", "0.2102"),
        (2025, "45000", "0.2469"),
        (2025, "70000", "0.3226"),
        (2025, "150000", "0.3500"),
        (2025, "200000", "0.4081"),
        (2026, "2000", "1"),
        (2026, "2000.01", "1"),
        (2026, "3500", "0.0758"),
        (2026, "3500.01", "0.0758"),
        (2026, "30000", "0.2065"),
        (2026, "45000", "0.2422"),
        (2026, "70000", "0.3228"),
        (2026, "275000", "0.4450"),
    ],
)
def test_the_marginal_rate_is_the_sum_of_the_rates_that_apply_rounded_to_four_decimals(
    year: int, salary: str, rate: str
) -> None:
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(NUNAVUT, year, (Artifact(EMPLOYMENT_INCOME, D(salary)),))
    )
    (summary,) = worksheets["ca-nu/return"]

    assert summary.get(bundled_kinds().kind("ca-nu/marginal_tax_rate")).value == D(rate)
