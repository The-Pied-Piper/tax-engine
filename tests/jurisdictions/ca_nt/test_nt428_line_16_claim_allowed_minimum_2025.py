"""The 2025 `ca-nt/nt428_line_16_claim_allowed_minimum` dataset, Form NT428 (5012-C) line 16.

The count of whether line 16 may be claimed beside line 13 is 1 or 0; 0 is below the printed one and
is refused, not capped. A count, so nothing is rounded."""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT, Amount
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
FAMILY = "ca-nt/nt428_line_16_claim_allowed_minimum"


def test_the_minimum_is_1_and_does_not_round() -> None:
    data = SOURCE.get(FAMILY, 2025, AMOUNT)

    assert data.values == Amount(Decimal(1))
    assert data.rounding == NO_ROUNDING
    assert data.sources == (
        "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5012-pc/5012-pc-25e.txt",
        "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5000-s5/5000-s5-25e.txt",
    )
