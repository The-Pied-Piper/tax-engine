"""Unit tests for the GivenOrMaximum capability (`ca/given_or_maximum`).

A form line the filer fills in, which may not exceed a maximum, and which is that maximum when left
blank, such as Schedule 15 line 57. Its slots: two consumed slots `given` (may be blank) and
`maximum`, and one produced slot `output`.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

import tax_engine.jurisdictions.ca.trace_english  # noqa: F401  (registers the renderers)
from tax_engine.adapters.inbound.trace_english import EnglishTraceRenderer
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.blank import BLANK, COMPUTE
from tax_engine.domain.errors import BlankNotAllowedError, InputAboveBoundError
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.trace import AtMostLine
from tax_engine.jurisdictions.ca.capabilities.given_or_maximum import GivenOrMaximum
from tax_engine.jurisdictions.ca.trace import MaximumTakenLine
from tests.capabilities import bundled_capabilities

D = Decimal

GIVEN = AmountKind("ex/given")
MAXIMUM = AmountKind("ex/maximum")
OUTPUT = AmountKind("ex/claim")


def pair(given: str | None, maximum: str) -> tuple[Artifact[Any], ...]:
    """The inputs for `given` and `maximum`; None is a blank."""
    return (
        Artifact(GIVEN, BLANK if given is None else D(given)),
        Artifact(MAXIMUM, D(maximum)),
    )


def test_is_registered_as_ca_given_or_maximum() -> None:
    assert bundled_capabilities().get("ca/given_or_maximum") is GivenOrMaximum


def test_declares_its_slots() -> None:
    wired = GivenOrMaximum(GIVEN, MAXIMUM, OUTPUT)
    assert GivenOrMaximum.CONSUMES == {"given": Decimal, "maximum": Decimal}
    assert GivenOrMaximum.PRODUCES == {"output": Decimal}
    assert GivenOrMaximum.BLANK_ALLOWED == frozenset({"given"})
    assert wired.consumes == frozenset({GIVEN, MAXIMUM})
    assert wired.produces == frozenset({OUTPUT})


@pytest.mark.parametrize("given", ["0", "5000.00", "8000"])
def test_a_given_figure_at_most_the_maximum_is_the_output_unchanged(given: str) -> None:
    result = GivenOrMaximum(GIVEN, MAXIMUM, OUTPUT).compute(pair(given, "8000"))

    assert result.outputs == (Artifact(OUTPUT, D(given)),)
    assert result.trace == (AtMostLine(OUTPUT, GIVEN, D(given), MAXIMUM, D("8000")),)


def test_a_given_negative_zero_is_produced_as_zero() -> None:
    (output,) = GivenOrMaximum(GIVEN, MAXIMUM, OUTPUT).compute(pair("-0", "8000")).outputs

    assert output.value.is_signed() is False


def test_a_given_zero_above_a_negative_maximum_is_refused() -> None:
    with pytest.raises(InputAboveBoundError):
        GivenOrMaximum(GIVEN, MAXIMUM, OUTPUT).compute(pair("0", "-1"))


def test_a_given_figure_above_the_maximum_is_refused() -> None:
    with pytest.raises(InputAboveBoundError):
        GivenOrMaximum(GIVEN, MAXIMUM, OUTPUT).compute(pair("8000.01", "8000"))


def test_a_blank_figure_is_the_maximum() -> None:
    wired = GivenOrMaximum(GIVEN, MAXIMUM, OUTPUT).with_blank_rules({"given": COMPUTE})
    result = wired.run(pair(None, "8000.00"))

    assert result.outputs == (Artifact(OUTPUT, D("8000.00")),)
    assert result.trace == (MaximumTakenLine(OUTPUT, GIVEN, MAXIMUM, D("8000.00")),)
    assert EnglishTraceRenderer().render(result.trace[0]) == "Left blank, taken as 8000.00."


def test_a_blank_figure_without_the_compute_rule_is_refused() -> None:
    with pytest.raises(BlankNotAllowedError):
        GivenOrMaximum(GIVEN, MAXIMUM, OUTPUT).run(pair(None, "8000"))
