"""The Schedule 2 datasets (2025 and provisional 2026), checked against Schedule 2 (5000-S2, 2025).

Line 7: "Enter the amount from line 26000 of their return on line 7 if it is $57,375 or less. If it
is more than $57,375, enter the result of the following calculation: amount from line 76 of their
return divided by 14.5%". 2026 takes the first federal bracket (58,523 at 14%) from T4127 (Jan
2026) until the 2026 schedule is published. Line 3: "(maximum $2,000)"; Note 2 on line 5: the
maximum tuition amount is $5,000. The 2026 maximums are the 2025 ones carried forward. Each rounds
half-up to the cent, the project's choice.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rate import Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.parameters.threshold_rate import THRESHOLD_RATE, ThresholdRate
from tax_engine.domain.registry import Namespace

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(), tax_engine.registrations.parameter_parsers()
)
CENT = RoundTo(D("0.01"), RoundingMode.HALF_UP)
INCOME_LIMIT = "ca/s2_spouse_income_limit"
PENSION_MAXIMUM = "ca/spouse_return_pension_income_amount_maximum"
S2_URL = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5000-s2/5000-s2-25e.txt"
T4127_URL = "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/t4127-jan/t4127-01-26e.pdf"


def _first_line(family: str, year: int) -> str:
    root = tax_engine.registrations.JURISDICTIONS.roots()[Namespace("ca")]
    path = root / "parameters" / family.split("/")[1] / f"{year}.yaml"
    return path.read_text(encoding="utf-8").splitlines()[0]


def test_the_2025_spouse_income_limit_is_57375_at_14_5_percent_and_cites_the_schedule() -> None:
    data = SOURCE.get(INCOME_LIMIT, 2025, THRESHOLD_RATE)

    assert data.values == ThresholdRate(threshold=D("57375"), rate=Rate(D("0.145")))
    assert data.rounding == CENT
    assert data.sources == (S2_URL,)


def test_the_2026_spouse_income_limit_is_58523_at_14_percent_and_provisional_from_t4127() -> None:
    data = SOURCE.get(INCOME_LIMIT, 2026, THRESHOLD_RATE)

    assert data.values == ThresholdRate(threshold=D("58523"), rate=Rate(D("0.14")))
    assert data.rounding == CENT
    assert data.sources == (T4127_URL,)
    assert _first_line(INCOME_LIMIT, 2026).startswith("# Provisional: ")


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_pension_income_amount_maximum_is_2000(year: int) -> None:
    data = SOURCE.get(PENSION_MAXIMUM, year, CREDIT)

    assert data.values == Credit(amount=D("2000"))
    assert data.rounding == CENT


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_designated_tuition_maximum_is_5000(year: int) -> None:
    data = SOURCE.get("ca/spouse_designated_tuition_maximum", year, CREDIT)

    assert data.values == Credit(amount=D("5000"))
    assert data.rounding == CENT


def test_the_2026_pension_income_amount_maximum_is_provisional() -> None:
    assert _first_line(PENSION_MAXIMUM, 2026).startswith("# Provisional: ")
