"""The 2026 `ca-nt/brackets` dataset, provisional.

Pins the 2026 figures, rounding, sources, tax year and the two header comment lines of the file.
The line 7 constants are derived as the cumulative tax at each threshold, to the cent half up,
and are checked here against that arithmetic.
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
)

D = Decimal
SOURCE = YamlParameterSource(
    northwest_territories_packages().roots(), northwest_territories_parameter_parsers()
)
FAMILY = "ca-nt/brackets"
SOURCES = ("https://www.canada.ca/content/dam/cra-arc/formspubs/pub/t4127-jan/t4127-01-26e.pdf",)
PROVISIONAL_HEADER = (
    "# Provisional: taken from T4127 (Jan 2026); to be confirmed against the 2026 "
    "form text when CRA publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: thresholds and rates as printed in T4127 (Jan 2026) Table 8.1, "
    "Northwest Territories row (53,003 / 106,009 / 172,346; 5.9% / 8.6% / 12.2% / "
    "14.05%; the July 2026 update changes nothing for Northwest Territories); "
    "tax_at_start calculated as the cumulative tax on the earlier brackets, "
    "rounded half-up to the cent, because the 2026 line 7 constants are not yet "
    "published: column 2 = 53,003 x 5.9% = 3,127.177 -> 3,127.18; column 3 = "
    "3,127.177 + 53,006 x 8.6% = 7,685.693 -> 7,685.69; column 4 = 7,685.693 + "
    "66,337 x 12.2% = 15,778.807 -> 15,778.81. UNCONFIRMED: re-check each against "
    "the 2026 form when it is out."
)
COLUMNS = [
    (D("0.00"), D("0.059"), D("0.00")),
    (D("53003.00"), D("0.086"), D("3127.18")),
    (D("106009.00"), D("0.122"), D("7685.69")),
    (D("172346.00"), D("0.1405"), D("15778.81")),
]


def test_2026_brackets_are_the_t4127_thresholds_and_rates() -> None:
    data = SOURCE.get(FAMILY, 2026, BRACKETS)

    assert [(b.lower, b.rate, b.tax_at_start) for b in data.values.brackets] == COLUMNS
    assert data.values.up_to is None


def test_each_derived_constant_is_the_cumulative_tax_at_its_threshold() -> None:
    brackets = SOURCE.get(FAMILY, 2026, BRACKETS).values.brackets
    cumulative = D("0")
    for earlier, later in zip(brackets, brackets[1:], strict=False):
        cumulative += (later.lower - earlier.lower) * earlier.rate
        derived = cumulative.quantize(D("0.01"), rounding=ROUND_HALF_UP)

        assert later.tax_at_start == derived


def test_2026_brackets_rounding() -> None:
    data = SOURCE.get(FAMILY, 2026, BRACKETS)

    assert data.rounding == NO_ROUNDING
    assert data.values.tax_at_start_rounding == NO_ROUNDING


@pytest.mark.parametrize(
    ("amount", "lower"),
    [
        ("0.00", "0.00"),
        ("53003.00", "0.00"),
        ("53003.01", "53003.00"),
        ("106009.00", "53003.00"),
        ("106009.01", "106009.00"),
        ("172346.00", "106009.00"),
        ("172346.01", "172346.00"),
        ("1000000.00", "172346.00"),
    ],
)
def test_the_column_is_the_one_t4127_gives_for_the_amount(amount: str, lower: str) -> None:
    column = SOURCE.get(FAMILY, 2026, BRACKETS).values.column_for(D(amount))

    assert column.lower == D(lower)


def test_2026_brackets_sources() -> None:
    assert SOURCE.get(FAMILY, 2026, BRACKETS).sources == SOURCES


def test_2026_brackets_is_for_tax_year_2026() -> None:
    assert SOURCE.get(FAMILY, 2026, BRACKETS).tax_year == 2026


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = northwest_territories_packages().roots()[Namespace("ca-nt")]
    path = root / "parameters" / "brackets" / "2026.yaml"
    lines = path.read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER


def test_2025_brackets_is_unchanged() -> None:
    data = SOURCE.get(FAMILY, 2025, BRACKETS)

    assert [(b.lower, b.rate, b.tax_at_start) for b in data.values.brackets] == [
        (D("0.00"), D("0.059"), D("0.00")),
        (D("51964.00"), D("0.086"), D("3065.88")),
        (D("103930.00"), D("0.122"), D("7534.95")),
        (D("168967.00"), D("0.1405"), D("15469.47")),
    ]
    assert data.sources != SOURCES
