"""The 2026 `ca-nu/eligible_dependant_amount_base` dataset: the eligible dependant amount base.

The 2026 Form NU428 text is not yet published, so the figure is carried from the 2026 basic
personal amount (T4127 Table 8.2, Nunavut row, 19,659), as the 2025 base (19,274.00)
is the 2025 basic personal amount; the dataset header says so. A `credit` dataset, rounded
half-up to the cent like 2025.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_nu.support import (
    nunavut_packages,
    nunavut_parameter_parsers,
)

SOURCE = YamlParameterSource(nunavut_packages().roots(), nunavut_parameter_parsers())
FAMILY = "ca-nu/eligible_dependant_amount_base"
T4127_URL = "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/t4127-jan/t4127-01-26e.pdf"
PROVISIONAL_HEADER = (
    "# Provisional: carried forward from the 2026 basic personal amount (T4127, Jan 2026); to be "
    "confirmed against the 2026 form text when CRA publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: the 2025 line 14 base amount (19,274.00) is the 2025 basic personal amount "
    "(19,274, line 9); the 2026 base is taken as the 2026 basic personal amount, T4127 Table 8.2, "
    "Nunavut row (19,659, as printed), no rounding applied here."
)


def test_2026_amount_is_19659() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.values == Credit(amount=Decimal("19659.00"))


def test_2026_amount_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.rounding == RoundTo(Decimal("0.01"), RoundingMode.HALF_UP)


def test_2026_amount_cites_t4127_only() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.sources == (T4127_URL,)


def test_2026_amount_is_for_tax_year_2026() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.tax_year == 2026


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = nunavut_packages().roots()[Namespace("ca-nu")]
    lines = (
        (root / "parameters" / "eligible_dependant_amount_base" / "2026.yaml")
        .read_text()
        .splitlines()
    )

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER
