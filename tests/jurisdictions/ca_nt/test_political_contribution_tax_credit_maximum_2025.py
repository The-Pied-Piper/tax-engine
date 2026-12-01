"""The 2025 `ca-nt/political_contribution_tax_credit_maximum` dataset, Form NT428 (5012-C).

Form NT428 (CRA 5012-c-25e.txt): "Line 65: Northwest Territories political contribution tax credit
(use Worksheet NT428) (maximum $500)". The maximum is printed, so the dataset holds it as printed,
claimed whole: the `credit` kind. The figure rounds half-up to the cent, the project's choice, as
the form states no rounding rule.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_nt.support import (
    northwest_territories_packages,
    northwest_territories_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(
    northwest_territories_packages().roots(), northwest_territories_parameter_parsers()
)
FAMILY = "ca-nt/political_contribution_tax_credit_maximum"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5012-c/5012-c-25e.txt"


def test_2025_political_contribution_tax_credit_maximum_is_500() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.values == Credit(amount=D("500"))


def test_2025_political_contribution_tax_credit_maximum_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2025_political_contribution_tax_credit_maximum_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.sources == (CRA_FORM_TEXT,)
