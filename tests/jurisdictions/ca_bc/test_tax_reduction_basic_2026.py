"""The 2026 `ca-bc/tax_reduction_basic` dataset (provisional): 690 from T4127 (July 2026).

Not the January edition's indexed 575 and not the prorated payroll figure 805."""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rate import RATE
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_bc.support import (
    british_columbia_packages,
    british_columbia_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(
    british_columbia_packages().roots(), british_columbia_parameter_parsers()
)
FAMILY = "ca-bc/tax_reduction_basic"


def test_2026_tax_reduction_basic_is_690() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.values == Credit(D("690"))


def test_2026_tax_reduction_basic_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2025_tax_reduction_basic_is_unchanged() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.values == Credit(D("562"))


def test_the_reduction_ends_at_net_income_44_952() -> None:
    base = SOURCE.get("ca-bc/tax_reduction_base_amount", 2026, CREDIT).values
    rate = SOURCE.get("ca-bc/tax_reduction_rate", 2026, RATE).values
    basic = SOURCE.get(FAMILY, 2026, CREDIT).values

    end = base.amount + basic.amount / rate.value

    assert int(end) == 44952
