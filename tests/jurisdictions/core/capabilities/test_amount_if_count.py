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

from collections.abc import Mapping
from dataclasses import fields
from decimal import Decimal
from types import MappingProxyType
from typing import Any, assert_type, cast

import pytest

from tax_engine.adapters.inbound.trace_english import EnglishTraceRenderer
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.blank import BLANK, COMPUTE, PASS_ON
from tax_engine.domain.errors import (
    BlankNotAllowedError,
    InvalidCapabilityError,
    MissingArtifactError,
)
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.parameters.kind import ParameterKind
from tax_engine.domain.trace import AmountIfCountLine, AmountLeftBlankLine, BlankPassedOnLine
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


def test_leaves_its_contract_to_the_base() -> None:
    assert "consumes" not in vars(AmountIfCount)
    assert "produces" not in vars(AmountIfCount)


def test_declares_its_slots() -> None:
    assert AmountIfCount.PARAMETERS == {}
    assert AmountIfCount.CONSUMES == {"amount": Decimal, "count": int}
    assert AmountIfCount.PRODUCES == {"output": Decimal}
    assert AmountIfCount.MAY_BE_BLANK == frozenset({"output"})
    assert capability().consumes == frozenset({FIGURE, PARTNERS})
    assert capability().produces == frozenset({KEPT})


def test_its_slots_are_read_only() -> None:
    for slots in (AmountIfCount.PARAMETERS, AmountIfCount.CONSUMES, AmountIfCount.PRODUCES):
        assert isinstance(slots, MappingProxyType)
        with pytest.raises(TypeError):
            cast(Any, slots)["extra"] = Decimal


def test_its_slots_are_typed_as_read_only_mappings() -> None:
    assert_type(AmountIfCount.PARAMETERS, Mapping[str, ParameterKind[Any]])
    assert_type(AmountIfCount.CONSUMES, Mapping[str, type])
    assert_type(AmountIfCount.PRODUCES, Mapping[str, type])


def test_is_built_from_its_slot_names_as_keywords() -> None:
    wired = AmountIfCount(amount=FIGURE, count=PARTNERS, output=KEPT)

    assert wired.compute(inputs(1)).outputs == (Artifact(KEPT, D("30000.50")),)


def test_takes_no_parameter_dataset() -> None:
    with pytest.raises(TypeError):
        AmountIfCount(FIGURE, PARTNERS, KEPT, object())  # type: ignore[call-arg]


def test_is_not_generic_over_artifacts() -> None:
    assert not getattr(AmountIfCount, "__type_params__", ())
    assert not getattr(AmountIfCount, "__parameters__", ())


def test_rejects_one_kind_as_both_amount_and_output() -> None:
    with pytest.raises(InvalidCapabilityError, match="AmountIfCount") as raised:
        AmountIfCount(FIGURE, PARTNERS, FIGURE)

    assert "'amount'" in str(raised.value)
    assert "'output'" in str(raised.value)


def test_rejects_a_list_of_kinds_for_its_count() -> None:
    with pytest.raises(InvalidCapabilityError, match="AmountIfCount.*'count'"):
        AmountIfCount(FIGURE, (PARTNERS,), KEPT)  # type: ignore[arg-type]


def test_mypy_rejects_wiring_a_money_kind_for_its_count() -> None:
    money = AmountKind("ex/money_count")
    # An ArtifactKind[Decimal] is not an ArtifactKind[int]; the ignore fails under mypy
    # (warn_unused_ignores) if it is ever accepted. At run time, building it fails too.
    with pytest.raises(InvalidCapabilityError, match="AmountIfCount.*'count'"):
        AmountIfCount(FIGURE, money, KEPT)  # type: ignore[arg-type]


# --- computing --------------------------------------------------------------------------------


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


def test_trace_holds_no_text() -> None:
    for given in (inputs(1), inputs(0)):
        for line in capability().compute(given).trace:
            assert not any(isinstance(getattr(line, f.name), str) for f in fields(line))


# --- a blank in either slot ---------------------------------------------------------------------


def test_declares_that_either_slot_may_be_blank() -> None:
    assert AmountIfCount.BLANK_ALLOWED == frozenset({"amount", "count"})


def test_without_rules_a_blank_amount_is_refused_naming_the_line_and_slot() -> None:
    with pytest.raises(BlankNotAllowedError, match="'partner_figure'.*'amount'"):
        capability().run((Artifact(FIGURE, BLANK), Artifact(PARTNERS, 1)))


def test_without_rules_a_blank_count_is_refused_naming_the_line_and_slot() -> None:
    with pytest.raises(BlankNotAllowedError, match="'partner_count'.*'count'"):
        capability().run((Artifact(FIGURE, D("1")), Artifact(PARTNERS, BLANK)))


def test_pass_on_for_a_blank_amount_blanks_the_output_for_any_count() -> None:
    passing = capability().with_blank_rules({"amount": PASS_ON})

    for count in (0, 1):
        result = passing.run((Artifact(FIGURE, BLANK), Artifact(PARTNERS, count)))
        assert result.outputs == (Artifact(KEPT, BLANK),)
        assert isinstance(result.trace[0], BlankPassedOnLine)


def test_under_a_compute_rule_a_blank_amount_is_refused_for_a_count_other_than_zero() -> None:
    computing = capability().with_blank_rules({"amount": COMPUTE})

    for count in (1, 2):
        with pytest.raises(BlankNotAllowedError, match="'partner_figure' was left blank"):
            computing.run((Artifact(FIGURE, BLANK), Artifact(PARTNERS, count)))


def test_under_a_compute_rule_a_blank_amount_with_a_count_of_zero_is_left_blank() -> None:
    computing = capability().with_blank_rules({"amount": COMPUTE})

    result = computing.run((Artifact(FIGURE, BLANK), Artifact(PARTNERS, 0)))

    assert result.outputs == (Artifact(KEPT, BLANK),)
    assert result.trace == (BlankPassedOnLine(KEPT, (FIGURE,)),)


def test_under_a_compute_rule_a_given_amount_is_kept_as_without_a_rule() -> None:
    computing = capability().with_blank_rules({"amount": COMPUTE})

    assert computing.run(inputs(1, "0")).outputs == (Artifact(KEPT, D("0")),)
