"""The 2025 `ca-nu/medical_expenses_maximum` dataset, Form NU428 (5014-C).

Form NU428 (CRA 5014-c-25e.txt): "Line 42: Enter whichever is less: $2,834 or the amount on line
41.". The figure is a dollars-and-cents figure, so it rounds half-up to the cent, the project's
choice, as the form states no rounding rule.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_nu.support import (
    nunavut_packages,
    nunavut_parameter_parsers,
    nunavut_units,
)

D = Decimal
SOURCE = YamlParameterSource(
    nunavut_packages().roots(),
    nunavut_parameter_parsers(),
    nunavut_units(),
)
FAMILY = "ca-nu/medical_expenses_maximum"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5014-c/5014-c-25e.txt"


def test_2025_medical_expenses_maximum_is_2834() -> None:
    data = SOURCE.get(FAMILY, 2025, AMOUNT)

    assert data.values == Amount(D("2834"))
    assert data.unit == nunavut_units().unit("ca/cad")


def test_2025_medical_expenses_maximum_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, 2025, AMOUNT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2025_medical_expenses_maximum_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, 2025, AMOUNT)

    assert data.sources == (CRA_FORM_TEXT,)
