"""The `ca-pe/reduction_for_eligible_dependant_gate` datasets, against Form PE428 (5002-c-25e.txt).

Form PE428 line 79: "Reduction for an eligible dependant claimed on line 58160 Claim $350". Only the
350 is a printed figure; the rows are a switch giving 0 where line 16 is 0.00 and 350 where it is a
cent or more. The second row starts above 0.005, so no cent amount but 0.00 is in the first band.
2026 carries the 2025 figure forward.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount_by_band import AMOUNT_BY_BAND
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_pe.support import (
    prince_edward_island_packages,
    prince_edward_island_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(
    prince_edward_island_packages().roots(), prince_edward_island_parameter_parsers()
)
FAMILY = "ca-pe/reduction_for_eligible_dependant_gate"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5002-c/5002-c-25e.txt"


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_gate_is_0_from_0_and_350_above_half_a_cent(year: int) -> None:
    data = SOURCE.get(FAMILY, year, AMOUNT_BY_BAND)

    assert [(band.over, band.amount) for band in data.values.bands] == [
        (D("0"), D("0")),
        (D("0.005"), D("350")),
    ]
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
    assert data.sources == (CRA_FORM_TEXT,)
