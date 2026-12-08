"""The Quebec return does not read the month of birth: the QPP months of a filer who turns 70 in
2025 are the whole year, as for any filer born in 1955 or earlier, whatever the federal Schedule 8
line A does with a month. A month of birth is not an input of the Quebec take-home."""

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


@pytest.fixture(scope="module")
def service() -> TakeHomeService:
    return build_take_home()


def quebec(inputs: dict[str, int | Decimal]) -> TakeHomeRequest:
    return TakeHomeRequest(JurisdictionCode("CA-QC"), 2025, Decimal(70000), inputs=inputs)


def test_born_1955_pays_the_qpp_of_all_twelve_months(service: TakeHomeService) -> None:
    got = service.compute(quebec({BIRTH_YEAR: 1955}))

    figures = {figure.name: figure.amount for figure in got.figures}
    assert figures["qpp_base"] == Decimal("3591.00")
    assert got.take_home == Decimal("51470.75")


def test_a_month_of_birth_is_not_an_input_of_the_quebec_take_home(
    service: TakeHomeService,
) -> None:
    with pytest.raises(DomainError, match="birth_month"):
        service.compute(quebec({BIRTH_YEAR: 1955, BIRTH_MONTH: 1}))
