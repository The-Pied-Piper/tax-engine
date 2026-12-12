"""The Prince Edward Island dependent children reduction (PE428 line 80) end to end.

Prince Edward Island, 2025, the real manifest. PE428 line 80 is the number of dependent children
times $300, line 81 adds it to the basic 350.00, line 86 takes 5% of the income over 22,650.00 and
line 87, the low-income tax reduction, is line 81 less line 86. The reduction takes tax off, so it
is claimed in full only while Prince Edward Island tax is at least as large.

Hand-computed from the basic-only figure at a salary of 20,000, whose line 87 is 350.00 (income is
under 22,650.00): 1 child makes line 80 300.00 and line 87 650.00, 2 children 600.00 and 950.00.
At 25,000 line 86 is 106.75, so 1 child gives 543.25 and 2 children 843.25. At 70,000 the
reduction is gone and children change nothing.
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
PRINCE_EDWARD_ISLAND = JurisdictionCode("CA-PE")
CHILDREN = "ca-pe/pe428_dependent_children_number_line_80"


@pytest.mark.parametrize(
    ("salary", "children", "line_80", "line_87", "income_tax"),
    [
        ("20000", "0", "0.00", "350.00", "191.92"),
        ("20000", "1", "300.00", "650.00", "158.09"),
        ("25000", "1", "300.00", "543.25", "1107.59"),
        ("25000", "2", "600.00", "843.25", "828.06"),
        ("70000", "2", "600.00", "0.00", "13941.56"),
    ],
)
def test_the_children_reduction_reaches_line_87_and_the_income_tax(
    salary: str, children: str, line_80: str, line_87: str, income_tax: str
) -> None:
    kinds = artifact_kinds()
    given = (Artifact(EMPLOYMENT_INCOME, D(salary)), Artifact(kinds.kind(CHILDREN), D(children)))
    sheets = build_tax_computation().compute(
        TaxCalculationRequest(PRINCE_EDWARD_ISLAND, 2025, given)
    )
    (pe428,) = sheets["ca-pe/pe428"]
    answer = build_take_home().compute(
        TakeHomeRequest(PRINCE_EDWARD_ISLAND, 2025, D(salary), inputs={CHILDREN: D(children)})
    )

    assert pe428.get(kinds.kind("ca-pe/pe428_reduction_for_dependent_children_line_80")).value == D(
        line_80
    )
    assert pe428.get(kinds.kind("ca-pe/pe428_low_income_tax_reduction_line_87")).value == D(line_87)
    assert answer.income_tax == D(income_tax)


@pytest.mark.parametrize("salary", ["20000", "25000", "26000"])
def test_the_marginal_rate_with_children_is_what_a_hundred_dollar_raise_takes_off_the_take_home(
    salary: str,
) -> None:
    inputs = {CHILDREN: D("2")}
    low = build_take_home().compute(
        TakeHomeRequest(PRINCE_EDWARD_ISLAND, 2025, D(salary), include_rates=True, inputs=inputs)
    )
    high = build_take_home().compute(
        TakeHomeRequest(PRINCE_EDWARD_ISLAND, 2025, D(salary) + 100, inputs=inputs)
    )
    assert low.marginal_tax_rate is not None

    # Each take-home is rounded to the cent, so the hundred-dollar slope is good to 0.0002.

    assert abs(1 - (high.take_home - low.take_home) / 100 - low.marginal_tax_rate.value) <= D(
        "0.0002"
    )
