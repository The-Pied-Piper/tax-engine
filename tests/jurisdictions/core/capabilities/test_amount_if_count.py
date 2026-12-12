"""Unit tests for the AmountIfCount capability (`core/amount_if_count`), with made-up kinds.

Its slots: two consumed single slots, `amount` (a `Decimal` artifact) and `count` (an `int`
artifact), one produced slot `output`, no parameter slots. The output is `amount`, unchanged with
its scale, for a count other than 0, and a blank for a count of 0 (a blank is no claim, which an
amount of 0 is not); it has no dataset, so it never rounds. It records one `AmountIfCountLine` for
a count other than 0 and one `AmountLeftBlankLine` for a count of 0.

Either consumed slot may be blank (`BLANK_ALLOWED`); the rules the manifest gives decide what a
blank does there.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine.adapters.inbound.trace_english import EnglishTraceRenderer
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.blank import BLANK
from tax_engine.domain.errors import InvalidCapabilityError, MissingArtifactError
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.trace import AmountIfCountLine, AmountLeftBlankLine
from tax_engine.jurisdictions.core.capabilities.amount_if_count import AmountIfCount
from tests.capabilities import bundled_capabilities

D = Decimal

PARTNERS = CountKind("ex/partner_count")
FIGURE = AmountKind("ex/partner_figure")
KEPT = AmountKind("ex/partner_figure_kept")


def capability() -> AmountIfCount:
    """By default the made-up partner figure, kept when the made-up partner count is not 0."""
    return AmountIfCount(FIGURE, PARTNERS, KEPT)


def inputs(count: int, amount: str = "30000.50") -> tuple[Artifact[Any], ...]:
    return (Artifact(PARTNERS, count), Artifact(FIGURE, D(amount)))


def test_is_registered_as_core_amount_if_count() -> None:
    assert bundled_capabilities().get("core/amount_if_count") is AmountIfCount


def test_declares_its_slots() -> None:
    assert AmountIfCount.PARAMETERS == {}
    assert AmountIfCount.CONSUMES == {"amount": Decimal, "count": int}
    assert AmountIfCount.PRODUCES == {"output": Decimal}
    assert AmountIfCount.MAY_BE_BLANK == frozenset({"output"})
    assert capability().consumes == frozenset({FIGURE, PARTNERS})
    assert capability().produces == frozenset({KEPT})


def test_rejects_one_kind_as_both_amount_and_output() -> None:
    with pytest.raises(InvalidCapabilityError, match="AmountIfCount") as raised:
        AmountIfCount(FIGURE, PARTNERS, FIGURE)

    assert "'amount'" in str(raised.value)
    assert "'output'" in str(raised.value)


def test_rejects_a_list_of_kinds_for_its_count() -> None:
    with pytest.raises(InvalidCapabilityError, match="AmountIfCount.*'count'"):
        AmountIfCount(FIGURE, (PARTNERS,), KEPT)  # type: ignore[arg-type]


def test_a_count_of_one_keeps_the_amount_with_its_scale() -> None:
    (output,) = capability().compute(inputs(1)).outputs

    assert output == Artifact(KEPT, D("30000.50"))
    assert str(output.value) == "30000.50"


def test_a_count_of_two_keeps_the_amount_unchanged() -> None:
    (output,) = capability().compute(inputs(2, "-500")).outputs

    assert output == Artifact(KEPT, D("-500"))


def test_a_count_of_zero_leaves_the_output_blank_not_zero() -> None:
    (output,) = capability().compute(inputs(0)).outputs

    assert output.kind is KEPT
    assert output.is_blank
    assert output != Artifact(KEPT, D("0"))


def test_a_count_of_zero_of_a_zero_amount_is_still_blank() -> None:
    (output,) = capability().compute(inputs(0, "0")).outputs

    assert output == Artifact(KEPT, BLANK)


def test_the_order_of_the_inputs_does_not_matter() -> None:
    (output,) = capability().compute(tuple(reversed(inputs(1)))).outputs

    assert output == Artifact(KEPT, D("30000.50"))


def test_a_missing_count_is_a_missing_artifact() -> None:
    with pytest.raises(MissingArtifactError):
        capability().compute((Artifact(FIGURE, D("1")),))


def test_traces_one_amount_if_count_line_for_a_count_other_than_zero() -> None:
    result = capability().compute(inputs(1))

    assert result.trace == (
        AmountIfCountLine(
            output=KEPT,
            amount_kind=FIGURE,
            amount_value=D("30000.50"),
            count_kind=PARTNERS,
            count=1,
        ),
    )
    assert result.trace[0].amount == D("30000.50")
    assert result.trace[0].label == KEPT.label


def test_traces_one_amount_left_blank_line_for_a_count_of_zero() -> None:
    result = capability().compute(inputs(0))

    assert result.trace == (
        AmountLeftBlankLine(
            output=KEPT, amount_kind=FIGURE, amount_value=D("30000.50"), count_kind=PARTNERS
        ),
    )
    assert result.trace[0].amount == D("0")


def test_renders_both_lines_in_english() -> None:
    renderer = EnglishTraceRenderer()
    kept = capability().compute(inputs(1)).trace[0]
    dropped = capability().compute(inputs(0)).trace[0]

    assert renderer.render(kept) == (
        "Partner count (1) is not 0, so partner figure (30000.50) gives 30000.50."
    )
    assert renderer.render(dropped) == (
        "Partner count (0) is 0, so partner figure (30000.50) does not apply and the result is "
        "left blank."
    )
