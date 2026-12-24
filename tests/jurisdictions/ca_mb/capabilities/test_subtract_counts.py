"""Unit tests for the SubtractCounts capability (`ca-mb/subtract_counts`), with made-up kinds.

The dependants the guide bars taken off a count (MB479 lines 14 to 16). Its slots: two consumed
`int` slots, `count` and `less`, and one produced slot `output`, no parameters. The output is
`count - less`; a `less` above the `count` is refused, not floored. One `SubtractedCountsLine`
records it. Either consumed slot may be blank, as the manifest's rules decide.
"""

from __future__ import annotations

from dataclasses import fields
from types import MappingProxyType
from typing import Any

import pytest

import tax_engine.jurisdictions.ca_mb.trace_english  # noqa: F401  (registers the renderers)
from tax_engine.adapters.inbound.trace_english import EnglishTraceRenderer
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.blank import BLANK, PASS_ON
from tax_engine.domain.errors import (
    BlankNotAllowedError,
    InputAboveBoundError,
    InvalidCapabilityError,
    MissingArtifactError,
)
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.jurisdictions.ca_mb.capabilities.subtract_counts import SubtractCounts
from tax_engine.jurisdictions.ca_mb.trace import SubtractedCountsLine
from tests.capabilities import bundled_capabilities

CLAIMED = CountKind("ex/claimed")
BARRED = CountKind("ex/barred")
ALLOWED = CountKind("ex/allowed")


def capability() -> SubtractCounts:
    return SubtractCounts(CLAIMED, BARRED, ALLOWED)


def test_is_registered_as_ca_mb_subtract_counts() -> None:
    assert bundled_capabilities().get("ca-mb/subtract_counts") is SubtractCounts


def test_declares_its_slots() -> None:
    assert SubtractCounts.CONSUMES == {"count": int, "less": int}
    assert SubtractCounts.PRODUCES == {"output": int}
    assert SubtractCounts.BLANK_ALLOWED == frozenset({"count", "less"})
    assert capability().consumes == frozenset({CLAIMED, BARRED})
    assert capability().produces == frozenset({ALLOWED})
    assert "consumes" not in vars(SubtractCounts)
    assert isinstance(SubtractCounts.CONSUMES, MappingProxyType)


@pytest.mark.parametrize(("claimed", "barred", "expected"), [(3, 1, 2), (3, 0, 3), (3, 3, 0)])
def test_the_output_is_the_difference(claimed: int, barred: int, expected: int) -> None:
    result = capability().compute((Artifact(CLAIMED, claimed), Artifact(BARRED, barred)))

    assert result.outputs == (Artifact(ALLOWED, expected),)


def test_a_less_above_the_count_is_refused_not_floored() -> None:
    with pytest.raises(InputAboveBoundError, match="ex/barred 5 is above ex/claimed 2"):
        capability().compute((Artifact(CLAIMED, 2), Artifact(BARRED, 5)))


def test_records_one_trace_line_that_reads_in_english() -> None:
    result = capability().compute((Artifact(CLAIMED, 5), Artifact(BARRED, 2)))

    assert result.trace == (SubtractedCountsLine(ALLOWED, CLAIMED, 5, BARRED, 2, 3),)
    (line,) = result.trace
    assert line.amount == 3
    assert not any(isinstance(getattr(line, f.name), str) for f in fields(line))
    (text,) = EnglishTraceRenderer().render_all(result.trace)
    assert " less " in text


def test_a_missing_count_is_a_missing_artifact() -> None:
    with pytest.raises(MissingArtifactError, match="barred"):
        capability().compute((Artifact(CLAIMED, 3),))


def test_a_blank_count_is_refused_without_a_rule_and_filled_by_one() -> None:
    given: tuple[Artifact[Any], ...] = (Artifact(CLAIMED, 3), Artifact(BARRED, BLANK))

    with pytest.raises(BlankNotAllowedError, match="'barred'.*'less'"):
        capability().run(given)
    assert capability().with_blank_rules({"less": 0}).run(given).outputs == (Artifact(ALLOWED, 3),)
    assert capability().with_blank_rules({"less": PASS_ON}).run(given).outputs == (
        Artifact(ALLOWED, BLANK),
    )


def test_rejects_a_count_of_another_value_type() -> None:
    with pytest.raises(InvalidCapabilityError, match="SubtractCounts.*'count'"):
        SubtractCounts(AmountKind("ex/amount"), BARRED, ALLOWED)  # type: ignore[arg-type]
