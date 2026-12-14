"""Unit tests for the AmountNeedingAFigure capability (`ca-on/amount_needing_a_figure`), with
made-up kinds.

Its slots: consumed `amount`, `first` and `second`, produced `output`. The output is `amount`
unchanged. `first` and `second` may be blank (`BLANK_ALLOWED`; the manifest gives them the rule
`compute`). An amount above 0 with both blank is refused, naming both; an amount of 0 needs neither.
It records one `AmountNeedingAFigureLine` naming the figures that were given.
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
from tax_engine.domain.errors import BlankNotAllowedError, MissingArtifactError
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_on.capabilities.amount_needing_a_figure import (
    AmountNeedingAFigure,
)
from tax_engine.jurisdictions.ca_on.trace import AmountNeedingAFigureLine
from tests.capabilities import bundled_capabilities

D = Decimal

AMOUNT = AmountKind("ex/claim", non_negative=True)
FIRST = AmountKind("ex/first_figure", non_negative=True)
SECOND = AmountKind("ex/second_figure", non_negative=True)
OUTPUT = AmountKind("ex/checked_claim", non_negative=True)


def capability() -> AmountNeedingAFigure:
    return AmountNeedingAFigure(AMOUNT, FIRST, SECOND, OUTPUT).with_blank_rules(
        {"first": COMPUTE, "second": COMPUTE}
    )


def inputs(amount: str, first: str | None, second: str | None) -> tuple[Artifact[Any], ...]:
    return (
        Artifact(AMOUNT, D(amount)),
        Artifact(FIRST, BLANK if first is None else D(first)),
        Artifact(SECOND, BLANK if second is None else D(second)),
    )


def test_is_registered_as_ca_on_amount_needing_a_figure() -> None:
    assert bundled_capabilities().get("ca-on/amount_needing_a_figure") is AmountNeedingAFigure


def test_declares_its_contract() -> None:
    assert AmountNeedingAFigure.CONSUMES == {
        "amount": Decimal,
        "first": Decimal,
        "second": Decimal,
    }
    assert AmountNeedingAFigure.PRODUCES == {"output": Decimal}
    assert AmountNeedingAFigure.BLANK_ALLOWED == frozenset({"first", "second"})


@pytest.mark.parametrize(
    ("first", "second"),
    [("0", "0"), ("40000", None), (None, "3000"), ("40000", "3000")],
)
def test_an_amount_is_passed_on_unchanged_when_a_figure_is_given(
    first: str | None, second: str | None
) -> None:
    result = capability().run(inputs("4735.50", first, second))

    assert result.outputs == (Artifact(OUTPUT, D("4735.50")),)


def test_an_amount_of_zero_needs_no_figure() -> None:
    result = capability().run(inputs("0", None, None))

    assert result.outputs == (Artifact(OUTPUT, D("0")),)


def test_an_amount_above_zero_with_both_figures_blank_is_refused_naming_them() -> None:
    with pytest.raises(BlankNotAllowedError, match="first_figure.*second_figure"):
        capability().run(inputs("0.01", None, None))


def test_a_blank_figure_without_a_manifest_rule_is_refused() -> None:
    wired = AmountNeedingAFigure(AMOUNT, FIRST, SECOND, OUTPUT)

    with pytest.raises(BlankNotAllowedError, match="first_figure"):
        wired.run(inputs("0", None, "1"))


def test_a_blank_amount_is_refused() -> None:
    with pytest.raises(BlankNotAllowedError, match="claim"):
        capability().run((Artifact(AMOUNT, BLANK), *inputs("0", "1", "1")[1:]))


def test_a_missing_figure_is_a_missing_artifact() -> None:
    with pytest.raises(MissingArtifactError, match="second_figure"):
        capability().run(inputs("1", "1", "1")[:2])


def test_traces_the_figures_that_were_given_in_slot_order() -> None:
    (line,) = capability().run(inputs("5", None, "3")).trace

    assert line == AmountNeedingAFigureLine(OUTPUT, AMOUNT, D("5"), (SECOND,))


def test_traces_no_figure_for_an_amount_of_zero() -> None:
    (line,) = capability().run(inputs("0", None, None)).trace

    assert isinstance(line, AmountNeedingAFigureLine)
    assert line.given == ()
    assert line.amount == D("0")
    assert line.label == OUTPUT.label


def test_the_line_fields_are_in_this_order() -> None:
    assert [field.name for field in fields(AmountNeedingAFigureLine)] == [
        "output",
        "amount_kind",
        "amount_value",
        "given",
    ]


def test_the_english_sentences() -> None:
    renderer = EnglishTraceRenderer()

    assert renderer.render_all(capability().run(inputs("5", "1", "3")).trace) == (
        "Claim (5.00) is claimed with first figure and second figure given, gives 5.00.",
    )
    assert renderer.render_all(capability().run(inputs("0", None, None)).trace) == (
        "Claim (0.00) claims nothing, so no figure is needed, gives 0.00.",
    )
