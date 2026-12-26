"""The Schedule YT(S2) datasets (2025 and provisional 2026), checked against Schedule YT(S2)
(5011-S2, 2025).

Line 3: "Enter the amount from line 58360 of their Form YT428. (maximum $2,000)". Line 7: "Enter the
amount from line 26000 of their return on line 7 if it is $57,375 or less. If it is more than
$57,375, enter the result of the following calculation: Amount from line 8 of their Form YT428
divided by 6.4%". The 2025 figures are held as printed; 2026 takes the first Yukon bracket's upper
bound (58,523) and carries the rest forward until the 2026 schedule is published. Both round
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
from tests.jurisdictions.ca_yt.support import yukon_packages, yukon_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(yukon_packages().roots(), yukon_parameter_parsers())
CENT = RoundTo(D("0.01"), RoundingMode.HALF_UP)


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_pension_income_amount_maximum_is_2000(year: int) -> None:
    data = SOURCE.get("ca-yt/s2_pension_income_amount_maximum", year, CREDIT)

    assert data.values == Credit(amount=D("2000"))
    assert data.rounding == CENT


@pytest.mark.parametrize(("year", "threshold"), [(2025, "57375"), (2026, "58523")])
def test_the_spouse_income_limit_is_the_first_bracket_at_6_4_percent(
    year: int, threshold: str
) -> None:
    data = SOURCE.get("ca-yt/s2_spouse_income_limit", year, THRESHOLD_RATE)

    assert data.values == ThresholdRate(threshold=D(threshold), rate=Rate(D("0.064")))
    assert data.rounding == CENT
