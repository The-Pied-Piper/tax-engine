"""The 2026 `ca-bc/dividend_tax_credit_worksheet_rate_line_1` dataset, carried forward from 2025.

Worksheet 5010-D (2025) line 1: "... multiplied by 1.96% =". Provisional: the 2026 form is not
published, so the 2025 printed figure, rounding and source are carried forward and the file says so.
"""

from __future__ import annotations

from decimal import Decimal

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(),
    tax_engine.registrations.parameter_parsers(),
    tax_engine.registrations.units(),
)
FAMILY = "ca-bc/dividend_tax_credit_worksheet_rate_line_1"


def test_2026_rate_is_carried_forward_unchanged_from_2025() -> None:
    carried = SOURCE.get(FAMILY, 2026, RATE)
    original = SOURCE.get(FAMILY, 2025, RATE)

    assert carried.values == Rate(D("0.0196"))
    assert carried.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
    assert carried.values == original.values
