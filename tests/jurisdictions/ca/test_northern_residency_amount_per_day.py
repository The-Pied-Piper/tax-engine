"""The `ca/northern_residency_amount_per_day` dataset, checked against Form T2222 (2025 edition).

Form T2222 Step 2, Zone A: "Basic residency amount. Line 1: Enter the number of days you lived in a
prescribed northern zone in 2025 multiplied by $11.00. Additional residency amount. Line 2: Enter
the number of days you qualify for the additional residency amount in 2025 multiplied by $11.00."
The $11.00 is one printed figure shared by both lines, read per day. Lines 1 and 2 are
dollars-and-cents boxes, so the product rounds half-up to the cent on this dataset. The 2026 form is
not published, so 2026 carries the figure forward as provisional.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.core.capabilities.per_unit_amount import PerUnitAmount

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(),
    tax_engine.registrations.parameter_parsers(),
    tax_engine.registrations.units(),
)
FAMILY = "ca/northern_residency_amount_per_day"
T2222 = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/t2222/t2222-25e.txt"
PROVISIONAL_HEADER = (
    "# Provisional: taken from the 2025 form text named in sources; to be confirmed against the "
    "2026 form text when CRA publishes it."
)

# Made up for this test and not registered: the line's product.
LINE = AmountKind("ex/line")


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_amount_per_day_is_11_dollars_rounded_half_up_to_the_cent(year: int) -> None:
    data = SOURCE.get(FAMILY, year, AMOUNT)

    assert data.values == Amount(D("11.00"))
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
    assert data.sources == (T2222,)


def test_the_2026_file_is_provisional() -> None:
    root = tax_engine.registrations.JURISDICTIONS.roots()[Namespace("ca")]
    lines = (root / "parameters" / "northern_residency_amount_per_day" / "2026.yaml").read_text()

    assert lines.splitlines()[0] == PROVISIONAL_HEADER


def test_365_days_at_the_amount_per_day_is_4015_dollars() -> None:
    days = CountKind("ex/days_count")
    capability = PerUnitAmount(SOURCE.get(FAMILY, 2025, AMOUNT), days, LINE)

    result = capability.compute((Artifact(days, 365),))

    assert result.outputs == (Artifact(LINE, D("4015.00")),)
