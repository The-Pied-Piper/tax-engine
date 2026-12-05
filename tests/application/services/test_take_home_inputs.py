"""A take-home request carries optional inputs beside the salary, and only the listed ones."""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_take_home
from tax_engine.application.models.take_home_request import TakeHomeRequest
from tax_engine.application.services.take_home import TakeHomeService
from tax_engine.domain.errors import UnknownTakeHomeInputError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tests.manifest_support import real_manifest

BIRTH_YEAR = "ca/birth_year"
BC_MONTHS = "ca-bc/bc479_renters_months_line_37"
DAYS_1 = "ca/t2222_line_1_days"
DAYS_2 = "ca/t2222_line_2_days"

# (jurisdiction, answers, total taken off, income tax, take-home, average, marginal), $70,000, 2025
CASES: list[tuple[str, dict[str, int], str, str, str, str, str]] = [
    ("CA-ON", {}, "16531.32", "11497.09", "53468.68", "0.2362", "0.3434"),
    ("CA-ON", {BIRTH_YEAR: 1950}, "12503.66", "11426.18", "57496.34", "0.1786", "0.3258"),
    ("CA-ON", {BIRTH_YEAR: 1955}, "15600.19", "10565.96", "54399.81", "0.2229", "0.3724"),
    ("CA-BC", {BC_MONTHS: 12}, "15782.26", "10748.03", "54217.74", "0.2255", "0.3290"),
    ("CA-BC", {BC_MONTHS: 6}, "15782.26", "10748.03", "54217.74", "0.2255", "0.3290"),
    ("CA-NU", {DAYS_1: 200, DAYS_2: 200}, "13676.38", "8642.15", "56323.62", "0.1954", "0.3226"),
    ("CA-NU", {}, "12678.13", "7643.90", "57321.87", "0.1811", "0.3226"),
    ("CA-YT", {DAYS_1: 200, DAYS_2: 200}, "14664.24", "9630.01", "55335.76", "0.2095", "0.3412"),
    ("CA-YT", {}, "13593.39", "8559.16", "56406.61", "0.1942", "0.3412"),
]


@pytest.fixture(scope="module")
def service() -> TakeHomeService:
    return build_take_home()


@pytest.mark.parametrize(("code", "answers", "taken", "tax", "home", "average", "marginal"), CASES)
def test_answers_reach_the_calculation(
    service: TakeHomeService,
    code: str,
    answers: dict[str, int],
    taken: str,
    tax: str,
    home: str,
    average: str,
    marginal: str,
) -> None:
    got = service.compute(
        TakeHomeRequest(
            JurisdictionCode(code), 2025, Decimal(70000), include_rates=True, inputs=answers
        )
    )
    assert got.total_deductions == Decimal(taken)
    assert got.income_tax == Decimal(tax)
    assert got.take_home == Decimal(home)
    assert got.average_tax_rate is not None
    assert got.average_tax_rate.value == Decimal(average)
    assert got.marginal_tax_rate is not None
    assert got.marginal_tax_rate.value == Decimal(marginal)


def test_an_empty_mapping_is_a_salary_only_request() -> None:
    plain = TakeHomeRequest(JurisdictionCode("CA-ON"), 2025, Decimal(70000))
    assert plain.inputs == {}
    assert plain == TakeHomeRequest(JurisdictionCode("CA-ON"), 2025, Decimal(70000), inputs={})
    assert hash(plain) == hash(TakeHomeRequest(JurisdictionCode("CA-ON"), 2025, Decimal(70000)))


def test_an_input_the_declaration_does_not_list_is_refused_by_name(
    service: TakeHomeService,
) -> None:
    request = TakeHomeRequest(
        JurisdictionCode("CA-ON"), 2025, Decimal(70000), inputs={BC_MONTHS: 12}
    )
    with pytest.raises(UnknownTakeHomeInputError, match=BC_MONTHS):
        service.compute(request)


def test_a_decimal_for_an_integer_input_is_refused_by_the_engine(
    service: TakeHomeService,
) -> None:
    request = TakeHomeRequest(
        JurisdictionCode("CA-ON"), 2025, Decimal(70000), inputs={BIRTH_YEAR: Decimal(1950)}
    )
    with pytest.raises(Exception, match="int"):
        service.compute(request)


@pytest.mark.parametrize(
    "code", ["AB", "BC", "MB", "NB", "NL", "NS", "NT", "NU", "ON", "PE", "QC", "SK", "YT"]
)
def test_every_jurisdiction_with_take_home_lists_its_inputs(code: str) -> None:
    manifest = real_manifest(f"CA-{code}")
    assert manifest.take_home is not None
    listed = set(manifest.take_home.inputs)
    want = {BIRTH_YEAR}
    if code == "BC":
        want.add(BC_MONTHS)
    if code in {"NT", "NU", "YT"}:
        want |= {DAYS_1, DAYS_2}
    assert listed == want
