"""The 2026 `ca-nu/cost_of_living_supplement_rate` dataset, Form NU479 (5014-TC) line 12.

Form text (CRA 5014-tc-25e.txt): "Line 12: Applicable rate 2%". The product is not rounded here:
the maximum on line 13 rounds it once. Provisional: carried forward unchanged from 2025 until the
2026 form is published."""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.rounding import NO_ROUNDING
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
FAMILY = "ca-nu/cost_of_living_supplement_rate"
SOURCES = ("https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5014-tc/5014-tc-25e.txt",)


def test_2026_supplement_rate_is_0_02_not_rounded_and_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, 2026, RATE)

    assert data.values == Rate(D("0.02"))
    assert data.rounding == NO_ROUNDING
    assert data.sources == SOURCES


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = nunavut_packages().roots()[Namespace("ca-nu")]
    lines = (
        (root / "parameters" / "cost_of_living_supplement_rate" / "2026.yaml")
        .read_text()
        .splitlines()
    )

    assert lines[0].startswith("# Provisional:")
    assert lines[1].startswith("# Derivation: carried forward unchanged from the 2025 file")
