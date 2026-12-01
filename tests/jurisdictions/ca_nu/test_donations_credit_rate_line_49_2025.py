"""The 2025 `ca-nu/donations_credit_rate_line_49` dataset, Form NU428 (5014-C).

Form NU428 (CRA 5014-c-25e.txt): "Line 49: Amount from line 13 of your federal Schedule 9
multiplied by 4% =". The figure is a dollars-and-cents figure, so it rounds half-up to the cent,
the project's choice, as the form states no rounding rule.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_nu.support import (
    nunavut_packages,
    nunavut_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(
    nunavut_packages().roots(),
    nunavut_parameter_parsers(),
)
FAMILY = "ca-nu/donations_credit_rate_line_49"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5014-c/5014-c-25e.txt"


def test_2025_donations_credit_rate_line_49_is_0_04() -> None:
    data = SOURCE.get(FAMILY, 2025, RATE)

    assert data.values == Rate(D("0.04"))


def test_2025_donations_credit_rate_line_49_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, 2025, RATE)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2025_donations_credit_rate_line_49_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, 2025, RATE)

    assert data.sources == (CRA_FORM_TEXT,)
