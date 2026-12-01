"""The `ca/northern_residency_rate` dataset, checked against Form T2222 (2025 edition).

Form T2222 Step 2 line 12: "Enter your net income from line 23600 of your return multiplied by
20%". Line 12 is a dollars-and-cents box, so the product rounds half-up to the cent on this
dataset. The 2026 form is not published, so 2026 carries the rate forward as provisional.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.core.capabilities.apply_rate import ApplyRate

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(),
    tax_engine.registrations.parameter_parsers(),
    tax_engine.registrations.units(),
)
FAMILY = "ca/northern_residency_rate"
T2222 = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/t2222/t2222-25e.txt"
PROVISIONAL_HEADER = (
    "# Provisional: taken from the 2025 form text named in sources; to be confirmed against the "
    "2026 form text when CRA publishes it."
)

# Made up for this test and not registered: net income and line 12.
NET_INCOME = AmountKind("ex/net_income")
LINE_12 = AmountKind("ex/line_12")


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_rate_is_20_percent_rounded_half_up_to_the_cent(year: int) -> None:
    data = SOURCE.get(FAMILY, year, RATE)

    assert data.values == Rate(D("0.20"))
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
    assert data.sources == (T2222,)


def test_the_2026_file_is_provisional() -> None:
    root = tax_engine.registrations.JURISDICTIONS.roots()[Namespace("ca")]
    text = (root / "parameters" / "northern_residency_rate" / "2026.yaml").read_text()

    assert text.splitlines()[0] == PROVISIONAL_HEADER


@pytest.mark.parametrize(
    ("net_income", "line_12"),
    [
        # 198,926.00 x 20% = 39,785.20, already in cents.
        ("198926.00", "39785.20"),
        # 0.03 x 20% = 0.006, rounded up to 0.01.
        ("0.03", "0.01"),
        # 0.02 x 20% = 0.004, rounded down to 0.00.
        ("0.02", "0.00"),
    ],
)
def test_20_percent_of_net_income_rounds_half_up_to_the_cent(net_income: str, line_12: str) -> None:
    capability = ApplyRate(SOURCE.get(FAMILY, 2025, RATE), NET_INCOME, LINE_12)

    result = capability.compute((Artifact(NET_INCOME, D(net_income)),))

    assert result.outputs == (Artifact(LINE_12, D(line_12)),)
