"""The 2025 `ca/northern_intermediate_residency_amount_per_day` dataset, Form T2222, Zone B.

Form text: "Line 6: Enter the number of days ... multiplied by $5.50" and line 7 likewise.

The $5.50 is one printed figure shared by lines 6 and 7, read per day; both are
dollars-and-cents boxes, so the product rounds half-up to the cent on this dataset.

"""

from __future__ import annotations

from decimal import Decimal

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.jurisdictions.core.capabilities.per_unit_amount import PerUnitAmount

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(),
    tax_engine.registrations.parameter_parsers(),
    tax_engine.registrations.units(),
)
FAMILY = "ca/northern_intermediate_residency_amount_per_day"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/t2222/t2222-25e.txt"
YEAR = 2025

# Made up for this test and not registered: the days and the product.
DAYS = CountKind("ex/days")
LINE = AmountKind("ex/line")


def test_2025_amount_per_day_is_5_50_dollars() -> None:
    data = SOURCE.get(FAMILY, YEAR, AMOUNT)

    assert data.values == Amount(D("5.50"))


def test_2025_amount_per_day_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, YEAR, AMOUNT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2025_amount_per_day_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, YEAR, AMOUNT)

    assert data.sources == (CRA_FORM_TEXT,)


def test_365_days_at_the_amount_per_day_is_2007_50_dollars() -> None:
    capability = PerUnitAmount(SOURCE.get(FAMILY, YEAR, AMOUNT), DAYS, LINE)

    result = capability.compute((Artifact(DAYS, 365),))

    assert result.outputs == (Artifact(LINE, D("2007.50")),)
