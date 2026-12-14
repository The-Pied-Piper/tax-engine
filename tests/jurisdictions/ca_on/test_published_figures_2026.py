"""The 2026 Ontario figures taken from the Ontario 2026 Fall Statement page "Descriptions of the Tax
Provisions Listed in the Taxation Transparency Report, 2026", each pinned once with its source and
provisional header.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.kind import ParameterKind
from tax_engine.domain.parameters.rate import RATE
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(),
    tax_engine.registrations.parameter_parsers(),
    tax_engine.registrations.units(),
)
FALL_STATEMENT = "https://budget.ontario.ca/2026/fallstatement/provisions.html"
HEADER = (
    '# Provisional: taken from the Ontario 2026 Fall Statement page "Descriptions of the Tax '
    'Provisions Listed in the Taxation Transparency Report, 2026" (fetched 2026-12-09); to be '
    "confirmed against the 2026 form text when CRA publishes it."
)
FIGURES: list[tuple[str, ParameterKind[Any], str]] = [
    ("medical_expense_dollar_limit", AMOUNT, "2940"),
    ("pension_income_amount_maximum", CREDIT, "1796"),
    ("age_maximum", CREDIT, "6342"),
    ("s2_pension_income_amount_maximum", CREDIT, "1796"),
    ("spouse_amount_base", CREDIT, "12132.00"),
    ("spouse_amount_maximum", CREDIT, "11029"),
    ("eligible_dependant_amount_base", CREDIT, "12132.00"),
    ("eligible_dependant_amount_maximum", CREDIT, "11029"),
    ("age_income_threshold", CREDIT, "47210"),
    ("age_rate", RATE, "0.15"),
]


@pytest.mark.parametrize(("name", "kind", "figure"), FIGURES, ids=[f[0] for f in FIGURES])
def test_2026_figure_is_the_published_one(name: str, kind: ParameterKind[Any], figure: str) -> None:
    data = SOURCE.get(f"ca-on/{name}", 2026, kind)

    values = data.values
    value = values.amount if isinstance(values, Credit) else values.value
    assert value == D(figure)
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
    assert data.sources == (FALL_STATEMENT,)
    assert data.tax_year == 2026


@pytest.mark.parametrize("name", [f[0] for f in FIGURES])
def test_2026_file_opens_with_the_provisional_header_and_a_derivation(name: str) -> None:
    root = tax_engine.registrations.JURISDICTIONS.roots()[Namespace("ca-on")]
    lines = (root / "parameters" / name / "2026.yaml").read_text().splitlines()

    assert lines[0] == HEADER
    assert lines[1].startswith("# Derivation: ")
