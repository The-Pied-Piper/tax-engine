"""The 2026 `ca-nt/cost_of_living_credit_brackets` dataset, provisional.

Pins the 2026 figures, rounding, sources, tax year and the two header comment lines of the file:
carried forward unchanged from the 2025 Form NT479 text until CRA publishes the 2026 form.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.brackets import BRACKETS
from tax_engine.domain.parameters.rounding import NO_ROUNDING
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_nt.support import (
    northwest_territories_packages,
    northwest_territories_parameter_parsers,
    northwest_territories_units,
)

D = Decimal
SOURCE = YamlParameterSource(
    northwest_territories_packages().roots(),
    northwest_territories_parameter_parsers(),
    northwest_territories_units(),
)
FAMILY = "ca-nt/cost_of_living_credit_brackets"
SOURCES = ("https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5012-tc/5012-tc-25e.txt",)
COLUMNS = [
    (D("0.00"), D("0.026"), D("0.00")),
    (D("12000.00"), D("0.0125"), D("312.00")),
    (D("48000.00"), D("0.01"), D("762.00")),
]


def test_2026_brackets_are_the_2025_columns_carried_forward() -> None:
    data = SOURCE.get(FAMILY, 2026, BRACKETS)

    assert [(b.lower, b.rate, b.tax_at_start) for b in data.values.brackets] == COLUMNS
    assert data.values.up_to is None
    assert data.tax_year == 2026


def test_2026_brackets_rounding_and_sources() -> None:
    data = SOURCE.get(FAMILY, 2026, BRACKETS)

    assert data.rounding == NO_ROUNDING
    assert data.values.tax_at_start_rounding == NO_ROUNDING
    assert data.sources == SOURCES


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = northwest_territories_packages().roots()[Namespace("ca-nt")]
    path = root / "parameters" / "cost_of_living_credit_brackets" / "2026.yaml"
    lines = path.read_text().splitlines()

    assert lines[0].startswith("# Provisional:")
    assert lines[1].startswith("# Derivation: carried forward unchanged from the 2025 file")
