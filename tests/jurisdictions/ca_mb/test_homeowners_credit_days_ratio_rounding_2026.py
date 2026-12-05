"""The 2026 `ca-mb/homeowners_credit_days_ratio_rounding` dataset: the rule of Form MB479 line 24,
the days at address divided by 365. The form prints no rounding for the quotient, which is inexact
(182 / 365), so it rounds half-up to the millionth, the project's choice; line 25 then rounds its
product to the cent."""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.parameters.rounding_only import ROUNDING_ONLY, RoundingOnly
from tests.jurisdictions.ca_mb.support import manitoba_packages, manitoba_parameter_parsers

SOURCE = YamlParameterSource(manitoba_packages().roots(), manitoba_parameter_parsers())
FAMILY = "ca-mb/homeowners_credit_days_ratio_rounding"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5007-tc/5007-tc-25e.txt"


def test_2026_days_ratio_rounds_half_up_to_the_millionth() -> None:
    data = SOURCE.get(FAMILY, 2026, ROUNDING_ONLY)

    assert data.values == RoundingOnly()
    assert data.rounding == RoundTo(Decimal("0.000001"), RoundingMode.HALF_UP)


def test_2026_days_ratio_cites_the_form() -> None:
    assert SOURCE.get(FAMILY, 2026, ROUNDING_ONLY).sources == (CRA_FORM_TEXT,)
