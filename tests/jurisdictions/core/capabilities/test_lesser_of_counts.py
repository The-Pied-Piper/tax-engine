"""Unit tests for the LesserOfCounts capability (`core/lesser_of_counts`), with made-up kinds.

The counts version of `core/lesser_of`: the least of a list of counts, such as the months a filer
typed in and the months a condition leaves. Its slots: one
consumed list slot `counts` (count kinds, at least one, since there is no lesser of nothing), one
produced slot `output`, no parameters. A count is exact, so nothing is rounded. One
`LesserOfCountsLine` records each count in wiring order. The `counts` slot may be blank, with one
rule for each kind (as in `core/multiply_counts`).
"""

from __future__ import annotations

from typing import Any

import pytest

from tax_engine.domain.artifact import Artifact
from tax_engine.domain.blank import BLANK, PASS_ON
from tax_engine.domain.errors import (
    BlankNotAllowedError,
    InvalidCapabilityError,
)
from tax_engine.domain.kinds import CountKind
from tax_engine.domain.trace import BlankFallbackLine, BlankPassedOnLine, LesserOfCountsLine
from tax_engine.jurisdictions.core.capabilities.lesser_of_counts import LesserOfCounts
from tests.capabilities import bundled_capabilities

TYPED = CountKind("ex/typed_months")
AFTER = CountKind("ex/months_after")
UP_TO = CountKind("ex/months_up_to")
LESSER = CountKind("ex/lesser_months")


def capability() -> LesserOfCounts:
    return LesserOfCounts((TYPED, AFTER, UP_TO), LESSER)


def given(typed: int, after: int, up_to: int) -> tuple[Artifact[Any], ...]:
    return (Artifact(TYPED, typed), Artifact(AFTER, after), Artifact(UP_TO, up_to))


def lesser(typed: int, after: int, up_to: int) -> Artifact[Any]:
    (output,) = capability().compute(given(typed, after, up_to)).outputs
    return output


def test_is_registered_as_core_lesser_of_counts() -> None:
    assert bundled_capabilities().get("core/lesser_of_counts") is LesserOfCounts


def test_declares_its_contract() -> None:
    assert capability().consumes == frozenset({TYPED, AFTER, UP_TO})
    assert capability().produces == frozenset({LESSER})


def test_declares_its_slots() -> None:
    assert LesserOfCounts.PARAMETERS == {}
    assert LesserOfCounts.CONSUMES == {"counts": list[int]}
    assert LesserOfCounts.PRODUCES == {"output": int}
    assert LesserOfCounts.is_list_slot("counts")
    assert "counts" in LesserOfCounts.BLANK_ALLOWED
    assert "counts" in LesserOfCounts.BLANK_PER_ITEM


def test_an_empty_list_of_kinds_is_refused() -> None:
    with pytest.raises(InvalidCapabilityError, match="at least one kind"):
        LesserOfCounts((), LESSER)


# --- computing --------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("typed", "after", "up_to", "expected"),
    [
        (12, 5, 9, 5),
        (3, 5, 9, 3),
        (12, 8, 2, 2),
        (4, 4, 4, 4),
        (0, 5, 9, 0),
    ],
)
def test_is_the_least_of_the_counts(typed: int, after: int, up_to: int, expected: int) -> None:
    output = lesser(typed, after, up_to)

    assert output == Artifact(LESSER, expected)
    assert type(output.value) is int


def test_one_count_is_its_own_least() -> None:
    (output,) = LesserOfCounts((TYPED,), LESSER).compute((Artifact(TYPED, 7),)).outputs

    assert output == Artifact(LESSER, 7)


def test_the_order_the_counts_are_wired_in_does_not_change_the_least() -> None:
    wired = LesserOfCounts((UP_TO, TYPED, AFTER), LESSER)

    (output,) = wired.compute(given(12, 5, 9)).outputs

    assert output == Artifact(LESSER, 5)


# --- trace ------------------------------------------------------------------------------------


def test_records_one_trace_line_with_each_count_in_wiring_order_and_the_lesser() -> None:
    wired = LesserOfCounts((UP_TO, TYPED, AFTER), LESSER)

    result = wired.compute(given(12, 5, 9))

    assert result.trace == (LesserOfCountsLine(LESSER, ((UP_TO, 9), (TYPED, 12), (AFTER, 5)), 5),)


# --- a blank count ----------------------------------------------------------------------------


def with_blank_after() -> tuple[Artifact[Any], ...]:
    return (Artifact(TYPED, 5), Artifact(AFTER, BLANK), Artifact(UP_TO, 12))


def test_without_rules_a_blank_count_is_refused_naming_the_line_and_slot() -> None:
    with pytest.raises(BlankNotAllowedError, match="'months_after'.*'counts'"):
        capability().run(with_blank_after())


def test_a_fallback_for_one_kind_stands_in_before_the_least_is_found() -> None:
    result = capability().with_blank_rules({}, per_item={AFTER: 12}).run(with_blank_after())

    assert result.outputs == (Artifact(LESSER, 5),)
    assert result.trace == (
        BlankFallbackLine(AFTER, 12),
        LesserOfCountsLine(LESSER, ((TYPED, 5), (AFTER, 12), (UP_TO, 12)), 5),
    )


def test_pass_on_blanks_the_output_and_never_takes_the_least_of_the_rest() -> None:
    result = capability().with_blank_rules({"counts": PASS_ON}).run(with_blank_after())

    assert result.outputs == (Artifact(LESSER, BLANK),)
    assert result.trace == (BlankPassedOnLine(LESSER, (AFTER,)),)


def test_a_typed_zero_is_not_a_blank() -> None:
    assert capability().run(given(12, 0, 12)).outputs == (Artifact(LESSER, 0),)
