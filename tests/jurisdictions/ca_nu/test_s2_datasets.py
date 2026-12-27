"""The Schedule NU(S2) datasets (2025 and provisional 2026), checked against Schedule NU(S2)
(5014-S2, 2025).

Line 3: "Enter the amount from line 58360 of their Form NU428. (maximum $2,000)". Line 7: "Enter the
amount from line 26000 of their return on line 7 if it is $54,707 or less. If it is more than
$54,707, enter the result of the following calculation: Amount from line 8 of their Form NU428
divided by 4%". The figures are held as printed; 2026 carries the pension maximum forward and
takes the first bracket from T4127 until the 2026 schedule is published. Both round half-up to the
cent, the project's choice.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rate import Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.parameters.threshold_rate import THRESHOLD_RATE, ThresholdRate
from tests.jurisdictions.ca_nu.support import nunavut_packages, nunavut_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(nunavut_packages().roots(), nunavut_parameter_parsers())
# 2026 is the first bracket of T4127 (Jan 2026), provisional until the schedule is published.
THRESHOLDS = {2025: "54707", 2026: "55801"}
CENT = RoundTo(D("0.01"), RoundingMode.HALF_UP)


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_pension_income_amount_maximum_is_2000(year: int) -> None:
    data = SOURCE.get("ca-nu/s2_pension_income_amount_maximum", year, CREDIT)

    assert data.values == Credit(amount=D("2000"))
    assert data.rounding == CENT


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_spouse_income_limit_is_the_first_bracket_at_4_percent(year: int) -> None:
    data = SOURCE.get("ca-nu/s2_spouse_income_limit", year, THRESHOLD_RATE)

    assert data.values == ThresholdRate(threshold=D(THRESHOLDS[year]), rate=Rate(D("0.04")))
    assert data.rounding == CENT
