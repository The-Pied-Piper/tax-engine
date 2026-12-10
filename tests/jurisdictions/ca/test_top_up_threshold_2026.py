"""The 2026 `ca/top_up_threshold` dataset, Federal Worksheet (5000-D1) "Line 34990 - Top-up tax
credit" line 4: "8,319.38", claimed whole. Provisional: carried forward from the 2025 file.
"""

from __future__ import annotations

from decimal import Decimal

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(), tax_engine.registrations.parameter_parsers()
)


def test_2026_top_up_threshold_is_8319_38_claimed_whole() -> None:
    data = SOURCE.get("ca/top_up_threshold", 2026, CREDIT)

    assert data.values == Credit(amount=D("8319.38"))
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
