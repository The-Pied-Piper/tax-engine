"""The 2025 `ca-nu/cost_of_living_credit_maximum` dataset, Form NU479 (5014-TC).

Form NU479 (CRA 5014-tc-25e.txt): "Line 8: Line 6 multiplied by the percentage from line 7 Basic
credit (maximum $1,500)". A printed ceiling on a computed amount, not a refusal: the dataset holds
1500 as an amount in dollars, rounded half-up to the cent, the project's choice.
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
    nunavut_packages().roots(), nunavut_parameter_parsers(), nunavut_units()
)
FAMILY = "ca-nu/cost_of_living_credit_maximum"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5014-tc/5014-tc-25e.txt"


def test_2025_cost_of_living_credit_maximum_is_1500() -> None:
    data = SOURCE.get(FAMILY, 2025, AMOUNT)

    assert data.values == Amount(D("1500"))
    assert data.unit == nunavut_units().unit("ca/cad")


def test_2025_cost_of_living_credit_maximum_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, 2025, AMOUNT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2025_cost_of_living_credit_maximum_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, 2025, AMOUNT)

    assert data.sources == (CRA_FORM_TEXT,)
