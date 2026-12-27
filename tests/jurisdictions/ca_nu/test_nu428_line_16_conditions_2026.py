"""The 2026 `ca-nu/nu428_line_16_conditions` dataset: the 2025 rule, carried forward unchanged.

Provisional until the 2026 form is published; the dataset header says so."""

from __future__ import annotations

from tax_engine.domain.parameters.conditions import CONDITIONS
from tests.jurisdictions.ca_nu.nu428_support import parameter_source

FAMILY = "ca-nu/nu428_line_16_conditions"


def test_2026_is_the_2025_rule() -> None:
    source = parameter_source()

    assert (
        source.get(FAMILY, 2026, CONDITIONS).values == source.get(FAMILY, 2025, CONDITIONS).values
    )
