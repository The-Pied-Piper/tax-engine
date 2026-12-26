"""The 2026 `ca-nt/nt428_line_16_conditions` dataset: the 2025 rule, carried forward unchanged.

Provisional until the 2026 form is published; the dataset header says so."""

from __future__ import annotations

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.conditions import CONDITIONS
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
FAMILY = "ca-nt/nt428_line_16_conditions"


def test_2026_is_the_2025_rule() -> None:
    assert (
        SOURCE.get(FAMILY, 2026, CONDITIONS).values == SOURCE.get(FAMILY, 2025, CONDITIONS).values
    )
