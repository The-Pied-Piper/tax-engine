"""Unit tests for the CountAtLeastFigure capability (`core/count_at_least_figure`), made-up kinds.

Its slots: one parameter slot `minimum` (an `amount` dataset holding a whole figure), one consumed
single slot `count` (an `int` kind), one produced slot `output` (an `int` kind). The output is the
count, unchanged, when it is at least the figure; a count below the figure is an input error,
`InputBelowBoundError`, naming the kind, the dataset family and the figure, not capped. It records
one `CountAtLeastFigureLine`. Only `count` may be blank: under `pass_on` it blanks the output.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine.domain.artifact import Artifact
from tax_engine.domain.blank import BLANK, PASS_ON
from tax_engine.domain.errors import (
    BlankNotAllowedError,
    InputBelowBoundError,
    InvalidCapabilityError,
    ValidationError,
)
from tax_engine.domain.kinds import CountKind
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.datasets import ParameterDataset
from tax_engine.domain.parameters.rounding import NO_ROUNDING
from tax_engine.domain.trace import CountAtLeastFigureLine
from tax_engine.domain.trace.blank import BlankPassedOnLine
from tax_engine.jurisdictions.core.capabilities.count_at_least_figure import CountAtLeastFigure
from tests.capabilities import bundled_capabilities

MONTHS = CountKind("ex/months_claimed")
ALLOWED = CountKind("ex/months_allowed")


def dataset(figure: str) -> ParameterDataset[Amount]:
    return ParameterDataset(
        "ex/year_months", 2025, AMOUNT, Amount(Decimal(figure)), NO_ROUNDING, ("https://x.org",)
    )


def capability(figure: str = "5") -> CountAtLeastFigure:
    return CountAtLeastFigure(dataset(figure), MONTHS, ALLOWED)


def compute(count: int, figure: str = "5") -> Artifact[Any]:
    (output,) = capability(figure).compute((Artifact(MONTHS, count),)).outputs
    return output


def test_is_registered_as_core_count_at_least_figure() -> None:
    assert bundled_capabilities().get("core/count_at_least_figure") is CountAtLeastFigure


def test_declares_its_contract() -> None:
    assert capability().consumes == frozenset({MONTHS})
    assert capability().produces == frozenset({ALLOWED})


def test_declares_its_slots() -> None:
    assert set(CountAtLeastFigure.PARAMETERS) == {"minimum"}
    assert CountAtLeastFigure.CONSUMES == {"count": int}
    assert CountAtLeastFigure.PRODUCES == {"output": int}
    for slot in ("count", "output"):
        assert not CountAtLeastFigure.is_list_slot(slot)


def test_refuses_a_figure_that_is_not_a_whole_number_when_wired() -> None:
    with pytest.raises(InvalidCapabilityError, match="not a whole number"):
        capability("5.5")


# --- computing --------------------------------------------------------------------------------


@pytest.mark.parametrize("count", [5, 12, 40])
def test_a_count_at_or_above_the_figure_is_passed_on_unchanged(count: int) -> None:
    output = compute(count)

    assert output.kind is ALLOWED
    assert output.value == count
    assert type(output.value) is int


def test_a_figure_written_5_00_is_read_as_a_whole_number() -> None:
    output = compute(5, "5.00")

    assert output.value == 5
    assert type(output.value) is int


# --- a count below the figure ---------------------------------------------------------------


def test_a_count_below_the_figure_is_an_input_below_bound_error_naming_both() -> None:
    with pytest.raises(InputBelowBoundError, match="ex/months_claimed 4 is below ex/year_months 5"):
        compute(4, "5")


def test_a_count_below_a_zero_figure_is_refused() -> None:
    with pytest.raises(InputBelowBoundError, match=r"ex/months_claimed -1 .*ex/year_months 0"):
        compute(-1, "0")


def test_an_input_below_bound_error_is_a_validation_error() -> None:
    assert issubclass(InputBelowBoundError, ValidationError)


# --- trace ------------------------------------------------------------------------------------


def test_traces_one_count_at_least_figure_line() -> None:
    result = capability().compute((Artifact(MONTHS, 7),))

    assert result.trace == (CountAtLeastFigureLine(ALLOWED, MONTHS, 7, dataset("5")),)


# --- a blank count ------------------------------------------------------------------------------


def test_without_rules_a_blank_count_is_refused_naming_the_slot() -> None:
    with pytest.raises(BlankNotAllowedError, match="'count'"):
        capability().run((Artifact(MONTHS, BLANK),))


def test_pass_on_blanks_the_output_for_a_blank_count() -> None:
    result = capability().with_blank_rules({"count": PASS_ON}).run((Artifact(MONTHS, BLANK),))

    assert result.outputs == (Artifact(ALLOWED, BLANK),)
    assert result.trace == (BlankPassedOnLine(ALLOWED, (MONTHS,)),)


def test_a_filled_count_below_the_figure_is_still_refused_when_pass_on_is_declared() -> None:
    with pytest.raises(InputBelowBoundError):
        capability().with_blank_rules({"count": PASS_ON}).run((Artifact(MONTHS, 4),))
