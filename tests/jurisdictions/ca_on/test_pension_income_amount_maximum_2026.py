"""The 2026 `ca-on/pension_income_amount_maximum` dataset: 1,796, as published in Ontario's 2026
Fall Statement.

Provisional: the 2026 Form ON428 is not published, so the indexed amount Ontario published replaces
the 2025 printed maximum ("Pension income amount (maximum $1,762)", 5006-C 2025).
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
FAMILY = "ca-on/pension_income_amount_maximum"
PROVISIONAL_HEADER = (
    '# Provisional: taken from the Ontario 2026 Fall Statement page "Descriptions of the Tax '
    'Provisions Listed in the Taxation Transparency Report, 2026" (fetched 2026-12-09); to be '
    "confirmed against the 2026 form text when CRA publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: the 2026 indexed amount, as published by Ontario, replaces "
    "the 2025 figure (1,762)."
)
FALL_STATEMENT = "https://budget.ontario.ca/2026/fallstatement/provisions.html"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5006-c/5006-c-25e.txt"


def test_2026_pension_income_amount_maximum_is_1796() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.values == Credit(amount=D("1796"))
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
    assert data.sources == (FALL_STATEMENT, CRA_FORM_TEXT)
    assert data.tax_year == 2026


def test_2026_pension_income_amount_maximum_is_a_provisional_file() -> None:
    root = tax_engine.registrations.JURISDICTIONS.roots()[Namespace("ca-on")]
    lines = (
        (root / "parameters" / "pension_income_amount_maximum" / "2026.yaml")
        .read_text()
        .splitlines()
    )

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER
