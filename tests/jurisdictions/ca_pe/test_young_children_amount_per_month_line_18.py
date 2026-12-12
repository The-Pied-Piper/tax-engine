"""The `ca-pe/young_children_amount_per_month_line_18` dataset, Form PE428 (CRA 5002-C) line 18:
"Amount for young children (complete the chart at the end of page 2) Line 58229: Number of months
multiplied by $100 = ^".

The printed $100 is the amount for each eligible month, claimed whole, so it is the `credit` kind
and rounds half-up to the cent, the project's choice, as the form states no rounding rule. 2026 is
provisional: the 2026 form is not published, so the 2025 printed figure is carried forward.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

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
    prince_edward_island_packages().roots(), prince_edward_island_parameter_parsers()
)
FAMILY = "ca-pe/young_children_amount_per_month_line_18"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5002-c/5002-c-25e.txt"


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_dataset_value_rounding_and_sources(year: int) -> None:
    data = SOURCE.get(FAMILY, year, CREDIT)

    assert data.values == Credit(amount=D("100"))
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
    assert data.sources == (CRA_FORM_TEXT,)
    assert data.tax_year == year


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = prince_edward_island_packages().roots()[Namespace("ca-pe")]
    lines = (
        (root / "parameters" / "young_children_amount_per_month_line_18" / "2026.yaml")
        .read_text()
        .splitlines()
    )

    assert lines[0].startswith("# Provisional: taken from the 2025 form text")
    assert lines[1].startswith("# Derivation: carried forward unchanged from the 2025 file")
