"""The Schedule BC(S2) datasets (2025 and provisional 2026), checked against Schedule BC(S2)
(5010-S2, 2025).

Line 2: "Enter the amount from line 58360 of their Form BC428. (maximum $1,000)". Line 6: "Enter the
amount from line 26000 of their return on line 6 if it is $49,279 or less. If it is more than
$49,279, enter the result of the following calculation: Amount from line 8 or line 15 of
their Form BC428 divided by 5.06%". The 2025 figures are held as printed; 2026 carries the pension
maximum forward and takes the first bracket of 2026 for line 6, until the 2026 schedule is
published. Both round half-up to the cent, the project's choice.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rate import Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.parameters.threshold_rate import THRESHOLD_RATE, ThresholdRate
from tests.jurisdictions.ca_bc.support import (
    british_columbia_packages,
    british_columbia_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(
    british_columbia_packages().roots(), british_columbia_parameter_parsers()
)
CENT = RoundTo(D("0.01"), RoundingMode.HALF_UP)


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_pension_income_amount_maximum_is_1000(year: int) -> None:
    data = SOURCE.get("ca-bc/s2_pension_income_amount_maximum", year, CREDIT)

    assert data.values == Credit(amount=D("1000"))
    assert data.rounding == CENT


@pytest.mark.parametrize(
    ("year", "threshold", "rate"), [(2025, "49279", "0.0506"), (2026, "50363", "0.056")]
)
def test_the_spouse_income_limit_is_the_first_bracket_at_its_rate(
    year: int, threshold: str, rate: str
) -> None:
    data = SOURCE.get("ca-bc/s2_spouse_income_limit", year, THRESHOLD_RATE)

    assert data.values == ThresholdRate(threshold=D(threshold), rate=Rate(D(rate)))
    assert data.rounding == CENT
