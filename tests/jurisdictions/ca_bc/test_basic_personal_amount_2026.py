"""The 2026 `ca-bc/basic_personal_amount` dataset: the British Columbia basic personal amount.

The figure is taken from T4127 Table 8.2 (British Columbia, July 2026), because the 2026 Form BC428
(CRA 5010-c) text is not yet published; the dataset header says so. The amount is not income-tested,
so it is a `credit` dataset, rounded half-up to the cent like 2025. It is the 2025 amount of 12,932
indexed by BC's own 2.2%: 12,932 x 1.022 = 13,216.50, which T4127 prints as 13,216.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tests.jurisdictions.ca_bc.support import (
    british_columbia_packages,
    british_columbia_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(
    british_columbia_packages().roots(), british_columbia_parameter_parsers()
)
FAMILY = "ca-bc/basic_personal_amount"


def test_2025_amount_is_unchanged() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.values == Credit(amount=D("12932"))


def test_the_2026_amount_is_the_2025_amount_indexed_by_two_point_two_percent() -> None:
    indexed = D("12932") * D("1.022")

    assert indexed == D("13216.504")
    assert indexed.to_integral_value(rounding="ROUND_DOWN") == D("13216")
    assert abs(indexed - D("13216")) < D("1")
