"""The Saskatchewan amount for an eligible dependant (SK428 lines 14 to 16) end to end.

Saskatchewan, 2025, the real manifest. SK428 line 14 is the printed base 21,440.00, line 15 is the
dependant's net income (Schedule 5 line 30400 line 4, asked once) and line 16 is line 14 less
line 15, not below 0, held to the printed maximum 19,491.00. Line 20 adds it to lines 9, 10, 13 and
19, and a blank line 15 is no claim.

Hand-computed at $70,000. Dependant net income 0: line 16 is 19,491.00 and line 20 is 38,982.00.
The Saskatchewan credit at 10.5% on the added 19,491.00 is 2,046.56 (2,046.555, half up); the
federal amount for an eligible dependant (Schedule 5 line 30400 line 5, 16,129.00 at 14.5%) takes
2,338.70 off the same return, so total payable falls from 12,677.94 to 12,677.94 - 2,338.70 -
2,046.56 = 8,292.68. Dependant net income 10,000: line 16 is 11,440.00 and total payable
10,588.04. A dependant net income of 25,000 is above both bases, so nothing claims and total payable
stays 12,677.94.

The rates. The take-home is salary less income tax 8,292.68, CPP 3,291.75 + 665.00 and EI 1,077.48,
56,673.09, so the average rate is 13,326.91 / 70,000 = 0.1904. The Saskatchewan amount is a printed
figure, not a share of the filer's income, so it does not fall as salary rises: the marginal rate
is the one without a dependant at $70,000 (0.3738) and $110,000 (0.3300), and at $200,000 it is
0.0030 above (0.4411 against 0.4381) only because the federal amount for an eligible dependant
tapers there.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_take_home, build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.models.calculation_result import TaxCalculationResult
from tax_engine.application.models.take_home_request import TakeHomeRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import InputBelowBoundError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds

D = Decimal
SASKATCHEWAN = JurisdictionCode("CA-SK")
DEPENDANT = "ca/eligible_dependant_net_income_line_4"


def _sheets(salary: str, dependant: str | None) -> TaxCalculationResult:
    kinds = artifact_kinds()
    given = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if dependant is not None:
        given.append(Artifact(kinds.kind(DEPENDANT), D(dependant)))
    return build_tax_computation().compute(TaxCalculationRequest(SASKATCHEWAN, 2025, tuple(given)))


@pytest.mark.parametrize(
    ("dependant", "line_16", "line_20", "total_payable"),
    [
        (None, None, "19491.00", "12677.94"),
        ("0", "19491.00", "38982.00", "8292.68"),
        ("10000", "11440.00", "30931.00", "10588.04"),
        ("25000", "0.00", "19491.00", "12677.94"),
    ],
)
def test_the_dependant_amount_reaches_line_20_and_the_total_payable(
    dependant: str | None, line_16: str | None, line_20: str, total_payable: str
) -> None:
    kinds = artifact_kinds()
    sheets = _sheets("70000", dependant)
    (sk428,) = sheets["ca-sk/sk428_credits"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    claimed = sk428.get(kinds.kind("ca-sk/sk428_eligible_dependant_amount_line_16"))
    assert (None if claimed.is_blank else claimed.value) == (
        None if line_16 is None else D(line_16)
    )
    assert sk428.get(kinds.kind("ca-sk/sk428_credits_subtotal_line_20")).value == D(line_20)
    assert t1.get(kinds.kind("ca/total_payable")).value == D(total_payable)


def _rates(salary: str, dependant: str | None) -> tuple[Decimal, Decimal]:
    inputs = {} if dependant is None else {DEPENDANT: D(dependant)}
    answer = build_take_home().compute(
        TakeHomeRequest(SASKATCHEWAN, 2025, D(salary), include_rates=True, inputs=inputs)
    )
    assert answer.average_tax_rate is not None
    assert answer.marginal_tax_rate is not None
    return answer.average_tax_rate.value, answer.marginal_tax_rate.value


def test_the_rates_at_70000_with_a_dependant_of_zero() -> None:
    assert _rates("70000", "0") == (D("0.1904"), D("0.3738"))
    assert _rates("70000", None)[1] == D("0.3738")


@pytest.mark.parametrize(
    ("salary", "with_dependant", "without"),
    [("110000", "0.3300", "0.3300"), ("200000", "0.4411", "0.4381")],
)
def test_the_marginal_rate_with_a_dependant_is_what_a_hundred_dollar_raise_takes(
    salary: str, with_dependant: str, without: str
) -> None:
    assert _rates(salary, "0")[1] == D(with_dependant)
    assert _rates(salary, None)[1] == D(without)
    inputs = {DEPENDANT: D("0")}
    low = build_take_home().compute(TakeHomeRequest(SASKATCHEWAN, 2025, D(salary), inputs=inputs))
    high = build_take_home().compute(
        TakeHomeRequest(SASKATCHEWAN, 2025, D(salary) + 100, inputs=inputs)
    )

    # The tax is in whole cents, so a $100 raise can differ from the rate by one in 10,000.
    assert abs((high.income_tax - low.income_tax) / 100 - D(with_dependant)) <= D("0.0001")


# The guide allows line 58160 only when the rules for line 30400 are met, and Schedule 5 allows
# line 30400 only with no amount on line 30300. A partner net income between the federal basic
# personal amount and the provincial base of 21,440 makes line 13 above 0 while the federal spouse
# amount is 0, so Schedule 5 alone does not catch the pair.
PARTNER = "ca/spouse_net_income_line_4"
SPOUSE = "ca/spouse_or_common_law_partner_on_december_31"


def _both_claimed(partner: str, dependant: str, lived_with: int | None = 0) -> TaxCalculationResult:
    kinds = artifact_kinds()
    given = [
        Artifact(EMPLOYMENT_INCOME, D("70000")),
        Artifact(kinds.kind(PARTNER), D(partner)),
        Artifact(kinds.kind(SPOUSE), 1),
        Artifact(kinds.kind(DEPENDANT), D(dependant)),
    ]
    # A filer who had a partner claims the dependant only if not living with them.
    if lived_with is not None:
        given.append(
            Artifact(kinds.kind("ca/partner_lived_with_supported_or_supported_by"), lived_with)
        )
    return build_tax_computation().compute(TaxCalculationRequest(SASKATCHEWAN, 2025, tuple(given)))


@pytest.mark.parametrize(
    ("partner", "dependant"), [("17000", "17000"), ("21439.99", "17000"), ("17000", "-100")]
)
def test_the_dependant_amount_is_refused_when_the_provincial_spouse_amount_is_claimed(
    partner: str, dependant: str
) -> None:
    with pytest.raises(InputBelowBoundError, match="ca-sk/sk428_eligible_dependant_claim_allowed"):
        _both_claimed(partner, dependant)


def test_the_dependant_amount_is_credited_when_the_partner_is_above_the_provincial_base() -> None:
    kinds = artifact_kinds()
    (credits,) = _both_claimed("25000", "10000")["ca-sk/sk428_credits"]

    assert credits.get(kinds.kind("ca-sk/sk428_eligible_dependant_amount_allowed")).value == D(
        "11440.00"
    )


# Schedule 5 line 30400: "You did not have a spouse or common-law partner or, if you did, you were
# not living with them, supporting them, or being supported by them". A partner above the
# provincial base leaves line 13 at 0, and a dependant net income of 17,000 is above the federal
# basic personal amount, so only the lived-with leg refuses the provincial amount.
@pytest.mark.parametrize("lived_with", [1, None])
def test_the_dependant_amount_is_refused_beside_a_partner_lived_with(
    lived_with: int | None,
) -> None:
    with pytest.raises(InputBelowBoundError, match="ca-sk/sk428_eligible_dependant_claim_allowed"):
        _both_claimed("25000", "17000", lived_with)
