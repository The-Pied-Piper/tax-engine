"""The `ca-nt/nt428_line_16_conditions` and `ca-nt/nt428_line_16_claim_allowed_minimum` datasets.

The territorial pair of Schedule 5 line 30400: the count is 0 when an amount is claimed on line 13
and on line 16, else 1, and a count below 1 is refused. Both years carry the same rule."""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.conditions import CONDITIONS
from tax_engine.domain.parameters.rounding import NO_ROUNDING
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


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_claim_allowed_minimum_is_1_and_does_not_round(year: int) -> None:
    data = SOURCE.get("ca-nt/nt428_line_16_claim_allowed_minimum", year, AMOUNT)

    assert data.values == Amount(Decimal(1))
    assert data.rounding == NO_ROUNDING
