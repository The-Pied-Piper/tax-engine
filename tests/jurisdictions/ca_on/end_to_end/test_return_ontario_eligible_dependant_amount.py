"""The Ontario amount for an eligible dependant (ON428 lines 14 to 16) end to end.

Ontario, 2025, the real manifest. ON428 line 14 is the printed base 11,905.00, line 15 is the
dependant's net income (Schedule 5 line 30400, line 4, asked once) and line 16 is line 14 less line
15, not below 0, held to the printed maximum 10,823.00. Line 18 adds it to lines 9, 10 and 13, and a
blank line 15 is no claim. The federal form refuses a return that claims line 30300 and line 30400
together, so Ontario adds no second check.

Hand-computed, as the spouse amount: dependant net income 0 gives 10,823.00 (held to the maximum),
10,000 gives 1,905.00 and 12,000 is above the base and gives 0.00. At $70,000 line 18 is 12,747.00
+ 10,823.00 = 23,570.00, so line 90 falls from 3,911.45 to 3,364.89, the same as for the spouse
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
ONTARIO = JurisdictionCode("CA-ON")
DEPENDANT = "ca/eligible_dependant_net_income_line_4"


@pytest.mark.parametrize(
    ("dependant", "line_16", "line_18", "line_90"),
    [
        ("0", "10823.00", "23570.00", "3364.89"),
        ("10000", "1905.00", "14652.00", "3815.25"),
        ("12000", "0.00", "12747.00", "3911.45"),
    ],
)
def test_the_dependant_amount_reaches_line_18_and_the_ontario_tax(
    dependant: str, line_16: str, line_18: str, line_90: str
) -> None:
    kinds = artifact_kinds()
    given = (Artifact(EMPLOYMENT_INCOME, D("70000")), Artifact(kinds.kind(DEPENDANT), D(dependant)))
    sheets = build_tax_computation().compute(TaxCalculationRequest(ONTARIO, 2025, given))
    (on428,) = sheets["ca-on/on428"]
    (on428_tax,) = sheets["ca-on/on428_tax"]

    assert on428.get(kinds.kind("ca-on/on428_eligible_dependant_net_income_line_15")).value == D(
        dependant
    )
    assert on428.get(kinds.kind("ca-on/on428_eligible_dependant_amount_line_16")).value == D(
        line_16
    )
    assert on428.get(kinds.kind("ca-on/on428_personal_amounts_subtotal_line_18")).value == D(
        line_18
    )
    assert on428_tax.get(kinds.kind("ca-on/on428_ontario_tax_line_90")).value == D(line_90)


def test_a_filer_with_no_dependant_net_income_claims_nothing() -> None:
    kinds = artifact_kinds()
    given = (Artifact(EMPLOYMENT_INCOME, D("70000")),)
    (on428,) = build_tax_computation().compute(TaxCalculationRequest(ONTARIO, 2025, given))[
        "ca-on/on428"
    ]

    assert on428.get(kinds.kind("ca-on/on428_eligible_dependant_amount_line_16")).is_blank
    assert on428.get(kinds.kind("ca-on/on428_personal_amounts_subtotal_line_18")).value == D(
        "12747.00"
    )


@pytest.mark.parametrize("salary", ["110000", "150000", "220000"])
def test_the_marginal_rate_with_a_dependant_is_what_a_hundred_dollar_raise_takes(
    salary: str,
) -> None:
    inputs = {DEPENDANT: D("0")}
    low = build_take_home().compute(
        TakeHomeRequest(ONTARIO, 2025, D(salary), include_rates=True, inputs=inputs)
    )
    high = build_take_home().compute(TakeHomeRequest(ONTARIO, 2025, D(salary) + 100, inputs=inputs))
    assert low.marginal_tax_rate is not None

    assert abs((high.income_tax - low.income_tax) / 100 - low.marginal_tax_rate.value) <= D(
        "0.0001"
    )
