"""Schedule MB428-A line 9, the amount for dependent children, from the shipped manifest.

Guide 5007-PC, Schedule MB428-A, line 9: "If you have a spouse or common-law partner, only the
spouse or common-law partner with the higher net income can claim this amount." At a salary of
30,000 in 2025 the filer's net income is 29,735.00, and two children are 5,504.00.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import TakeHomeService, build_take_home
from tax_engine.application.models.take_home_request import TakeHomeRequest
from tax_engine.domain.errors import ValidationError
from tax_engine.domain.jurisdiction_code import JurisdictionCode

D = Decimal
PARTNER = "ca/spouse_or_common_law_partner_on_december_31"
PARTNER_NET_INCOME = "ca/spouse_net_income_line_4"
CHILDREN = "ca-mb/mb479_dependent_children_number_line_16"


def _take_home(service: TakeHomeService, inputs: dict[str, int | Decimal]) -> Decimal:
    request = TakeHomeRequest(JurisdictionCode("CA-MB"), 2025, D("30000"), inputs=inputs)
    return service.compute(request).take_home


@pytest.mark.parametrize(
    ("partner_net_income", "expected"),
    [
        (None, "25649.30"),  # no partner
        ("29734", "25649.30"),
        ("29735", "25649.30"),  # equal net incomes: this return claims
        ("29736", "25120.88"),
        ("100000", "25120.88"),
    ],
)
def test_only_the_partner_with_the_higher_net_income_claims(
    partner_net_income: str | None, expected: str
) -> None:
    inputs: dict[str, int | Decimal] = {"ca/parent_of_a_child": 1, CHILDREN: 2}
    if partner_net_income is not None:
        inputs |= {PARTNER: 1, PARTNER_NET_INCOME: D(partner_net_income)}

    assert _take_home(build_take_home(), inputs) == D(expected)


def test_a_partner_with_children_and_no_net_income_is_refused() -> None:
    with pytest.raises(ValidationError):
        _take_home(build_take_home(), {PARTNER: 1, CHILDREN: 2})
