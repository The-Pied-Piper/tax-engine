"""The Saskatchewan amount for dependent children (SK428 line 18) end to end.

Saskatchewan, the real manifest. SK428 line 18 is the number of children times the printed amount
(7,704 for 2025, 8,358 for 2026, provisional) and line 20 adds it to line 9. The credit is at 10.5%.

Hand-computed. 2025 at $70,000: with no children total payable is 12,677.94; one child makes line
18 7,704.00 and takes 7,704 x 10.5% = 808.92 off, 11,869.02; two children make 15,408.00 and take
1,617.84 off, 11,060.10. 2026 at $60,000: total payable 9,140.68 with none; one child 8,358.00 takes
877.59 off, 8,263.09; two children 16,716.00 take 1,755.18 off, 7,385.50. At $20,000 in 2026
Saskatchewan tax is already used up by the basic amount, so children change nothing.

The rates at 2025, $70,000, two children: the take-home is 70,000 less income tax 11,060.10, CPP
3,291.75 + 665.00 and EI 1,077.48, 53,905.67, so the average rate is 16,094.33 / 70,000 = 0.2299.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_take_home, build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.models.take_home_request import TakeHomeRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds

D = Decimal
SASKATCHEWAN = JurisdictionCode("CA-SK")
CHILDREN = "ca-sk/sk428_dependent_children_number_line_18"


@pytest.mark.parametrize(
    ("year", "salary", "children", "line_18", "line_20", "total_payable"),
    [
        (2025, "70000", 0, "0.00", "19491.00", "12677.94"),
        (2025, "70000", 1, "7704.00", "27195.00", "11869.02"),
        (2025, "70000", 2, "15408.00", "34899.00", "11060.10"),
        (2026, "60000", 1, "8358.00", "28739.00", "8263.09"),
        (2026, "60000", 2, "16716.00", "37097.00", "7385.50"),
        (2026, "20000", 2, "16716.00", "37097.00", "103.49"),
    ],
)
def test_the_children_amount_reaches_line_20_and_the_total_payable(
    year: int, salary: str, children: int, line_18: str, line_20: str, total_payable: str
) -> None:
    kinds = artifact_kinds()
    given = (Artifact(EMPLOYMENT_INCOME, D(salary)), Artifact(kinds.kind(CHILDREN), children))
    sheets = build_tax_computation().compute(TaxCalculationRequest(SASKATCHEWAN, year, given))
    (sk428,) = sheets["ca-sk/sk428_credits"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert sk428.get(kinds.kind("ca-sk/sk428_dependent_children_amount_line_18")).value == D(
        line_18
    )
    assert sk428.get(kinds.kind("ca-sk/sk428_credits_subtotal_line_20")).value == D(line_20)
    assert t1.get(kinds.kind("ca/total_payable")).value == D(total_payable)


def test_the_average_rate_with_two_children() -> None:
    answer = build_take_home().compute(
        TakeHomeRequest(SASKATCHEWAN, 2025, D("70000"), include_rates=True, inputs={CHILDREN: 2})
    )

    assert answer.income_tax == D("11060.10")
    assert answer.take_home == D("53905.67")
    assert answer.average_tax_rate is not None
    assert answer.average_tax_rate.value == D("0.2299")


@pytest.mark.parametrize("salary", ["70000", "110000"])
def test_the_marginal_rate_with_children_is_what_a_hundred_dollar_raise_takes_off_the_take_home(
    salary: str,
) -> None:
    inputs = {CHILDREN: 2}
    low = build_take_home().compute(
        TakeHomeRequest(SASKATCHEWAN, 2025, D(salary), include_rates=True, inputs=inputs)
    )
    high = build_take_home().compute(
        TakeHomeRequest(SASKATCHEWAN, 2025, D(salary) + 100, inputs=inputs)
    )
    assert low.marginal_tax_rate is not None

    # Each take-home is rounded to the cent, so the hundred-dollar slope is good to 0.0002.

    assert abs(1 - (high.take_home - low.take_home) / 100 - low.marginal_tax_rate.value) <= D(
        "0.0002"
    )
