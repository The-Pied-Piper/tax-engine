"""The 2026 `ca-nu/disability_amount_self` dataset, provisional.

Pins the 2026 figure, rounding, sources, tax year and the two header comment lines of the file.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_nu.support import nunavut_packages, nunavut_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(nunavut_packages().roots(), nunavut_parameter_parsers())
FAMILY = "ca-nu/disability_amount_self"
SOURCES = (
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5014-c/5014-c-25e.txt",
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/td1nu/td1nu-26e.pdf",
)
PROVISIONAL_HEADER = (
    "# Provisional: taken from the CRA 2026 TD1NU named in sources; to be confirmed a"
    "gainst the 2026 form text when CRA publishes it."
)
DERIVATION_HEADER = (
    '# Derivation: 16,733 as printed on the CRA 2026 TD1NU (item 5, "enter $16,733"),'
    " replacing the 2025 figure 16,405 carried forward; it is 16,405 x 1.020 (Nunavut"
    " Income Tax Act s. 2.13 indexes s. 2.24; T4127 Jan 2026 index 0.020). The 2026 f"
    "orm is not yet published."
)


def test_2026_disability_amount_self_value() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.values == Credit(amount=D("16733"))


def test_2026_disability_amount_self_rounding() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2026_disability_amount_self_sources() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.sources == SOURCES


def test_2026_disability_amount_self_is_for_tax_year_2026() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.tax_year == 2026


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = nunavut_packages().roots()[Namespace("ca-nu")]
    path = root / "parameters" / "disability_amount_self" / "2026.yaml"
    lines = path.read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER


def test_2026_differs_from_2025() -> None:
    indexed = SOURCE.get(FAMILY, 2026, CREDIT)
    original = SOURCE.get(FAMILY, 2025, CREDIT)

    assert indexed.values != original.values
    assert indexed.rounding == original.rounding


def test_2025_disability_amount_self_is_unchanged() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.values == Credit(amount=D("16405"))
    assert data.sources == SOURCES[:1]
