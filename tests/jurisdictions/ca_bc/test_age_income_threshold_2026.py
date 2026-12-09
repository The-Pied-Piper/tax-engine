"""The 2026 `ca-bc/age_income_threshold` dataset, Worksheet BC428
(5010-d-25e.txt), Line 3 "Income threshold 43,169.00" on the 2025 form:
that figure indexed by 1.022 to 44,119.00 (provisional),
claimed whole (the `credit` kind). Rounds half-up to the cent, the project's choice, as the form
states no rounding rule.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_bc.support import (
    british_columbia_packages,
    british_columbia_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(
    british_columbia_packages().roots(), british_columbia_parameter_parsers()
)
FAMILY = "ca-bc/age_income_threshold"
YEAR = 2026


def test_2026_age_income_threshold_is_44119_00() -> None:
    data = SOURCE.get(FAMILY, YEAR, CREDIT)

    assert data.values == Credit(amount=D("44119.00"))


def test_2026_age_income_threshold_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, YEAR, CREDIT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2026_age_threshold_is_for_tax_year_2026() -> None:
    data = SOURCE.get(FAMILY, YEAR, CREDIT)

    assert data.tax_year == 2026


def test_2025_age_threshold_is_unchanged() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.values == Credit(amount=D("43169.00"))


def test_the_2026_age_threshold_is_the_2025_figure_indexed_by_one_point_zero_two_two() -> None:
    indexed = D("43169") * D("1.022")

    assert indexed.quantize(D("1"), rounding="ROUND_HALF_UP") == D("44119")
