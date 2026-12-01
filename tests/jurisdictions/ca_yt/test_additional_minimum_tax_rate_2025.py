"""The 2025 `ca-yt/additional_minimum_tax_rate` dataset, Form YT428 (5011-C).

Form YT428 (CRA 5011-c-25e.txt): "Line 58: ... multiplied by 43.9% =". The figure
is a dollars-and-cents figure, so it rounds half-up to the cent, the project's choice, as the form
states no rounding rule.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_yt.support import (
    yukon_packages,
    yukon_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(
    yukon_packages().roots(),
    yukon_parameter_parsers(),
)
FAMILY = "ca-yt/additional_minimum_tax_rate"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5011-c/5011-c-25e.txt"


def test_2025_additional_minimum_tax_rate_is_43_9_percent() -> None:
    data = SOURCE.get(FAMILY, 2025, RATE)

    assert data.values == Rate(D("0.439"))


def test_2025_additional_minimum_tax_rate_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, 2025, RATE)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2025_additional_minimum_tax_rate_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, 2025, RATE)

    assert data.sources == (CRA_FORM_TEXT,)
