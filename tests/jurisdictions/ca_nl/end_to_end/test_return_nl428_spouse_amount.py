"""The Newfoundland and Labrador spouse or common-law partner amount (NL428 lines 18 to 20) end to
end.

Newfoundland and Labrador, 2025, the real manifest. NL428 line 18 is the printed base 9,948.00,
line 19 is the partner's net income (Schedule 5 line 4, asked once) and line 20 is line 18 less
line 19, not below 0 and at most the printed maximum 9,043.00. Line 25 adds it to lines 16, 17,
23 and 24, and a blank line 19 is no claim.

Hand-computed. Partner net income 0 gives 9,043.00; 5,000 gives 4,948.00; 20,000 is above
the base and gives 0.00. At $70,000 line 25 is 11,067.00 + 9,043.00 = 20,110.00, and the credits at
8.7% take 9,043.00 x 8.7% = 786.74 off the Newfoundland and Labrador tax (1,749.57 against 962.83
on the basic personal amount alone), so line 62 is 1,342.95 + 786.74 = 2,129.69 and line 81 is
6,147.49 - 786.74 = 5,360.75; a partner of 5,000: 4,948.00 x 8.7% = 430.48 off, 1,773.43 and
5,717.01. The same partner answer also claims the federal spouse amount, which takes a further
2,338.70 off the federal tax, so total payable falls from 13,733.13 by 2,338.70 + 786.74 = 3,125.44
to 10,607.69. A $200,000 salary has the same Newfoundland and Labrador credit, so line 81 falls from
27,192.33 to 26,405.59.

The rates. The amount is a printed figure, not a share of the filer's income, so it does not fall
as salary rises: a $100 raise still takes the marginal rate of itself, give or take the cent the
tax is held to.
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
NEWFOUNDLAND = JurisdictionCode("CA-NL")
PARTNER = "ca/spouse_net_income_line_4"
SPOUSE = "ca/spouse_or_common_law_partner_on_december_31"


def _sheets(salary: str, partner: str | None) -> TaxCalculationResult:
    kinds = artifact_kinds()
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if partner is not None:
        given.append(Artifact(kinds.kind(PARTNER), D(partner)))
        given.append(Artifact(kinds.kind(SPOUSE), 1))
    return build_tax_computation().compute(TaxCalculationRequest(NEWFOUNDLAND, 2025, tuple(given)))


@pytest.mark.parametrize(
    ("salary", "partner", "line_20", "line_25", "line_62", "line_81", "total_payable"),
    [
        ("70000", "0", "9043.00", "20110.00", "2129.69", "5360.75", "10607.69"),
        ("70000", "5000", "4948.00", "16015.00", "1773.43", "5717.01", "11688.95"),
        ("70000", "20000", "0.00", "11067.00", "1342.95", "6147.49", "13733.13"),
        ("200000", "0", "9043.00", "20110.00", "2135.29", "26405.59", "63598.89"),
    ],
)
def test_the_partner_amount_reaches_line_25_and_the_newfoundland_tax(
    salary: str,
    partner: str,
    line_20: str,
    line_25: str,
    line_62: str,
    line_81: str,
    total_payable: str,
) -> None:
    kinds = artifact_kinds()
    sheets = _sheets(salary, partner)
    (credits,) = sheets["ca-nl/nl428_credits"]
    (nl428,) = sheets["ca-nl/nl428"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert credits.get(kinds.kind("ca-nl/nl428_spouse_net_income_line_19")).value == D(partner)
    assert credits.get(kinds.kind("ca-nl/nl428_spouse_amount_line_20")).value == D(line_20)
    assert credits.get(kinds.kind("ca-nl/nl428_credits_subtotal_line_25")).value == D(line_25)
    assert credits.get(kinds.kind("ca-nl/nl428_non_refundable_credits_line_62")).value == D(line_62)
    assert nl428.get(kinds.kind("ca-nl/nl428_tax_line_81")).value == D(line_81)
    assert t1.get(kinds.kind("ca/total_payable")).value == D(total_payable)


def test_a_filer_with_no_partner_net_income_claims_nothing_and_nothing_else_moves() -> None:
    kinds = artifact_kinds()
    sheets = _sheets("70000", None)
    (credits,) = sheets["ca-nl/nl428_credits"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert credits.get(kinds.kind("ca-nl/nl428_spouse_amount_line_20")).is_blank
    assert credits.get(kinds.kind("ca-nl/nl428_credits_subtotal_line_25")).value == D("11067.00")
    assert t1.get(kinds.kind("ca/total_payable")).value == D("13733.13")


@pytest.mark.parametrize("salary", ["110000", "150000", "220000"])
def test_the_marginal_rate_with_a_partner_is_what_a_hundred_dollar_raise_takes(
    salary: str,
) -> None:
    inputs: dict[str, Decimal | int] = {PARTNER: D("0"), SPOUSE: 1}
    low = build_take_home().compute(
        TakeHomeRequest(NEWFOUNDLAND, 2025, D(salary), include_rates=True, inputs=inputs)
    )
    high = build_take_home().compute(
        TakeHomeRequest(NEWFOUNDLAND, 2025, D(salary) + 100, inputs=inputs)
    )
    assert low.marginal_tax_rate is not None

    assert abs((high.income_tax - low.income_tax) / 100 - low.marginal_tax_rate.value) <= D(
        "0.0001"
    )
