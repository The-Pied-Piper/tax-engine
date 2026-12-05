"""The 2026 `ca-nt/cost_of_living_credit_brackets` dataset, provisional.

Pins the 2026 figures, rounding, sources, tax year and the two header comment lines of the file:
carried forward unchanged from the 2025 Form NT479 text until CRA publishes the 2026 form.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.brackets import BRACKETS
from tax_engine.domain.parameters.rounding import NO_ROUNDING
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_nt.support import (
    northwest_territories_packages,
    northwest_territories_parameter_parsers,
    northwest_territories_units,
)

D = Decimal
SOURCE = YamlParameterSource(
    northwest_territories_packages().roots(),
    northwest_territories_parameter_parsers(),
    northwest_territories_units(),
)
FAMILY = "ca-nt/cost_of_living_credit_brackets"
SOURCES = ("https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5012-tc/5012-tc-25e.txt",)
COLUMNS = [
    (D("0.00"), D("0.026"), D("0.00")),
    (D("12000.00"), D("0.0125"), D("312.00")),
    (D("48000.00"), D("0.01"), D("762.00")),
]


def test_2026_brackets_are_the_2025_columns_carried_forward() -> None:
    data = SOURCE.get(FAMILY, 2026, BRACKETS)

    assert [(b.lower, b.rate, b.tax_at_start) for b in data.values.brackets] == COLUMNS
    assert data.values.up_to is None
    assert data.tax_year == 2026


def test_each_printed_constant_is_the_unrounded_tax_of_the_columns_below_it_to_the_cent() -> None:
    brackets = SOURCE.get(FAMILY, 2026, BRACKETS).values.brackets
    owed = D(0)
    for below, bracket in zip(brackets, brackets[1:], strict=False):
        owed += (bracket.lower - below.lower) * below.rate

        assert owed.quantize(D("0.01"), rounding=ROUND_HALF_UP) == bracket.tax_at_start


def test_2026_brackets_rounding() -> None:
    data = SOURCE.get(FAMILY, 2026, BRACKETS)

    assert data.rounding == NO_ROUNDING
    assert data.values.tax_at_start_rounding == NO_ROUNDING


@pytest.mark.parametrize("amount", ["0.00", "48000.00", "48000.01", "500000.00", "99999999.99"])
def test_the_2026_table_covers_every_amount(amount: str) -> None:
    assert SOURCE.get(FAMILY, 2026, BRACKETS).values.covers(D(amount))


@pytest.mark.parametrize(
    ("amount", "lower"),
    [
        ("0.00", "0.00"),
        ("12000.00", "0.00"),
        ("12000.01", "12000.00"),
        ("48000.00", "12000.00"),
        ("48000.01", "48000.00"),
        ("500000.00", "48000.00"),
    ],
)
def test_the_column_is_the_one_the_form_prints_for_the_amount(amount: str, lower: str) -> None:
    column = SOURCE.get(FAMILY, 2026, BRACKETS).values.column_for(D(amount))

    assert column.lower == D(lower)


def test_2026_brackets_sources() -> None:
    assert SOURCE.get(FAMILY, 2026, BRACKETS).sources == SOURCES


def test_2026_brackets_is_for_tax_year_2026() -> None:
    assert SOURCE.get(FAMILY, 2026, BRACKETS).tax_year == 2026


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = northwest_territories_packages().roots()[Namespace("ca-nt")]
    path = root / "parameters" / "cost_of_living_credit_brackets" / "2026.yaml"
    lines = path.read_text().splitlines()

    assert lines[0].startswith("# Provisional:")
    assert lines[1].startswith("# Derivation: carried forward unchanged from the 2025 file")


def test_2025_brackets_is_unchanged() -> None:
    data = SOURCE.get(FAMILY, 2025, BRACKETS)

    assert [(b.lower, b.rate, b.tax_at_start) for b in data.values.brackets] == COLUMNS
    assert data.values.up_to is None
    assert data.tax_year == 2025
