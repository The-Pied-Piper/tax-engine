"""The `ca-nb/unused_tuition_income_limit` datasets (2025 and provisional 2026), Schedule NB(S11)
line 4 (5004-S11, 2025).

"Enter the amount from line 26000 of your return on line 4 if it is $51,306 or less. If it is more
than $51,306, enter the result of the following calculation: Amount from line 8 of your Form NB428
divided by 9.4% =". The 2025 figures are held as printed; 2026 takes the first bracket of 2026
until the 2026 schedule is published. Both round half-up to the cent, the project's choice, as the
form states no rounding rule.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rate import Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.parameters.threshold_rate import THRESHOLD_RATE, ThresholdRate
from tests.jurisdictions.ca_nb.support import (
    new_brunswick_packages,
    new_brunswick_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(new_brunswick_packages().roots(), new_brunswick_parameter_parsers())


@pytest.mark.parametrize(("year", "threshold"), [(2025, "51306"), (2026, "52333")])
def test_the_income_limit_is_the_first_bracket_at_9_4_percent(year: int, threshold: str) -> None:
    data = SOURCE.get("ca-nb/unused_tuition_income_limit", year, THRESHOLD_RATE)

    assert data.values == ThresholdRate(threshold=D(threshold), rate=Rate(D("0.094")))
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
