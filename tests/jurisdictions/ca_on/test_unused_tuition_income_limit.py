"""The `ca-on/unused_tuition_income_limit` datasets, Schedule ON(S11) (5006-s11-25e.txt) line 2:
"Enter the amount from line 26000 of your return on line 2 if it is $52,886 or less. If it is more
than $52,886, enter the result of the following calculation: Amount from line 8 of your Form ON428
divided by 5.05% =". 2026 is provisional (the 2026 schedule is not published).
"""

from __future__ import annotations

from decimal import Decimal

import pytest

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rate import Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.parameters.threshold_rate import THRESHOLD_RATE, ThresholdRate

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(), tax_engine.registrations.parameter_parsers()
)
FAMILY = "ca-on/unused_tuition_income_limit"


@pytest.mark.parametrize(("year", "threshold"), [(2025, "52886"), (2026, "53891")])
def test_the_threshold_and_the_5_05_percent_rate(year: int, threshold: str) -> None:
    data = SOURCE.get(FAMILY, year, THRESHOLD_RATE)

    assert data.values == ThresholdRate(rate=Rate(D("0.0505")), threshold=D(threshold))
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2025_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, 2025, THRESHOLD_RATE)

    assert data.sources == (
        "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5006-s11/5006-s11-25e.txt",
    )
