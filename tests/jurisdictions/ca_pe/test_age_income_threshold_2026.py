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


def test_2026_age_income_threshold_is_36600_00() -> None:
    data = SOURCE.get(FAMILY, YEAR, CREDIT)

    assert data.values == Credit(amount=D("36600.00"))


def test_2026_age_income_threshold_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, YEAR, CREDIT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2026_age_income_threshold_cites_the_pei_page() -> None:
    data = SOURCE.get(FAMILY, YEAR, CREDIT)

    assert data.sources == (PEI_PAGE,)
