"""The 2025 `ca/donations_credit_rate_line_21` dataset,
Schedule 9 (5000-S9) line 21: "Amount E minus amount F Line G multiplied by 29% =".

The figure is a dollars-and-cents figure, so it rounds half-up to the cent, the project's choice,
as the form states no rounding rule.
"""

from __future__ import annotations

from decimal import Decimal

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(), tax_engine.registrations.parameter_parsers()
)


def test_2025_donations_credit_rate_line_21_is_0_29() -> None:
    data = SOURCE.get("ca/donations_credit_rate_line_21", 2025, RATE)

    assert data.values == Rate(D("0.29"))
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
