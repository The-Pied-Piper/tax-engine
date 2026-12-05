"""The 2025 `ca-nt/cost_of_living_supplement_spouse` dataset, Form NT479 (5012-TC).

Form NT479 (CRA 5012-tc-25e.txt): "Line 15 and line 62470: If you had a spouse or common-law
partner on December 31, 2025, enter $350. If not, enter "0"." The printed 350 is claimed through a
yes/no answer, so it is a `credit` dataset, rounded half-up to the cent, the project's choice."""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_nt.support import (
    northwest_territories_packages,
    northwest_territories_parameter_parsers,
    northwest_territories_units,
)

D = Decimal
SOURCE = YamlParameterSource(
    northwest_territories_packages().roots(),
    northwest_territories_parameter_parsers(),
    northwest_territories_units(),
)
FAMILY = "ca-nt/cost_of_living_supplement_spouse"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5012-tc/5012-tc-25e.txt"


def test_2025_cost_of_living_supplement_spouse_is_350() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.values == Credit(amount=D("350"))


def test_2025_cost_of_living_supplement_spouse_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2025_cost_of_living_supplement_spouse_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.sources == (CRA_FORM_TEXT,)
