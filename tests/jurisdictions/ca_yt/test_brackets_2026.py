"""The 2026 `ca-yt/brackets` dataset, provisional.

Pins the 2026 figures, rounding, sources, tax year and the two header comment lines of the file.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.brackets import BRACKETS
from tax_engine.domain.parameters.rounding import NO_ROUNDING
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_yt.support import yukon_packages, yukon_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(yukon_packages().roots(), yukon_parameter_parsers())
FAMILY = "ca-yt/brackets"
SOURCES = (
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/t4127-jan/t4127-01-26e.pdf",
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/t4127-jul/t4127-jul-26e.pdf",
)
PROVISIONAL_HEADER = (
    "# Provisional: taken from T4127 (Jan 2026); to be confirmed against the 2026"
    " form text when CRA publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: thresholds 58,523 / 117,045 / 181,440 / 500,000 and rates 6.4%"
    " / 9% / 10.9% / 12.8% / 15% as printed in T4127 (Jan and Jul 2026) Table 8.1"
    " for Yukon (the first three thresholds are the 2025 printed thresholds "
    "57,375 / 114,750 / 177,882 x 1.02, rounded to the nearest dollar, half up: "
    "58,522.5 to 58,523, 117,045, 181,439.64 to 181,440; 500,000 is unchanged); "
    "tax_at_start calculated as the cumulative tax on the earlier brackets, "
    "exact, then rounded half-up to the cent, the way the 2025 printed constants "
    "come out (58,523 x 6.4% = 3,745.472, 3,745.47; plus 58,522 x 9% = 5,266.98, "
    "total 9,012.452, 9,012.45; plus 64,395 x 10.9% = 7,019.055, total "
    "16,031.507, 16,031.51; plus 318,560 x 12.8% = 40,775.68, total 56,807.187, "
    "56,807.19), because the 2026 line 7 constants are not yet published."
)


def test_2026_brackets_are_the_t4127_thresholds_and_rates() -> None:
    data = SOURCE.get(FAMILY, 2026, BRACKETS)

    assert [(b.lower, b.rate, b.tax_at_start) for b in data.values.brackets] == [
        (D("0.00"), D("0.064"), D("0.00")),
        (D("58523.00"), D("0.09"), D("3745.47")),
        (D("117045.00"), D("0.109"), D("9012.45")),
        (D("181440.00"), D("0.128"), D("16031.51")),
        (D("500000.00"), D("0.15"), D("56807.19")),
    ]
    assert data.values.up_to is None


def test_2026_brackets_rounding() -> None:
    data = SOURCE.get(FAMILY, 2026, BRACKETS)

    assert data.rounding == NO_ROUNDING
    assert data.values.tax_at_start_rounding == NO_ROUNDING


@pytest.mark.parametrize(
    ("amount", "lower"),
    [
        ("0.00", "0.00"),
        ("58523.00", "0.00"),
        ("58523.01", "58523.00"),
        ("117045.00", "58523.00"),
        ("117045.01", "117045.00"),
        ("181440.00", "117045.00"),
        ("181440.01", "181440.00"),
        ("500000.00", "181440.00"),
        ("500000.01", "500000.00"),
        ("1000000.00", "500000.00"),
    ],
)
def test_the_column_is_the_one_t4127_gives_for_the_amount(amount: str, lower: str) -> None:
    column = SOURCE.get(FAMILY, 2026, BRACKETS).values.column_for(D(amount))

    assert column.lower == D(lower)


@pytest.mark.parametrize(
    ("lower", "tax"),
    [
        ("58523", "3745.472"),
        ("117045", "9012.452"),
        ("181440", "16031.507"),
        ("500000", "56807.187"),
    ],
)
def test_each_constant_is_the_cumulative_tax_at_its_lower_bound_to_the_cent(
    lower: str, tax: str
) -> None:
    brackets = SOURCE.get(FAMILY, 2026, BRACKETS).values.brackets
    cumulative = D(0)
    for earlier, later in zip(brackets, brackets[1:], strict=False):
        cumulative += (later.lower - earlier.lower) * earlier.rate
        if later.lower == D(lower):
            break

    assert cumulative == D(tax)
    assert later.tax_at_start == cumulative.quantize(D("0.01"), rounding="ROUND_HALF_UP")


@pytest.mark.parametrize(
    ("printed_2025", "threshold_2026"),
    [("57375", "58523"), ("114750", "117045"), ("177882", "181440")],
)
def test_each_threshold_is_the_2025_printed_threshold_indexed_by_2_percent(
    printed_2025: str, threshold_2026: str
) -> None:
    indexed = (D(printed_2025) * D("1.02")).quantize(D("1"), rounding="ROUND_HALF_UP")

    assert indexed == D(threshold_2026)


def test_2026_brackets_sources() -> None:
    data = SOURCE.get(FAMILY, 2026, BRACKETS)

    assert data.sources == SOURCES


def test_2026_brackets_is_for_tax_year_2026() -> None:
    data = SOURCE.get(FAMILY, 2026, BRACKETS)

    assert data.tax_year == 2026


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = yukon_packages().roots()[Namespace("ca-yt")]
    path = root / "parameters" / "brackets" / "2026.yaml"
    lines = path.read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER


def test_2025_brackets_are_unchanged() -> None:
    data = SOURCE.get(FAMILY, 2025, BRACKETS)

    assert [(b.lower, b.rate, b.tax_at_start) for b in data.values.brackets] == [
        (D("0.00"), D("0.064"), D("0.00")),
        (D("57375.00"), D("0.09"), D("3672.00")),
        (D("114750.00"), D("0.109"), D("8835.75")),
        (D("177882.00"), D("0.128"), D("15717.14")),
        (D("500000.00"), D("0.15"), D("56948.24")),
    ]
    assert data.sources != SOURCES
