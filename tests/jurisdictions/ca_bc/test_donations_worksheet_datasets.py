"""The `ca-bc/donations_*` datasets of Worksheet BC428 (CRA 5010-D), "Line 58969 - Donations and
gifts": the $200 of line 2, the income threshold of line 5 and the rates of lines 7, 8 and 9.

2025 is as printed on the form. 2026 is provisional: the $200 and the 20.5% and 16.8% rates are
carried forward (T4127, Jul 2026, Table 8.1 prints the same two top bracket rates), the threshold
is T4127's lower bound of the top bracket (265,545) and line 9 is the 5.60% credit percentage of the
BC budget changes page. Rates round half-up to the cent, the project's choice.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_bc.support import (
    british_columbia_packages,
    british_columbia_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(
    british_columbia_packages().roots(), british_columbia_parameter_parsers()
)
CENT = RoundTo(D("0.01"), RoundingMode.HALF_UP)


@pytest.mark.parametrize(
    ("family", "year", "amount"),
    [
        ("ca-bc/donations_limit_line_2", 2025, "200.00"),
        ("ca-bc/donations_limit_line_2", 2026, "200.00"),
        ("ca-bc/donations_income_threshold_line_5", 2025, "259829.00"),
        ("ca-bc/donations_income_threshold_line_5", 2026, "265545.00"),
    ],
)
def test_the_printed_amounts_are_claimed_whole(family: str, year: int, amount: str) -> None:
    data = SOURCE.get(family, year, CREDIT)

    assert data.values == Credit(amount=D(amount))
    assert data.rounding == CENT


@pytest.mark.parametrize(
    ("family", "year", "rate"),
    [
        ("ca-bc/donations_rate_line_7", 2025, "0.205"),
        ("ca-bc/donations_rate_line_7", 2026, "0.205"),
        ("ca-bc/donations_rate_line_8", 2025, "0.168"),
        ("ca-bc/donations_rate_line_8", 2026, "0.168"),
        ("ca-bc/donations_rate_line_9", 2025, "0.0506"),
        ("ca-bc/donations_rate_line_9", 2026, "0.056"),
    ],
)
def test_the_printed_rates_round_half_up_to_the_cent(family: str, year: int, rate: str) -> None:
    data = SOURCE.get(family, year, RATE)

    assert data.values == Rate(D(rate))
    assert data.rounding == CENT
