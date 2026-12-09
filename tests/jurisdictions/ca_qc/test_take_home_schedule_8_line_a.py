"""Quebec Schedule 8 (5005-S8, 2025) Part 1 line A, the number of months that QPP applied, from the
typed months and the optional year and month of birth.

Form text (CRA 5005-s8-25e.txt): "a) You turned 18 years of age in 2025. Enter the number of months
in the year after the month you turned 18 on line A ... c) You were 73 years of age or older at the
end of 2025 ..., enter "0" on line A ... If more than one condition above applies to you, calculate
the number of months based on the combined conditions". Born in 2007 has 12 minus the month of
birth (January 11, July 5, December 0). The form has no turn-70 condition, so a filer born in 1955
pays all twelve months whatever the month. The form counts the months where every condition holds
together, so a filer who turns 18 and gives a month may not also type months other than 12.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_take_home
from tax_engine.application.models.take_home_request import TakeHomeRequest
from tax_engine.application.services.take_home import TakeHomeService
from tax_engine.domain.errors import DomainError
from tax_engine.domain.jurisdiction_code import JurisdictionCode

BIRTH_YEAR = "ca/birth_year"
BIRTH_MONTH = "ca/birth_month"
MONTHS = "ca/cpp_months"


@pytest.fixture(scope="module")
def service() -> TakeHomeService:
    return build_take_home()


def qpp_base(service: TakeHomeService, inputs: dict[str, int | Decimal]) -> Decimal:
    request = TakeHomeRequest(JurisdictionCode("CA-QC"), 2025, Decimal(70000), inputs=inputs)
    figures = {figure.name: figure.amount for figure in service.compute(request).figures}
    return figures["qpp_base"]


def test_a_month_of_birth_does_not_change_a_filer_who_turns_70(service: TakeHomeService) -> None:
    full_year = qpp_base(service, {BIRTH_YEAR: 1955})

    assert full_year == Decimal("3591.00")
    assert qpp_base(service, {BIRTH_YEAR: 1955, BIRTH_MONTH: 1}) == full_year


def test_turned_18_in_the_year_pays_the_months_after_the_month_of_birth(
    service: TakeHomeService,
) -> None:
    full_year = qpp_base(service, {})

    assert qpp_base(service, {BIRTH_YEAR: 2007, BIRTH_MONTH: 12}) == Decimal("0.00")
    july = qpp_base(service, {BIRTH_YEAR: 2007, BIRTH_MONTH: 7})
    assert 0 < july < full_year
    assert qpp_base(service, {BIRTH_YEAR: 2007}) == full_year


def test_a_filer_who_turns_18_and_types_other_months_is_refused(service: TakeHomeService) -> None:
    with pytest.raises(DomainError, match="part-year"):
        qpp_base(service, {BIRTH_YEAR: 2007, BIRTH_MONTH: 7, MONTHS: 6})


def test_a_month_outside_1_to_12_is_refused(service: TakeHomeService) -> None:
    with pytest.raises(DomainError, match="birth_month"):
        qpp_base(service, {BIRTH_YEAR: 2007, BIRTH_MONTH: 13})
