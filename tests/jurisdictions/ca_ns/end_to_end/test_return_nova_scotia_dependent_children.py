"""The Nova Scotia dependent children reduction (NS428 lines 75 and 76) end to end.

Nova Scotia, 2025, the real manifest. NS428 line 75 is the number of dependent children times
$165, line 76 adds it to line 74 (the basic 300.00) and line 84, the low-income tax reduction, is
line 76 less 5% of the income over 15,000.00. The reduction takes tax off, so it is claimed in
full only while Nova Scotia tax is at least as large.

Hand-computed from the basic-only figure at a salary of 20,000, whose line 84 is 58.25 (line 83 is
241.75, the 5% of the income over 15,000.00): 2 children make line 75 330.00 and line 76 630.00, so
line 84 is 630.00 less 241.75, 388.25, and income tax falls by 330.00, from 710.42 to 380.42. At
25,000 line 83 is 489.25, so 2 children give 140.75 and 1 child gives nothing. At 70,000 the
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
NOVA_SCOTIA = JurisdictionCode("CA-NS")
CHILDREN = "ca-ns/ns428_dependent_children_number_line_75"


@pytest.mark.parametrize(
    ("salary", "children", "line_75", "line_84", "income_tax"),
    [
        ("20000", "0", "0.00", "58.25", "710.42"),
        ("20000", "2", "330.00", "388.25", "380.42"),
        ("25000", "1", "165.00", "0.00", "1844.78"),
        ("25000", "2", "330.00", "140.75", "1704.03"),
        ("70000", "2", "330.00", "0.00", "14798.74"),
    ],
)
def test_the_children_reduction_reaches_line_84_and_the_income_tax(
    salary: str, children: str, line_75: str, line_84: str, income_tax: str
) -> None:
    kinds = artifact_kinds()
    given = (Artifact(EMPLOYMENT_INCOME, D(salary)), Artifact(kinds.kind(CHILDREN), D(children)))
    sheets = build_tax_computation().compute(TaxCalculationRequest(NOVA_SCOTIA, 2025, given))
    (ns428,) = sheets["ca-ns/ns428"]
    answer = build_take_home().compute(
        TakeHomeRequest(NOVA_SCOTIA, 2025, D(salary), inputs={CHILDREN: D(children)})
    )

    assert ns428.get(kinds.kind("ca-ns/ns428_dependent_children_reduction_line_75")).value == D(
        line_75
    )
    assert ns428.get(kinds.kind("ca-ns/ns428_low_income_reduction_line_84")).value == D(line_84)
    assert answer.income_tax == D(income_tax)


@pytest.mark.parametrize("salary", ["20000", "24000", "25000"])
def test_the_marginal_rate_with_children_is_what_a_hundred_dollar_raise_takes_off_the_take_home(
    salary: str,
) -> None:
    inputs = {CHILDREN: D("2")}
    low = build_take_home().compute(
        TakeHomeRequest(NOVA_SCOTIA, 2025, D(salary), include_rates=True, inputs=inputs)
    )
    high = build_take_home().compute(
        TakeHomeRequest(NOVA_SCOTIA, 2025, D(salary) + 100, inputs=inputs)
    )
    assert low.marginal_tax_rate is not None

    # Each take-home is rounded to the cent, so the hundred-dollar slope is good to 0.0002.

    assert abs(1 - (high.take_home - low.take_home) / 100 - low.marginal_tax_rate.value) <= D(
        "0.0002"
    )
