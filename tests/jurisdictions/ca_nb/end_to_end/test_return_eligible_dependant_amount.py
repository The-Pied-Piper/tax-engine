"""The New Brunswick amount for an eligible dependant (NB428 lines 14 to 16) end to end.

New Brunswick, 2025, the real manifest. NB428 line 14 is the printed base 11,550.00, line 15 is the
dependant's net income (Schedule 5 line 30400, line 4, asked once) and line 16 is line 14 less line
15, not below 0, held to the printed maximum 10,499.00. Line 18 adds it to lines 9, 10 and 13, and a
blank line 15 is no claim.

Hand-computed at $70,000, as the spouse amount. Dependant net income 0 and 1,051.00 both give
10,499.00; 5,000 gives 6,550.00; 11,550 and more gives 0.00. Line 18 is 13,396.00 + line 16. The
credit rate on line 18 is 9.4%, so the tax on line 97 falls from 5,676.89 by 9.4% of line 16:
10,499.00 gives 986.91 (4,689.98), 6,550.00 gives 615.70 (5,061.19) and 1,550.00 (dependant 10,000)
gives 145.70 (5,531.19).

The low-income reduction (lines 70 to 86) with a dependant. Net income is 69,335.00. Line 79 tests
the amount claimed on line 30400 of the return (Schedule 5), which is above 0 for every dependant
net income here, even where this form's line 16 is 0.00, so line 79 is 802.00 and line 80 is
802.00 + 802.00 = 1,604.00, and the second eligibility test applies with the filer's own adjusted
family income, 69,335.00, under 75,387. Line 83 is 47,415.00, line 85 is 1,422.45 and line 86 is
181.55, so line 97 is the figure above less 181.55: 4,508.43, 4,508.43, 4,879.64 and 5,349.64. A
dependant of 11,550 gives line 16 of 0.00 but the federal amount is still claimed, so line 79 is
802.00 and line 97 is 5,676.89 - 181.55 = 5,495.34.

The rates. The amount is a printed figure, not a share of the filer's income, so the marginal rate
with a dependant is still what a $100 raise takes in income tax, give or take the cent the tax is
held to (salaries above the CPP and EI maximums, where the rate is the income tax rate alone).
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
from tests.jurisdictions.ca_nb.support import nb428_figure

D = Decimal
DEPENDANT = "ca/eligible_dependant_net_income_line_4"


def _nb428(dependant: str | None) -> dict[str, Decimal | None]:
    kinds = artifact_kinds()
    given = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    if dependant is not None:
        given.append(Artifact(kinds.kind(DEPENDANT), D(dependant)))
    sheets = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-NB"), 2025, tuple(given))
    )
    names = {
        "line_15": "ca-nb/nb428_eligible_dependant_net_income_line_15",
        "line_16": "ca-nb/nb428_eligible_dependant_amount_line_16",
        "line_18": "ca-nb/nb428_credits_subtotal_line_18",
        "line_97": "ca-nb/nb428_new_brunswick_tax_line_97",
    }
    found = {key: nb428_figure(sheets, kinds.kind(name)) for key, name in names.items()}
    return {key: None if value.is_blank else value.value for key, value in found.items()}


@pytest.mark.parametrize(
    ("dependant", "line_16", "line_18", "line_97"),
    [
        ("0", "10499.00", "23895.00", "4508.43"),
        ("1051", "10499.00", "23895.00", "4508.43"),
        ("5000", "6550.00", "19946.00", "4879.64"),
        ("10000", "1550.00", "14946.00", "5349.64"),
        ("11550", "0.00", "13396.00", "5495.34"),
    ],
)
def test_the_dependant_amount_reaches_line_18_and_the_new_brunswick_tax(
    dependant: str, line_16: str, line_18: str, line_97: str
) -> None:
    assert _nb428(dependant) == {
        "line_15": D(dependant),
        "line_16": D(line_16),
        "line_18": D(line_18),
        "line_97": D(line_97),
    }


def test_a_filer_with_no_dependant_net_income_claims_nothing() -> None:
    values = _nb428(None)

    assert values["line_16"] is None
    assert values["line_18"] == D("13396.00")
    assert values["line_97"] == D("5676.89")


@pytest.mark.parametrize("salary", ["110000", "150000", "220000"])
def test_the_marginal_rate_with_a_dependant_is_what_a_hundred_dollar_raise_takes(
    salary: str,
) -> None:
    inputs = {DEPENDANT: D("0")}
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
