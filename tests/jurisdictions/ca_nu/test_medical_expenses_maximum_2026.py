"""The 2026 `ca-nu/medical_expenses_maximum` dataset, provisional.

Pins the 2026 figure, rounding, sources, tax year and the two header comment lines of the file.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_nu.support import (
    nunavut_packages,
    nunavut_parameter_parsers,
    nunavut_units,
)

D = Decimal
SOURCE = YamlParameterSource(
    nunavut_packages().roots(),
    nunavut_parameter_parsers(),
    nunavut_units(),
)
FAMILY = "ca-nu/medical_expenses_maximum"
SOURCES = (
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5014-c/5014-c-25e.txt",
    "https://www.canada.ca/en/revenue-agency/services/tax/individuals/frequently-asked-questions-individuals/adjustment-personal-income-tax-benefit-amounts.html",
    "https://prod.gov.nu.ca/sites/default/files/documents/2021-10/income_tax_act-eng.pdf",
)
PROVISIONAL_HEADER = (
    "# Provisional: taken from the CRA indexation page named in sources; to be confir"
    "med against the 2026 form text when CRA publishes it."
)
DERIVATION_HEADER = (
    '# Derivation: 2890 as published for 2026 on the CRA indexation page (row "Medica'
    'l expense tax credit (3% of net income ceiling)"), replacing the 2025 figure 283'
    "4 carried forward. Nunavut Income Tax Act s. 2.23 applies federal s. 118.2 with "
    "the federal s. 117.1 adjustments, so the limit is the federal ceiling. The 2026 "
    "form is not yet published."
)


def test_2026_medical_expenses_maximum_value() -> None:
    data = SOURCE.get(FAMILY, 2026, AMOUNT)

    assert data.values == Amount(D("2890"))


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
    root = nunavut_packages().roots()[Namespace("ca-nu")]
    path = root / "parameters" / "medical_expenses_maximum" / "2026.yaml"
    lines = path.read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER


def test_2026_differs_from_2025() -> None:
    indexed = SOURCE.get(FAMILY, 2026, AMOUNT)
    original = SOURCE.get(FAMILY, 2025, AMOUNT)

    assert indexed.values != original.values
    assert indexed.rounding == original.rounding


def test_2025_medical_expenses_maximum_is_unchanged() -> None:
    data = SOURCE.get(FAMILY, 2025, AMOUNT)

    assert data.values == Amount(D("2834"))
    assert data.sources == SOURCES[:1]
