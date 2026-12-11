"""The 2026 `ca-sk/spouse_amount_base` dataset: provisional,
the SK428 line 11 base amount, 22,419, from the
Saskatchewan Ministry of Finance page "Personal income tax structure". Replace it when the 2026
SK428 is published.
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
FAMILY = "ca-sk/spouse_amount_base"
PAGE = "https://www.saskatchewan.ca/residents/taxes-and-investments/personal-income-tax/personal-income-tax-structure"


def test_2026_spouse_amount_base_is_22419_00_from_the_government_page() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.values == Credit(amount=D("22419.00"))
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
    assert data.sources == (PAGE,)
    assert data.tax_year == 2026


def test_the_2026_file_is_provisional() -> None:
    root = saskatchewan_packages().roots()[Namespace("ca-sk")]
    path = root / "parameters" / "spouse_amount_base" / "2026.yaml"

    assert path.read_text().startswith("# Provisional: ")
