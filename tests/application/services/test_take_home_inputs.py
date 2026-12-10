"""A take-home request carries optional inputs beside the salary: any optional input of it."""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_take_home
from tax_engine.application.models.take_home_request import TakeHomeRequest
from tax_engine.application.services.take_home import TakeHomeService
from tax_engine.domain.errors import DomainError, ValidationError
from tax_engine.domain.jurisdiction_code import JurisdictionCode

BIRTH_YEAR = "ca/birth_year"
BIRTH_MONTH = "ca/birth_month"
CPP_MONTHS = "ca/cpp_months"
BC_MONTHS = "ca-bc/bc479_renters_months_line_37"
DAYS_1 = "ca/t2222_line_1_days"
DAYS_2 = "ca/t2222_line_2_days"
MB_RENT = "ca-mb/mb479_rent_paid_line_30"
MB_MONTHS = "ca-mb/mb479_months_rented_line_37"
MB_SCHOOL_TAXES = "ca-mb/mb479_school_taxes_line_20"
MB_DAYS = "ca-mb/mb479_days_at_address_line_24"

# (jurisdiction, answers, total taken off, income tax, take-home, average, marginal), $70,000, 2025
CASES: list[tuple[str, dict[str, int | Decimal], str, str, str, str, str]] = [
    ("CA-ON", {}, "16531.32", "11497.09", "53468.68", "0.2362", "0.3434"),
    ("CA-ON", {BIRTH_YEAR: 1950}, "12503.66", "11426.18", "57496.34", "0.1786", "0.3258"),
    ("CA-ON", {BIRTH_YEAR: 1955}, "15600.19", "10565.96", "54399.81", "0.2229", "0.3724"),
    (
        "CA-ON",
        {BIRTH_YEAR: 1955, BIRTH_MONTH: 1},
        "12789.00",
        "11342.34",
        "57211.00",
        "0.1827",
        "0.3258",
    ),
    ("CA-BC", {BC_MONTHS: 12}, "15782.26", "10748.03", "54217.74", "0.2255", "0.3290"),
    ("CA-BC", {BC_MONTHS: 6}, "15782.26", "10748.03", "54217.74", "0.2255", "0.3290"),
    ("CA-NU", {DAYS_1: 200, DAYS_2: 200}, "13676.38", "8642.15", "56323.62", "0.1954", "0.3226"),
    ("CA-NU", {}, "12678.13", "7643.90", "57321.87", "0.1811", "0.3226"),
    ("CA-YT", {DAYS_1: 200, DAYS_2: 200}, "14664.24", "9630.01", "55335.76", "0.2095", "0.3412"),
    # Manitoba's affordability credits go to T1 line 47900, not into take-home: no answer moves it.
    (
        "CA-MB",
        {MB_RENT: Decimal(9000), MB_MONTHS: Decimal(12)},
        "18367.46",
        "13333.23",
        "51632.54",
        "0.2624",
        "0.3762",
    ),
    (
        "CA-MB",
        {MB_SCHOOL_TAXES: Decimal(2000), MB_DAYS: Decimal(365)},
        "18367.46",
        "13333.23",
        "51632.54",
        "0.2624",
        "0.3762",
    ),
    ("CA-YT", {}, "13593.39", "8559.16", "56406.61", "0.1942", "0.3412"),
]


@pytest.fixture(scope="module")
def service() -> TakeHomeService:
    return build_take_home()


@pytest.mark.parametrize(("code", "answers", "taken", "tax", "home", "average", "marginal"), CASES)
def test_answers_reach_the_calculation(
    service: TakeHomeService,
    code: str,
    answers: dict[str, int | Decimal],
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


def test_a_name_that_is_not_an_input_of_the_return_is_refused_by_name(
    service: TakeHomeService,
) -> None:
    request = TakeHomeRequest(
        JurisdictionCode("CA-ON"), 2025, Decimal(70000), inputs={BC_MONTHS: 12}
    )
    with pytest.raises(DomainError, match="bc479_renters_months_line_37"):
        service.compute(request)


def test_a_decimal_for_an_integer_input_is_refused_by_the_engine(
    service: TakeHomeService,
) -> None:
    request = TakeHomeRequest(
        JurisdictionCode("CA-ON"), 2025, Decimal(70000), inputs={BIRTH_YEAR: Decimal(1950)}
    )
    with pytest.raises(TypeError, match="must be a int"):
        service.compute(request)


def test_a_manitoba_rent_answer_reaches_the_form_but_not_take_home(
    service: TakeHomeService,
) -> None:
    request = TakeHomeRequest(
        JurisdictionCode("CA-MB"),
        2025,
        Decimal(70000),
        include_trace=True,
        inputs={MB_RENT: Decimal(9000), MB_MONTHS: Decimal(12)},
    )
    got = service.compute(request)
    assert got.trace is not None
    (form,) = (trace for trace in got.trace if trace.form == "ca-mb/mb479")
    assert {line.reference: line.amount for line in form.lines if line.reference == "53"} == {
        "53": Decimal("574.92")
    }


def test_a_quebec_filer_turning_18_pays_qpp_only_for_the_months_after_the_month_of_birth(
    service: TakeHomeService,
) -> None:
    request = TakeHomeRequest(
        JurisdictionCode("CA-QC"), 2025, Decimal(70000), inputs={BIRTH_YEAR: 2007, BIRTH_MONTH: 7}
    )
    figures = {figure.name: figure.amount for figure in service.compute(request).figures}

    assert figures["qpp_base"] == Decimal("1525.50")


def test_a_filer_turning_70_with_a_birth_month_cannot_give_part_year_cpp_months(
    service: TakeHomeService,
) -> None:
    request = TakeHomeRequest(
        JurisdictionCode("CA-ON"),
        2025,
        Decimal(70000),
        inputs={BIRTH_YEAR: 1955, BIRTH_MONTH: 1, CPP_MONTHS: 3},
    )
    with pytest.raises(ValidationError, match="cannot also give part-year CPP months"):
        service.compute(request)


def test_the_refusal_names_the_input_the_caller_typed(service: TakeHomeService) -> None:
    request = TakeHomeRequest(
        JurisdictionCode("CA-ON"),
        2025,
        Decimal(70000),
        inputs={BIRTH_YEAR: 1955, BIRTH_MONTH: 1, CPP_MONTHS: 6},
    )
    with pytest.raises(ValidationError, match="cannot also give part-year CPP months") as raised:
        service.compute(request)

    assert f"{CPP_MONTHS} 6, not 12" in str(raised.value)
    assert "cpp_months_checked" not in str(raised.value)


def test_a_filer_70_all_year_may_still_give_part_year_cpp_months(
    service: TakeHomeService,
) -> None:
    request = TakeHomeRequest(
        JurisdictionCode("CA-ON"),
        2025,
        Decimal(70000),
        inputs={BIRTH_YEAR: 1950, BIRTH_MONTH: 1, CPP_MONTHS: 3},
    )
    assert service.compute(request).take_home == Decimal("57496.34")


@pytest.mark.parametrize(("code", "year", "earliest"), [("ON", 2025, 1905), ("QC", 2026, 1906)])
def test_a_year_of_birth_more_than_120_years_back_is_refused_naming_the_input(
    service: TakeHomeService, code: str, year: int, earliest: int
) -> None:
    def compute(born: int) -> None:
        request = TakeHomeRequest(
            JurisdictionCode(f"CA-{code}"), year, Decimal(70000), inputs={BIRTH_YEAR: born}
        )
        service.compute(request)

    compute(earliest)
    with pytest.raises(
        ValidationError, match=f"{earliest - 1} is below ca/earliest_birth_year {earliest}"
    ):
        compute(earliest - 1)
    with pytest.raises(ValidationError, match="0 is below ca/earliest_birth_year"):
        compute(0)
