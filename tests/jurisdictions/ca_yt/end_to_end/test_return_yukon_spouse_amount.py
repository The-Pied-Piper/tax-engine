"""The Yukon spouse or common-law partner amount (YT428 line 11) end to end.

Yukon, 2025, the real manifest. YT428 line 11 is a copy of the amount Schedule 5 line 5 enters on
line 30300 of the return, which is the partner's net income (Schedule 5 line 4, asked once) taken
off the printed 16,129.00 base, not below 0; the form prints no maximum. Line 16 adds it to lines
9 and 10, and a partner answer that is not given is no claim.

Hand-computed. Partner net income 0 gives 16,129.00; 10,000 gives 6,129.00; 16,129 and above give
0.00. At $70,000 line 16 is 16,129.00 + 16,129.00 = 32,258.00. The same partner answer also claims
the federal spouse amount, so each dollar of the amount takes 14.5% (federal) and 6.4% (Yukon, the
first bracket rate) off the tax: 16,129.00 x 20.9% = 3,370.96, and total payable falls from
8,559.16 to 5,188.20 (a partner of 10,000: 6,129.00 x 20.9% = 1,280.96, 7,278.20).

The rates. The amount is the basic personal amount less the partner's net income, so it falls
with the basic personal amount between about $177,882 and $253,414 of net income: the marginal
rate with a partner is what a $100 raise takes, give or take the cent the tax is held to.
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
YUKON = JurisdictionCode("CA-YT")
PARTNER = "ca/spouse_net_income_line_4"
SPOUSE = "ca/spouse_or_common_law_partner_on_december_31"
LINE_11 = "ca-yt/yt428_spouse_or_common_law_partner_amount_line_11"
LINE_16 = "ca-yt/yt428_credits_subtotal_line_16"


def _sheets(salary: str, partner: str | None) -> TaxCalculationResult:
    kinds = artifact_kinds()
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if partner is not None:
        given.append(Artifact(kinds.kind(PARTNER), D(partner)))
        given.append(Artifact(kinds.kind(SPOUSE), 1))
    return build_tax_computation().compute(TaxCalculationRequest(YUKON, 2025, tuple(given)))


@pytest.mark.parametrize(
    ("partner", "line_11", "line_16", "total_payable"),
    [
        ("0", "16129.00", "32258.00", "5188.20"),
        ("10000", "6129.00", "22258.00", "7278.20"),
        ("30000", "0.00", "16129.00", "8559.16"),
    ],
)
def test_the_partner_amount_reaches_line_16_and_the_tax(
    partner: str, line_11: str, line_16: str, total_payable: str
) -> None:
    kinds = artifact_kinds()
    sheets = _sheets("70000", partner)
    (credits,) = sheets["ca-yt/yt428_credits"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert credits.get(kinds.kind(LINE_11)).value == D(line_11)
    assert credits.get(kinds.kind(LINE_16)).value == D(line_16)
    assert t1.get(kinds.kind("ca/total_payable")).value == D(total_payable)


def test_a_filer_with_no_partner_net_income_claims_nothing_and_nothing_else_moves() -> None:
    kinds = artifact_kinds()
    sheets = _sheets("70000", None)
    (credits,) = sheets["ca-yt/yt428_credits"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert credits.get(kinds.kind(LINE_11)).value == D("0.00")
    assert credits.get(kinds.kind(LINE_16)).value == D("16129.00")
    assert t1.get(kinds.kind("ca/total_payable")).value == D("8559.16")


@pytest.mark.parametrize("salary", ["110000", "150000", "220000"])
def test_the_marginal_rate_with_a_partner_is_what_a_hundred_dollar_raise_takes(
    salary: str,
) -> None:
    inputs: dict[str, Decimal | int] = {PARTNER: D("0"), SPOUSE: 1}
    low = build_take_home().compute(
        TakeHomeRequest(YUKON, 2025, D(salary), include_rates=True, inputs=inputs)
    )
    high = build_take_home().compute(TakeHomeRequest(YUKON, 2025, D(salary) + 100, inputs=inputs))
    assert low.marginal_tax_rate is not None

    assert abs((high.income_tax - low.income_tax) / 100 - low.marginal_tax_rate.value) <= D(
        "0.0001"
    )
