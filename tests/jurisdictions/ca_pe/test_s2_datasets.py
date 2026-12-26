"""The Schedule PE(S2) datasets (2025 and provisional 2026), checked against Schedule PE(S2)
(5002-S2, 2025).

Line 2: "Enter the amount from line 58360 of their Form PE428. (maximum $1,000)". Line 6: "Enter the
amount from line 26000 of their return on line 6 if it is $33,328 or less. If it is more than
$33,328, enter the result of the following calculation: Amount from line 8 of their Form PE428
divided by 9.5%". The 2025 figures are held as printed; 2026 carries the pension maximum forward
and takes the first bracket of 2026 for line 6, until the 2026 schedule is published. Both round
half-up to the cent, the project's choice.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rate import Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.parameters.threshold_rate import THRESHOLD_RATE, ThresholdRate
from tests.jurisdictions.ca_pe.support import (
    prince_edward_island_packages,
    prince_edward_island_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(
    prince_edward_island_packages().roots(), prince_edward_island_parameter_parsers()
)
CENT = RoundTo(D("0.01"), RoundingMode.HALF_UP)


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_pension_income_amount_maximum_is_1000(year: int) -> None:
    data = SOURCE.get("ca-pe/s2_pension_income_amount_maximum", year, CREDIT)

    assert data.values == Credit(amount=D("1000"))
    assert data.rounding == CENT


@pytest.mark.parametrize(("year", "threshold"), [(2025, "33328"), (2026, "33928")])
def test_the_spouse_income_limit_is_the_first_bracket_at_9_5_percent(
    year: int, threshold: str
) -> None:
    data = SOURCE.get("ca-pe/s2_spouse_income_limit", year, THRESHOLD_RATE)

    assert data.values == ThresholdRate(threshold=D(threshold), rate=Rate(D("0.095")))
    assert data.rounding == CENT
