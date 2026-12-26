"""The New Brunswick spouse or common-law partner amount (NB428 lines 11 to 13) end to end.

New Brunswick, 2025, the real manifest. NB428 line 11 is the printed base 11,550.00, line 12 is the
partner's net income (Schedule 5 line 4, asked once) and line 13 is line 11 less line 12, not below
0, held to the printed maximum 10,499.00. Line 18 adds it to lines 9 and 10, and a blank line 12 is
no claim.

Hand-computed at $70,000. Partner net income 0 and 1,051.00 both give 10,499.00; 5,000 gives
6,550.00; 11,550 and more gives 0.00. Line 18 is 13,396.00 + line 13. The credit rate on line 18 is
9.4%, so the tax on line 97 falls from 5,676.89 by 9.4% of line 13: 10,499.00 gives 986.91
(4,689.98), 6,550.00 gives 615.70 (5,061.19) and 1,550.00 (partner 10,000) gives 145.70 (5,531.19).

The low-income reduction (lines 70 to 86) with a partner. Net income is 69,335.00 and the answer
"spouse or common-law partner on December 31" is yes, so line 78 and line 80 are 802.00 + 802.00 =
1,604.00 and the second eligibility test applies: adjusted family income (line 75) is 69,335.00 plus
the partner's net income, under 75,387. Partner 0: line 83 is 47,415.00, line 85 is 1,422.45 and
line 86 is 181.55, so line 97 is 4,689.98 - 181.55 = 4,508.43. Partner 1,051: line 83 is 48,466.00,
line 85 is 1,453.98, line 86 is 150.02, line 97 is 4,539.96. Partner 5,000: line 83 is 52,415.00,
line 85 is 1,572.45, line 86 is 31.55, line 97 is 5,029.64. From partner 10,000 the adjusted family
income, 79,335.00, is not under 75,387, so line 86 is 0 and line 97 is unchanged.

The rates. The amount is a printed figure, not a share of the filer's income, so the marginal rate
with a partner is still what a $100 raise takes in income tax, give or take the cent the tax is
held to (salaries above the CPP and EI maximums, where the rate is the income tax rate alone).
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine import build_take_home, build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.models.take_home_request import TakeHomeRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds
from tests.jurisdictions.ca_nb.support import nb428_figure

D = Decimal
PARTNER = "ca/spouse_net_income_line_4"


def _nb428(partner: str | None) -> dict[str, Decimal | None]:
    kinds = artifact_kinds()
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    if partner is not None:
        given.append(Artifact(kinds.kind(PARTNER), D(partner)))
        given.append(Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), 1))
    sheets = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-NB"), 2025, tuple(given))
    )
    names = {
        "line_12": "ca-nb/nb428_spouse_net_income_line_12",
        "line_13": "ca-nb/nb428_spouse_amount_line_13",
        "line_18": "ca-nb/nb428_credits_subtotal_line_18",
        "line_97": "ca-nb/nb428_new_brunswick_tax_line_97",
    }
    found = {key: nb428_figure(sheets, kinds.kind(name)) for key, name in names.items()}
    return {key: None if value.is_blank else value.value for key, value in found.items()}


@pytest.mark.parametrize(
    ("partner", "line_13", "line_18", "line_97"),
    [
        ("0", "10499.00", "23895.00", "4508.43"),
        ("1051", "10499.00", "23895.00", "4539.96"),
        ("5000", "6550.00", "19946.00", "5029.64"),
        ("10000", "1550.00", "14946.00", "5531.19"),
        ("11550", "0.00", "13396.00", "5676.89"),
    ],
)
def test_the_partner_amount_reaches_line_18_and_the_new_brunswick_tax(
    partner: str, line_13: str, line_18: str, line_97: str
) -> None:
    assert _nb428(partner) == {
        "line_12": D(partner),
        "line_13": D(line_13),
        "line_18": D(line_18),
        "line_97": D(line_97),
    }


def test_a_filer_with_no_partner_net_income_claims_nothing() -> None:
    values = _nb428(None)

    assert values["line_13"] is None
    assert values["line_18"] == D("13396.00")
    assert values["line_97"] == D("5676.89")


@pytest.mark.parametrize("salary", ["110000", "150000", "220000"])
def test_the_marginal_rate_with_a_partner_is_what_a_hundred_dollar_raise_takes(
    salary: str,
) -> None:
    inputs: dict[str, Decimal | int] = {
        PARTNER: D("0"),
        "ca/spouse_or_common_law_partner_on_december_31": 1,
    }
    low = build_take_home().compute(
        TakeHomeRequest(
            JurisdictionCode("CA-NB"), 2025, D(salary), include_rates=True, inputs=inputs
        )
    )
    high = build_take_home().compute(
        TakeHomeRequest(JurisdictionCode("CA-NB"), 2025, D(salary) + 100, inputs=inputs)
    )
    assert low.marginal_tax_rate is not None

    assert abs((high.income_tax - low.income_tax) / 100 - low.marginal_tax_rate.value) <= D(
        "0.0001"
    )
