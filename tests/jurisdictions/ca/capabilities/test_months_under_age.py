"""Unit tests for the MonthsUnderAge capability (`ca/months_under_age`), with made-up kinds.

NS428 line 18 (Form NS428, CRA 5003-C) "Amount for young children (complete the chart on the last
page of this form)" and its chart "Details of amount for young children": for each child the
date of birth (Year/Month/Day) and the "number of eligible months". The guide (5003-PC, line 58230)
pays $100 per month for a child who "was less than 6 years of age and living with you on the first
day of the month". The capability is the counterpart of `MonthsFromBirthMonth`, taking the whole
date of birth, and counts the months of the tax year whose first day is on or after the date of
birth and on which the child has not reached the age: the child reaches age `age` on the birthday,
a child born on 29 February reaches it on 1 March in a common year.

Slots: parameters `age` (an amount dataset, the printed 6) and `tax_year` (an amount dataset, the
tax year, in the real manifest `ca/latest_birth_year`), consumed single slots `year`, `month` and
`day` of the date of birth (counts, none may be blank), one produced slot `output` (the months, an
amount). The date is validated before any month is counted, each refusal a `ValidationError`
naming the filer's input kind and value: a month outside 1 to 12, a day the month does not have
(29 February in a common year included), and a year after the tax year (`InputAboveBoundError`).
It records one `MonthsUnderAgeLine`.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.domain.artifact import Artifact
from tax_engine.domain.blank import BLANK
from tax_engine.domain.capability import Capability
from tax_engine.domain.errors import BlankNotAllowedError, InputAboveBoundError, ValidationError
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.datasets import ParameterDataset
from tax_engine.domain.parameters.rounding import NO_ROUNDING
from tax_engine.jurisdictions.ca.capabilities.months_under_age import MonthsUnderAge
from tax_engine.jurisdictions.ca.trace import MonthsUnderAgeLine
from tests.capabilities import bundled_capabilities

D = Decimal
YEAR = CountKind("ex/child_birth_year")
MONTH = CountKind("ex/child_birth_month")
DAY = CountKind("ex/child_birth_day")
OUTPUT = AmountKind("ex/eligible_months")


def dataset(family: str, value: str) -> ParameterDataset[Amount]:
    return ParameterDataset(
        family, 2025, AMOUNT, Amount(D(value)), NO_ROUNDING, ("https://example.org/a",)
    )


def capability(tax_year: str = "2025") -> MonthsUnderAge:
    """The age 6 and the made-up tax year, wired to the made-up kinds."""
    return MonthsUnderAge(
        dataset("ex/age", "6"), dataset("ex/tax_year", tax_year), YEAR, MONTH, DAY, OUTPUT
    )


def given(year: int, month: int, day: int) -> tuple[Artifact[int], ...]:
    return (Artifact(YEAR, year), Artifact(MONTH, month), Artifact(DAY, day))


def months(year: int, month: int, day: int, tax_year: str = "2025") -> Decimal:
    (output,) = capability(tax_year).run(given(year, month, day)).outputs
    assert output.kind is OUTPUT
    assert type(output.value) is Decimal
    return output.value


def test_is_registered_as_ca_months_under_age() -> None:
    assert bundled_capabilities().get("ca/months_under_age") is MonthsUnderAge
    assert issubclass(MonthsUnderAge, Capability)


def test_declares_its_contract_and_slots() -> None:
    assert capability().consumes == frozenset({YEAR, MONTH, DAY})
    assert capability().produces == frozenset({OUTPUT})
    assert MonthsUnderAge.PARAMETERS == {"age": AMOUNT, "tax_year": AMOUNT}
    assert MonthsUnderAge.CONSUMES == {"year": int, "month": int, "day": int}
    assert MonthsUnderAge.PRODUCES == {"output": Decimal}
    assert MonthsUnderAge.BLANK_ALLOWED == frozenset()


def test_is_built_from_its_slot_names_as_keywords() -> None:
    wired = MonthsUnderAge(
        age=dataset("ex/age", "6"),
        tax_year=dataset("ex/tax_year", "2025"),
        year=YEAR,
        month=MONTH,
        day=DAY,
        output=OUTPUT,
    )

    assert wired.compute(given(2025, 3, 15)).outputs == (Artifact(OUTPUT, D("9")),)


# Hand-computed for the 2025 tax year, the first days being 1 January to 1 December 2025. A child
# counts for a month when the first day is on or after the birth and before the sixth birthday.
@pytest.mark.parametrize(
    ("born", "expected"),
    [
        ((2025, 3, 15), 9),  # 1 April to 1 December are after the birth and under 6: 9
        ((2025, 1, 1), 12),  # born on the first day of the year: counts from 1 January
        ((2025, 1, 2), 11),  # 1 January is before the birth: 1 February to 1 December
        ((2025, 12, 1), 1),  # only 1 December
        ((2025, 12, 15), 0),  # 1 December is before the birth
        ((2019, 6, 1), 5),  # turns 6 on 1 June: 1 January to 1 May only
        ((2019, 6, 2), 6),  # still 5 on 1 June: 1 January to 1 June
        ((2019, 1, 1), 0),  # already 6 on 1 January
        ((2019, 1, 2), 1),  # 5 on 1 January, 6 on 1 February
        ((2020, 2, 29), 12),  # turns 6 on 1 March 2026, so all of 2025
    ],
)
def test_the_eligible_months_of_2025(born: tuple[int, int, int], expected: int) -> None:
    assert months(*born) == D(expected)


def test_born_on_29_february_reaches_six_on_1_march_in_a_common_year() -> None:
    # 2026 is a common year: 1 January and 1 February are under 6, 1 March is the sixth birthday.
    assert months(2020, 2, 29, tax_year="2026") == D("2")


@pytest.mark.parametrize("month", [0, 13])
def test_a_month_outside_1_to_12_is_refused_naming_the_kind_and_value(month: int) -> None:
    with pytest.raises(
        ValidationError, match=rf"ex/child_birth_month {month} is not a month from 1 to 12"
    ):
        months(2020, month, 1)


@pytest.mark.parametrize(
    ("year", "month", "day"),
    [(2024, 2, 30), (2021, 2, 29), (2020, 4, 31), (2020, 3, 0)],
)
def test_a_day_the_month_does_not_have_is_refused_naming_the_kind_and_value(
    year: int, month: int, day: int
) -> None:
    with pytest.raises(
        ValidationError,
        match=rf"ex/child_birth_day {day} is not a day of month {month} of {year}",
    ):
        months(year, month, day)


def test_29_february_of_a_leap_year_is_a_day() -> None:
    assert months(2024, 2, 29) == D("12")  # under 6 on every first of 2025


def test_a_year_after_the_tax_year_is_refused_naming_the_kind_and_value() -> None:
    with pytest.raises(InputAboveBoundError, match="ex/child_birth_year 2026 is above"):
        months(2026, 1, 1)


def test_a_blank_date_part_is_refused() -> None:
    with pytest.raises(BlankNotAllowedError, match="'child_birth_day'.*'day'"):
        capability().run((Artifact(YEAR, 2020), Artifact(MONTH, 3), Artifact(DAY, BLANK)))


def test_records_one_trace_line_with_the_date_the_age_the_year_and_the_months() -> None:
    result = capability().compute(given(2025, 3, 15))

    assert result.trace == (
        MonthsUnderAgeLine(OUTPUT, YEAR, 2025, MONTH, 3, DAY, 15, 6, 2025, D("9")),
    )
