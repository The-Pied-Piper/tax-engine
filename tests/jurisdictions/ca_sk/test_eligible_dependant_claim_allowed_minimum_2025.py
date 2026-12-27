"""The 2025 `ca-sk/eligible_dependant_claim_allowed_minimum` dataset: the printed count of 1."""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tests.jurisdictions.ca_sk.support import (
    saskatchewan_packages,
    saskatchewan_parameter_parsers,
)

SOURCE = YamlParameterSource(saskatchewan_packages().roots(), saskatchewan_parameter_parsers())
FAMILY = "ca-sk/eligible_dependant_claim_allowed_minimum"


def test_2025_minimum_is_1() -> None:
    assert SOURCE.get(FAMILY, 2025, AMOUNT).values == Amount(Decimal(1))
