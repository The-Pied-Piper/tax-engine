"""The 2026 `ca-nu/brackets` dataset, provisional.

Pins the 2026 figures, rounding, sources, tax year and the two header comment lines of the file.
The line 7 constants are derived as the cumulative tax at each threshold, to the cent half up,
and are checked here against that arithmetic and against the T4127 constants (KP: the
threshold x rate minus the constant).
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.brackets import BRACKETS
from tax_engine.domain.parameters.rounding import NO_ROUNDING
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_nu.support import nunavut_packages, nunavut_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(nunavut_packages().roots(), nunavut_parameter_parsers())
FAMILY = "ca-nu/brackets"
SOURCES = ("https://www.canada.ca/content/dam/cra-arc/formspubs/pub/t4127-jan/t4127-01-26e.pdf",)
PROVISIONAL_HEADER = (
    "# Provisional: taken from T4127 (Jan 2026); to be confirmed against the 2026 "
    "form text when CRA publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: thresholds and rates as printed in T4127 (Jan 2026) Table 8.1, "
    "Nunavut row (55,801 / 111,602 / 181,439; 4% / 7% / 9% / 11.5%; the July 2026 "
    "update changes nothing for Nunavut); tax_at_start calculated as the cumulative"
    " tax on the earlier brackets, rounded half-up to the cent (reproduces the 2025"
    " printed constants), because the 2026 line 7 constants are not yet published: "
    "column 2 = 55,801 x 4% = 2,232.04; column 3 = 2,232.04 + 55,801 x 7% "
    "(3,906.07) = 6,138.11; column 4 = 6,138.11 + 69,837 x 9% (6,285.33) = "
    "12,423.44. T4127 prints the constants KP 1,674 / 3,906 / 8,442; each equals "
    "the threshold x rate minus the constant above, to the dollar."
)
COLUMNS = [
    (D("0.00"), D("0.04"), D("0.00")),
    (D("55801.00"), D("0.07"), D("2232.04")),
    (D("111602.00"), D("0.09"), D("6138.11")),
    (D("181439.00"), D("0.115"), D("12423.44")),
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


def test_each_kp_equals_threshold_times_rate_minus_the_constant_to_the_dollar() -> None:
    brackets = SOURCE.get(FAMILY, 2026, BRACKETS).values.brackets
    printed_kp = [D("1674"), D("3906"), D("8442")]

    for column, kp in zip(brackets[1:], printed_kp, strict=True):
        assert column.tax_at_start is not None
        constant_from_tax_at_start = column.lower * column.rate - column.tax_at_start

        assert abs(constant_from_tax_at_start - kp) < 1


def test_2026_brackets_rounding() -> None:
    data = SOURCE.get(FAMILY, 2026, BRACKETS)

    assert data.rounding == NO_ROUNDING
    assert data.values.tax_at_start_rounding == NO_ROUNDING


@pytest.mark.parametrize(
    ("amount", "lower"),
    [
        ("0.00", "0.00"),
        ("55801.00", "0.00"),
        ("55801.01", "55801.00"),
        ("111602.00", "55801.00"),
        ("111602.01", "111602.00"),
        ("181439.00", "111602.00"),
        ("181439.01", "181439.00"),
        ("1000000.00", "181439.00"),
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
    root = nunavut_packages().roots()[Namespace("ca-nu")]
    path = root / "parameters" / "brackets" / "2026.yaml"
    lines = path.read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER


def test_2025_brackets_is_unchanged() -> None:
    data = SOURCE.get(FAMILY, 2025, BRACKETS)

    assert [(b.lower, b.rate, b.tax_at_start) for b in data.values.brackets] == [
        (D("0.00"), D("0.04"), D("0.00")),
        (D("54707.00"), D("0.07"), D("2188.28")),
        (D("109413.00"), D("0.09"), D("6017.70")),
        (D("177881.00"), D("0.115"), D("12179.82")),
    ]
    assert data.sources != SOURCES
