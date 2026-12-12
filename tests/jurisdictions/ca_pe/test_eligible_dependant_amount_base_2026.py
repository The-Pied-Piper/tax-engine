"""The 2026 `ca-pe/eligible_dependant_amount_base` dataset: the base of PE428 line 14, provisional.

The 2026 Form PE428 text is not yet published and the Government of Prince Edward Island page prints
the 2026 maximum (12,740) but not the base. The 2025 base (13,687.00) is the 2025 maximum (12,443)
plus 10% (1,244), and Ontario's published pair keeps the same 10% gap in 2026, so the 2026 base is
carried as 12,740 + 1,274 = 14,014.00; the dataset header says so. A `credit` dataset, rounded
half-up to the cent like 2025.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_pe.support import (
    prince_edward_island_packages,
    prince_edward_island_parameter_parsers,
)

SOURCE = YamlParameterSource(
    prince_edward_island_packages().roots(), prince_edward_island_parameter_parsers()
)
FAMILY = "ca-pe/eligible_dependant_amount_base"
SOURCES = (
    "https://www.princeedwardisland.ca/en/information/finance-and-affordability/provincial-personal-income-tax",
)
PROVISIONAL_HEADER = (
    "# Provisional: carried forward from the 2026 maximum on the Government of Prince Edward Island"
    ' page "Provincial personal income tax" (fetched 9 Dec 2026); to be confirmed against the 2026'
    " form text when CRA publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: the page prints the 2026 maximum, $12,740, but not the line 14 base amount. The"
    " 2025 base (13,687.00) is the 2025 maximum (12,443) plus 10% (1,244), and Ontario's published"
    " pair keeps the same 10% gap in 2026, so the 2026 base is carried as 12,740 + 1,274 ="
    " 14,014.00."
)


def test_2026_amount_is_14014() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.values == Credit(amount=Decimal("14014.00"))


def test_2026_amount_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.rounding == RoundTo(Decimal("0.01"), RoundingMode.HALF_UP)


def test_2026_amount_cites_the_pei_page_only() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.sources == SOURCES


def test_2026_amount_is_for_tax_year_2026() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.tax_year == 2026


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = prince_edward_island_packages().roots()[Namespace("ca-pe")]
    lines = (
        (root / "parameters" / "eligible_dependant_amount_base" / "2026.yaml")
        .read_text()
        .splitlines()
    )

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER


def test_2025_amount_is_unchanged() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.values == Credit(amount=Decimal("13687.00"))
