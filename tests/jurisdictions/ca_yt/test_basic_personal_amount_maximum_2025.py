"""The 2025 `ca-yt/basic_personal_amount_maximum` dataset, Form YT428 (5011-C).

Form YT428 (CRA 5011-c-25e.txt): "Line 9 and line 58040: Basic personal amount (amount from line
30000 of your return) (maximum $16,129)". The maximum is printed, so the dataset holds it as
printed, claimed whole: the `credit` kind. The figure rounds half-up to the cent, the project's
choice, as the form states no rounding rule.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_yt.support import (
    yukon_packages,
    yukon_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(yukon_packages().roots(), yukon_parameter_parsers())
FAMILY = "ca-yt/basic_personal_amount_maximum"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5011-c/5011-c-25e.txt"


def test_2025_basic_personal_amount_maximum_is_16129() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.values == Credit(amount=D("16129"))


def test_2025_basic_personal_amount_maximum_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2025_basic_personal_amount_maximum_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.sources == (CRA_FORM_TEXT,)
