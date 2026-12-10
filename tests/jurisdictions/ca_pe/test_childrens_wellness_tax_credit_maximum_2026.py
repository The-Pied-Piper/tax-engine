"""The 2026 `ca-pe/childrens_wellness_tax_credit_maximum` dataset, provisional.

The Government of Prince Edward Island page (provincial personal income tax) says "up to $1,000
per child" for 2026, the same as 2025; the 2026 forms are not out, so the figure is provisional.
Pins the 2026 figure, rounding, sources and tax year.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_pe.support import (
    prince_edward_island_packages,
    prince_edward_island_parameter_parsers,
    prince_edward_island_units,
)

D = Decimal
SOURCE = YamlParameterSource(
    prince_edward_island_packages().roots(),
    prince_edward_island_parameter_parsers(),
    prince_edward_island_units(),
)
FAMILY = "ca-pe/childrens_wellness_tax_credit_maximum"
SOURCES = (
    "https://www.princeedwardisland.ca/en/information/finance-and-affordability/provincial-personal-income-tax",
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5002-pc/5002-pc-25e.txt",
)


def test_2026_childrens_wellness_tax_credit_maximum_value() -> None:
    data = SOURCE.get(FAMILY, 2026, AMOUNT)

    assert data.values == Amount(D("1000"))


def test_2026_childrens_wellness_tax_credit_maximum_rounding_and_tax_year() -> None:
    data = SOURCE.get(FAMILY, 2026, AMOUNT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
    assert data.tax_year == 2026


def test_2026_childrens_wellness_tax_credit_maximum_sources() -> None:
    data = SOURCE.get(FAMILY, 2026, AMOUNT)

    assert data.sources == SOURCES
