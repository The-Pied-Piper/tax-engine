"""The 2025 `ca-yt/business_investment_tax_credit_maximum` dataset, Form YT428 (5011-C).

Form YT428 (CRA 5011-c-25e.txt): "Line 67: Enter whichever is less: amount from line 65 or line
66. Business investment tax credit (maximum $25,000)". The maximum is printed, so the dataset
holds it as printed, claimed whole: the `credit` kind. The figure rounds half-up to the cent, the
project's choice, as the form states no rounding rule."""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_yt.support import (
    yukon_packages,
    yukon_parameter_parsers,
    yukon_units,
)

D = Decimal
SOURCE = YamlParameterSource(
    yukon_packages().roots(),
    yukon_parameter_parsers(),
    yukon_units(),
)
FAMILY = "ca-yt/business_investment_tax_credit_maximum"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5011-c/5011-c-25e.txt"


def test_2025_business_investment_tax_credit_maximum_is_25000() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.values == Credit(amount=D("25000"))


def test_2025_business_investment_tax_credit_maximum_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2025_business_investment_tax_credit_maximum_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.sources == (CRA_FORM_TEXT,)
