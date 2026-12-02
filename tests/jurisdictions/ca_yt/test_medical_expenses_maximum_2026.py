"""The 2026 `ca-yt/medical_expenses_maximum` dataset, provisional.

Pins the 2026 figure, rounding, sources, tax year and the two header comment lines of the file.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_yt.support import (
    yukon_packages,
    yukon_parameter_parsers,
    yukon_units,
)

D = Decimal
SOURCE = YamlParameterSource(yukon_packages().roots(), yukon_parameter_parsers(), yukon_units())
FAMILY = "ca-yt/medical_expenses_maximum"
SOURCES = (
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5011-c/5011-c-25e.txt",
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/t4127-jan/t4127-01-26e.pdf",
)
PROVISIONAL_HEADER = (
    "# Provisional: taken from the 2025 form text named in sources; to be "
    "confirmed against the 2026 form text when CRA publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: UNCONFIRMED. The 2025 form prints $2,834 (line 39); no 2026 "
    "source for this figure has been seen. Indexed by the Yukon factor 2.0% "
    "(printed in T4127 Jan 2026): 2,834 x 1.02 = 2,890.68, rounded to the nearest"
    " dollar, half up, 2,891. It has no effect on a salary-only take-home: line "
    "40 floors at 0 while line 35 is blank."
)


def test_2026_medical_expenses_maximum_value() -> None:
    data = SOURCE.get(FAMILY, 2026, AMOUNT)

    assert data.values == Amount(D("2891"))
    assert data.unit == yukon_units().unit("ca/cad")


def test_2026_medical_expenses_maximum_rounding() -> None:
    data = SOURCE.get(FAMILY, 2026, AMOUNT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2026_medical_expenses_maximum_sources() -> None:
    data = SOURCE.get(FAMILY, 2026, AMOUNT)

    assert data.sources == SOURCES


def test_2026_medical_expenses_maximum_is_for_tax_year_2026() -> None:
    data = SOURCE.get(FAMILY, 2026, AMOUNT)

    assert data.tax_year == 2026


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = yukon_packages().roots()[Namespace("ca-yt")]
    path = root / "parameters" / "medical_expenses_maximum" / "2026.yaml"
    lines = path.read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER


def test_2026_is_the_2025_printed_figure_indexed_by_2_percent_to_the_nearest_dollar() -> None:
    printed_2025 = SOURCE.get(FAMILY, 2025, AMOUNT).values.value

    assert printed_2025 == D("2834")
    assert printed_2025 * D("1.02") == D("2890.68")
    assert (printed_2025 * D("1.02")).quantize(D("1"), rounding="ROUND_HALF_UP") == D("2891")
