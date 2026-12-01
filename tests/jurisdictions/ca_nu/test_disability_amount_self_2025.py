"""The 2025 `ca-nu/disability_amount_self` dataset, Form NU428 (5014-C).

Form NU428 (CRA 5014-c-25e.txt): "Line 30 and line 58440: Disability amount for self (claim $16,405
or, if you were under 18 years of age, use Worksheet NU428)". The amount is claimed whole by a filer
18 or older, so it is a `credit` dataset. It rounds half-up to the cent, the project's choice, as
the form states no rounding rule.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_nu.support import (
    nunavut_packages,
    nunavut_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(nunavut_packages().roots(), nunavut_parameter_parsers())
FAMILY = "ca-nu/disability_amount_self"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5014-c/5014-c-25e.txt"


def test_2025_disability_amount_self_is_16405() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.values == Credit(amount=D("16405"))


def test_2025_disability_amount_self_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2025_disability_amount_self_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.sources == (CRA_FORM_TEXT,)
