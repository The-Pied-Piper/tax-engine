"""The 2025 `ca-yt/donations_credit_rate_line_47` dataset, Form YT428 (5011-C).

Form YT428 (CRA 5011-c-25e.txt): "Line 47: Amount from line 14 of your federal Schedule 9
multiplied by 12.8% =". The figure is a dollars-and-cents figure, so it rounds half-up to the
cent, the project's choice, as the form states no rounding rule.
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
FAMILY = "ca-yt/donations_credit_rate_line_47"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5011-c/5011-c-25e.txt"


def test_2025_donations_credit_rate_line_47_is_0_115() -> None:
    data = SOURCE.get(FAMILY, 2025, RATE)

    assert data.values == Rate(D("0.128"))


def test_2025_donations_credit_rate_line_47_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, 2025, RATE)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2025_donations_credit_rate_line_47_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, 2025, RATE)

    assert data.sources == (CRA_FORM_TEXT,)
