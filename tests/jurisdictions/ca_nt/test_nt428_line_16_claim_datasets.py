"""The `ca-nt/nt428_line_16_conditions` and `ca-nt/nt428_line_16_claim_allowed_minimum` datasets.

The territorial pair of Schedule 5 line 30400: the count is 0 when an amount is claimed on line 13
and on line 16, else 1, and a count below 1 is refused. Both years carry the same rule."""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.conditions import CONDITIONS
from tax_engine.domain.parameters.rounding import NO_ROUNDING
from tax_engine.jurisdictions.ca.capabilities.count_by_conditions import CountByConditions
from tests.jurisdictions.ca_nt.support import (
    northwest_territories_packages,
    northwest_territories_parameter_parsers,
    northwest_territories_units,
)

SOURCE = YamlParameterSource(
    northwest_territories_packages().roots(),
    northwest_territories_parameter_parsers(),
    northwest_territories_units(),
)


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_count_is_0_when_line_13_and_line_16_are_both_claimed(year: int) -> None:
    values = SOURCE.get("ca-nt/nt428_line_16_conditions", year, CONDITIONS).values

    assert values.count_when_none_applies == 1
    assert values.amount_positions_read == frozenset({1, 2})
    assert values.count_positions_read == frozenset()


# Made up for this test and not registered.
LINE_13 = AmountKind("ex/line_13")
LINE_16 = AmountKind("ex/line_16")
RESULT = CountKind("ex/claim_allowed")


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize(
    ("line_13", "line_16", "count"),
    [("0", "0", 1), ("842", "0", 1), ("0", "842", 1), ("842", "842", 0)],
)
def test_the_count_reads_the_two_amounts(year: int, line_13: str, line_16: str, count: int) -> None:
    capability = CountByConditions(
        SOURCE.get("ca-nt/nt428_line_16_conditions", year, CONDITIONS),
        (),
        (LINE_13, LINE_16),
        RESULT,
    )

    (output,) = capability.compute(
        (Artifact(LINE_13, Decimal(line_13)), Artifact(LINE_16, Decimal(line_16)))
    ).outputs

    assert output.value == count


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_claim_allowed_minimum_is_1_and_does_not_round(year: int) -> None:
    data = SOURCE.get("ca-nt/nt428_line_16_claim_allowed_minimum", year, AMOUNT)

    assert data.values == Amount(Decimal(1))
    assert data.rounding == NO_ROUNDING
