"""The 2026 `ca-nt/cost_of_living_credit_maximum` dataset, Form NT479 (5012-TC).

Pins the 2026 figure, rounding and sources of the provisional file, carried forward unchanged from
the 2025 Form NT479 text until CRA publishes the 2026 form, and the two header comment lines of the
file.

Form NT479 (CRA 5012-tc-25e.txt): "Line 13 and line 62460: Enter the amount from line 12 or $942,
whichever applies. Basic credit for self (maximum $942)". A printed ceiling on a computed amount,
not a refusal: the dataset holds 942 as an amount in dollars, rounded half-up to the cent, the
project's choice."""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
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
FAMILY = "ca-nt/cost_of_living_credit_maximum"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5012-tc/5012-tc-25e.txt"


def test_2026_cost_of_living_credit_maximum_is_942() -> None:
    data = SOURCE.get(FAMILY, 2026, AMOUNT)

    assert data.values == Amount(D("942"))


def test_2026_cost_of_living_credit_maximum_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, 2026, AMOUNT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2026_cost_of_living_credit_maximum_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, 2026, AMOUNT)

    assert data.sources == (CRA_FORM_TEXT,)


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = northwest_territories_packages().roots()[Namespace("ca-nt")]
    lines = (
        (root / "parameters" / "cost_of_living_credit_maximum" / "2026.yaml")
        .read_text()
        .splitlines()
    )

    assert lines[0].startswith("# Provisional:")
    assert lines[1].startswith("# Derivation: carried forward unchanged from the 2025 file")
