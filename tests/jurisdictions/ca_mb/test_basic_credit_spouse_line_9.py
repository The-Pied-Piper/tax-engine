"""The 2025 and 2026 `ca-mb/basic_credit_spouse_line_9` datasets of MB479 line 9, checked against
Form MB479 (5007-TC, 2025): "Line 9: Basic credit for spouse or common-law partner Claim $195".

The claim is printed, so it is held as printed, claimed whole: the `credit` kind. The 2026 file is
provisional, carried forward from the 2025 form text.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_mb.support import manitoba_packages, manitoba_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(manitoba_packages().roots(), manitoba_parameter_parsers())
FAMILY = "ca-mb/basic_credit_spouse_line_9"
SOURCES = ("https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5007-tc/5007-tc-25e.txt",)


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_credit_is_195_rounded_half_up_to_the_cent(year: int) -> None:
    data = SOURCE.get(FAMILY, year, CREDIT)

    assert data.values == Credit(amount=D("195"))
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
    assert data.sources == SOURCES
    assert data.tax_year == year


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = manitoba_packages().roots()[Namespace("ca-mb")]
    lines = (root / "parameters" / "basic_credit_spouse_line_9" / "2026.yaml").read_text()

    assert "# Provisional: taken from the 2025 form text" in lines
    assert "# Derivation: carried forward unchanged from the 2025 file" in lines
