"""The 2025 `ca-nt/donations_credit_rate_line_48` dataset, Form NT428 (5012-C).

Form NT428 (CRA 5012-c-25e.txt): "Line 48: Amount from line 13 of your federal Schedule 9
multiplied by 5.9% =". The figure is a dollars-and-cents figure, so it rounds half-up to the cent,
the project's choice, as the form states no rounding rule.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_nt.support import (
    northwest_territories_packages,
    northwest_territories_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(
    northwest_territories_packages().roots(),
    northwest_territories_parameter_parsers(),
)
FAMILY = "ca-nt/donations_credit_rate_line_48"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5012-c/5012-c-25e.txt"


def test_2025_donations_credit_rate_line_48_is_0_059() -> None:
    data = SOURCE.get(FAMILY, 2025, RATE)

    assert data.values == Rate(D("0.059"))


def test_2025_donations_credit_rate_line_48_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, 2025, RATE)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2025_donations_credit_rate_line_48_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, 2025, RATE)

    assert data.sources == (CRA_FORM_TEXT,)
