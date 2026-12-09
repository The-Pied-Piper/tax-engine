"""The 2026 `ca-bc/credit_rate` dataset, provisional until Form BC428 2026 appears.

From 2026 British Columbia's lowest personal income tax rate rises from 5.06% to 5.60%, announced on
17 February 2026 and printed in the July 2026 T4127 (the January edition still shows 5.06%). The
credit rate is that lowest rate; the dataset header says where it comes from. Rounding is half-up to
the cent like 2025.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rate import RATE, Rate
from tests.jurisdictions.ca_bc.support import (
    british_columbia_packages,
    british_columbia_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(
    british_columbia_packages().roots(), british_columbia_parameter_parsers()
)
FAMILY = "ca-bc/credit_rate"


def test_2025_credit_rate_is_unchanged() -> None:
    data = SOURCE.get(FAMILY, 2025, RATE)

    assert data.values == Rate(D("0.0506"))
