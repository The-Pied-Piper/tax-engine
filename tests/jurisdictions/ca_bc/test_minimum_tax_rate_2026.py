"""The 2026 `ca-bc/minimum_tax_rate` dataset, provisional.

Income Tax Act (British Columbia) s. 4.68 multiplies the federal minimum tax carryover by the
appropriate percentage (the lowest rate in s. 4.1 (1), 5.6%) divided by the federal one (14%),
the quotient rounded to the nearest one-thousandth: 5.6 / 14 = 0.400. The 2025 figure 0.349 was
5.06 / 14.5. The 2026 BC428 is not yet published, so the file is provisional.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_bc.support import (
    british_columbia_packages,
    british_columbia_parameter_parsers,
)

# The source is built over its own packages.
SOURCE = YamlParameterSource(
    british_columbia_packages().roots(), british_columbia_parameter_parsers()
)
FAMILY = "ca-bc/minimum_tax_rate"
PROVISIONAL_HEADER = (
    "# Provisional: derived from the British Columbia Income Tax Act (current to "
    "December 15, 2026) and T4127; to be confirmed against the 2026 form text when "
    "CRA publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: Income Tax Act (British Columbia) s. 4.68 multiplies the federal "
    "minimum tax carryover by the appropriate percentage (the lowest rate in s. 4.1 "
    "(1), 5.6%) divided by the federal appropriate percentage (the lowest federal "
    "rate, 14%), the quotient rounded to the nearest one-thousandth (s. 4.68 (2)): "
    "5.6 / 14 = 0.400. It replaces the 2025 figure 0.349 (5.06 / 14.5)."
)


def test_2026_minimum_tax_rate_is_the_lowest_bc_rate_over_the_lowest_federal_rate() -> None:
    data = SOURCE.get(FAMILY, 2026, RATE)

    assert data.values == Rate(Decimal("0.400"))
    assert data.values.value == Decimal("0.056") / Decimal("0.14")


def test_2026_minimum_tax_rate_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, 2026, RATE)

    assert data.rounding == RoundTo(Decimal("0.01"), RoundingMode.HALF_UP)


def test_2026_minimum_tax_rate_cites_the_act_and_t4127() -> None:
    data = SOURCE.get(FAMILY, 2026, RATE)

    assert data.sources == (
        "https://www.bclaws.gov.bc.ca/civix/document/id/complete/statreg/96215_01",
        "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/t4127-jan/t4127-01-26e.pdf",
    )


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = british_columbia_packages().roots()[Namespace("ca-bc")]
    lines = (root / "parameters" / "minimum_tax_rate" / "2026.yaml").read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER
