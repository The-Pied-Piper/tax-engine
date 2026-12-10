"""The 2025 `ca-pe/childrens_wellness_tax_credit_maximum` dataset: the per-child maximum of PE428
line 28 (line 58365), a plain cap on each child's fees paid, so the amount kind (as
`ca-pe/equity_tax_credit_maximum` is).

Form text (CRA 5002-PC, Prince Edward Island Tax Information, page 5): "Line 58365 - Children's
wellness tax credit. You can claim up to $1,000 per child for fees paid in 2025". The text states
no rounding rule, so the figure rounds half-up to the cent (the project's choice).
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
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
CRA_GUIDE_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5002-pc/5002-pc-25e.txt"


def test_2025_childrens_wellness_tax_credit_maximum_value() -> None:
    data = SOURCE.get(FAMILY, 2025, AMOUNT)

    assert data.values == Amount(D("1000"))


def test_2025_childrens_wellness_tax_credit_maximum_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, 2025, AMOUNT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2025_childrens_wellness_tax_credit_maximum_cites_the_5002_pc_text() -> None:
    data = SOURCE.get(FAMILY, 2025, AMOUNT)

    assert data.sources == (CRA_GUIDE_TEXT,)
