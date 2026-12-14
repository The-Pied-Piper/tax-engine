"""Unit tests for the FigureNeededForAmount capability (`ca-on/figure_needed_for_amount`), with
made-up kinds.

Its slots: consumed `amount` and `figure`, produced `output`. The output is `figure` unchanged.
`figure` may be blank (`BLANK_ALLOWED`; the manifest gives it the rule `compute`). A blank figure
with an amount above 0 is refused, naming it; with an amount of 0 it reads 0. It records one
`FigureNeededForAmountLine`.
"""

from __future__ import annotations

from dataclasses import fields
from decimal import Decimal
from typing import Any

import pytest

import tax_engine.jurisdictions.ca_on.trace_english  # noqa: F401  (registers the renderers)
from tax_engine.adapters.inbound.trace_english import EnglishTraceRenderer
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.blank import BLANK, COMPUTE
from tax_engine.domain.errors import BlankNotAllowedError, InvalidCapabilityError
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_on.capabilities.figure_needed_for_amount import (
    FigureNeededForAmount,
)
from tax_engine.jurisdictions.ca_on.trace import FigureNeededForAmountLine
from tests.capabilities import bundled_capabilities

D = Decimal

AMOUNT = AmountKind("ex/claim", non_negative=True)
FIGURE = AmountKind("ex/figure", non_negative=True)
OUTPUT = AmountKind("ex/checked_figure", non_negative=True)


def capability() -> FigureNeededForAmount:
    return FigureNeededForAmount(AMOUNT, FIGURE, OUTPUT).with_blank_rules({"figure": COMPUTE})


def inputs(amount: str, figure: str | None) -> tuple[Artifact[Any], ...]:
    return (Artifact(AMOUNT, D(amount)), Artifact(FIGURE, BLANK if figure is None else D(figure)))


def compute(amount: str, figure: str | None) -> Artifact[Any]:
    (output,) = capability().compute(inputs(amount, figure)).outputs
    return output


def test_is_registered_as_ca_on_figure_needed_for_amount() -> None:
    assert bundled_capabilities().get("ca-on/figure_needed_for_amount") is FigureNeededForAmount


def test_declares_its_slots() -> None:
    assert FigureNeededForAmount.CONSUMES == {"amount": Decimal, "figure": Decimal}
    assert FigureNeededForAmount.PRODUCES == {"output": Decimal}
    assert FigureNeededForAmount.BLANK_ALLOWED == frozenset({"figure"})
    assert capability().consumes == frozenset({AMOUNT, FIGURE})
    assert capability().produces == frozenset({OUTPUT})


def test_rejects_one_kind_as_both_figure_and_output() -> None:
    with pytest.raises(InvalidCapabilityError, match="FigureNeededForAmount"):
        FigureNeededForAmount(AMOUNT, FIGURE, FIGURE)


# --- computing --------------------------------------------------------------------------------


@pytest.mark.parametrize(("amount", "figure"), [("4735.50", "0"), ("4735.50", "12.34"), ("0", "7")])
def test_a_given_figure_is_passed_on_unchanged(amount: str, figure: str) -> None:
    assert compute(amount, figure) == Artifact(OUTPUT, D(figure))


def test_a_blank_figure_reads_0_when_the_amount_is_0() -> None:
    assert compute("0", None) == Artifact(OUTPUT, D("0"))


def test_a_blank_figure_with_an_amount_above_zero_is_refused_naming_it() -> None:
    with pytest.raises(BlankNotAllowedError, match="'figure'.*0.01"):
        capability().run(inputs("0.01", None))


def test_a_blank_figure_without_a_manifest_rule_is_refused() -> None:
    wired = FigureNeededForAmount(AMOUNT, FIGURE, OUTPUT)

    with pytest.raises(BlankNotAllowedError, match="figure"):
        wired.run(inputs("0", None))


def test_a_blank_amount_is_refused() -> None:
    with pytest.raises(BlankNotAllowedError, match="claim"):
        capability().run((Artifact(AMOUNT, BLANK), Artifact(FIGURE, D("1"))))


# --- trace ------------------------------------------------------------------------------------


def test_traces_one_line_saying_whether_the_figure_was_given() -> None:
    assert capability().compute(inputs("5", "3")).trace == (
        FigureNeededForAmountLine(OUTPUT, FIGURE, D("3"), AMOUNT, D("5"), True),
    )
    assert capability().compute(inputs("0", None)).trace == (
        FigureNeededForAmountLine(OUTPUT, FIGURE, D("0"), AMOUNT, D("0"), False),
    )


def test_the_line_fields_are_in_this_order() -> None:
    assert [field.name for field in fields(FigureNeededForAmountLine)] == [
        "output",
        "figure_kind",
        "figure_value",
        "amount_kind",
        "amount_value",
        "given",
    ]


def test_trace_amount_is_the_figure_and_its_label_is_the_outputs() -> None:
    (line,) = capability().compute(inputs("5", "3")).trace

    assert isinstance(line, FigureNeededForAmountLine)
    assert line.amount == D("3")
    assert line.label == OUTPUT.label


# --- English trace ----------------------------------------------------------------------------


def test_the_english_sentences() -> None:
    renderer = EnglishTraceRenderer()

    assert renderer.render_all(capability().compute(inputs("5", "3")).trace) == (
        "Figure is given for claim (5.00), gives 3.00.",
    )
    assert renderer.render_all(capability().compute(inputs("0", None)).trace) == (
        "Claim (0.00) claims nothing, so figure is not needed, gives 0.00.",
    )
