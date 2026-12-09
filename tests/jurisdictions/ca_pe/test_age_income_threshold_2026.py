"""The 2026 `ca-pe/age_income_threshold` dataset, Worksheet PE428
(5002-d-25e.txt), Line 3 "Income threshold 30,828.00": the printed figure,
claimed whole (the `credit` kind). Rounds half-up to the cent, the project's choice, as the form
states no rounding rule.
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

D = Decimal
SOURCE = YamlParameterSource(
    prince_edward_island_packages().roots(),
    prince_edward_island_parameter_parsers(),
)
FAMILY = "ca-pe/age_income_threshold"
PEI_PAGE = "https://www.princeedwardisland.ca/en/information/finance-and-affordability/provincial-personal-income-tax"
YEAR = 2026
PROVISIONAL_HEADER = (
    "# Provisional: taken from the Government of Prince Edward Island page"
    ' "Provincial personal income tax" (Budget 2026 changes effective 1 Jan 2026,'
    " fetched 9 Dec 2026); to be confirmed against the 2026 form text when CRA publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: the 2026 age amount income threshold, $36,600, "
    "is printed on the page named in sources"
    ' (2025 worksheet: "Income threshold 36,600.00").'
)


def test_2026_age_income_threshold_is_36600_00() -> None:
    data = SOURCE.get(FAMILY, YEAR, CREDIT)

    assert data.values == Credit(amount=D("36600.00"))


def test_2026_age_income_threshold_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, YEAR, CREDIT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2026_age_income_threshold_cites_the_pei_page() -> None:
    data = SOURCE.get(FAMILY, YEAR, CREDIT)

    assert data.sources == (PEI_PAGE,)


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = prince_edward_island_packages().roots()[Namespace("ca-pe")]
    path = root / "parameters" / "age_income_threshold" / "2026.yaml"
    lines = path.read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER
