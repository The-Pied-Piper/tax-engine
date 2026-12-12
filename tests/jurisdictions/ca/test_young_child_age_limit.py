"""The `ca/young_child_age_limit` dataset: the age under which a child counts for the amount for
young children, NS428 and PE428 line 18 (guide 5003-PC line 58230, "The child was less than 6
years of age"). A printed whole figure of years, so the amount kind in `core/years`, with no
rounding. 2026 is provisional: the 2026 guide is not published, so the 2025 figure is carried
forward.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.rounding import NO_ROUNDING
from tax_engine.domain.registry import Namespace

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(),
    tax_engine.registrations.parameter_parsers(),
    tax_engine.registrations.units(),
)
FAMILY = "ca/young_child_age_limit"
CRA_GUIDE_TEXTS = tuple(
    f"https://www.canada.ca/content/dam/cra-arc/formspubs/pub/{guide}/{guide}-25e.txt"
    for guide in ("5003-pc", "5002-pc", "5014-pc")
)


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_dataset_value_rounding_and_sources(year: int) -> None:
    data = SOURCE.get(FAMILY, year, AMOUNT)

    assert data.values == Amount(D("6"))
    assert data.rounding == NO_ROUNDING
    assert data.sources == CRA_GUIDE_TEXTS
    assert data.tax_year == year


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = tax_engine.registrations.JURISDICTIONS.roots()[Namespace("ca")]
    lines = (root / "parameters" / "young_child_age_limit" / "2026.yaml").read_text().splitlines()

    assert lines[0].startswith("# Provisional: taken from the 2025 form text")
    assert lines[1].startswith("# Derivation: carried forward unchanged from the 2025 file")
