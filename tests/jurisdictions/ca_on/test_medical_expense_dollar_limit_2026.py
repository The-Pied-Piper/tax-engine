"""The 2026 `ca-on/medical_expense_dollar_limit` dataset, from Form ON428 (5006-c-25e.txt) line 40:
"Enter whichever is less: $2,885 or the amount on line 39."

The figure is a dollars-and-cents figure, so it rounds half-up to the cent, the project's choice, as
the form states no rounding rule.

Provisional: the 2026 Form ON428 is not published, so the figure is the 2026 indexed amount that
Ontario published in its 2026 Fall Statement (2,940), which replaces the 2025 printed 2,885.
"""

from __future__ import annotations

from decimal import Decimal

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace

D = Decimal
PROVISIONAL_HEADER = (
    '# Provisional: taken from the Ontario 2026 Fall Statement page "Descriptions of the Tax '
    'Provisions Listed in the Taxation Transparency Report, 2026" (fetched 2026-12-09); to be '
    "confirmed against the 2026 form text when CRA publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: the 2026 indexed amount, as published by Ontario, replaces "
    "the 2025 figure (2,885)."
)
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5006-c/5006-c-25e.txt"
FALL_STATEMENT = "https://budget.ontario.ca/2026/fallstatement/provisions.html"
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(),
    tax_engine.registrations.parameter_parsers(),
    tax_engine.registrations.units(),
)


def test_2026_medical_expense_dollar_limit_is_2940() -> None:
    data = SOURCE.get("ca-on/medical_expense_dollar_limit", 2026, AMOUNT)

    assert data.values == Amount(D("2940"))
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2026_medical_expense_dollar_limit_is_a_provisional_file() -> None:
    root = tax_engine.registrations.JURISDICTIONS.roots()[Namespace("ca-on")]
    lines = (
        (root / "parameters" / "medical_expense_dollar_limit" / "2026.yaml")
        .read_text()
        .splitlines()
    )

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER


def test_2026_medical_expense_dollar_limit_cites_the_fall_statement_and_the_form() -> None:
    data = SOURCE.get("ca-on/medical_expense_dollar_limit", 2026, AMOUNT)

    assert data.sources == (FALL_STATEMENT, CRA_FORM_TEXT)
