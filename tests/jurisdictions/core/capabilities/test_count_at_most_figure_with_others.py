"""Unit tests for CountAtMostFigureWithOthers (`core/count_at_most_figure_with_others`).

Made-up kinds. Its slots: one parameter slot `maximum` (an `amount` dataset holding a whole figure),
one consumed single slot `count` and one consumed list slot `others` (`int` kinds, at least one),
one produced slot `output` (an `int` kind). The output is the count, unchanged, when it plus the
other counts is at most the figure; a total above the figure is an input error,
`InputAboveBoundError`, naming the kinds, the dataset family and the figure, not capped. It records
one `CountAtMostFigureWithOthersLine`. Only `count` may be blank: under `pass_on` it blanks the
output.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine.domain.artifact import Artifact
from tax_engine.domain.blank import BLANK, PASS_ON
from tax_engine.domain.errors import (
    BlankNotAllowedError,
    InputAboveBoundError,
    InvalidCapabilityError,
)
from tax_engine.domain.kinds import CountKind
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.datasets import ParameterDataset
from tax_engine.domain.parameters.rounding import NO_ROUNDING
from tax_engine.domain.trace import CountAtMostFigureWithOthersLine
from tax_engine.domain.trace.blank import BlankPassedOnLine
from tax_engine.jurisdictions.core.capabilities.count_at_most_figure_with_others import (
    CountAtMostFigureWithOthers,
)
from tests.capabilities import bundled_capabilities

MONTHS = CountKind("ex/months_claimed")
OTHER = CountKind("ex/other_months")
ANOTHER = CountKind("ex/another_months")
ALLOWED = CountKind("ex/months_allowed")


def dataset(figure: str) -> ParameterDataset[Amount]:
    return ParameterDataset(
        "ex/year_months", 2025, AMOUNT, Amount(Decimal(figure)), NO_ROUNDING, ("https://x.org",)
    )


def capability(figure: str = "12") -> CountAtMostFigureWithOthers:
    return CountAtMostFigureWithOthers(dataset(figure), MONTHS, (OTHER, ANOTHER), ALLOWED)


def given(count: int, other: int, another: int = 0) -> tuple[Artifact[Any], ...]:
    return (Artifact(MONTHS, count), Artifact(OTHER, other), Artifact(ANOTHER, another))


def compute(count: int, other: int, another: int = 0, figure: str = "12") -> Artifact[Any]:
    (output,) = capability(figure).compute(given(count, other, another)).outputs
    return output


def test_is_registered_as_core_count_at_most_figure_with_others() -> None:
    registered = bundled_capabilities().get("core/count_at_most_figure_with_others")

    assert registered is CountAtMostFigureWithOthers


def test_declares_its_contract() -> None:
    assert capability().consumes == frozenset({MONTHS, OTHER, ANOTHER})
    assert capability().produces == frozenset({ALLOWED})


def test_declares_its_slots() -> None:
    assert set(CountAtMostFigureWithOthers.PARAMETERS) == {"maximum"}
    assert CountAtMostFigureWithOthers.CONSUMES == {"count": int, "others": list[int]}
    assert CountAtMostFigureWithOthers.PRODUCES == {"output": int}
    assert CountAtMostFigureWithOthers.is_list_slot("others")
    for slot in ("count", "output"):
        assert not CountAtMostFigureWithOthers.is_list_slot(slot)


def test_refuses_a_figure_that_is_not_a_whole_number_when_wired() -> None:
    with pytest.raises(InvalidCapabilityError, match="not a whole number"):
        capability("12.5")


def test_an_empty_list_of_other_kinds_is_refused() -> None:
    with pytest.raises(InvalidCapabilityError, match="at least one kind"):
        CountAtMostFigureWithOthers(dataset("12"), MONTHS, (), ALLOWED)


# --- computing --------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("count", "other", "another"), [(0, 0, 0), (7, 5, 0), (4, 4, 4), (12, 0, 0)]
)
def test_a_total_at_or_below_the_figure_passes_the_count_on_unchanged(
    count: int, other: int, another: int
) -> None:
    output = compute(count, other, another)

    assert output.kind is ALLOWED
    assert output.value == count
    assert type(output.value) is int


def test_a_figure_written_12_00_is_read_as_a_whole_number() -> None:
    assert compute(7, 5, 0, "12.00").value == 7


# --- a total above the figure -----------------------------------------------------------------


def test_a_total_above_the_figure_is_refused_naming_every_kind_and_the_figure() -> None:
    with pytest.raises(
        InputAboveBoundError,
        match="ex/months_claimed 5 plus ex/other_months 4 plus ex/another_months 4 total 13 "
        "is above ex/year_months 12",
    ):
        compute(5, 4, 4)


def test_a_count_above_the_figure_alone_is_refused() -> None:
    with pytest.raises(InputAboveBoundError, match="total 13 "):
        compute(13, 0)


def test_a_total_above_a_zero_figure_is_refused() -> None:
    with pytest.raises(InputAboveBoundError, match=r"ex/months_claimed 1 .*ex/year_months 0"):
        compute(1, 0, 0, "0")


# --- trace ------------------------------------------------------------------------------------


def test_traces_one_count_at_most_figure_with_others_line() -> None:
    result = capability().compute(given(7, 3, 2))

    assert result.trace == (
        CountAtMostFigureWithOthersLine(
            ALLOWED, MONTHS, 7, ((OTHER, 3), (ANOTHER, 2)), dataset("12")
        ),
    )


# --- a blank count ------------------------------------------------------------------------------


def test_without_rules_a_blank_count_is_refused_naming_the_slot() -> None:
    with pytest.raises(BlankNotAllowedError, match="'count'"):
        capability().run((Artifact(MONTHS, BLANK), Artifact(OTHER, 1), Artifact(ANOTHER, 1)))


def test_pass_on_blanks_the_output_for_a_blank_count() -> None:
    result = (
        capability()
        .with_blank_rules({"count": PASS_ON})
        .run((Artifact(MONTHS, BLANK), Artifact(OTHER, 1), Artifact(ANOTHER, 1)))
    )

    assert result.outputs == (Artifact(ALLOWED, BLANK),)
    assert result.trace == (BlankPassedOnLine(ALLOWED, (MONTHS,)),)


def test_a_filled_total_above_the_figure_is_still_refused_when_pass_on_is_declared() -> None:
    with pytest.raises(InputAboveBoundError):
        capability().with_blank_rules({"count": PASS_ON}).run(given(13, 0))


def test_rejects_a_count_listed_twice() -> None:
    with pytest.raises(InvalidCapabilityError, match="CountAtMostFigureWithOthers"):
        CountAtMostFigureWithOthers(dataset("12"), MONTHS, (OTHER, MONTHS), ALLOWED)


def test_a_blank_other_count_is_refused() -> None:
    with pytest.raises(BlankNotAllowedError, match="'others'"):
        capability().run((Artifact(MONTHS, 1), Artifact(OTHER, BLANK), Artifact(ANOTHER, 1)))
