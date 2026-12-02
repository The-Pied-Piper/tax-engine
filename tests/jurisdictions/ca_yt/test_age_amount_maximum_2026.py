"""The 2026 `ca-yt/age_amount_maximum` dataset, provisional.

Pins the 2026 figure, rounding, sources, tax year and the two header comment lines of the file.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_yt.support import (
    yukon_packages,
    yukon_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(yukon_packages().roots(), yukon_parameter_parsers())
FAMILY = "ca-yt/age_amount_maximum"
SOURCES = (
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5011-c/5011-c-25e.txt",
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/td1/td1-26e.pdf",
)
PROVISIONAL_HEADER = (
    "# Provisional: taken from the 2025 form text named in sources; to be "
    "confirmed against the 2026 form text when CRA publishes it."
)
DERIVATION_HEADER = (
    '# Derivation: the federal 2026 TD1 (td1-26e, page 1, item 3) prints "$46,432'
    ' or less, enter $9,208", and Yukon prints the federal age amount maximum on '
    "line 10 (2025: $9,028, the same as the federal figure); the 2026 form is not"
    " yet published, so it is unconfirmed."
)


def test_2026_age_amount_maximum_value() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.values == Credit(amount=D("9208"))


def test_2026_age_amount_maximum_rounding() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2026_age_amount_maximum_sources() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.sources == SOURCES


def test_2026_age_amount_maximum_is_for_tax_year_2026() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.tax_year == 2026


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = yukon_packages().roots()[Namespace("ca-yt")]
    path = root / "parameters" / "age_amount_maximum" / "2026.yaml"
    lines = path.read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER


def test_2026_is_the_federal_2026_age_amount_maximum() -> None:
    federal = SOURCE.get("ca/age_maximum", 2026, CREDIT)

    assert SOURCE.get(FAMILY, 2026, CREDIT).values == federal.values


def test_2025_age_amount_maximum_is_unchanged() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.values == Credit(amount=D("9028"))
