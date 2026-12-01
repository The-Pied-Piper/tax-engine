"""The 2026 `ca-nt/age_income_threshold` dataset, provisional.

Pins the 2026 figure, rounding, sources, tax year and the two header comment lines of the file.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_nt.support import (
    northwest_territories_packages,
    northwest_territories_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(
    northwest_territories_packages().roots(), northwest_territories_parameter_parsers()
)
FAMILY = "ca-nt/age_income_threshold"
SOURCES = ("https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5012-d/5012-d-25e.txt",)
PROVISIONAL_HEADER = (
    "# Provisional: indexed from the 2025 form text by the T4127 (Jan 2026) "
    "Northwest Territories index rate; UNCONFIRMED, to be confirmed against the "
    "2026 form text when CRA publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: UNCONFIRMED. The age amount income threshold is in neither "
    "T4127 (Jan and Jul 2026) nor an indexation page we can read, so it is the "
    "2025 figure 45,522 indexed by the T4127 Northwest Territories index rate "
    "0.020: 45,522 x 1.02 = 46,432.44, nearest dollar half up = 46,432."
)


def test_2026_age_income_threshold_value() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.values == Credit(amount=D("46432.00"))


def test_2026_age_income_threshold_rounding() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2026_age_income_threshold_sources() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.sources == SOURCES


def test_2026_age_income_threshold_is_for_tax_year_2026() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.tax_year == 2026


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = northwest_territories_packages().roots()[Namespace("ca-nt")]
    path = root / "parameters" / "age_income_threshold" / "2026.yaml"
    lines = path.read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER


def test_2025_age_income_threshold_is_unchanged() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.values == Credit(amount=D("45522.00"))
    assert data.sources == SOURCES
