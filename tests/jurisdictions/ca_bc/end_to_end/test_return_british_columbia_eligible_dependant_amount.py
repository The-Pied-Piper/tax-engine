"""The British Columbia amount for an eligible dependant (BC428 lines 21 to 23) end to end.

British Columbia, 2025, the real manifest. BC428 line 21 is the printed base 12,181.00, line 22 is
the dependant's net income (Schedule 5 line 30400, line 4, asked once) and line 23 is line 21 less
line 22, not below 0, held to the printed maximum 11,073.00. Line 25 adds it to lines 16, 17 and 20,
and a blank line 22 is no claim. The federal form refuses a return that claims line 30300 and line
30400 together, so British Columbia adds no second check.

Hand-computed, as the spouse amount: dependant net income 0 gives 11,073.00 (held to the maximum),
10,000 gives 2,181.00 and 13,000 is above the base and gives 0.00. At $70,000 line 25 is 12,932.00
+ 11,073.00 = 24,005.00, so line 91 falls from 3,162.39 to 2,602.09, the same as for the spouse
amount.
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
BRITISH_COLUMBIA = JurisdictionCode("CA-BC")
DEPENDANT = "ca/eligible_dependant_net_income_line_4"


@pytest.mark.parametrize(
    ("dependant", "line_23", "line_25", "line_91"),
    [
        ("0", "11073.00", "24005.00", "2602.09"),
        ("10000", "2181.00", "15113.00", "3052.03"),
        ("13000", "0.00", "12932.00", "3162.39"),
    ],
)
def test_the_dependant_amount_reaches_line_25_and_the_british_columbia_tax(
    dependant: str, line_23: str, line_25: str, line_91: str
) -> None:
    kinds = artifact_kinds()
    given = (Artifact(EMPLOYMENT_INCOME, D("70000")), Artifact(kinds.kind(DEPENDANT), D(dependant)))
    sheets = build_tax_computation().compute(TaxCalculationRequest(BRITISH_COLUMBIA, 2025, given))
    (bc428,) = sheets["ca-bc/bc428"]

    assert bc428.get(kinds.kind("ca-bc/bc428_eligible_dependant_net_income_line_22")).value == D(
        dependant
    )
    assert bc428.get(kinds.kind("ca-bc/bc428_eligible_dependant_amount_line_23")).value == D(
        line_23
    )
    assert bc428.get(kinds.kind("ca-bc/bc428_subtotal_line_25")).value == D(line_25)
    assert bc428.get(kinds.kind("ca-bc/bc428_british_columbia_tax_line_91")).value == D(line_91)


def test_a_filer_with_no_dependant_net_income_claims_nothing() -> None:
    kinds = artifact_kinds()
    given = (Artifact(EMPLOYMENT_INCOME, D("70000")),)
    (bc428,) = build_tax_computation().compute(
        TaxCalculationRequest(BRITISH_COLUMBIA, 2025, given)
    )["ca-bc/bc428"]

    assert bc428.get(kinds.kind("ca-bc/bc428_eligible_dependant_amount_line_23")).is_blank
    assert bc428.get(kinds.kind("ca-bc/bc428_subtotal_line_25")).value == D("12932.00")


@pytest.mark.parametrize("salary", ["110000", "150000", "220000"])
def test_the_marginal_rate_with_a_dependant_is_what_a_hundred_dollar_raise_takes(
    salary: str,
) -> None:
    inputs = {DEPENDANT: D("0")}
    low = build_take_home().compute(
        TakeHomeRequest(BRITISH_COLUMBIA, 2025, D(salary), include_rates=True, inputs=inputs)
    )
    high = build_take_home().compute(
        TakeHomeRequest(BRITISH_COLUMBIA, 2025, D(salary) + 100, inputs=inputs)
    )
    assert low.marginal_tax_rate is not None

    assert abs((high.income_tax - low.income_tax) / 100 - low.marginal_tax_rate.value) <= D(
        "0.0001"
    )
