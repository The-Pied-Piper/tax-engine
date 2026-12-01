"""The 2026 `ca-nt/donations_credit_rate_line_48` dataset, provisional.

Pins the 2026 figure, rounding, sources, tax year and the two header comment lines of the file.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rate import RATE, Rate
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
FAMILY = "ca-nt/donations_credit_rate_line_48"
SOURCES = (
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5012-c/5012-c-25e.txt",
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/t4127-jan/t4127-01-26e.pdf",
)
PROVISIONAL_HEADER = (
    "# Provisional: taken from T4127 (Jan 2026); to be confirmed against the 2026 "
    "form text when CRA publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: rate as printed in T4127 (Jan 2026) Table 8.1, Northwest "
    "Territories row (lowest rate 5.9%); unchanged from the 2025 form; the "
    "donation credit rates are the bracket rates. The 2026 NT428 is not yet "
    "published."
)


def test_2026_donations_credit_rate_line_48_value() -> None:
    data = SOURCE.get(FAMILY, 2026, RATE)

    assert data.values == Rate(D("0.059"))


def test_2026_donations_credit_rate_line_48_rounding() -> None:
    data = SOURCE.get(FAMILY, 2026, RATE)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2026_donations_credit_rate_line_48_sources() -> None:
    data = SOURCE.get(FAMILY, 2026, RATE)

    assert data.sources == SOURCES


def test_2026_donations_credit_rate_line_48_is_for_tax_year_2026() -> None:
    data = SOURCE.get(FAMILY, 2026, RATE)

    assert data.tax_year == 2026


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = northwest_territories_packages().roots()[Namespace("ca-nt")]
    path = root / "parameters" / "donations_credit_rate_line_48" / "2026.yaml"
    lines = path.read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER


def test_2025_donations_credit_rate_line_48_is_unchanged() -> None:
    data = SOURCE.get(FAMILY, 2025, RATE)

    assert data.values == Rate(D("0.059"))
    assert data.sources == (
        "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5012-c/5012-c-25e.txt",
    )
