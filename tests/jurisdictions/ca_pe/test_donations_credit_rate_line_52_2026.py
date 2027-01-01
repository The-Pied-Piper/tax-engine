"""The 2026 `ca-pe/donations_credit_rate_line_52` dataset, provisional.

Pins the 2026 figure, rounding, sources, tax year and the two header comment lines of the file.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_pe.support import (
    prince_edward_island_packages,
    prince_edward_island_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(
    prince_edward_island_packages().roots(), prince_edward_island_parameter_parsers()
)
FAMILY = "ca-pe/donations_credit_rate_line_52"
SOURCES = (
    "https://www.princeedwardisland.ca/sites/default/files/legislation/i-01-income_tax_act.pdf",
    "https://www.princeedwardisland.ca/en/information/finance-and-affordability/provincial-personal-income-tax",
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/t4127-jul/t4127-jul-26e.pdf",
)
PROVISIONAL_HEADER = (
    "# Provisional: taken from the PEI Income Tax Act section 10 and the PEI government personal "
    "income tax page named in sources; to be confirmed against the 2026 form text when CRA "
    "publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: the top provincial rate is 20% over $200,000 from 2026 (T4127 (Jul 2026): "
    '"For 2026 and subsequent years, taxable income above $200,000 is subject to a 20% tax rate"; '
    "the PEI government page lists the same), and the PEI Income Tax Act gives the credit on gifts "
    "above $200 at the highest provincial rate; the 2025 printed 19% was the 2025 top rate in "
    "ca-pe/brackets."
)


def test_2026_donations_credit_rate_line_52_value() -> None:
    data = SOURCE.get(FAMILY, 2026, RATE)

    assert data.values == Rate(D("0.20"))


def test_2026_donations_credit_rate_line_52_rounding() -> None:
    data = SOURCE.get(FAMILY, 2026, RATE)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2026_donations_credit_rate_line_52_sources() -> None:
    data = SOURCE.get(FAMILY, 2026, RATE)

    assert data.sources == SOURCES


def test_2026_donations_credit_rate_line_52_is_for_tax_year_2026() -> None:
    data = SOURCE.get(FAMILY, 2026, RATE)

    assert data.tax_year == 2026


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = prince_edward_island_packages().roots()[Namespace("ca-pe")]
    path = root / "parameters" / "donations_credit_rate_line_52" / "2026.yaml"
    lines = path.read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER


def test_2025_donations_credit_rate_line_52_is_unchanged() -> None:
    data = SOURCE.get(FAMILY, 2025, RATE)

    assert data.values == Rate(D("0.19"))
