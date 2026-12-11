"""The 2026 `ca-on/spouse_amount_base` dataset, Form ON428 line 11: the 2026
maximum 11,029 plus the 1,103 the partner's net income may reach before the amount falls.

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


def test_2026_spouse_amount_base() -> None:
    data = SOURCE.get("ca-on/spouse_amount_base", 2026, CREDIT)

    assert data.values == Credit(amount=D("12132.00"))
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
    assert data.sources == (ONTARIO_PAGE,)


def test_2026_spouse_amount_base_is_a_provisional_file() -> None:
    root = tax_engine.registrations.JURISDICTIONS.roots()[Namespace("ca-on")]
    lines = (root / "parameters" / "spouse_amount_base" / "2026.yaml").read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
