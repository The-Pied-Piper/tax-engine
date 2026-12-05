"""The 2026 `ca-nt/cost_of_living_supplement_spouse` dataset, Form NT479 (5012-TC).

Pins the 2026 figure, rounding and sources of the provisional file, carried forward unchanged from
the 2025 Form NT479 text until CRA publishes the 2026 form, and the two header comment lines of the
file.

Form NT479 (CRA 5012-tc-25e.txt): "Line 15 and line 62470: If you had a spouse or common-law
partner on December 31, 2025, enter $350. If not, enter "0"." The printed 350 is claimed through a
yes/no answer, so it is a `credit` dataset, rounded half-up to the cent, the project's choice."""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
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
FAMILY = "ca-nt/cost_of_living_supplement_spouse"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5012-tc/5012-tc-25e.txt"


def test_2026_cost_of_living_supplement_spouse_is_350() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.values == Credit(amount=D("350"))


def test_2026_cost_of_living_supplement_spouse_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2026_cost_of_living_supplement_spouse_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.sources == (CRA_FORM_TEXT,)


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = northwest_territories_packages().roots()[Namespace("ca-nt")]
    lines = (
        (root / "parameters" / "cost_of_living_supplement_spouse" / "2026.yaml")
        .read_text()
        .splitlines()
    )

    assert lines[0].startswith("# Provisional:")
    assert lines[1].startswith("# Derivation: carried forward unchanged from the 2025 file")
