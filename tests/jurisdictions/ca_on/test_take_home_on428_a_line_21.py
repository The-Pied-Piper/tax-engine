"""ON428-A (2025) Part B line 21, real engine.

Form text (Schedule ON428-A, CRA 5006-A-25E): "Line 21: Net income from line 23600 of your
spouse's or common-law partner's return". It is Schedule 5's partner net income, taken once as a
record total. Signed, and blank where no partner net income is given or there is no partner.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.jurisdictions.ca_on.conftest import TakeHomeService
from tests.jurisdictions.ca_on.end_to_end.test_on428_a import FORM, HEADER, PARTS
from tests.kinds import bundled_kinds

D = Decimal


def _lines(take_home_service: TakeHomeService, given: dict[str, str], *names: str) -> list[Decimal]:
    kinds = bundled_kinds()
    request = TaxCalculationRequest(
        JurisdictionCode("CA-ON"),
        2025,
        (
            Artifact(EMPLOYMENT_INCOME, D("30000")),
            *(
                Artifact(kinds.kind(name), kinds.kind(name).value_type(value))
                for name, value in given.items()
            ),
        ),
    )
    (sheet,) = take_home_service(HEADER, FORM, *PARTS).compute(request)["ca-on/on428_a"]
    return [sheet.get(kinds.kind(f"ca-on/{name}")).value for name in names]


def _line_21(take_home_service: TakeHomeService, answer: int, partner: str | None) -> list[Decimal]:
    given = {"ca/spouse_or_common_law_partner_on_december_31": str(answer)}
    if partner is not None:
        given["ca/spouse_net_income_line_4"] = partner
    return _lines(take_home_service, given, "lift_spouse_net_income_line_21")


@pytest.mark.parametrize("partner", ["40000", "-1500", "0"])
def test_line_21_is_the_partner_net_income_as_given(
    take_home_service: TakeHomeService, partner: str
) -> None:
    assert _line_21(take_home_service, 1, partner) == [D(partner)]
