"""The 2026 `ca-nu/cost_of_living_supplement_maximum` dataset, provisional.

Pins the 2026 figure, rounding, sources and the two header comment lines of the file. Income Tax
Act (Nunavut) s. 4.1(1.3): "a single parent may deduct from tax otherwise payable under this Act an
amount equal to 2% of the portion of the individual's net income that exceeds $60,000 to a maximum
of $255.12." s. 2.13 does not index s. 4.1. The 2025 Form NU479 line 13 prints the same figure; to
be confirmed against the 2026 form text when CRA publishes it."""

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
SOURCES = (
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5014-tc/5014-tc-25e.txt",
    "https://www.nunavutlegislation.ca/en/consolidated-law/income-tax-act-consolidation",
)
PROVISIONAL_HEADER = (
    "# Provisional: taken from the Nunavut Income Tax Act and the 2025 form text named in sources;"
    " to be confirmed against the 2026 form text when CRA publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: 255.12 is the fixed maximum of Nunavut Income Tax Act s. 4.1(1.3), which s. 2.13"
    " does not index; the 2025 form prints the same figure."
)


def test_2026_supplement_maximum_value() -> None:
    data = SOURCE.get(FAMILY, 2026, AMOUNT)

    assert data.values == Amount(D("255.12"))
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
    assert lines[1] == DERIVATION_HEADER
