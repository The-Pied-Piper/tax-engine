"""The `ca-pe/age_reduction_for_spouse_or_common_law_partner`
datasets, Form PE428 (5002-c-25e.txt) line 78 "Claim $250": the printed figure, claimed whole (the
`credit` kind), rounded half-up to the cent as the form states no rounding rule. 2026 carries the
2025 figure forward.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_pe.support import (
    prince_edward_island_packages,
    prince_edward_island_parameter_parsers,
)

SOURCE = YamlParameterSource(
    prince_edward_island_packages().roots(),
    prince_edward_island_parameter_parsers(),
)
FAMILY = "ca-pe/age_reduction_for_spouse_or_common_law_partner"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5002-c/5002-c-25e.txt"


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_figure_is_250_rounded_half_up_and_cites_the_form(year: int) -> None:
    data = SOURCE.get(FAMILY, year, CREDIT)

    assert data.values == Credit(amount=Decimal("250"))
    assert data.rounding == RoundTo(Decimal("0.01"), RoundingMode.HALF_UP)
    assert data.sources == (CRA_FORM_TEXT,)
