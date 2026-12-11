"""The `ca-ab/spouse_amount_base` dataset, Form AB428 (5009-c-25e.txt), Line 18 "Base amount
22,323.00": the printed figure, claimed whole (the `credit` kind). Rounds half-up to the cent, the
project's choice, as the form states no rounding rule. The 2026 figure is provisional, carried from
the 2026 basic personal amount (T4127, Jan 2026).
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_ab.support import alberta_packages, alberta_parameter_parsers

SOURCE = YamlParameterSource(alberta_packages().roots(), alberta_parameter_parsers())
FAMILY = "ca-ab/spouse_amount_base"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5009-c/5009-c-25e.txt"
T4127 = "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/t4127-jan/t4127-01-26e.pdf"


@pytest.mark.parametrize(
    ("year", "amount", "source"),
    [(2025, "22323.00", CRA_FORM_TEXT), (2026, "22769.00", T4127)],
)
def test_the_base_amount_is_the_printed_figure_rounded_half_up_to_the_cent(
    year: int, amount: str, source: str
) -> None:
    data = SOURCE.get(FAMILY, year, CREDIT)

    assert data.values == Credit(amount=Decimal(amount))
    assert data.rounding == RoundTo(Decimal("0.01"), RoundingMode.HALF_UP)
    assert data.sources == (source,)
