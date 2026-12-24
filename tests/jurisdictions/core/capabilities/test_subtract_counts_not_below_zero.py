"""Unit tests for the SubtractCountsNotBelowZero capability (`core/subtract_counts_not_below_zero`).

The counts version of `core/subtract_not_below_zero`, with made-up kinds. Its slots: two consumed
`int` slots, `count` and `less`, and one produced slot `output`, no parameters. The output is
`max(count - less, 0)`; one `SubtractedCountsNotBelowZeroLine` records it. Either consumed slot may
be blank, as the manifest's rules decide.
"""

from __future__ import annotations

from dataclasses import fields
from typing import Any

import pytest

from tax_engine.adapters.inbound.trace_english import EnglishTraceRenderer
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.blank import BLANK, PASS_ON
from tax_engine.domain.errors import BlankNotAllowedError, InvalidCapabilityError
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.trace import SubtractedCountsNotBelowZeroLine
from tax_engine.jurisdictions.core.capabilities.subtract_counts_not_below_zero import (
    SubtractCountsNotBelowZero,
)
from tests.capabilities import bundled_capabilities

CLAIMED = CountKind("ex/claimed")
BARRED = CountKind("ex/barred")
ALLOWED = CountKind("ex/allowed")


def capability() -> SubtractCountsNotBelowZero:
    return SubtractCountsNotBelowZero(CLAIMED, BARRED, ALLOWED)


def test_is_registered_as_core_subtract_counts_not_below_zero() -> None:
    assert (
        bundled_capabilities().get("core/subtract_counts_not_below_zero")
        is SubtractCountsNotBelowZero
    )


def test_declares_its_slots() -> None:
    assert SubtractCountsNotBelowZero.CONSUMES == {"count": int, "less": int}
    assert SubtractCountsNotBelowZero.PRODUCES == {"output": int}
    assert SubtractCountsNotBelowZero.BLANK_ALLOWED == frozenset({"count", "less"})
    assert capability().consumes == frozenset({CLAIMED, BARRED})
    assert capability().produces == frozenset({ALLOWED})


@pytest.mark.parametrize(
    ("claimed", "barred", "expected"), [(3, 1, 2), (3, 0, 3), (3, 3, 0), (2, 5, 0), (0, 0, 0)]
)
def test_the_output_is_the_difference_floored_at_zero(
    claimed: int, barred: int, expected: int
) -> None:
    result = capability().compute((Artifact(CLAIMED, claimed), Artifact(BARRED, barred)))

    assert result.outputs == (Artifact(ALLOWED, expected),)


def test_records_one_trace_line_that_reads_in_english() -> None:
    result = capability().compute((Artifact(CLAIMED, 2), Artifact(BARRED, 5)))

    assert result.trace == (SubtractedCountsNotBelowZeroLine(ALLOWED, CLAIMED, 2, BARRED, 5, 0),)
    (line,) = result.trace
    assert line.amount == 0
    assert not any(isinstance(getattr(line, f.name), str) for f in fields(line))
    (text,) = EnglishTraceRenderer().render_all(result.trace)
    assert "not below 0" in text


def test_a_blank_count_is_refused_without_a_rule_and_filled_by_one() -> None:
    given: tuple[Artifact[Any], ...] = (Artifact(CLAIMED, 3), Artifact(BARRED, BLANK))

    with pytest.raises(BlankNotAllowedError, match="'barred'.*'less'"):
        capability().run(given)
    assert capability().with_blank_rules({"less": 0}).run(given).outputs == (Artifact(ALLOWED, 3),)
    assert capability().with_blank_rules({"less": PASS_ON}).run(given).outputs == (
        Artifact(ALLOWED, BLANK),
    )


def test_rejects_a_count_of_another_value_type() -> None:
    with pytest.raises(InvalidCapabilityError, match="SubtractCountsNotBelowZero.*'count'"):
        SubtractCountsNotBelowZero(AmountKind("ex/amount"), BARRED, ALLOWED)  # type: ignore[arg-type]
