"""The 2026 `ca-mb/homeowners_credit_base_amount` dataset, provisional.

Pins the 2026 figure, rounding, sources, tax year, and the two header comment lines of the file.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_mb.support import manitoba_packages, manitoba_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(manitoba_packages().roots(), manitoba_parameter_parsers())
FAMILY = "ca-mb/homeowners_credit_base_amount"
SOURCES = ("https://www.gov.mb.ca/asset_library/en/budget2026/budget2026.pdf",)
PROVISIONAL_HEADER = (
    "# Provisional: taken from Manitoba Budget 2026 (Tax Measures, pages 144 to 145, "
    "Homeowners Affordability Tax Credit), fetched 9 Dec 2026; to be confirmed against "
    "the 2026 form text when CRA publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: the budget states the credit was increased to $1,600 in 2026 (1,700 is "
    "for 2027, not used); the 2025 form printed 1,500 on line 23."
)


def test_2026_homeowners_credit_base_amount_value() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.values == Credit(amount=D("1600"))


def test_2026_homeowners_credit_base_amount_rounding() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2026_homeowners_credit_base_amount_sources() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.sources == SOURCES


def test_2026_homeowners_credit_base_amount_is_for_tax_year_2026() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.tax_year == 2026


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = manitoba_packages().roots()[Namespace("ca-mb")]
    lines = (
        (root / "parameters" / "homeowners_credit_base_amount" / "2026.yaml")
        .read_text()
        .splitlines()
    )

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER
