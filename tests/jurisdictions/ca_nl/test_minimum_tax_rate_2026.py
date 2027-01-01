"""The 2026 and 2027 `ca-nl/minimum_tax_rate` datasets, provisional.

Income Tax Act, 2000 s. 2 (f) defines the provincial percentage as the appropriate percentage
(the lowest provincial rate, 8.7%) divided by the federal one (14%), as a percentage rounded to
the nearest one tenth: 8.7 / 14 = 62.14...%, so 62.1%. The 2025 figure 60% was 8.7 / 14.5. The
2026 NL428 is not yet published, so both files are provisional.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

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


@pytest.mark.parametrize("year", [2026, 2027])
def test_minimum_tax_rate_is_the_act_quotient_rounded_to_a_tenth_of_a_percent(year: int) -> None:
    data = SOURCE.get(FAMILY, year, RATE)

    assert data.values == Rate(D("0.621"))
    assert (D("0.087") / D("0.14")).quantize(D("0.001")) == data.values.value


@pytest.mark.parametrize("year", [2026, 2027])
def test_minimum_tax_rate_rounding(year: int) -> None:
    data = SOURCE.get(FAMILY, year, RATE)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


@pytest.mark.parametrize("year", [2026, 2027])
def test_minimum_tax_rate_sources(year: int) -> None:
    data = SOURCE.get(FAMILY, year, RATE)

    assert data.sources == SOURCES
    assert data.tax_year == year


@pytest.mark.parametrize("year", [2026, 2027])
def test_the_file_is_provisional_and_states_its_derivation(year: int) -> None:
    root = newfoundland_packages().roots()[Namespace("ca-nl")]
    lines = (root / "parameters" / "minimum_tax_rate" / f"{year}.yaml").read_text().splitlines()

    assert lines[0].startswith("# Provisional: ")
    assert lines[1].startswith("# Derivation: ")


def test_2025_minimum_tax_rate_is_unchanged() -> None:
    data = SOURCE.get(FAMILY, 2025, RATE)

    assert data.values == Rate(D("0.60"))
