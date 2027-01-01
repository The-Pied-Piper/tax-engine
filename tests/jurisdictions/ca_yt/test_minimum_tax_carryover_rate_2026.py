"""The 2026 `ca-yt/minimum_tax_carryover_rate` dataset, provisional.

Yukon Income Tax Act s. 6 (38) "A" is Yukon's lowest rate (6.4%) over the federal one (14%):
6.4 / 14 = 45.714...%, held as 45.71% like the 2025 form's 44.14%.
The 2025 figure 44.14% was 6.4 / 14.5.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_yt.support import (
    yukon_packages,
    yukon_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(yukon_packages().roots(), yukon_parameter_parsers())
FAMILY = "ca-yt/minimum_tax_carryover_rate"
SOURCES = (
    "https://laws.yukon.ca/cms/images/LEGISLATION/PRINCIPAL/2002/2002-0118/2002-0118.pdf",
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/t4127-jan/t4127-01-26e.pdf",
)
PROVISIONAL_HEADER = (
    "# Provisional: derived from the Yukon Income Tax Act s. 6 (38) as amended by SY 2025 c. 6 "
    "(transition rule s. 6 (1)) and T4127; to be confirmed against the 2026 form text when CRA "
    "publishes it."
)

DERIVATION_HEADER = (
    "# Derivation: for minimum tax from years ending before 2025, Yukon Income Tax "
    'Act s. 6 (38) "A" is Yukon\'s lowest rate (6.4%) divided by the federal lowest '
    "rate (14%): 6.4 / 14 = 45.714...%, expressed here as 45.71% (0.4571), to the "
    "hundredth of a percent as the 2025 form prints 44.14%. It replaces the 2025 "
    'figure 44.14% (6.4 / 14.5). The part for minimum tax from 2025 onward ("C", '
    "9.00 / 20.5 = 43.9%) is not modelled: carryover from 2025 or later is "
    "overstated by about 1.8 points until the 2026 YT428 shows how line 55 splits."
)


def test_2026_minimum_tax_carryover_rate_value() -> None:
    data = SOURCE.get(FAMILY, 2026, RATE)

    assert data.values == Rate(D("0.4571"))
    assert (D("0.064") / D("0.14")).quantize(D("0.0001")) == data.values.value


def test_2026_minimum_tax_carryover_rate_rounding() -> None:
    data = SOURCE.get(FAMILY, 2026, RATE)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2026_minimum_tax_carryover_rate_sources() -> None:
    data = SOURCE.get(FAMILY, 2026, RATE)

    assert data.sources == SOURCES


def test_2026_minimum_tax_carryover_rate_is_for_tax_year_2026() -> None:
    data = SOURCE.get(FAMILY, 2026, RATE)

    assert data.tax_year == 2026


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = yukon_packages().roots()[Namespace("ca-yt")]
    path = root / "parameters" / "minimum_tax_carryover_rate" / "2026.yaml"
    lines = path.read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER


def test_2025_minimum_tax_carryover_rate_is_unchanged() -> None:
    assert SOURCE.get(FAMILY, 2025, RATE).values == Rate(D("0.4414"))
