"""The `ca-ns/low_income_reduction_spouse_gate` and `ca-ns/low_income_reduction_dependant_gate`
datasets, 2025 and the provisional 2026: each a two-band switch giving 0 where the base is 0.00 and
the printed 300 where it is a cent or more (Form NS428 lines 72 and 73, 5003-C 2025: "Claim $300").

Only the 300 is a printed form figure; the rows are a switch. The second row starts above 0.005, so
no cent amount but 0.00 is in the first band. The 2026 files carry the 2025 figure and say so in
their two header comment lines.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount_by_band import AMOUNT_BY_BAND
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_ns.support import (
    nova_scotia_packages,
    nova_scotia_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(nova_scotia_packages().roots(), nova_scotia_parameter_parsers())
FAMILIES = ("low_income_reduction_spouse_gate", "low_income_reduction_dependant_gate")
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5003-c/5003-c-25e.txt"


@pytest.mark.parametrize("family", FAMILIES)
@pytest.mark.parametrize("year", [2025, 2026])
def test_the_gate_is_0_from_0_and_300_above_half_a_cent(family: str, year: int) -> None:
    data = SOURCE.get(f"ca-ns/{family}", year, AMOUNT_BY_BAND)

    assert [(band.over, band.amount) for band in data.values.bands] == [
        (D("0"), D("0")),
        (D("0.005"), D("300")),
    ]
    assert data.sources == (CRA_FORM_TEXT,)
    assert data.tax_year == year


@pytest.mark.parametrize("family", FAMILIES)
def test_the_2026_file_is_provisional_and_states_its_derivation(family: str) -> None:
    root = nova_scotia_packages().roots()[Namespace("ca-ns")]
    lines = (root / "parameters" / family / "2026.yaml").read_text().splitlines()

    assert lines[0].startswith("# Provisional: taken from the 2025 form text")
    assert lines[1].startswith("# Derivation: carried forward unchanged from the 2025 file")
