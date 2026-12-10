"""The `ca/northern_intermediate_residency_amount_per_day` dataset, Form T2222 (2025 edition).

Form text: "Line 6: Enter the number of days you lived in an intermediate zone in 2025.
multiplied by $5.50" and line 7 likewise. The $5.50 is one printed figure shared by lines 6 and 7, a
dollars-and-cents box, so the product rounds half-up to the cent on this dataset. 2026 carries it
forward, provisional until the 2026 form is published.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo

SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(),
    tax_engine.registrations.parameter_parsers(),
    tax_engine.registrations.units(),
)
FAMILY = "ca/northern_intermediate_residency_amount_per_day"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/t2222/t2222-25e.txt"


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_amount_per_day_is_5_50_dollars_rounded_half_up_to_the_cent(year: int) -> None:
    data = SOURCE.get(FAMILY, year, AMOUNT)

    assert data.values == Amount(Decimal("5.50"))
    assert data.rounding == RoundTo(Decimal("0.01"), RoundingMode.HALF_UP)
    assert data.sources == (CRA_FORM_TEXT,)
