"""The 2026 `ca-nu/cost_of_living_supplement_maximum` dataset, provisional.

Pins the 2026 figure, rounding, sources and the two header comment lines of the file. The Nunavut
government income tax page states "Single parents with more than $60,000 in adjusted net income
can claim a refundable tax credit of up to $300" (2% of 15,000 over $60,000); to be confirmed
against the 2026 form text when CRA publishes it."""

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
    nunavut_packages().roots(), nunavut_parameter_parsers(), nunavut_units()
)
FAMILY = "ca-nu/cost_of_living_supplement_maximum"
SOURCES = ("https://www.gov.nu.ca/en/taxation-and-insurance/income-tax",)
PROVISIONAL_HEADER = (
    "# Provisional: taken from the Nunavut government page named in sources, not from a CRA"
    " form; to be confirmed against the 2026 form text when CRA publishes it."
)
DERIVATION_PREFIX = "# Derivation: carried forward unchanged from the 2025 file"


def test_2026_supplement_maximum_value() -> None:
    data = SOURCE.get(FAMILY, 2026, AMOUNT)

    assert data.values == Amount(D("300"))
    assert data.unit == nunavut_units().unit("ca/cad")


def test_2026_supplement_maximum_rounding_and_sources() -> None:
    data = SOURCE.get(FAMILY, 2026, AMOUNT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
    assert data.sources == SOURCES


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = nunavut_packages().roots()[Namespace("ca-nu")]
    lines = (
        (root / "parameters" / "cost_of_living_supplement_maximum" / "2026.yaml")
        .read_text()
        .splitlines()
    )

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1].startswith(DERIVATION_PREFIX)
