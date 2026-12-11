"""The 2026 `ca-sk/eligible_dependant_amount_base` dataset: provisional,
the SK428 line 14 base amount, 22,419, from
the Saskatchewan Ministry of Finance page "Personal income tax structure". Replace it when the 2026
SK428 is published.

Pins the 2026 figure, rounding, source, tax year and the two header comment lines of the file.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_sk.support import (
    saskatchewan_packages,
    saskatchewan_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(saskatchewan_packages().roots(), saskatchewan_parameter_parsers())
FAMILY = "ca-sk/eligible_dependant_amount_base"
SOURCES = (
    "https://www.saskatchewan.ca/residents/taxes-and-investments/personal-income-tax/"
    "personal-income-tax-structure",
)
PROVISIONAL_HEADER = (
    "# Provisional: taken from the Saskatchewan Ministry of Finance page "
    '"Personal income tax structure" (2026 figures; saved in cra-docs as '
    "2026-indexation/sk-pit-structure); to be confirmed against the 2026 form text when CRA "
    "publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: the page says to determine the spousal (or equivalent) credit, "
    "subtract your spouse's (or dependant's) net income from $22,419 and claim the "
    "remainder or $20,381, whichever is less; 22,419 is the 2026 line 14 base amount, as "
    "the 2025 line 14 base 21,440 is printed on SK428."
)


def test_2026_eligible_dependant_amount_base_value() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.values == Credit(amount=D("22419.00"))


def test_2026_eligible_dependant_amount_base_rounding() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2026_eligible_dependant_amount_base_sources() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.sources == SOURCES


def test_2026_eligible_dependant_amount_base_is_for_tax_year_2026() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.tax_year == 2026


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = saskatchewan_packages().roots()[Namespace("ca-sk")]
    lines = (
        (root / "parameters" / "eligible_dependant_amount_base" / "2026.yaml")
        .read_text()
        .splitlines()
    )

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER


def test_2025_eligible_dependant_amount_base_is_unchanged() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.values == Credit(amount=D("21440.00"))
    assert data.sources != SOURCES
