"""The 2025 `ca-mb/renters_credit_monthly_amount_rounding` dataset, checked against Form MB479
(5007-TC, 2025).

Form MB479 line 35: "Line 33 divided by line 34 ="; the form prints no rounding for the inexact
quotient (575.00 / 12), so it rounds half-up to twelve decimals, the project's choice.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.parameters.rounding_only import ROUNDING_ONLY, RoundingOnly
from tests.jurisdictions.ca_mb.support import manitoba_packages, manitoba_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(manitoba_packages().roots(), manitoba_parameter_parsers())
FAMILY = "ca-mb/renters_credit_monthly_amount_rounding"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5007-tc/5007-tc-25e.txt"


def test_2025_renters_credit_monthly_amount_rounding_value() -> None:
    data = SOURCE.get(FAMILY, 2025, ROUNDING_ONLY)

    assert data.values == RoundingOnly()
    assert data.tax_year == 2025


def test_2025_renters_credit_monthly_amount_rounding_rounding() -> None:
    data = SOURCE.get(FAMILY, 2025, ROUNDING_ONLY)

    assert data.rounding == RoundTo(Decimal("0.000000000001"), RoundingMode.HALF_UP)


def test_2025_renters_credit_monthly_amount_rounding_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, 2025, ROUNDING_ONLY)

    assert data.sources == (CRA_FORM_TEXT,)
