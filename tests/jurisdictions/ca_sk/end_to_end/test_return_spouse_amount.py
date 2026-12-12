"""The Saskatchewan spouse or common-law partner amount (SK428 lines 11 to 13) end to end.

Saskatchewan, 2025, the real manifest. SK428 line 11 is the printed base 21,440.00, line 12 is the
partner's net income (Schedule 5 line 4, asked once) and line 13 is line 11 less line 12, not below
0, held to the printed maximum 19,491.00. Line 20 adds it to lines 9, 10 and 19, and a blank line 12
is no claim.

Hand-computed at $70,000. Partner net income 0: line 13 is 19,491.00 and line 20 is 38,982.00. The
Saskatchewan credit at 10.5% on the added 19,491.00 is 2,046.56 (2,046.555, half up); the federal
spouse amount (Schedule 5 line 5, 16,129.00 at 14.5%) takes 2,338.70 off the same return, so total
payable falls from 12,677.94 to 12,677.94 - 2,338.70 - 2,046.56 = 8,292.68. Partner net income
10,000: line 13 is 11,440.00 and total payable 10,588.04. A partner net income of 25,000 is above
both bases, so nothing claims and total payable stays 12,677.94.

The rates. The take-home is salary less income tax 8,292.68, CPP 3,291.75 + 665.00 and EI 1,077.48,
56,673.09, so the average rate is 13,326.91 / 70,000 = 0.1904. The Saskatchewan amount is a printed
figure, not a share of the filer's income, so it does not fall as salary rises: the marginal rate
is the one without a partner at $70,000 (0.3738) and $110,000 (0.3300), and at $200,000 it is
0.0030 above (0.4411 against 0.4381) only because the federal spouse amount tapers there.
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
SASKATCHEWAN = JurisdictionCode("CA-SK")
PARTNER = "ca/spouse_net_income_line_4"
SPOUSE = "ca/spouse_or_common_law_partner_on_december_31"


def _sheets(salary: str, partner: str | None) -> TaxCalculationResult:
    kinds = artifact_kinds()
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if partner is not None:
        given.append(Artifact(kinds.kind(PARTNER), D(partner)))
        given.append(Artifact(kinds.kind(SPOUSE), 1))
    return build_tax_computation().compute(TaxCalculationRequest(SASKATCHEWAN, 2025, tuple(given)))


@pytest.mark.parametrize(
    ("partner", "line_13", "line_20", "total_payable"),
    [
        (None, None, "19491.00", "12677.94"),
        ("0", "19491.00", "38982.00", "8292.68"),
        ("10000", "11440.00", "30931.00", "10588.04"),
        ("25000", "0.00", "19491.00", "12677.94"),
    ],
)
def test_the_partner_amount_reaches_line_20_and_the_total_payable(
    partner: str | None, line_13: str | None, line_20: str, total_payable: str
) -> None:
    kinds = artifact_kinds()
    sheets = _sheets("70000", partner)
    (sk428,) = sheets["ca-sk/sk428_credits"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    claimed = sk428.get(kinds.kind("ca-sk/sk428_spouse_amount_line_13"))
    assert (None if claimed.is_blank else claimed.value) == (
        None if line_13 is None else D(line_13)
    )
    assert sk428.get(kinds.kind("ca-sk/sk428_credits_subtotal_line_20")).value == D(line_20)
    assert t1.get(kinds.kind("ca/total_payable")).value == D(total_payable)


def _rates(salary: str, partner: str | None) -> tuple[Decimal, Decimal]:
    inputs: dict[str, Decimal | int] = {} if partner is None else {PARTNER: D(partner), SPOUSE: 1}
    answer = build_take_home().compute(
        TakeHomeRequest(SASKATCHEWAN, 2025, D(salary), include_rates=True, inputs=inputs)
    )
    assert answer.average_tax_rate is not None
    assert answer.marginal_tax_rate is not None
    return answer.average_tax_rate.value, answer.marginal_tax_rate.value


def test_the_rates_at_70000_with_a_partner_of_zero() -> None:
    assert _rates("70000", "0") == (D("0.1904"), D("0.3738"))
    assert _rates("70000", None)[1] == D("0.3738")


@pytest.mark.parametrize(
    ("salary", "with_partner", "without"),
    [("110000", "0.3300", "0.3300"), ("200000", "0.4411", "0.4381")],
)
def test_the_marginal_rate_with_a_partner_is_what_a_hundred_dollar_raise_takes(
    salary: str, with_partner: str, without: str
) -> None:
    assert _rates(salary, "0")[1] == D(with_partner)
    assert _rates(salary, None)[1] == D(without)
    inputs: dict[str, Decimal | int] = {PARTNER: D("0"), SPOUSE: 1}
    low = build_take_home().compute(TakeHomeRequest(SASKATCHEWAN, 2025, D(salary), inputs=inputs))
    high = build_take_home().compute(
        TakeHomeRequest(SASKATCHEWAN, 2025, D(salary) + 100, inputs=inputs)
    )

    # The tax is in whole cents, so a $100 raise can differ from the rate by one in 10,000.
    assert abs((high.income_tax - low.income_tax) / 100 - D(with_partner)) <= D("0.0001")
