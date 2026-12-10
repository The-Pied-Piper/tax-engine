"""The `ca/donations_credit_rate_line_20`, `_21` and `_22` datasets, checked against Schedule 9.

Schedule 9 (5000-S9, 2025) prints the three rates: line 20 "multiplied by 33%", line 21 "multiplied
by 29%" and line 22 "multiplied by 14.5%". Each product is a dollars-and-cents box, so it rounds
half-up to the cent, the project's choice, as the form states no rounding rule. The 2026 files are
provisional carry-forwards, except line 22, which prints the lowest federal rate: 14% for 2026
(T4127, 122nd edition, the same figure as `ca/credit_rate`).
"""

from __future__ import annotations

from decimal import Decimal

import pytest

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(), tax_engine.registrations.parameter_parsers()
)
SCHEDULE_9_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5000-s9/5000-s9-25e.txt"


@pytest.mark.parametrize(
    ("line", "year", "rate"),
    [
        (20, 2025, "0.33"),
        (21, 2025, "0.29"),
        (22, 2025, "0.145"),
        (20, 2026, "0.33"),
        (21, 2026, "0.29"),
        (22, 2026, "0.14"),
    ],
)
def test_the_rate_is_the_one_printed_on_the_line_rounded_to_the_cent(
    line: int, year: int, rate: str
) -> None:
    data = SOURCE.get(f"ca/donations_credit_rate_line_{line}", year, RATE)

    assert data.values == Rate(D(rate))
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
    assert data.tax_year == year
    assert SCHEDULE_9_TEXT in data.sources


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_top_up_rate_and_threshold_are_the_worksheet_figures(year: int) -> None:
    # Federal Worksheet 5000-D1, "Line 34990 - Top-up tax credit": lines 4 and 6.
    assert SOURCE.get("ca/top_up_rate", year, RATE).values == Rate(D("0.0345"))
    assert SOURCE.get("ca/top_up_threshold", year, CREDIT).values == Credit(amount=D("8319.38"))
