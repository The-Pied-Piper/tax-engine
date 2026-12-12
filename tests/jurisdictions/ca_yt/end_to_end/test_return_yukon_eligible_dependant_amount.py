"""The Yukon amount for an eligible dependant (YT428 line 12) end to end.

Yukon, 2025, the real manifest. YT428 line 12 is a copy of the amount Schedule 5 allows on
line 30400 of the return, which is the dependant's net income (Schedule 5 line 4, asked once) taken
off the basic personal amount of 16,129.00, not below 0; the form prints no maximum. Line 16 adds it
to lines 9 and 10, and a dependant answer that is not given is no claim.

Hand-computed. Dependant net income 0 gives 16,129.00; 10,000 gives 6,129.00; 16,129 and above give
0.00. At $70,000 line 16 is 16,129.00 + 16,129.00 = 32,258.00. The same dependant answer also claims
the federal amount for an eligible dependant, so each dollar of the amount takes 14.5% (federal) and
6.4% (Yukon, the first bracket rate) off the tax: 16,129.00 x 20.9% = 3,370.96, and total payable
falls from 8,559.16 to 5,188.20 (a dependant of 10,000: 6,129.00 x 20.9% = 1,280.96, 7,278.20).

The rates. The amount is the basic personal amount less the dependant's net income, so it falls
with the basic personal amount between about $177,882 and $253,414 of net income: the marginal
rate with a dependant is what a $100 raise takes, give or take the cent the tax is held to.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_take_home, build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.models.calculation_result import TaxCalculationResult
from tax_engine.application.models.take_home_request import TakeHomeRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds

D = Decimal
YUKON = JurisdictionCode("CA-YT")
DEPENDANT = "ca/eligible_dependant_net_income_line_4"
LINE_12 = "ca-yt/yt428_eligible_dependant_amount_line_12"
LINE_16 = "ca-yt/yt428_credits_subtotal_line_16"


def _sheets(salary: str, dependant: str | None) -> TaxCalculationResult:
    kinds = artifact_kinds()
    given = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if dependant is not None:
        given.append(Artifact(kinds.kind(DEPENDANT), D(dependant)))
    return build_tax_computation().compute(TaxCalculationRequest(YUKON, 2025, tuple(given)))


@pytest.mark.parametrize(
    ("dependant", "line_12", "line_16", "total_payable"),
    [
        ("0", "16129.00", "32258.00", "5188.20"),
        ("10000", "6129.00", "22258.00", "7278.20"),
        ("30000", "0.00", "16129.00", "8559.16"),
    ],
)
def test_the_dependant_amount_reaches_line_16_and_the_tax(
    dependant: str, line_12: str, line_16: str, total_payable: str
) -> None:
    kinds = artifact_kinds()
    sheets = _sheets("70000", dependant)
    (credits,) = sheets["ca-yt/yt428_credits"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert credits.get(kinds.kind(LINE_12)).value == D(line_12)
    assert credits.get(kinds.kind(LINE_16)).value == D(line_16)
    assert t1.get(kinds.kind("ca/total_payable")).value == D(total_payable)


def test_a_filer_with_no_dependant_net_income_claims_nothing_and_nothing_else_moves() -> None:
    kinds = artifact_kinds()
    sheets = _sheets("70000", None)
    (credits,) = sheets["ca-yt/yt428_credits"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert credits.get(kinds.kind(LINE_12)).value == D("0.00")
    assert credits.get(kinds.kind(LINE_16)).value == D("16129.00")
    assert t1.get(kinds.kind("ca/total_payable")).value == D("8559.16")


@pytest.mark.parametrize("salary", ["110000", "150000", "220000"])
def test_the_marginal_rate_with_a_dependant_is_what_a_hundred_dollar_raise_takes(
    salary: str,
) -> None:
    inputs = {DEPENDANT: D("0")}
    low = build_take_home().compute(
        TakeHomeRequest(YUKON, 2025, D(salary), include_rates=True, inputs=inputs)
    )
    high = build_take_home().compute(TakeHomeRequest(YUKON, 2025, D(salary) + 100, inputs=inputs))
    assert low.marginal_tax_rate is not None

    assert abs((high.income_tax - low.income_tax) / 100 - low.marginal_tax_rate.value) <= D(
        "0.0001"
    )
