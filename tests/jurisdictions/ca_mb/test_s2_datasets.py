"""The Schedule MB(S2) datasets (2025 and provisional 2026), checked against Schedule MB(S2)
(5007-S2, 2025).

Line 2: "Enter the amount from line 58360 of their Form MB428. (maximum $1,000)". Line 6: "Enter the
amount from line 26000 of their return on line 6 if it is $47,000 or less. If it is more than
$47,000, enter the result of the following calculation: Amount from line 8 of their Form MB428
divided by 10.8%". The figures are held as printed; 2026 carries them forward until the 2026
schedule is published. Both round half-up to the cent, the project's choice.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rate import Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.parameters.threshold_rate import THRESHOLD_RATE, ThresholdRate
from tests.jurisdictions.ca_mb.support import manitoba_packages, manitoba_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(manitoba_packages().roots(), manitoba_parameter_parsers())
CENT = RoundTo(D("0.01"), RoundingMode.HALF_UP)


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_pension_income_amount_maximum_is_1000(year: int) -> None:
    data = SOURCE.get("ca-mb/s2_pension_income_amount_maximum", year, CREDIT)

    assert data.values == Credit(amount=D("1000"))
    assert data.rounding == CENT


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_spouse_income_limit_is_47000_at_10_8_percent(year: int) -> None:
    data = SOURCE.get("ca-mb/s2_spouse_income_limit", year, THRESHOLD_RATE)

    assert data.values == ThresholdRate(threshold=D("47000"), rate=Rate(D("0.108")))
    assert data.rounding == CENT
