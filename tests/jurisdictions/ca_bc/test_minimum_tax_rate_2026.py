"""The 2026 and 2027 `ca-bc/minimum_tax_rate` datasets, provisional.

Income Tax Act (British Columbia) s. 4.68 multiplies the federal minimum tax carryover by the
appropriate percentage (the lowest rate in s. 4.1 (1), 5.6%) divided by the federal one (14%),
the quotient rounded to the nearest one-thousandth: 5.6 / 14 = 0.400. The 2025 figure 0.349 was
5.06 / 14.5. The 2026 BC428 is not yet published, so both files are provisional.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_bc.support import (
    british_columbia_packages,
    british_columbia_parameter_parsers,
)

# The source is built over its own packages.
SOURCE = YamlParameterSource(
    british_columbia_packages().roots(), british_columbia_parameter_parsers()
)
FAMILY = "ca-bc/minimum_tax_rate"
SOURCES = (
    "https://www.bclaws.gov.bc.ca/civix/document/id/complete/statreg/96215_01",
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/t4127-jan/t4127-01-26e.pdf",
)


@pytest.mark.parametrize("year", [2026, 2027])
def test_minimum_tax_rate_is_the_lowest_bc_rate_over_the_lowest_federal_rate(year: int) -> None:
    data = SOURCE.get(FAMILY, year, RATE)

    assert data.values == Rate(Decimal("0.400"))
    assert data.values.value == Decimal("0.056") / Decimal("0.14")


@pytest.mark.parametrize("year", [2026, 2027])
def test_minimum_tax_rate_rounds_half_up_to_the_cent(year: int) -> None:
    data = SOURCE.get(FAMILY, year, RATE)

    assert data.rounding == RoundTo(Decimal("0.01"), RoundingMode.HALF_UP)


@pytest.mark.parametrize("year", [2026, 2027])
def test_minimum_tax_rate_cites_the_act_and_t4127(year: int) -> None:
    data = SOURCE.get(FAMILY, year, RATE)

    assert data.sources == SOURCES


@pytest.mark.parametrize("year", [2026, 2027])
def test_the_file_is_provisional_and_states_its_derivation(year: int) -> None:
    root = british_columbia_packages().roots()[Namespace("ca-bc")]
    lines = (root / "parameters" / "minimum_tax_rate" / f"{year}.yaml").read_text().splitlines()

    assert lines[0].startswith("# Provisional: ")
    assert lines[1].startswith("# Derivation: ")
