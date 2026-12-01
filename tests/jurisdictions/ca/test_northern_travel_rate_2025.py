"""The 2025 `ca/northern_travel_rate` dataset, Form T2222 (2025 edition).

Form text: "Line 15: Enter the total from box B. Line 67560 multiplied by 50%".

Line 15 is a dollars-and-cents box, so the product rounds half-up to the cent on this dataset.

"""

from __future__ import annotations

from decimal import Decimal

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.jurisdictions.core.capabilities.apply_rate import ApplyRate

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(),
    tax_engine.registrations.parameter_parsers(),
    tax_engine.registrations.units(),
)
FAMILY = "ca/northern_travel_rate"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/t2222/t2222-25e.txt"
YEAR = 2025

# Made up for this test and not registered: the box B total and line 15.
BASE = AmountKind("ex/box_b")
LINE = AmountKind("ex/line_15")


def test_2025_travel_rate_is_50_percent() -> None:
    data = SOURCE.get(FAMILY, YEAR, RATE)

    assert data.values == Rate(D("0.50"))


def test_2025_travel_rate_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, YEAR, RATE)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2025_travel_rate_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, YEAR, RATE)

    assert data.sources == (CRA_FORM_TEXT,)


def test_50_percent_of_a_box_b_total_rounds_half_up_to_the_cent() -> None:
    capability = ApplyRate(SOURCE.get(FAMILY, YEAR, RATE), BASE, LINE)

    result = capability.compute((Artifact(BASE, D("1200.01")),))

    assert result.outputs == (Artifact(LINE, D("600.01")),)
