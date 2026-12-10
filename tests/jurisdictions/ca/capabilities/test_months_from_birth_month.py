"""Unit tests for the two months-from-the-birth-month capabilities, with made-up kinds.

Schedule 8 (5000-S8, 2025) Part 2 line A: condition a), "You turned 18 years of age in 2025. Enter
the number of months in the year after the month you turned 18 on line A"
(MonthsAfterBirthMonth: 12 minus the month of birth, born in July 5, born in December 0), and
condition f), "You turned 70 years of age in 2025 and did not elect to stop paying CPP
contributions. Enter the number of months in the year, up to and including the month you turned 70
years of age, on line A" (MonthsUpToBirthMonth: the month itself, born in July 7, born in January
1). The two share the undecorated base class MonthsFromBirthMonth. Slots: consumed single slots
`flag` (1 when the condition's year of birth applies, else 0), `year` (the year of birth, blank
when the filer left it out), `month` (the month of birth, 1 to 12, blank when the filer left it
out) and `typed` (the typed months), one produced slot `output`, no parameters and no dataset. The
output is 12 when the flag is 0 or the month is blank (the form's "12"), and when the year is
blank. A month outside 1 to 12 is refused with a `ValidationError` naming the filer's input
`ca/birth_month` and the value, whatever the flag, and so is a month given with a blank year.
Each records one `MonthsFromBirthMonthLine`. Only `year` and `month` may be blank; their blank
reaches `compute` under the `COMPUTE` rule.
"""

from __future__ import annotations

import pytest

from tax_engine.domain.artifact import Artifact
from tax_engine.domain.blank import BLANK, COMPUTE
from tax_engine.domain.capability import Capability
from tax_engine.domain.errors import (
    BlankNotAllowedError,
    ValidationError,
)
from tax_engine.domain.kinds import CountKind
from tax_engine.jurisdictions.ca.capabilities.months_from_birth_month import (
    MonthsAfterBirthMonth,
    MonthsFromBirthMonth,
    MonthsUpToBirthMonth,
)
from tax_engine.jurisdictions.ca.trace import MonthsFromBirthMonthLine
from tests.capabilities import bundled_capabilities

FLAG = CountKind("ex/turned_in_year")
YEAR = CountKind("ex/birth_year")
MONTH = CountKind("ex/birth_month")
TYPED = CountKind("ex/cpp_months_checked")
OUTPUT = CountKind("ex/cpp_months")

CAPABILITIES = (MonthsAfterBirthMonth, MonthsUpToBirthMonth)
IDENTIFIERS = {
    MonthsAfterBirthMonth: "ca/months_after_birth_month",
    MonthsUpToBirthMonth: "ca/months_up_to_birth_month",
}
INCLUDES_BIRTH_MONTH = {MonthsAfterBirthMonth: False, MonthsUpToBirthMonth: True}
# What a flagged filer born in July (month 7) gets: 12 minus 7, or 7.
JULY = {MonthsAfterBirthMonth: 5, MonthsUpToBirthMonth: 7}
EACH_MONTH = [
    (cls, month, expected)
    for cls, figures in (
        (MonthsAfterBirthMonth, range(11, -1, -1)),
        (MonthsUpToBirthMonth, range(1, 13)),
    )
    for month, expected in zip(range(1, 13), figures, strict=True)
]

Cls = type[MonthsFromBirthMonth]


def capability(cls: Cls) -> MonthsFromBirthMonth:
    return cls(FLAG, YEAR, MONTH, TYPED, OUTPUT)


def computing(cls: Cls) -> MonthsFromBirthMonth:
    """Wired as the manifest wires it: a blank month is handed to `compute`."""
    return capability(cls).with_blank_rules({"year": COMPUTE, "month": COMPUTE})


def given(
    flag: int, month: int | None, year: int | None = 2007, typed: int = 12
) -> tuple[Artifact[int], ...]:
    return (
        Artifact(FLAG, flag),
        Artifact(YEAR, BLANK if year is None else year),
        Artifact(MONTH, BLANK if month is None else month),
        Artifact(TYPED, typed),
    )


def months(cls: Cls, flag: int, month: int | None, year: int | None = 2007, typed: int = 12) -> int:
    (output,) = computing(cls).run(given(flag, month, year, typed)).outputs
    assert output.kind is OUTPUT
    assert type(output.value) is int
    return output.value


# --- the contract ------------------------------------------------------------------------------


def test_the_capabilities_share_one_unregistered_base_class() -> None:
    assert all(cls.__mro__[1] is MonthsFromBirthMonth for cls in CAPABILITIES)
    assert issubclass(MonthsFromBirthMonth, Capability)
    assert MonthsFromBirthMonth.identifier() is None


def test_are_registered_under_their_identifiers() -> None:
    registered = bundled_capabilities()

    for cls in CAPABILITIES:
        assert registered.get(IDENTIFIERS[cls]) is cls


@pytest.mark.parametrize("cls", CAPABILITIES)
def test_declares_its_contract_and_slots(cls: Cls) -> None:
    assert capability(cls).consumes == frozenset({FLAG, YEAR, MONTH, TYPED})
    assert capability(cls).produces == frozenset({OUTPUT})
    assert "consumes" not in vars(cls)
    assert "produces" not in vars(cls)
    assert cls.PARAMETERS == {}
    assert cls.CONSUMES == {"flag": int, "year": int, "month": int, "typed": int}
    assert cls.PRODUCES == {"output": int}
    assert cls.BLANK_ALLOWED == frozenset({"year", "month"})


@pytest.mark.parametrize("cls", CAPABILITIES)
def test_is_built_from_its_slot_names_as_keywords(cls: Cls) -> None:
    wired = cls(flag=FLAG, year=YEAR, month=MONTH, typed=TYPED, output=OUTPUT)

    result = wired.compute(given(1, 7))

    assert result.outputs == (Artifact(OUTPUT, JULY[cls]),)


@pytest.mark.parametrize("cls", CAPABILITIES)
def test_is_not_generic_over_artifacts(cls: Cls) -> None:
    assert not getattr(cls, "__type_params__", ())
    assert not getattr(cls, "__parameters__", ())


# --- computing --------------------------------------------------------------------------------


@pytest.mark.parametrize(("cls", "month", "expected"), EACH_MONTH)
def test_the_months_for_each_month_of_birth_when_the_flag_applies(
    cls: Cls, month: int, expected: int
) -> None:
    assert months(cls, 1, month) == expected


def test_is_12_when_the_flag_is_0_or_the_month_is_blank() -> None:
    assert months(MonthsAfterBirthMonth, 0, 7) == 12
    assert months(MonthsAfterBirthMonth, 1, None) == 12
    assert months(MonthsUpToBirthMonth, 0, None) == 12


@pytest.mark.parametrize("flag", [0, 1])
@pytest.mark.parametrize("month", [0, 13])
def test_a_month_outside_1_to_12_is_refused_naming_the_kind_and_value(
    flag: int, month: int
) -> None:
    with pytest.raises(
        ValidationError, match=rf"ca/birth_month {month} is not a month from 1 to 12"
    ):
        months(MonthsAfterBirthMonth, flag, month)


def test_a_blank_month_and_a_blank_year_give_12() -> None:
    assert months(MonthsUpToBirthMonth, 1, None, year=None) == 12


@pytest.mark.parametrize("flag", [0, 1])
@pytest.mark.parametrize("month", [7, 13])
def test_a_month_given_without_a_year_is_refused_naming_the_kind_and_value(
    flag: int, month: int
) -> None:
    with pytest.raises(
        ValidationError, match=rf"ca/birth_month {month} was given without a year of birth"
    ):
        months(MonthsUpToBirthMonth, flag, month, year=None)


# --- a blank -----------------------------------------------------------------------------------


def test_without_a_rule_a_blank_year_is_refused_naming_the_line_and_slot() -> None:
    with pytest.raises(BlankNotAllowedError, match="'birth_year'.*'year'"):
        capability(MonthsAfterBirthMonth).with_blank_rules({"month": COMPUTE}).run(
            given(0, 7, None)
        )


def test_without_a_rule_a_blank_month_is_refused_naming_the_line_and_slot() -> None:
    with pytest.raises(BlankNotAllowedError, match="'birth_month'.*'month'"):
        capability(MonthsAfterBirthMonth).run(given(1, None))


def test_a_blank_flag_is_refused_as_the_slot_may_not_be_blank() -> None:
    flag_blank = (Artifact(FLAG, BLANK), *given(1, 7)[1:])

    with pytest.raises(BlankNotAllowedError, match="'turned_in_year'.*'flag'"):
        computing(MonthsAfterBirthMonth).run(flag_blank)


# --- trace ------------------------------------------------------------------------------------


@pytest.mark.parametrize("cls", CAPABILITIES)
def test_records_one_trace_line_with_the_flag_the_month_and_the_months(cls: Cls) -> None:
    result = capability(cls).compute(given(1, 7))

    assert result.trace == (
        MonthsFromBirthMonthLine(OUTPUT, FLAG, 1, MONTH, 7, INCLUDES_BIRTH_MONTH[cls], JULY[cls]),
    )


def test_records_the_blank_month_in_the_trace_line() -> None:
    result = computing(MonthsUpToBirthMonth).run(given(1, None))

    assert result.trace == (MonthsFromBirthMonthLine(OUTPUT, FLAG, 1, MONTH, BLANK, True, 12),)


# --- the typed months -------------------------------------------------------------------------


@pytest.mark.parametrize("cls", CAPABILITIES)
@pytest.mark.parametrize("typed", [0, 5, 11])
def test_typed_months_other_than_12_are_refused_when_the_flag_applies(cls: Cls, typed: int) -> None:
    with pytest.raises(ValidationError, match="cannot also give part-year CPP months") as raised:
        months(cls, 1, 7, typed=typed)

    assert f"ca/cpp_months {typed}, not 12" in str(raised.value)


@pytest.mark.parametrize(("flag", "month", "year"), [(0, 7, 2007), (1, None, 2007)])
@pytest.mark.parametrize("typed", [0, 5])
def test_typed_months_are_not_read_without_a_flag_a_month_or_a_year(
    flag: int, month: int | None, year: int | None, typed: int
) -> None:
    assert months(MonthsAfterBirthMonth, flag, month, year, typed) == 12
