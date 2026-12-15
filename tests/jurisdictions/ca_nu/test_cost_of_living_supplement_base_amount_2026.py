"""The 2026 `ca-nu/cost_of_living_supplement_base_amount` dataset, Form NU479 (5014-TC) line 10.

Form text (CRA 5014-tc-25e.txt): "Line 10: Base amount $60,000.00". A printed figure claimed
whole, so the `credit` kind, rounded half-up to the cent. Provisional: carried forward unchanged
from 2025 until the 2026 form is published."""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_nu.support import (
    nunavut_packages,
    nunavut_parameter_parsers,
    nunavut_units,
)

D = Decimal
SOURCE = YamlParameterSource(
    nunavut_packages().roots(), nunavut_parameter_parsers(), nunavut_units()
)
FAMILY = "ca-nu/cost_of_living_supplement_base_amount"
SOURCES = ("https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5014-tc/5014-tc-25e.txt",)


def test_2026_base_amount_is_60000_rounded_half_up_to_the_cent_and_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.values == Credit(amount=D("60000"))
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
    assert data.sources == SOURCES


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = nunavut_packages().roots()[Namespace("ca-nu")]
    lines = (
        (root / "parameters" / "cost_of_living_supplement_base_amount" / "2026.yaml")
        .read_text()
        .splitlines()
    )

    assert lines[0].startswith("# Provisional:")
    assert lines[1].startswith("# Derivation: carried forward unchanged from the 2025 file")
