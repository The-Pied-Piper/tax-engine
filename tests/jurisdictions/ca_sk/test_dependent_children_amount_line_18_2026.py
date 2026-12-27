"""The 2026 `ca-sk/dependent_children_amount_line_18` dataset: provisional, the figure the
Saskatchewan Ministry of Finance page "Personal income tax structure" prints, "Claim $8,358 for
each child". Replace it when the 2026 SK428 is published.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_sk.support import (
    saskatchewan_packages,
    saskatchewan_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(saskatchewan_packages().roots(), saskatchewan_parameter_parsers())
FAMILY = "ca-sk/dependent_children_amount_line_18"
PAGE = (
    "https://www.saskatchewan.ca/residents/taxes-and-investments/personal-income-tax/"
    "personal-income-tax-structure"
)


def test_2026_dependent_children_amount_is_8358_from_the_government_page() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.values == Credit(amount=D("8358"))
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
    assert data.sources == (PAGE,)
    assert data.tax_year == 2026


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = saskatchewan_packages().roots()[Namespace("ca-sk")]
    path = root / "parameters" / "dependent_children_amount_line_18" / "2026.yaml"
    lines = path.read_text().splitlines()

    assert lines[0].startswith("# Provisional: taken from the Saskatchewan Ministry of Finance")
    assert lines[1].startswith("# Derivation: ")
