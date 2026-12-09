"""Unit tests for the CountAtMostFigure capability (`core/count_at_most_figure`), made-up kinds.

Its slots: one parameter slot `maximum` (an `amount` dataset holding a whole figure), one consumed
single slot `count` (an `int` kind), one produced slot `output` (an `int` kind). The output is the
count, unchanged, when it is at most the figure; a count above the figure is an input error,
`InputAboveBoundError`, naming the kind, the dataset family and the figure, not capped. It records
one `CountAtMostFigureLine`. Only `count` may be blank: under `pass_on` it blanks the output.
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
from tax_engine.domain.trace import CountAtMostFigureLine
from tax_engine.domain.trace.blank import BlankPassedOnLine
from tax_engine.jurisdictions.core.capabilities.count_at_most_figure import CountAtMostFigure
from tests.capabilities import bundled_capabilities

MONTHS = CountKind("ex/months_claimed")
ALLOWED = CountKind("ex/months_allowed")


def dataset(figure: str) -> ParameterDataset[Amount]:
    return ParameterDataset(
        "ex/year_months", 2025, AMOUNT, Amount(Decimal(figure)), NO_ROUNDING, ("https://x.org",)
    )


def capability(figure: str = "12") -> CountAtMostFigure:
    return CountAtMostFigure(dataset(figure), MONTHS, ALLOWED)


def compute(count: int, figure: str = "12") -> Artifact[Any]:
    (output,) = capability(figure).compute((Artifact(MONTHS, count),)).outputs
    return output


def test_is_registered_as_core_count_at_most_figure() -> None:
    assert bundled_capabilities().get("core/count_at_most_figure") is CountAtMostFigure


def test_declares_its_contract() -> None:
    assert capability().consumes == frozenset({MONTHS})
    assert capability().produces == frozenset({ALLOWED})


def test_declares_its_slots() -> None:
    assert set(CountAtMostFigure.PARAMETERS) == {"maximum"}
    assert CountAtMostFigure.CONSUMES == {"count": int}
    assert CountAtMostFigure.PRODUCES == {"output": int}
    for slot in ("count", "output"):
        assert not CountAtMostFigure.is_list_slot(slot)


def test_refuses_a_figure_that_is_not_a_whole_number_when_wired() -> None:
    with pytest.raises(InvalidCapabilityError, match="not a whole number"):
        capability("12.5")


# --- computing --------------------------------------------------------------------------------


@pytest.mark.parametrize("count", [0, 7, 12])
def test_a_count_at_or_below_the_figure_is_passed_on_unchanged(count: int) -> None:
    output = compute(count)

    assert output.kind is ALLOWED
    assert output.value == count
    assert type(output.value) is int


def test_a_figure_written_12_00_is_read_as_a_whole_number() -> None:
    output = compute(12, "12.00")

    assert output.value == 12
    assert type(output.value) is int


# --- a count above the figure ---------------------------------------------------------------


def test_a_count_above_the_figure_is_an_input_above_bound_error_naming_both() -> None:
    with pytest.raises(
        InputAboveBoundError, match="ex/months_claimed 13 is above ex/year_months 12"
    ):
        compute(13)


def test_a_count_above_a_zero_figure_is_refused() -> None:
    with pytest.raises(InputAboveBoundError, match=r"ex/months_claimed 1 .*ex/year_months 0"):
        compute(1, "0")


# --- trace ------------------------------------------------------------------------------------


def test_traces_one_count_at_most_figure_line() -> None:
    result = capability().compute((Artifact(MONTHS, 7),))

    assert result.trace == (CountAtMostFigureLine(ALLOWED, MONTHS, 7, dataset("12")),)


# --- a blank count ------------------------------------------------------------------------------


def test_without_rules_a_blank_count_is_refused_naming_the_slot() -> None:
    with pytest.raises(BlankNotAllowedError, match="'count'"):
        capability().run((Artifact(MONTHS, BLANK),))


def test_pass_on_blanks_the_output_for_a_blank_count() -> None:
    result = capability().with_blank_rules({"count": PASS_ON}).run((Artifact(MONTHS, BLANK),))

    assert result.outputs == (Artifact(ALLOWED, BLANK),)
    assert result.trace == (BlankPassedOnLine(ALLOWED, (MONTHS,)),)


def test_a_filled_count_above_the_figure_is_still_refused_when_pass_on_is_declared() -> None:
    with pytest.raises(InputAboveBoundError):
        capability().with_blank_rules({"count": PASS_ON}).run((Artifact(MONTHS, 13),))
