"""The Schedule SK(S2) datasets (2025 and provisional 2026), checked against Schedule SK(S2)
(5008-S2, 2025).

Line 4: "Enter the amount from line 58360 of their Form SK428. (maximum $1,000)". Line 7: "Enter the
amount from line 26000 of their return on line 7 if it is $53,463 or less. If it is more than
$53,463, enter the result of the following calculation: Amount from line 8 of their Form SK428
divided by 10.5%". The 2025 figures are held as printed; 2026 carries the pension maximum forward
and takes the first bracket of 2026 for line 7, until the 2026 schedule is published. Both round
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
from tests.jurisdictions.ca_sk.support import saskatchewan_packages, saskatchewan_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(saskatchewan_packages().roots(), saskatchewan_parameter_parsers())
CENT = RoundTo(D("0.01"), RoundingMode.HALF_UP)


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_pension_income_amount_maximum_is_1000(year: int) -> None:
    data = SOURCE.get("ca-sk/s2_pension_income_amount_maximum", year, CREDIT)

    assert data.values == Credit(amount=D("1000"))
    assert data.rounding == CENT


@pytest.mark.parametrize(("year", "threshold"), [(2025, "53463"), (2026, "54532")])
def test_the_spouse_income_limit_is_the_first_bracket_at_10_5_percent(
    year: int, threshold: str
) -> None:
    data = SOURCE.get("ca-sk/s2_spouse_income_limit", year, THRESHOLD_RATE)

    assert data.values == ThresholdRate(threshold=D(threshold), rate=Rate(D("0.105")))
    assert data.rounding == CENT
