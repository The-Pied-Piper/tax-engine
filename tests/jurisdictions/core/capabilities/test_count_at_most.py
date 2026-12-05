"""Unit tests for the CountAtMost capability (`core/count_at_most`), with made-up kinds and values.

Its slots: two consumed single slots, `count` and `maximum` (both `int` kinds), one produced slot
`output` (an `int` kind), no parameter slots. The output is the count, unchanged, when it is at most
the maximum; a count above the maximum is an input error, `InputAboveBoundError`, naming both kinds
and their values, not capped. It records one `CountAtMostLine` holding the count and the maximum.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import fields
from types import MappingProxyType
from typing import Any, assert_type, cast

import pytest

from tax_engine.domain.artifact import Artifact
from tax_engine.domain.blank import BLANK, PASS_ON
from tax_engine.domain.errors import (
    BlankNotAllowedError,
    DomainError,
    InputAboveBoundError,
    InvalidCapabilityError,
    MissingArtifactError,
    ValidationError,
)
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.parameters.kind import ParameterKind
from tax_engine.domain.trace import CountAtMostLine
from tax_engine.domain.trace.blank import BlankPassedOnLine
from tax_engine.jurisdictions.core.capabilities.count_at_most import CountAtMost
from tests.capabilities import bundled_capabilities

DAYS = CountKind("ex/days_claimed")
LIMIT = CountKind("ex/days_limit")
ALLOWED = CountKind("ex/days_allowed")


def capability() -> CountAtMost:
    return CountAtMost(DAYS, LIMIT, ALLOWED)


def inputs(count: int, maximum: int) -> tuple[Artifact[Any], ...]:
    return (Artifact(DAYS, count), Artifact(LIMIT, maximum))


def compute(count: int, maximum: int) -> Artifact[Any]:
    (output,) = capability().compute(inputs(count, maximum)).outputs
    return output


def test_is_registered_as_core_count_at_most() -> None:
    assert bundled_capabilities().get("core/count_at_most") is CountAtMost


def test_declares_its_contract() -> None:
    assert capability().consumes == frozenset({DAYS, LIMIT})
    assert capability().produces == frozenset({ALLOWED})


def test_leaves_its_contract_to_the_base() -> None:
    assert "consumes" not in vars(CountAtMost)
    assert "produces" not in vars(CountAtMost)


def test_declares_its_slots() -> None:
    assert CountAtMost.PARAMETERS == {}
    assert CountAtMost.CONSUMES == {"count": int, "maximum": int}
    assert CountAtMost.PRODUCES == {"output": int}
    for slot in ("count", "maximum", "output"):
        assert not CountAtMost.is_list_slot(slot)


def test_its_slots_are_read_only() -> None:
    for slots in (CountAtMost.PARAMETERS, CountAtMost.CONSUMES, CountAtMost.PRODUCES):
        assert isinstance(slots, MappingProxyType)


def test_its_slots_are_typed_as_read_only_mappings() -> None:
    assert_type(CountAtMost.PARAMETERS, Mapping[str, ParameterKind[Any]])
    assert_type(CountAtMost.CONSUMES, Mapping[str, type])
    assert_type(CountAtMost.PRODUCES, Mapping[str, type])


def test_its_slots_cannot_be_changed() -> None:
    for slots in (CountAtMost.PARAMETERS, CountAtMost.CONSUMES, CountAtMost.PRODUCES):
        with pytest.raises(TypeError):
            cast(Any, slots)["extra"] = int


def test_is_built_from_its_slot_names_as_keywords() -> None:
    wired = CountAtMost(count=DAYS, maximum=LIMIT, output=ALLOWED)

    assert wired.compute(inputs(40, 100)).outputs == (Artifact(ALLOWED, 40),)


def test_takes_no_parameter_dataset() -> None:
    with pytest.raises(TypeError):
        CountAtMost(DAYS, LIMIT, ALLOWED, object())  # type: ignore[call-arg]


def test_rejects_one_kind_in_two_slots() -> None:
    with pytest.raises(InvalidCapabilityError, match="CountAtMost") as raised:
        CountAtMost(DAYS, DAYS, ALLOWED)

    assert "'count'" in str(raised.value)
    assert "'maximum'" in str(raised.value)


def test_rejects_a_list_of_kinds_for_its_count() -> None:
    with pytest.raises(InvalidCapabilityError, match="CountAtMost.*'count'"):
        CountAtMost((DAYS,), LIMIT, ALLOWED)  # type: ignore[arg-type]


def test_mypy_rejects_wiring_a_money_kind_for_a_count() -> None:
    money = AmountKind("ex/money")
    # An ArtifactKind[Decimal] is not an ArtifactKind[int]; the ignore fails under mypy
    # (warn_unused_ignores) if it is ever accepted. At run time, building it fails too.
    with pytest.raises(InvalidCapabilityError, match="CountAtMost.*'maximum'"):
        CountAtMost(DAYS, money, ALLOWED)  # type: ignore[arg-type]


def test_is_not_generic_over_artifacts() -> None:
    assert not getattr(CountAtMost, "__type_params__", ())
    assert not getattr(CountAtMost, "__parameters__", ())


# --- computing --------------------------------------------------------------------------------


@pytest.mark.parametrize(("count", "maximum"), [(40, 100), (100, 100), (0, 100), (0, 0)])
def test_a_count_at_most_the_maximum_is_produced_unchanged(count: int, maximum: int) -> None:
    output = compute(count, maximum)

    assert output == Artifact(ALLOWED, count)
    assert type(output.value) is int


def test_ignores_artifacts_it_does_not_consume() -> None:
    other = Artifact(CountKind("ex/other"), 9)

    assert capability().compute((other, *inputs(3, 5))).outputs == (Artifact(ALLOWED, 3),)


def test_a_missing_count_is_a_missing_artifact() -> None:
    with pytest.raises(MissingArtifactError, match="days_claimed"):
        capability().compute((Artifact(LIMIT, 1),))


def test_a_missing_maximum_is_a_missing_artifact() -> None:
    with pytest.raises(MissingArtifactError, match="days_limit"):
        capability().compute((Artifact(DAYS, 1),))


# --- a count above the maximum ----------------------------------------------------------------


def test_a_count_above_the_maximum_is_an_input_above_bound_error() -> None:
    with pytest.raises(InputAboveBoundError):
        compute(300, 100)


def test_the_error_names_both_kinds_and_their_values() -> None:
    with pytest.raises(InputAboveBoundError) as raised:
        compute(300, 100)

    assert str(raised.value) == "ex/days_claimed 300 is above ex/days_limit 100"


def test_a_count_one_above_the_maximum_is_refused_not_capped() -> None:
    with pytest.raises(InputAboveBoundError):
        compute(101, 100)


def test_a_positive_count_above_a_zero_maximum_is_refused() -> None:
    with pytest.raises(InputAboveBoundError, match=r"ex/days_claimed 1 .*ex/days_limit 0"):
        compute(1, 0)


# --- trace ------------------------------------------------------------------------------------


def test_traces_one_count_at_most_line() -> None:
    assert capability().compute(inputs(40, 100)).trace == (
        CountAtMostLine(output=ALLOWED, count_kind=DAYS, count=40, maximum_kind=LIMIT, maximum=100),
    )


def test_trace_amount_is_the_count() -> None:
    result = capability().compute(inputs(40, 100))

    (output,) = result.outputs
    assert [line.amount for line in result.trace] == [output.value]


def test_trace_holds_no_text() -> None:
    for line in capability().compute(inputs(40, 100)).trace:
        assert not any(isinstance(getattr(line, f.name), str) for f in fields(line))


# --- error hierarchy ----------------------------------------------------------------------------


def test_an_input_above_bound_error_is_a_validation_and_domain_error_not_a_wiring_error() -> None:
    assert issubclass(InputAboveBoundError, DomainError)
    assert issubclass(InputAboveBoundError, ValidationError)
    assert not issubclass(InputAboveBoundError, InvalidCapabilityError)


# --- a blank count ------------------------------------------------------------------------------


def blank_inputs(maximum: int) -> tuple[Artifact[Any], ...]:
    return (Artifact(DAYS, BLANK), Artifact(LIMIT, maximum))


def test_declares_that_only_the_count_may_be_blank() -> None:
    assert CountAtMost.BLANK_ALLOWED == frozenset({"count"})


def test_without_rules_a_blank_count_is_refused_naming_the_slot() -> None:
    with pytest.raises(BlankNotAllowedError, match="'count'"):
        capability().run(blank_inputs(100))


def test_pass_on_blanks_the_output_for_a_blank_count() -> None:
    result = capability().with_blank_rules({"count": PASS_ON}).run(blank_inputs(100))

    assert result.outputs == (Artifact(ALLOWED, BLANK),)
    assert result.trace == (BlankPassedOnLine(ALLOWED, (DAYS,)),)


def test_a_filled_count_above_the_maximum_is_still_refused_when_pass_on_is_declared() -> None:
    with pytest.raises(InputAboveBoundError):
        capability().with_blank_rules({"count": PASS_ON}).run(inputs(101, 100))


def test_a_rule_for_the_maximum_is_refused() -> None:
    with pytest.raises(InvalidCapabilityError, match="'maximum'"):
        capability().with_blank_rules({"maximum": PASS_ON})
