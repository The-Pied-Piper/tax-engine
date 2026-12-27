"""The 2026 `ca-nt/nt428_line_16_claim_allowed_minimum` dataset: the 2025 figure, carried forward.

Provisional until the 2026 form is published; the dataset header says so."""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT, Amount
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


def test_2026_minimum_is_1() -> None:
    assert SOURCE.get(FAMILY, 2026, AMOUNT).values == Amount(Decimal(1))
