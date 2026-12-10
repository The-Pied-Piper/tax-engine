"""The `ca/t2222_days_in_year` dataset: the days of the tax year, the most T2222 line 1 days may be.

Form text: "Line 1: Enter the number of days you lived in a prescribed northern zone in 2025." Both
years have 365 days, a whole count measured in `core/days`.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT, Amount

SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(),
    tax_engine.registrations.parameter_parsers(),
    tax_engine.registrations.units(),
)


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_days_in_the_tax_year_are_365_days(year: int) -> None:
    data = SOURCE.get("ca/t2222_days_in_year", year, AMOUNT)

    assert data.values == Amount(Decimal("365"))
    assert data.unit is not None
    assert data.unit.identifier == "core/days"
