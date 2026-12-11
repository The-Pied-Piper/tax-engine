"""The 2026 `ca-on/spouse_amount_maximum` dataset, Form ON428 line 13: the published
maximum claim, 11,029.

Provisional, from the Ontario 2026 Fall Statement page, until the 2026 ON428 is published.
"""

from __future__ import annotations

from decimal import Decimal

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(), tax_engine.registrations.parameter_parsers()
)
PROVISIONAL_HEADER = (
    "# Provisional: taken from the Ontario 2026 Fall Statement page "
    '"Descriptions of the Tax Provisions Listed in the Taxation Transparency Report, 2026" '
    "(fetched 2026-12-09); to be confirmed against the 2026 form text when CRA publishes it."
)
ONTARIO_PAGE = "https://budget.ontario.ca/2026/fallstatement/provisions.html"


def test_2026_spouse_amount_maximum() -> None:
    data = SOURCE.get("ca-on/spouse_amount_maximum", 2026, CREDIT)

    assert data.values == Credit(amount=D("11029"))
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
    assert data.sources == (ONTARIO_PAGE,)


def test_2026_spouse_amount_maximum_is_a_provisional_file() -> None:
    root = tax_engine.registrations.JURISDICTIONS.roots()[Namespace("ca-on")]
    lines = (root / "parameters" / "spouse_amount_maximum" / "2026.yaml").read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
