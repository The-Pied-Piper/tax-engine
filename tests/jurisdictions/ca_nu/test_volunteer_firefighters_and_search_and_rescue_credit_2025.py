"""The 2025 `ca-nu/volunteer_firefighters_and_search_and_rescue_credit` dataset, Form NU428.

Form NU428 (CRA 5014-c-25e.txt): "Line 65 and line 62290: Tax credit for volunteer firefighters
and search and rescue volunteers Claim $722". The amount is claimed whole by a qualifying filer, so
it is a `credit` dataset. It rounds half-up to the cent, the project's choice, as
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
FAMILY = "ca-nu/volunteer_firefighters_and_search_and_rescue_credit"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5014-c/5014-c-25e.txt"


def test_2025_volunteer_firefighters_and_search_and_rescue_credit_is_722() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.values == Credit(amount=D("722"))


def test_2025_volunteer_firefighters_and_search_and_rescue_credit_rounds_half_up_to_the_cent() -> (
    None
):
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2025_volunteer_firefighters_and_search_and_rescue_credit_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.sources == (CRA_FORM_TEXT,)
