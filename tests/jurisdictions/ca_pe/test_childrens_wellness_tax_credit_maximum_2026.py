"""The 2026 `ca-pe/childrens_wellness_tax_credit_maximum` dataset, provisional.

The Government of Prince Edward Island page (provincial personal income tax) says "up to $1,000
per child" for 2026, the same as 2025; the 2026 forms are not out, so the figure is provisional.
Pins the 2026 figure, rounding, sources, tax year and the two header comment lines of the file.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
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
PROVISIONAL_HEADER = (
    "# Provisional: the 2026 forms are not out. The Government of Prince Edward Island page "
    '(provincial personal income tax) says "up to $1,000 per child", the same as the 2025 guide '
    '(5002-PC page 5: "You can claim up to $1,000 per child for fees paid in 2025 ..."); to be '
    "confirmed against the 2026 form text when CRA publishes it."
)
DERIVATION_HEADER = (
    '# Derivation: the page\'s table labels the credit "New" for 2026, which '
    'conflicts with its own text ("Effective January 1, 2024 ... $1,000") and the '
    "2025 guide, so 2026 carries the 2025 figure forward."
)
SOURCES = (
    "https://www.princeedwardisland.ca/en/information/finance-and-affordability/provincial-personal-income-tax",
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5002-pc/5002-pc-25e.txt",
)


def test_2026_childrens_wellness_tax_credit_maximum_value() -> None:
    data = SOURCE.get(FAMILY, 2026, AMOUNT)

    assert data.values == Amount(D("1000"))


def test_2026_childrens_wellness_tax_credit_maximum_rounding() -> None:
    data = SOURCE.get(FAMILY, 2026, AMOUNT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2026_childrens_wellness_tax_credit_maximum_sources() -> None:
    data = SOURCE.get(FAMILY, 2026, AMOUNT)

    assert data.sources == SOURCES


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = prince_edward_island_packages().roots()[Namespace("ca-pe")]
    path = root / "parameters" / "childrens_wellness_tax_credit_maximum" / "2026.yaml"

    lines = path.read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER


def test_2026_childrens_wellness_tax_credit_maximum_is_for_tax_year_2026() -> None:
    data = SOURCE.get(FAMILY, 2026, AMOUNT)

    assert data.tax_year == 2026
