"""Unit tests for the ChildUnderAge capability (`ca/child_under_age`), with made-up kinds.

NU428 line 18 (Form NU428, CRA 5014-C) "Amount for young children less than 6 years of age
(complete the chart on the last page)" and its chart "Details of amount for young children": for
each child the date of birth (Year/Month/Day). The guide (5014-PC, line 58230) pays $1,200 for each
child if "The child was less than 6 years of age at any time in 2025". The capability is the
counterpart of `MonthsUnderAge`, taking the same date of birth and giving 1 when the child is under
the `age` on at least one day of the tax year and 0 when not: the child is under it on 1 January
when the birthday that makes it `age` falls after 1 January, and a child born after the tax year is
refused. The living-with-you and other claim conditions are the filer's answers.

Slots: parameters `age` (an amount dataset, the printed 6) and `tax_year` (an amount dataset, in the
real manifest `ca/latest_birth_year`), consumed single slots `year`, `month` and `day` of the date
of birth (counts, none may be blank), one produced slot `output` (1 or 0, an amount, so that
`core/record_total` can add it over the children). The date is validated with the same refusals as
`MonthsUnderAge`, the filer's input kind and value named (the shared check is the implementer's to
place; the messages below are the ones `MonthsUnderAge` raises). It records one `ChildUnderAgeLine`.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.domain.artifact import Artifact
from tax_engine.domain.capability import Capability
from tax_engine.domain.errors import InputAboveBoundError, ValidationError
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.datasets import ParameterDataset
from tax_engine.domain.parameters.rounding import NO_ROUNDING
from tax_engine.jurisdictions.ca.capabilities.child_under_age import ChildUnderAge
from tax_engine.jurisdictions.ca.trace import ChildUnderAgeLine
from tests.capabilities import bundled_capabilities

D = Decimal
YEAR = CountKind("ex/child_birth_year")
MONTH = CountKind("ex/child_birth_month")
DAY = CountKind("ex/child_birth_day")
OUTPUT = AmountKind("ex/child_counted")


def dataset(family: str, value: str) -> ParameterDataset[Amount]:
    return ParameterDataset(
        family, 2025, AMOUNT, Amount(D(value)), NO_ROUNDING, ("https://example.org/a",)
    )


def capability(tax_year: str = "2025") -> ChildUnderAge:
    """The age 6 and the made-up tax year, wired to the made-up kinds."""
    return ChildUnderAge(
        dataset("ex/age", "6"), dataset("ex/tax_year", tax_year), YEAR, MONTH, DAY, OUTPUT
    )


def given(year: int, month: int, day: int) -> tuple[Artifact[int], ...]:
    return (Artifact(YEAR, year), Artifact(MONTH, month), Artifact(DAY, day))


def counted(year: int, month: int, day: int, tax_year: str = "2025") -> Decimal:
    (output,) = capability(tax_year).run(given(year, month, day)).outputs
    assert output.kind is OUTPUT
    assert type(output.value) is Decimal
    return output.value


def test_is_registered_as_ca_child_under_age_and_declares_its_slots() -> None:
    assert bundled_capabilities().get("ca/child_under_age") is ChildUnderAge
    assert issubclass(ChildUnderAge, Capability)
    assert ChildUnderAge.PARAMETERS == {"age": AMOUNT, "tax_year": AMOUNT}
    assert ChildUnderAge.CONSUMES == {"year": int, "month": int, "day": int}
    assert ChildUnderAge.PRODUCES == {"output": Decimal}
    assert ChildUnderAge.BLANK_ALLOWED == frozenset()
    assert capability().consumes == frozenset({YEAR, MONTH, DAY})
    assert capability().produces == frozenset({OUTPUT})


# Hand-computed for the 2025 tax year: the child counts when the sixth birthday is after 1 January
# 2025 (under 6 on 1 January) and the child is born by 31 December 2025.
@pytest.mark.parametrize(
    ("born", "expected"),
    [
        ((2025, 3, 15), 1),  # born in the year
        ((2025, 12, 31), 1),  # born on the last day of the year
        ((2024, 2, 29), 1),  # a leap day is a date
        ((2019, 1, 2), 1),  # turns 6 on 2 January 2025, so is 5 on 1 January
        ((2019, 1, 1), 0),  # already 6 on 1 January 2025
        ((2018, 12, 31), 0),  # turned 6 on 31 December 2024
        ((2019, 12, 31), 1),  # turns 6 on 31 December 2025, under 6 nearly all year
    ],
)
def test_one_when_under_6_at_any_time_in_2025_else_zero(
    born: tuple[int, int, int], expected: int
) -> None:
    assert counted(*born) == D(expected)


def test_the_tax_year_moves_the_boundary() -> None:
    # Born 1 January 2020 is 5 on 1 January 2025 and 6 on 1 January 2026.
    assert counted(2020, 1, 1, tax_year="2025") == D("1")
    assert counted(2020, 1, 1, tax_year="2026") == D("0")


def test_a_month_outside_1_to_12_is_refused_naming_the_kind_and_value() -> None:
    with pytest.raises(
        ValidationError, match="ex/child_birth_month 13 is not a month from 1 to 12"
    ):
        counted(2020, 13, 1)


def test_a_day_the_month_does_not_have_is_refused_naming_the_kind_and_value() -> None:
    with pytest.raises(
        ValidationError, match="ex/child_birth_day 29 is not a day of month 2 of 2021"
    ):
        counted(2021, 2, 29)


def test_a_year_after_the_tax_year_is_refused_naming_the_kind_and_value() -> None:
    with pytest.raises(InputAboveBoundError, match="ex/child_birth_year 2026 is above"):
        counted(2026, 1, 1)


def test_records_one_trace_line_with_the_date_the_age_the_year_and_the_result() -> None:
    result = capability().compute(given(2025, 3, 15))

    assert result.trace == (
        ChildUnderAgeLine(OUTPUT, YEAR, 2025, MONTH, 3, DAY, 15, 6, 2025, D("1")),
    )
