"""The British Columbia spouse or common-law partner amount (BC428 lines 18 to 20) end to end.

British Columbia, 2025, the real manifest. BC428 line 18 is the printed base 12,181.00, line 19 is
the partner's net income (Schedule 5 line 4, asked once) and line 20 is line 18 less line 19, not
below 0, held to the printed maximum 11,073.00. Line 25 adds it to lines 16 and 17, and a blank line
19 is no claim.

Hand-computed. Partner net income 0 and 1,108.00 both give 11,073.00 (12,181.00 less 1,108.00 is
the maximum); 10,000 gives 2,181.00; 13,000 is above the base and gives 0.00. At $70,000 line 25 is
12,932.00 + 11,073.00 = 24,005.00, and 11,073.00 at the 5.06% credit rate is 560.29 of provincial
tax (560.30 here, the one credits total being rounded once), so line 91 falls from 3,162.39 to
2,602.09. The same partner answer also claims the federal spouse amount (Schedule 5 line 5), so
total payable falls from 10,748.03 to 7,849.03 (2,338.70 federal and 560.30 British Columbia).

The rates. The amount is a printed figure, not a share of the filer's income, so it does not fall as
salary rises and the marginal rate is the one without a partner: a $100 raise still takes the
marginal rate of itself, give or take the cent the tax is held to.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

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
BRITISH_COLUMBIA = JurisdictionCode("CA-BC")
PARTNER = "ca/spouse_net_income_line_4"


def _sheets(salary: str, partner: str | None) -> TaxCalculationResult:
    kinds = artifact_kinds()
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if partner is not None:
        given.append(Artifact(kinds.kind(PARTNER), D(partner)))
        given.append(Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), 1))
    return build_tax_computation().compute(
        TaxCalculationRequest(BRITISH_COLUMBIA, 2025, tuple(given))
    )


@pytest.mark.parametrize(
    ("partner", "line_20", "line_25", "line_91"),
    [
        ("0", "11073.00", "24005.00", "2602.09"),
        ("1108", "11073.00", "24005.00", "2602.09"),
        ("10000", "2181.00", "15113.00", "3052.03"),
        ("13000", "0.00", "12932.00", "3162.39"),
    ],
)
def test_the_partner_amount_reaches_line_25_and_the_british_columbia_tax(
    partner: str, line_20: str, line_25: str, line_91: str
) -> None:
    kinds = artifact_kinds()
    (bc428,) = _sheets("70000", partner)["ca-bc/bc428"]

    assert bc428.get(kinds.kind("ca-bc/bc428_spouse_net_income_line_19")).value == D(partner)
    assert bc428.get(kinds.kind("ca-bc/bc428_spouse_amount_line_20")).value == D(line_20)
    assert bc428.get(kinds.kind("ca-bc/bc428_subtotal_line_25")).value == D(line_25)
    assert bc428.get(kinds.kind("ca-bc/bc428_british_columbia_tax_line_91")).value == D(line_91)


def test_a_filer_with_no_partner_net_income_claims_nothing_and_nothing_else_moves() -> None:
    kinds = artifact_kinds()
    sheets = _sheets("70000", None)
    (bc428,) = sheets["ca-bc/bc428"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert bc428.get(kinds.kind("ca-bc/bc428_spouse_amount_line_20")).is_blank
    assert bc428.get(kinds.kind("ca-bc/bc428_subtotal_line_25")).value == D("12932.00")
    assert t1.get(kinds.kind("ca/total_payable")).value == D("10748.03")


def test_the_total_payable_with_a_partner_of_zero() -> None:
    kinds = artifact_kinds()
    (t1,) = _sheets("70000", "0")["ca/t1_tax_and_credits"]

    assert t1.get(kinds.kind("ca/total_payable")).value == D("7849.03")


@pytest.mark.parametrize("salary", ["110000", "150000", "220000"])
def test_the_marginal_rate_with_a_partner_is_what_a_hundred_dollar_raise_takes(
    salary: str,
) -> None:
    inputs: dict[str, Decimal | int] = {
        PARTNER: D("0"),
        "ca/spouse_or_common_law_partner_on_december_31": 1,
    }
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
