"""The 2026 `ca-nl/minimum_tax_rate` dataset, provisional.

Income Tax Act, 2000 s. 2 (f) defines the provincial percentage as the appropriate percentage
(the lowest provincial rate, 8.7%) divided by the federal one (14%), as a percentage rounded to
the nearest one tenth: 8.7 / 14 = 62.14...%, so 62.1%. The 2025 figure 60% was 8.7 / 14.5. The
2026 NL428 is not yet published, so the file is provisional.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_nl.support import (
    newfoundland_packages,
    newfoundland_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(newfoundland_packages().roots(), newfoundland_parameter_parsers())
FAMILY = "ca-nl/minimum_tax_rate"
SOURCES = (
    "https://www.assembly.nl.ca/legislation/sr/statutes/i01-1.htm",
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/t4127-jan/t4127-01-26e.pdf",
)
PROVISIONAL_HEADER = (
    "# Provisional: derived from the Income Tax Act, 2000 (Newfoundland and Labrador) "
    "and T4127; to be confirmed against the 2026 form text when CRA publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: Income Tax Act, 2000 s. 2 (f) defines the provincial percentage as "
    "the appropriate percentage (the lowest provincial rate, 8.7%) divided by the "
    "federal appropriate percentage (the lowest federal rate, 14%), expressed as a "
    "percentage rounded to the nearest one tenth: 8.7 / 14 = 62.14...%, so 62.1%. It "
    "replaces the 2025 figure 60% (8.7 / 14.5)."
)


def test_2026_minimum_tax_rate_value() -> None:
    data = SOURCE.get(FAMILY, 2026, RATE)

    assert data.values == Rate(D("0.621"))
    assert (D("0.087") / D("0.14")).quantize(D("0.001")) == data.values.value


def test_2026_minimum_tax_rate_rounding() -> None:
    data = SOURCE.get(FAMILY, 2026, RATE)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2026_minimum_tax_rate_sources() -> None:
    data = SOURCE.get(FAMILY, 2026, RATE)

    assert data.sources == SOURCES


def test_2026_minimum_tax_rate_is_for_tax_year_2026() -> None:
    data = SOURCE.get(FAMILY, 2026, RATE)

    assert data.tax_year == 2026


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = newfoundland_packages().roots()[Namespace("ca-nl")]
    path = root / "parameters" / "minimum_tax_rate" / "2026.yaml"
    lines = path.read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER


def test_2025_minimum_tax_rate_is_unchanged() -> None:
    data = SOURCE.get(FAMILY, 2025, RATE)

    assert data.values == Rate(D("0.60"))
