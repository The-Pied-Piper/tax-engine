"""The 2026 `ca-nt/medical_expenses_maximum` dataset, provisional.

Pins the 2026 figure, rounding, sources, tax year and the two header comment lines of the file,
and that it equals the federal ceiling.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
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
FAMILY = "ca-nt/medical_expenses_maximum"
SOURCES = (
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5012-c/5012-c-25e.txt",
    "https://www.canada.ca/en/revenue-agency/services/tax/individuals/frequently-asked-questi"
    "ons-individuals/adjustment-personal-income-tax-benefit-amounts.html",
    "https://gnwt.ca/sites/default/files/legacy_justice/files/legislation/income-tax/income-t"
    "ax.a.pdf",
)
PROVISIONAL_HEADER = (
    '# Provisional: taken from the CRA page "Indexation adjustment for personal income '
    'tax and benefit amounts" (2026); to be confirmed against the 2026 form text when CRA '
    "publishes it."
)
DERIVATION_HEADER = (
    '# Derivation: 2890 as published for 2026 on the CRA page, row "Medical expense tax '
    'credit (3% of net income ceiling)" (page dated 2026-11-26, fetched 9 Dec 2026). The '
    "Northwest Territories Income Tax Act agrees: s.2.23(c) prints $1,813, the federal "
    "2004 ceiling, and indexing it as s.2.13(2) does, on the unrounded amount, gives "
    "2,890.48 for 2026, so 2,890 (s.2.13(5)); this also gives the figures printed on "
    "NT428 for 2019 to 2025. The 1,677.5109 in s.2.13(7)(b), tied to an earlier $1,678, "
    "would give a dollar more for 2019 to 2024. The 2026 form is not yet published, so it "
    "is unconfirmed."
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
    root = northwest_territories_packages().roots()[Namespace("ca-nt")]
    path = root / "parameters" / "medical_expenses_maximum" / "2026.yaml"
    lines = path.read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER


def test_2026_maximum_is_the_published_federal_ceiling() -> None:
    federal = SOURCE.get("ca/medical_threshold_ceiling", 2026, AMOUNT)

    assert SOURCE.get(FAMILY, 2026, AMOUNT).values == federal.values


def test_2025_medical_expenses_maximum_is_unchanged() -> None:
    data = SOURCE.get(FAMILY, 2025, AMOUNT)

    assert data.values == Amount(D("2834"))
    assert data.sources == (
        "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5012-c/5012-c-25e.txt",
    )
