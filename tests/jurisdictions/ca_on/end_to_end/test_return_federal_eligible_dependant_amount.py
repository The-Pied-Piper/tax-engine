"""The federal amount for an eligible dependant (Schedule 5 line 30400, lines 1 to 5, T1 line 80).

Ontario, 2025, the real manifest. Schedule 5 (5000-S5) line 30400: line 1 is the basic personal
amount (T1 line 30000), line 3 is line 1 (line 2, the caregiver supplement, is left blank), line 4
is the dependant's net income and line 5 is line 3 less line 4, not below 0. T1 line 80 is line 5
and line 84 adds it to lines 77 and 78. A blank line 4 is no claim. The form allows the amount only
"If you did not claim an amount on line 30300": an amount claimed on both lines is refused. It also
requires that "You did not have a spouse or common-law partner or, if you did, you were not living
with them, supporting them, or being supported by them": a partner answer of 1 with an amount
claimed on line 30400 is refused.

Hand-computed, as the spouse amount: the basic personal amount is 16,129.00 at a $70,000 salary, so
a dependant net income of 0 gives line 5 of 16,129.00, line 84 of 32,258.00 and a total payable of
8,611.83 against 11,497.09 without it (the same figure as the spouse amount, since the Ontario
amount for an eligible dependant, ON428 line 16, is claimed too and takes a further 546.56 off the
Ontario tax); a dependant net income of 5,000 gives line 5 of 11,129.00 and a total payable of
9,534.69.

The rates. The amount starts from the basic personal amount, so inside the taper (net income 177,882
to 253,414) it falls with each dollar of salary at the same rate, 1,591 / 75,532, and each dollar of
that fall is tax at 14.5%: a $200,000 salary with a dependant of 0 has a marginal rate of 0.4858
against 0.4828 without. At $70,000 the amount does not fall, so the marginal rate stays 0.3434, and
the average rate is 0.1949.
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
from tax_engine.domain.errors import InputBelowBoundError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds

D = Decimal
ONTARIO = JurisdictionCode("CA-ON")
DEPENDANT = "ca/eligible_dependant_net_income_line_4"
PARTNER = "ca/spouse_net_income_line_4"
SPOUSE = "ca/spouse_or_common_law_partner_on_december_31"
LIVED_WITH = "ca/partner_lived_with_supported_or_supported_by"


def _sheets(salary: str, given_figures: dict[str, str]) -> TaxCalculationResult:
    kinds = artifact_kinds()
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    given += [
        Artifact(kinds.kind(name), int(value) if name in (SPOUSE, LIVED_WITH) else D(value))
        for name, value in given_figures.items()
    ]
    return build_tax_computation().compute(TaxCalculationRequest(ONTARIO, 2025, tuple(given)))


@pytest.mark.parametrize(
    ("dependant", "line_5", "line_84", "total_payable"),
    [
        ("0", "16129.00", "32258.00", "8611.83"),
        ("5000", "11129.00", "27258.00", "9534.69"),
        ("20000", "0.00", "16129.00", "11497.09"),
    ],
)
def test_the_dependant_amount_reaches_t1_line_84_and_the_total_payable(
    dependant: str, line_5: str, line_84: str, total_payable: str
) -> None:
    kinds = artifact_kinds()
    sheets = _sheets("70000", {DEPENDANT: dependant})
    (schedule_5,) = sheets["ca/schedule_5"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert schedule_5.get(kinds.kind("ca/eligible_dependant_amount_line_30400")).value == D(line_5)
    assert t1.get(kinds.kind("ca/eligible_dependant_amount_line_80")).value == D(line_5)
    assert t1.get(kinds.kind("ca/credit_amounts_line_84")).value == D(line_84)
    assert t1.get(kinds.kind("ca/total_payable")).value == D(total_payable)


def test_a_filer_with_no_dependant_net_income_claims_nothing_and_nothing_else_moves() -> None:
    kinds = artifact_kinds()
    sheets = _sheets("70000", {})
    (schedule_5,) = sheets["ca/schedule_5"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert schedule_5.get(kinds.kind("ca/eligible_dependant_amount_line_30400")).is_blank
    assert t1.get(kinds.kind("ca/eligible_dependant_amount_line_80")).value == D("0.00")
    assert t1.get(kinds.kind("ca/credit_amounts_line_84")).value == D("16129.00")
    assert t1.get(kinds.kind("ca/total_payable")).value == D("11497.09")


def test_an_amount_claimed_on_line_30300_and_line_30400_is_refused() -> None:
    with pytest.raises(InputBelowBoundError, match="ca/eligible_dependant_claim_allowed"):
        _sheets("70000", {PARTNER: "0", SPOUSE: "1", DEPENDANT: "0"})


def test_a_partner_on_december_31_refuses_line_30400_even_when_their_amount_is_nothing() -> None:
    with pytest.raises(InputBelowBoundError, match="ca/eligible_dependant_claim_allowed"):
        _sheets("70000", {PARTNER: "30000", SPOUSE: "1", DEPENDANT: "0"})


def test_a_partner_on_december_31_refuses_line_30400_for_2026_too() -> None:
    kinds = artifact_kinds()
    given: list[Artifact[Any]] = [
        Artifact(EMPLOYMENT_INCOME, D("70000")),
        Artifact(kinds.kind(SPOUSE), 1),
        Artifact(kinds.kind(PARTNER), D("30000")),
        Artifact(kinds.kind(DEPENDANT), D("0")),
    ]
    with pytest.raises(InputBelowBoundError, match="ca/eligible_dependant_claim_allowed"):
        build_tax_computation().compute(TaxCalculationRequest(ONTARIO, 2026, tuple(given)))


def test_a_partner_with_no_dependant_claim_is_unchanged() -> None:
    sheets = _sheets("70000", {PARTNER: "30000", SPOUSE: "1"})
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert t1.get(artifact_kinds().kind("ca/eligible_dependant_amount_line_80")).value == D("0.00")


def test_a_partner_not_lived_with_or_supported_leaves_line_30400_allowed() -> None:
    kinds = artifact_kinds()
    sheets = _sheets("70000", {SPOUSE: "1", PARTNER: "30000", LIVED_WITH: "0", DEPENDANT: "0"})
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert t1.get(kinds.kind("ca/eligible_dependant_amount_line_80")).value == D("16129.00")


def test_a_partner_lived_with_refuses_line_30400() -> None:
    with pytest.raises(InputBelowBoundError, match="ca/eligible_dependant_claim_allowed"):
        _sheets("70000", {SPOUSE: "1", PARTNER: "30000", LIVED_WITH: "1", DEPENDANT: "0"})


def test_no_partner_on_december_31_leaves_line_30400_allowed() -> None:
    kinds = artifact_kinds()
    sheets = _sheets("70000", {SPOUSE: "0", DEPENDANT: "0"})
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert t1.get(kinds.kind("ca/spouse_amount_line_79")).value == D("0.00")
    assert t1.get(kinds.kind("ca/eligible_dependant_amount_line_80")).value == D("16129.00")


def _rates(salary: str, dependant: str | None) -> tuple[Decimal, Decimal]:
    inputs = {} if dependant is None else {DEPENDANT: D(dependant)}
    answer = build_take_home().compute(
        TakeHomeRequest(ONTARIO, 2025, D(salary), include_rates=True, inputs=inputs)
    )
    assert answer.average_tax_rate is not None
    assert answer.marginal_tax_rate is not None
    return answer.average_tax_rate.value, answer.marginal_tax_rate.value


def test_the_rates_at_70000_with_a_dependant_of_zero() -> None:
    assert _rates("70000", "0") == (D("0.1949"), D("0.3434"))


def test_the_marginal_rate_counts_the_fall_of_the_dependant_amount_inside_the_taper() -> None:
    assert _rates("200000", None)[1] == D("0.4828")
    assert _rates("200000", "0")[1] == D("0.4858")


def test_the_marginal_rate_with_a_dependant_is_what_a_hundred_dollar_raise_takes() -> None:
    low = build_take_home().compute(
        TakeHomeRequest(ONTARIO, 2025, D("200000"), inputs={DEPENDANT: D("0")})
    )
    high = build_take_home().compute(
        TakeHomeRequest(ONTARIO, 2025, D("200100"), inputs={DEPENDANT: D("0")})
    )

    # The tax is in whole cents, so a $100 raise can differ from the rate by one in 10,000.
    assert abs((high.income_tax - low.income_tax) / 100 - D("0.4858")) <= D("0.0001")
