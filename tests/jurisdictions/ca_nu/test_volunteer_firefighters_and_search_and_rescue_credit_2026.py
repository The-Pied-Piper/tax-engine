"""The 2026 `ca-nu/volunteer_firefighters_and_search_and_rescue_credit` dataset, provisional.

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
FAMILY = "ca-nu/volunteer_firefighters_and_search_and_rescue_credit"
SOURCES = (
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5014-c/5014-c-25e.txt",
    "https://www.canada.ca/en/revenue-agency/services/forms-publications/payroll/t4127-payroll-deductions-formulas/t4127-jan/t4127-jan-payroll-deductions-formulas-computer-programs.html",
    "https://prod.gov.nu.ca/sites/default/files/documents/2021-10/income_tax_act-eng.pdf",
)
PROVISIONAL_HEADER = (
    "# Provisional: derived from the 2025 form text by indexing under the Act; to be conf"
    "irmed against the 2026 form text when CRA publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: UNCONFIRMED. Nunavut Income Tax Act s. 2.13 indexes s. 6.2(1); 722"
    " x 1.020 (T4127 Jan 2026 index 0.020) = 736 to the nearest dollar, half up (s. 2"
    ".13(3)), replacing the 2025 figure carried forward. No government page prints th"
    "e 2026 figure."
)


def test_2026_volunteer_firefighters_and_search_and_rescue_credit_value() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.values == Credit(amount=D("736"))


def test_2026_volunteer_firefighters_and_search_and_rescue_credit_rounding() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2026_volunteer_firefighters_and_search_and_rescue_credit_sources() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.sources == SOURCES


def test_2026_volunteer_firefighters_and_search_and_rescue_credit_is_for_tax_year_2026() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.tax_year == 2026


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = nunavut_packages().roots()[Namespace("ca-nu")]
    path = root / "parameters" / "volunteer_firefighters_and_search_and_rescue_credit" / "2026.yaml"
    lines = path.read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER


def test_2026_differs_from_2025() -> None:
    indexed = SOURCE.get(FAMILY, 2026, CREDIT)
    original = SOURCE.get(FAMILY, 2025, CREDIT)

    assert indexed.values != original.values
    assert indexed.rounding == original.rounding


def test_2025_volunteer_firefighters_and_search_and_rescue_credit_is_unchanged() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.values == Credit(amount=D("722"))
    assert data.sources == SOURCES[:1]
